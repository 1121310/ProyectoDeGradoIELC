"""
correr_todo.py - Corre el estudio multi-IED completo en orden.

    python multi_ied/correr_todo.py --dataset-root "C:/ruta/IEC61850SecurityDataset"

Pasos:
  1. 01_extraer_todos.py          trazas de los 18 IED en los 14 escenarios
  2. 02_mapa_evidencia.py         que IED registran cada evento
  3. 06_sensibilidad_umbrales.py  estabilidad del mapa (umbrales y referencia)
  4. 03_experimento.py            cada experimento, UNA SEMILLA POR PROCESO
  5. 07_unir_semillas.py          une las semillas de cada experimento
  6. 04_ranking_ied.py            un clasificador por IED (reutiliza el paso 4)
  7. 05_comparar.py               tabla y figura comparativas
  8. 08_falsas_alarmas_posicion.py  donde ocurren las falsas alarmas

Cada semilla corre en su propio proceso para poder repartir el trabajo
(--procesos N corre N a la vez, con un hilo cada uno) y retomar si se
interrumpe: lo que ya tiene resultados se salta. Con 2 nucleos la bateria
completa (165 corridas) tarda del orden de 7-8 horas.

Opciones:
    --rapido        3 epocas y una semilla, para probar que todo corre
    --semillas ...  por defecto 0 1 2 3 4
    --procesos N    por defecto 1
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent

IEDS = ["BIED100", "LIED10", "LIED11", "LIED12", "LIED20", "LIED21", "LIED22",
        "LIED30", "LIED31", "LIED32", "LIED33", "LIED40", "LIED41", "LIED42",
        "LIED43", "TIED13", "TIED23", "UFIED"]

# Experimentos principales (representacion absoluta, como Pacheco et al.)
EXPERIMENTOS = [
    ["--conjunto", "todos"],
    ["--conjunto", "evidencia"],
    ["--conjunto", "tabla_ii"],
    # Protocolo de Pacheco (IED por clase, etiqueta por escenario) evaluado por escenarios
    ["--conjunto", "tabla_ii_clase", "--etiquetado", "escenario"],
    # Fusion: una muestra con los canales de varios IED
    ["--modo", "fusion", "--conjunto", "todos"],
    ["--modo", "fusion", "--conjunto", "evidencia"],
    ["--modo", "fusion", "--conjunto", "tabla_ii"],
]
# Conjuntos minimos sugeridos por el ranking
EXPERIMENTOS.append(["--modo", "fusion", "--conjunto", "LIED10,LIED11,LIED12,LIED21,LIED22"])
EXPERIMENTOS.append(["--modo", "fusion", "--conjunto", "LIED10,LIED11,LIED12,LIED32"])
# Representaciones alternativas (control del atajo de posicion)
for _r in ("diferencial", "invariante"):
    for _c in ("todos", "tabla_ii"):
        EXPERIMENTOS.append(["--modo", "fusion", "--conjunto", _c, "--representacion", _r])
# Sensibilidad al tamano de ventana
for _v, _p in ((30, 15), (120, 60)):
    EXPERIMENTOS.append(["--modo", "fusion", "--conjunto", "todos",
                         "--ventana", str(_v), "--paso", str(_p)])
# Ranking: un experimento por IED
EXPERIMENTOS += [["--conjunto", i] for i in IEDS]


def correr(script: str, *args: str, hilos: int | None = None) -> None:
    cmd = [sys.executable, str(AQUI / script), *args]
    env = dict(os.environ, **({"MULTI_IED_HILOS": str(hilos)} if hilos else {}))
    print(">>>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, env=env)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset-root", default=None)
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--semillas", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--procesos", type=int, default=1)
    a = ap.parse_args()
    semillas = [0] if a.rapido else a.semillas
    extra = ["--epocas", "3"] if a.rapido else []

    if not (AQUI / "datos" / "manifest.json").exists():
        if not a.dataset_root:
            sys.exit("Falta --dataset-root para extraer las trazas la primera vez.")
        correr("01_extraer_todos.py", "--dataset-root", a.dataset_root)
    correr("02_mapa_evidencia.py")
    correr("06_sensibilidad_umbrales.py")

    trabajos = [[*e, "--semillas", str(s), *extra] for e in EXPERIMENTOS for s in semillas]
    hilos = 1 if a.procesos > 1 else None
    with ThreadPoolExecutor(a.procesos) as ex:
        list(ex.map(lambda t: correr("03_experimento.py", *t, hilos=hilos), trabajos))

    sem = list(map(str, semillas))
    sufijo = "_s" + "-".join(sem)
    if len(semillas) > 1:
        correr("07_unir_semillas.py", "--semillas", *sem)
    correr("04_ranking_ied.py", "--semillas", *sem, *extra)
    correr("05_comparar.py", "--sufijo", sufijo)
    correr("08_falsas_alarmas_posicion.py", "--sufijo", sufijo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
