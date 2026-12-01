"""
02_mapa_evidencia.py - Que IED registran cada evento.

Para cada escenario y cada uno de los 18 IED se compara la traza con la de
operacion normal del MISMO IED (Normal/No_Variable_Loading) y se miden dos
tipos de evidencia, sin entrenar ningun modelo.

  Comunicacion
    * paquetes de mas o de menos frente a la referencia
    * cambios de stNum y cambios de stNum sin reinicio de sqNum
    * paquetes cuyo contenido no aparece en la referencia (solo se cuenta
      cuando el cambio es localizado, es decir, menos del 50 % de la traza)
  Medicion
    * fraccion de paquetes cuya corriente se aleja de la referencia mas de
      K_SIGMA desviaciones estandar (con un piso de 1 A)

Ademas se guardan los instantes (t_rel) en que aparece la evidencia, que
03_experimentos.py usa para etiquetar ventanas por evento.

Salidas en pruebas_propias/resultados/:
    mapa_evidencia.csv       una fila por (escenario, IED)
    mapa_evidencia.png       mapa de calor escenario x IED
    evidencia_eventos.json   IED con evidencia e intervalos de tiempo
"""

from __future__ import annotations

import difflib

import numpy as np
import pandas as pd

import comun as K

K_SIGMA = 6.0            # umbral de desviacion de corriente
PISO_SIGMA = 1.0         # A, evita umbrales nulos en IED sin variacion
MIN_FRAC_MEDICION = 0.01 # 1 % de los paquetes
MAX_FRAC_LOCAL = 0.50    # por encima, el cambio de contenido no es localizado
CORR = ["I_L1", "I_L2", "I_L3"]


def cambios_stnum(d: pd.DataFrame) -> tuple[int, int, list[float]]:
    """Cambios de stNum por bloque de control, sin reinicio de sqNum, instantes."""
    n_cambios, n_sin_reinicio, tiempos = 0, 0, []
    for _, b in d.groupby("gocbRef", sort=False):
        st, sq, t = b["stNum"].to_numpy(), b["sqNum"].to_numpy(), b["t_rel"].to_numpy()
        sube = np.where(st[1:] > st[:-1])[0] + 1
        n_cambios += len(sube)
        n_sin_reinicio += int((sq[sube] != 0).sum())
        tiempos.extend(t[sube].tolist())
    return n_cambios, n_sin_reinicio, tiempos


def contenido_distinto(d: pd.DataFrame, ref: pd.DataFrame) -> tuple[int, list[float]]:
    """Paquetes de d que no casan con la secuencia de referencia."""
    clave = ["gocbRef", "stNum", "sqNum"] + CORR
    a = list(map(tuple, ref[clave].to_numpy()))
    b = list(map(tuple, d[clave].to_numpy()))
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    idx = []
    for op, _, _, j1, j2 in sm.get_opcodes():
        if op != "equal":
            idx.extend(range(j1, j2))
    return len(idx), d["t_rel"].to_numpy()[idx].tolist()


def desviacion_corriente(d: pd.DataFrame, ref: pd.DataFrame) -> tuple[float, list[float]]:
    med = ref[CORR].median()
    sig = np.maximum(ref[CORR].std().fillna(0).to_numpy(), PISO_SIGMA)
    fuera = (d[CORR].sub(med).abs() > K_SIGMA * sig).any(axis=1).to_numpy()
    return float(fuera.mean()), d["t_rel"].to_numpy()[fuera].tolist()


def intervalo(tiempos: list[float]) -> list[float] | None:
    return [round(min(tiempos), 3), round(max(tiempos), 3)] if tiempos else None


