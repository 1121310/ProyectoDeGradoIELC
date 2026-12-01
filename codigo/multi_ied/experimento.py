"""
experimento.py - Motor de los experimentos multi-IED (sin CLI).

Lo usan 03_experimento.py, 04_ranking_ied.py y 05_comparar.py.

Representacion
    Cada traza se pasa a una rejilla de 1 s. En cada segundo se guardan las
    corrientes (ultimo valor), stNum y sqNum (maximo) y, opcionalmente, el
    numero de paquetes recibidos en ese segundo (tasa). La rejilla permite
    alinear IED distintos en el tiempo y evita que la inundacion de DoS
    llene una ventana por numero de paquetes.

Modos
    traza   cada (escenario, IED) aporta ventanas independientes, como en la
            linea base de Pacheco et al.
    fusion  una muestra es una ventana del escenario con los canales de
            todos los IED del conjunto concatenados.

Etiquetado
    escenario  toda ventana toma la clase del escenario (protocolo de Pacheco).
    evento     una ventana toma la clase del escenario solo si contiene
               evidencia del evento (segun 02_mapa_evidencia.py) en el IED
               observado. Si no, se etiqueta Normal, porque su contenido es
               el de operacion normal.

Evaluacion
    Se deja un escenario fuera en cada pliegue (validacion cruzada por
    escenarios). Escalado (z-score) y pesos de clase se calculan solo con entrenamiento.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

import comun as K

CANALES = ["I_L1", "I_L2", "I_L3", "stNum", "sqNum", "tasa"]


@dataclass
class Config:
    modo: str = "traza"              # traza | fusion
    conjunto: str = "todos"          # tabla_ii | tabla_ii_clase | todos | evidencia | LIED10,LIED11
    etiquetado: str = "evento"       # evento | escenario
    ventana: int = 60                # s
    paso: int = 30                   # s
    con_tasa: bool = True
    incluir_dos_composite: bool = True
    semillas: list = field(default_factory=lambda: [0])
    epocas: int = 20
    lote: int = 32
    representacion: str = "absoluta"  # absoluta | diferencial | invariante

    def ident(self) -> str:
        c = self.conjunto.replace(",", "+")
        return (f"{self.modo}_{c}_{self.etiquetado}_w{self.ventana}p{self.paso}"
                f"{ {'absoluta': '', 'diferencial': '_dif', 'invariante': '_inv'}[self.representacion] }"
                f"{'' if self.con_tasa else '_sintasa'}"
                f"{'' if self.incluir_dos_composite else '_sinDoSComp'}"
                f"_s{'-'.join(map(str, self.semillas))}")


# ==========================================================================
# Datos
# ==========================================================================
_CACHE: dict = {}


def rejilla(d: pd.DataFrame) -> np.ndarray:
    """Traza -> matriz (segundos, 6) en rejilla de 1 s."""
    seg = np.floor(d["t_rel"].to_numpy()).astype(int)
    T = seg.max() + 1
    g = pd.DataFrame({"s": seg, "I_L1": d.I_L1, "I_L2": d.I_L2, "I_L3": d.I_L3,
                      "stNum": d.stNum, "sqNum": d.sqNum})
    agg = g.groupby("s").agg(I_L1=("I_L1", "last"), I_L2=("I_L2", "last"),
                             I_L3=("I_L3", "last"), stNum=("stNum", "max"),
                             sqNum=("sqNum", "max"), tasa=("I_L1", "size"))
    agg = agg.reindex(range(T))
    agg["tasa"] = agg["tasa"].fillna(0)
    agg = agg.ffill().bfill()
    return agg[CANALES].to_numpy(dtype=np.float32)


def diferencial(M: np.ndarray) -> np.ndarray:
    """stNum y sqNum -> cambio segundo a segundo, comprimido con signo*log1p.

    En la representacion absoluta sqNum crece de 0 a ~600 durante toda la
    captura, asi que su valor le dice al modelo en que momento de la captura
    esta la ventana. Como todos los ataques ocurren en los primeros ~60 s,
    el modelo aprende "sqNum bajo = ataque" y marca como ataque el inicio de
    cualquier captura normal. La diferencia elimina esa informacion de
    posicion y conserva lo que importa: cambios de stNum, saltos y
    reinicios de sqNum (incluidos los valores inyectados 9999).
    """
    M = M.copy()
    for j in (CANALES.index("stNum"), CANALES.index("sqNum")):
        d = np.diff(M[:, j])
        # El primer segundo no tiene anterior. Usar 0 crearia un valor atipico
        # identico en todas las capturas que delata la primera ventana; se
        # repite el cambio del segundo siguiente.
        d = np.concatenate([d[:1], d])
        M[:, j] = np.sign(d) * np.log1p(np.abs(d))
    return M


SUAVIZADO_S = 10   # s, promedio movil causal de las corrientes


def invariante(M: np.ndarray) -> np.ndarray:
    """Representacion diferencial + corrientes suavizadas.

    Las 14 capturas reproducen la MISMA secuencia de corrientes segundo a
    segundo (el ruido de medicion es identico en todas). Por eso la ventana
    inicial de cualquier captura es casi igual en todas, y como en los
    ataques esa ventana es la que contiene el evento, el modelo aprende a
    reconocer "la ventana inicial" en vez del paquete inyectado. Un promedio
    movil causal de SUAVIZADO_S segundos borra esa huella de ruido (~3 A) y
    conserva los cambios de nivel: fallas, baja frecuencia, carga variable y
    manipulacion sostenida de medidas.
    """
    M = diferencial(M)
    k = SUAVIZADO_S
    for j in range(3):
        c = np.cumsum(np.concatenate([[0.0], M[:, j].astype(np.float64)]))
        n = np.minimum(np.arange(1, len(M) + 1), k)
        M[:, j] = (c[1:] - c[np.maximum(np.arange(1, len(M) + 1) - k, 0)]) / n
    return M


def cargar_datos():
    if "datos" in _CACHE:
        return _CACHE["datos"]
    man = K.cargar_manifest()
    with open(K.RESULTADOS / "evidencia_eventos.json", encoding="utf-8") as fh:
        ev = json.load(fh)["escenarios"]
    G = {}
    for t in man["trazas"]:
        G[(t["escenario"], t["ied"])] = rejilla(K.cargar_traza(t["archivo"]))
    esc = {e: v["clase"] for e, v in man["escenarios"].items()}
    _CACHE["datos"] = (G, esc, ev, man)
    return _CACHE["datos"]


def intervalos(ev: dict, esc: str, ied: str) -> list[tuple[float, float]]:
    info = ev[esc]["ieds"].get(ied)
    if not info:
        return []
    return [tuple(info[k]) for k in ("t_comunicacion", "t_medicion") if info[k]]


def toca(ini: float, fin: float, ivs) -> bool:
    return any(a < fin and b >= ini for a, b in ivs)


def ieds_conjunto(cfg: Config, clase: str, todos: list[str], ev: dict,
                  esc_train: list[str]) -> list[str]:
    c = cfg.conjunto
    if c == "todos":
        return todos
    if c == "tabla_ii":
        return sorted(K.IEDS_TABLA_II["Normal"])
    if c == "tabla_ii_clase":
        return K.IEDS_TABLA_II[clase]
    if c == "evidencia":
        # Solo con escenarios de ENTRENAMIENTO, para no usar el escenario de prueba.
        u = set()
        for e in esc_train:
            if ev[e]["clase"] != "Normal":
                u |= set(ev[e]["ieds"])
        return sorted(u)
    return [x.strip() for x in c.split(",")]


def construir(cfg: Config, escenarios: list[str], esc_train: list[str]):
    """Ventanas, etiquetas y grupo (escenario) para la lista de escenarios."""
    G, clase_de, ev, _ = cargar_datos()
    if cfg.representacion != "absoluta":
        f = {"diferencial": diferencial, "invariante": invariante}[cfg.representacion]
        clave = "datos_" + cfg.representacion
        if clave not in _CACHE:
            _CACHE[clave] = {k: f(v) for k, v in G.items()}
        G = _CACHE[clave]
    todos = sorted({i for (_, i) in G})
    canales = slice(None) if cfg.con_tasa else slice(0, 5)
    X, y, grupo, origen = [], [], [], []
    for e in escenarios:
        clase = clase_de[e]
        ieds = ieds_conjunto(cfg, clase, todos, ev, esc_train)
        if cfg.modo == "traza":
            for ied in ieds:
                M = G[(e, ied)][:, canales]
                ivs = intervalos(ev, e, ied)
                for s in range(0, M.shape[0] - cfg.ventana + 1, cfg.paso):
                    lab = etiqueta(cfg, clase, s, ivs)
                    X.append(M[s:s + cfg.ventana]); y.append(lab)
                    grupo.append(e); origen.append(ied)
        else:  # fusion
            T = min(G[(e, i)].shape[0] for i in ieds)
            M = np.concatenate([G[(e, i)][:T, canales] for i in ieds], axis=1)
            ivs = [iv for i in ieds for iv in intervalos(ev, e, i)]
            for s in range(0, T - cfg.ventana + 1, cfg.paso):
                X.append(M[s:s + cfg.ventana]); y.append(etiqueta(cfg, clase, s, ivs))
                grupo.append(e); origen.append("+".join(ieds))
    return (np.stack(X), np.array(y), np.array(grupo), np.array(origen))


def etiqueta(cfg: Config, clase: str, s: int, ivs) -> int:
    if cfg.etiquetado == "escenario" or clase == "Normal":
        return K.CLASES.index(clase)
    return K.CLASES.index(clase) if toca(s, s + cfg.ventana, ivs) else 0


# ==========================================================================
# Modelo (arquitectura de la Tabla III de Pacheco et al.)
# ==========================================================================
def modelo(T: int, F: int):
    import tensorflow as tf
    from tensorflow.keras import layers
    m = tf.keras.Sequential([
        layers.Input((T, F)),
        layers.LSTM(64, return_sequences=True), layers.Dropout(0.30),
        layers.LSTM(32), layers.Dropout(0.30),
        layers.Dense(32, activation="relu"), layers.Dropout(0.20),
        layers.Dense(len(K.CLASES), activation="softmax"),
    ])
    m.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
              loss="categorical_crossentropy", metrics=["accuracy"])
    return m


def pesos_clase(y) -> dict:
    """Balanceo de clases por pesos inversos a la frecuencia (solo training)."""
    clases, n = np.unique(y, return_counts=True)
    return {int(c): float(len(y) / (len(clases) * k)) for c, k in zip(clases, n)}


# ==========================================================================
# Validacion cruzada dejando un escenario fuera
# ==========================================================================
def ejecutar(cfg: Config, verbose: bool = True) -> dict:
    import tensorflow as tf
    _, clase_de, _, _ = cargar_datos()
    escenarios = sorted(e for e in clase_de
                        if cfg.incluir_dos_composite
                        or not any(k in e for k in ("Denial", "Composite")))
    filas = []
    t0 = time.time()
    for semilla in cfg.semillas:
        for e_test in escenarios:
            tf.keras.utils.set_random_seed(semilla)
            e_train = [e for e in escenarios if e != e_test]
            Xtr, ytr, _, _ = construir(cfg, e_train, e_train)
            Xte, yte, _, ote = construir(cfg, [e_test], e_train)
            mu = Xtr.reshape(-1, Xtr.shape[2]).mean(0)
            sd = Xtr.reshape(-1, Xtr.shape[2]).std(0) + 1e-6
            Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
            m = modelo(Xtr.shape[1], Xtr.shape[2])
            m.fit(Xtr, tf.keras.utils.to_categorical(ytr, len(K.CLASES)),
                  epochs=cfg.epocas, batch_size=cfg.lote, verbose=0,
                  class_weight=pesos_clase(ytr), shuffle=True)
            p = m.predict(Xte, verbose=0)
            pred = p.argmax(1)
            for k in range(len(yte)):
                filas.append({"semilla": semilla, "escenario": e_test,
                              "clase_escenario": clase_de[e_test], "ied": ote[k],
                              "y": int(yte[k]), "pred": int(pred[k]),
                              **{f"p_{c}": float(p[k, j]) for j, c in enumerate(K.CLASES)}})
            if verbose:
                acc = float((pred == yte).mean())
                print(f"  semilla {semilla} | prueba {K.nombre_corto(e_test):20s} "
                      f"ventanas={len(yte):4d} acc={acc:.2f}  ({time.time()-t0:.0f} s)")
            tf.keras.backend.clear_session()
    pred = pd.DataFrame(filas)
    por_semilla = {int(s): metricas(g) for s, g in pred.groupby("semilla")}
    return {"config": asdict(cfg), "id": cfg.ident(), "predicciones": pred,
            "metricas": metricas(pred), "metricas_por_semilla": por_semilla,
            "resumen_semillas": resumir(por_semilla)}


def escalares(m: dict) -> dict:
    """Numeros que se promedian entre semillas."""
    ev = [v for v in m["por_escenario"].values() if v["clase"] != "Normal"]
    no = [v for v in m["por_escenario"].values() if v["clase"] == "Normal"]
    return {"macro_f1": m["macro_f1"], "accuracy": m["accuracy"],
            **{f"recall_{c}": v for c, v in m["recall"].items() if v is not None},
            "eventos_detectados": sum(v["detectado"] for v in ev),
            "eventos_total": len(ev),
            "falsas_alarmas_normal": float(np.mean([v["falsas_alarmas"] for v in no])) if no else None}


def resumir(por_semilla: dict) -> dict:
    """Media, desviacion, minimo y maximo de cada metrica entre semillas."""
    tabla = pd.DataFrame([escalares(m) for m in por_semilla.values()])
    out = {"n_semillas": len(tabla)}
    for c in tabla.columns:
        v = tabla[c].dropna().astype(float)
        out[c] = {"media": float(v.mean()), "std": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
                  "min": float(v.min()), "max": float(v.max())}
    return out


def metricas(pred: pd.DataFrame) -> dict:
    y, p = pred["y"].to_numpy(), pred["pred"].to_numpy()
    n = len(K.CLASES)
    cm = np.zeros((n, n), int)
    for a, b in zip(y, p):
        cm[a, b] += 1
    rec = {c: (float(cm[i, i] / cm[i].sum()) if cm[i].sum() else None)
           for i, c in enumerate(K.CLASES)}
    prec = {c: (float(cm[i, i] / cm[:, i].sum()) if cm[:, i].sum() else 0.0)
            for i, c in enumerate(K.CLASES)}
    f1 = {}
    for c in K.CLASES:
        r, q = rec[c], prec[c]
        f1[c] = (2 * r * q / (r + q)) if r and q else 0.0
    validas = [c for c in K.CLASES if rec[c] is not None]
    # Deteccion por escenario: el escenario de evento se considera detectado si
    # alguna ventana que contiene el evento se clasifica en su clase.
    det = {}
    for e, g in pred.groupby("escenario"):
        c = g["clase_escenario"].iloc[0]
        ci = K.CLASES.index(c)
        if c == "Normal":
            det[K.nombre_corto(e)] = {"clase": c, "falsas_alarmas": float((g.pred != 0).mean())}
        else:
            ev = g[g.y == ci]
            det[K.nombre_corto(e)] = {"clase": c,
                                      "recall_evento": float((ev.pred == ci).mean()) if len(ev) else None,
                                      "detectado": bool((ev.pred == ci).any()) if len(ev) else False}
    return {"n_ventanas": int(len(y)), "accuracy": float((y == p).mean()),
            "macro_f1": float(np.mean([f1[c] for c in validas])),
            "recall": rec, "precision": prec, "f1": f1,
            "matriz_confusion": cm.tolist(), "por_escenario": det}


def guardar(res: dict) -> None:
    out = K.RESULTADOS / "experimentos" / res["id"]
    out.mkdir(parents=True, exist_ok=True)
    res["predicciones"].to_csv(out / "predicciones.csv", index=False)
    K.guardar_json({"config": res["config"], "metricas": res["metricas"],
                    "resumen_semillas": res.get("resumen_semillas"),
                    "metricas_por_semilla": res.get("metricas_por_semilla")},
                   out / "resumen.json")
