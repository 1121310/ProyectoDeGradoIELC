"""
06_sensibilidad_umbrales.py - Que tan estable es el mapa de evidencia.

El mapa de 02_mapa_evidencia.py depende de tres elecciones:
  * K_SIGMA            desviaciones estandar para marcar una corriente como desviada
  * MIN_FRAC_MEDICION  fraccion minima de paquetes desviados
  * la captura de referencia (Normal/No_Variable_Loading)

Este script recalcula el mapa con una rejilla de valores y compara cada
variante con el mapa base (K_SIGMA=6, MIN_FRAC=0.01, referencia sin carga
variable). No entrena modelos.

Salidas en pruebas_propias/resultados/sensibilidad/:
    sensibilidad_umbrales.csv   una fila por (variante, escenario)
    resumen_variantes.csv       una fila por variante
    sensibilidad_umbrales.png
"""

from __future__ import annotations

import importlib.util
import json

import numpy as np
import pandas as pd

import comun as K

_spec = importlib.util.spec_from_file_location("mapa", K.AQUI / "02_mapa_evidencia.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

K_SIGMAS = [3.0, 4.0, 6.0, 8.0, 10.0]
MIN_FRACS = [0.005, 0.01, 0.02, 0.05]
REFERENCIAS = ["Normal/No_Variable_Loading/Normal", "Normal/Variable_Loading/VariableLoad"]
BASE = (6.0, 0.01, REFERENCIAS[0])
OUT = K.RESULTADOS / "sensibilidad"


def desviacion(d, ref, k_sigma):
    med = ref[M.CORR].median()
    sig = np.maximum(ref[M.CORR].std().fillna(0).to_numpy(), M.PISO_SIGMA)
    return float((d[M.CORR].sub(med).abs() > k_sigma * sig).any(axis=1).mean())


def main() -> int:
    man = K.cargar_manifest()
    arch = {(t["escenario"], t["ied"]): t["archivo"] for t in man["trazas"]}
    ieds = sorted({t["ied"] for t in man["trazas"]})
    eventos = [e for e, v in man["escenarios"].items() if v["clase"] != "Normal"]
    cache = {k: K.cargar_traza(v) for k, v in arch.items()}

    # Evidencia de comunicacion: no depende de K_SIGMA ni de MIN_FRAC.
    com, frac = {}, {}
    for ref_esc in REFERENCIAS:
        for e in eventos:
            for i in ieds:
                d, ref = cache[(e, i)], cache[(ref_esc, i)]
                n_st, n_sq, _ = M.cambios_stnum(d)
                n_dist, _ = M.contenido_distinto(d, ref)
                local = 0 < n_dist / len(d) < M.MAX_FRAC_LOCAL
                com[(ref_esc, e, i)] = (len(d) != len(ref)) or n_st > 0 or n_sq > 0 or local
                for ks in K_SIGMAS:
                    frac[(ref_esc, e, i, ks)] = desviacion(d, ref, ks)
        print(f"referencia {ref_esc}: listo")

    def mapa(ks, mf, ref_esc):
        return {e: {i for i in ieds
                    if com[(ref_esc, e, i)] or frac[(ref_esc, e, i, ks)] >= mf}
                for e in eventos}

    base = mapa(*BASE)
    tii = set(K.IEDS_TABLA_II["Normal"])
    filas, resumen = [], []
    for ref_esc in REFERENCIAS:
        for ks in K_SIGMAS:
            for mf in MIN_FRACS:
                m = mapa(ks, mf, ref_esc)
                iguales = 0
                for e in eventos:
                    a, b = base[e], m[e]
                    jac = len(a & b) / len(a | b) if (a | b) else 1.0
                    iguales += a == b
                    filas.append({"referencia": ref_esc.split("/")[1], "K_SIGMA": ks,
                                  "MIN_FRAC": mf, "escenario": man["escenarios"][e]["corto"],
                                  "n_ied": len(b), "jaccard_vs_base": round(jac, 3),
                                  "agregados": " ".join(sorted(b - a)),
                                  "quitados": " ".join(sorted(a - b)),
                                  "con_tabla_ii": bool(b & tii),
                                  "ieds": " ".join(sorted(b))})
                atk = [e for e in eventos if man["escenarios"][e]["clase"] == "Attack"]
                sin_tii = sorted(man["escenarios"][e]["corto"] for e in eventos if not (m[e] & tii))
                resumen.append({
                    "referencia": ref_esc.split("/")[1], "K_SIGMA": ks, "MIN_FRAC": mf,
                    "es_base": (ks, mf, ref_esc) == BASE,
                    "escenarios_identicos_a_base": f"{iguales}/{len(eventos)}",
                    "jaccard_medio": round(float(np.mean([f["jaccard_vs_base"] for f in filas[-len(eventos):]])), 3),
                    "pares_con_evidencia": sum(len(v) for v in m.values()),
                    "ieds_que_ven_ataques": " ".join(sorted(set().union(*(m[e] for e in atk)))),
                    "eventos_sin_ied_tabla_ii": " ".join(sin_tii),
                    "LIED11_unico_en_DM2_y_Composite": all(
                        "LIED11" in m[e] and not (m[e] & {"LIED10", "LIED12", "LIED21"})
                        for e in atk if man["escenarios"][e]["corto"] in ("DM/AS2", "CompositeAttack")),
                })

    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(filas)
    R = pd.DataFrame(resumen)
    df.to_csv(OUT / "sensibilidad_umbrales.csv", index=False)
    R.to_csv(OUT / "resumen_variantes.csv", index=False)
    dibujar(df)
    pd.set_option("display.width", 220)
    print(R.to_string(index=False))
    return 0


def dibujar(df):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axs = plt.subplots(1, 2, figsize=(13, 5.5), sharey=True)
    for ax, (ref, g) in zip(axs, df.groupby("referencia", sort=False)):
        P = g.assign(v=g["K_SIGMA"].map(lambda x: f"{x:g}σ") + " / " + (g["MIN_FRAC"] * 100).map(lambda x: f"{x:g} %")) \
             .pivot(index="escenario", columns="v", values="jaccard_vs_base")
        cols = [f"{k:g}σ / {m * 100:g} %" for k in K_SIGMAS for m in MIN_FRACS]
        P = P[cols]
        im = ax.imshow(P.to_numpy(), vmin=0, vmax=1, cmap="viridis", aspect="auto")
        ax.set_xticks(range(len(cols)))
        ax.set_xticklabels(cols, rotation=75, fontsize=7)
        ax.set_yticks(range(len(P)))
        ax.set_yticklabels(P.index)
        ax.set_title(f"Referencia: {ref}")
    fig.colorbar(im, ax=axs, shrink=0.8, label="Jaccard frente al mapa base (6σ / 1 %, sin carga variable)")
    fig.suptitle("Sensibilidad del conjunto de IED con evidencia a los umbrales y a la referencia")
    fig.savefig(OUT / "sensibilidad_umbrales.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