def main() -> int:
    man = K.cargar_manifest()
    arch = {(t["escenario"], t["ied"]): t for t in man["trazas"]}
    ieds = sorted({t["ied"] for t in man["trazas"]})
    escenarios = sorted(man["escenarios"], key=lambda e: (K.CLASES.index(man["escenarios"][e]["clase"]), e))

    filas, eventos = [], {}
    for esc in escenarios:
        clase = man["escenarios"][esc]["clase"]
        corto = man["escenarios"][esc]["corto"]
        eventos[esc] = {"clase": clase, "corto": corto, "ieds": {}}
        for ied in ieds:
            d = K.cargar_traza(arch[(esc, ied)]["archivo"])
            ref = K.cargar_traza(arch[(K.ESC_REFERENCIA, ied)]["archivo"])
            n_st, n_sq, t_st = cambios_stnum(d)
            n_dist, t_dist = contenido_distinto(d, ref)
            frac_dist = n_dist / len(d)
            frac_med, t_med = desviacion_corriente(d, ref)

            local = 0 < frac_dist < MAX_FRAC_LOCAL
            ev_com = (len(d) != len(ref)) or n_st > 0 or n_sq > 0 or local
            ev_med = frac_med >= MIN_FRAC_MEDICION
            t_com = t_st + (t_dist if local else [])

            filas.append({
                "clase": clase, "escenario": corto, "ied": ied,
                "tabla_ii": ied in K.IEDS_TABLA_II[clase],
                "paquetes_extra": len(d) - len(ref),
                "cambios_stNum": n_st, "stNum_sin_reinicio_sqNum": n_sq,
                "paquetes_distintos": n_dist, "frac_distintos": round(frac_dist, 4),
                "frac_corriente_desviada": round(frac_med, 4),
                "evidencia_comunicacion": ev_com, "evidencia_medicion": ev_med,
                "evidencia": ev_com or ev_med,
                "t_comunicacion": intervalo(t_com), "t_medicion": intervalo(t_med),
            })
            if ev_com or ev_med:
                eventos[esc]["ieds"][ied] = {
                    "comunicacion": ev_com, "medicion": ev_med,
                    "t_comunicacion": intervalo(t_com),
                    "t_medicion": intervalo(t_med),
                }
        print(f"{corto:22s} IED con evidencia: {sorted(eventos[esc]['ieds'])}")

    df = pd.DataFrame(filas)
    K.RESULTADOS.mkdir(parents=True, exist_ok=True)
    df.to_csv(K.RESULTADOS / "mapa_evidencia.csv", index=False)
    K.guardar_json({"parametros": {"K_SIGMA": K_SIGMA, "PISO_SIGMA": PISO_SIGMA,
                                    "MIN_FRAC_MEDICION": MIN_FRAC_MEDICION,
                                    "MAX_FRAC_LOCAL": MAX_FRAC_LOCAL,
                                    "referencia": K.ESC_REFERENCIA},
                    "escenarios": eventos}, K.RESULTADOS / "evidencia_eventos.json")
    dibujar(df, ieds)

    # Resumen frente a la Tabla II
    ev = df[df.evidencia & (df.clase != "Normal")]
    fuera = ev[~ev.tabla_ii]
    print(f"\nPares (escenario, IED) con evidencia en eventos: {len(ev)}")
    print(f"  dentro de la Tabla II : {int(ev.tabla_ii.sum())}")
    print(f"  fuera de la Tabla II  : {len(fuera)}")
    sin_cobertura = [e for e, g in ev.groupby("escenario") if not g.tabla_ii.any()]
    print(f"Escenarios sin ningun IED de la Tabla II con evidencia: {sin_cobertura}")
    return 0


def dibujar(df: pd.DataFrame, ieds: list[str]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap

    orden = list(dict.fromkeys(df["escenario"]))
    codigo = (df["evidencia_medicion"].astype(int) + 2 * df["evidencia_comunicacion"].astype(int))
    M = (df.assign(c=codigo).pivot(index="escenario", columns="ied", values="c")
           .loc[orden, ieds])
    cmap = ListedColormap(["#f2f2f2", "#9ecae1", "#fd8d3c", "#a63603"])
    fig, ax = plt.subplots(figsize=(12, 6.5))
    ax.imshow(M.to_numpy(), cmap=cmap, vmin=0, vmax=3, aspect="auto")
    ax.set_xticks(range(len(ieds)))
    ax.set_xticklabels(ieds, rotation=60, ha="right")
    ax.set_yticks(range(len(orden)))
    clases = df.drop_duplicates("escenario").set_index("escenario")["clase"]
    ax.set_yticklabels([f"{e}  ({clases[e]})" for e in orden])
    tii = set(K.IEDS_TABLA_II["Normal"])
    for k, lab in enumerate(ax.get_xticklabels()):
        if ieds[k] in tii:
            lab.set_fontweight("bold")
    ax.set_xticks(np.arange(-.5, len(ieds)), minor=True)
    ax.set_yticks(np.arange(-.5, len(orden)), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", length=0)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=cmap(i), label=l) for i, l in
                       enumerate(["Sin evidencia", "Cambio en corrientes",
                                  "Cambio en mensajes",
                                  "Corrientes y mensajes"])],
              loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False)
    ax.set_title("Evidencia de cada evento por IED frente a la operación normal del mismo IED\n"
                 "(en negrita los IED de la Tabla II de Pacheco et al.)")
    fig.tight_layout()
    fig.savefig(K.RESULTADOS / "mapa_evidencia.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
