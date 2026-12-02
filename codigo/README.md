# Código

Todo el código del proyecto. Los scripts de esta carpeta son la réplica de Pacheco *et al.* y la decodificación de GOOSE. `multi_ied/` contiene el modelo extendido con varios IED, que reutiliza el decodificador y la configuración de esta carpeta.

## Requisitos

```
python -m pip install -r requirements.txt
```

El dataset está en `dataset/IEC61850SecurityDataset/` y los scripts lo usan por defecto. Otra copia se indica con `--dataset-root` o con la variable `IEC61850_DATASET_ROOT`. El código nunca modifica el dataset.

## Dónde se guarda cada cosa

| Qué | Dónde |
|---|---|
| Trazas decodificadas de la línea base | `codigo/processed_data/` |
| Inventario y auditoría de las trazas de ataque | `codigo/logs/` |
| Resultados y modelos de la réplica | `pruebas_pacheco/resultados/` y `pruebas_pacheco/modelos/` |
| Trazas de los 18 IED | `codigo/multi_ied/datos/` (se generan con el paso 1 y no se suben) |
| Mapa de evidencia, sensibilidad, ranking y experimentos con IED fuera de la Tabla II | `pruebas_propias/resultados/` |
| Experimentos con los IED de la Tabla II y comparaciones | `pruebas_conjuntas/resultados/` |

## 1. Réplica de Pacheco *et al.*

Desde `codigo/`.

```
python parse_goose.py
python audit_muestras.py
python paper_reproduction.py --mode paper29 --balance oversample --seed 3 --start 0 --window 700 --run-id paper_100_seed3_start0
```

El primer comando decodifica las capturas de los 4 IED de la Tabla II. El segundo compara cada traza de ataque con la captura normal y guarda qué trazas difieren, que es lo que permite reconstruir las 29 muestras. El tercero reproduce el 100 %. Las trazas y la auditoría deben corresponder a la misma copia del dataset, así que si se vuelve a decodificar también se vuelve a auditar. Los barridos y las figuras están en `pruebas_pacheco/README.md`.

Modos de selección de muestras de `paper_reproduction.py`

| Modo | Muestras |
|---|---|
| `paper29` | 29, las trazas de ataque de los 4 IED que difieren de la captura normal según la auditoría. Es el que reproduce el artículo |
| `full` | 34, la Tabla II literal |
| `documented` | 28, los IED involucrados según el README del dataset |
| `minimal` | 24, una captura por tipo de ataque y los dos IED de ataque de la Tabla II |

## 2. Modelo extendido y comparaciones

Desde `codigo/`. Corre todo, se puede interrumpir y retomar porque salta lo que ya tiene resultados.

```
python multi_ied/correr_todo.py --procesos 2
```

Pasos, también ejecutables por separado

| Paso | Script | Qué hace | Guarda en |
|---|---|---|---|
| 1 | `multi_ied/01_extraer_todos.py` | Extrae las trazas de los 18 IED en los 14 escenarios | `multi_ied/datos/` |
| 2 | `multi_ied/02_mapa_evidencia.py` | Determina qué IED registran cada evento, sin entrenar | `pruebas_propias/` |
| 3 | `multi_ied/06_sensibilidad_umbrales.py` | Recalcula el mapa con 40 variantes de umbrales y referencia | `pruebas_propias/` |
| 4 | `multi_ied/03_experimento.py` | Entrena una configuración con una o varias semillas | `pruebas_propias/` o `pruebas_conjuntas/` según los IED |
| 5 | `multi_ied/07_unir_semillas.py` | Une las semillas 0 a 4 de cada configuración | Junto a cada experimento |
| 6 | `multi_ied/04_ranking_ied.py` | Un clasificador por cada IED | `pruebas_propias/` |
| 7 | `multi_ied/05_comparar.py` | Tabla y figura que comparan todas las configuraciones | `pruebas_conjuntas/` |
| 8 | `multi_ied/08_falsas_alarmas_posicion.py` | Falsas alarmas dentro y fuera de los primeros 70 s | `pruebas_conjuntas/` |

Ejemplos del paso 4

```
python multi_ied/03_experimento.py --modo fusion --conjunto todos --semillas 0 1 2 3 4
python multi_ied/03_experimento.py --conjunto tabla_ii_clase --etiquetado escenario
python multi_ied/03_experimento.py --modo fusion --conjunto todos --representacion diferencial
python multi_ied/03_experimento.py --modo fusion --conjunto todos --ventana 120 --paso 60
python multi_ied/03_experimento.py --modo fusion --conjunto LIED10,LIED11,LIED12
```

La batería completa son 33 configuraciones por 5 semillas. `--rapido` corre una semilla con 3 épocas para probar que todo funciona, pero guarda con el mismo nombre que la corrida real, así que esos resultados se deben borrar antes de la corrida completa.

## Pruebas unitarias

```
python -m pip install pytest
python -m pytest tests
```
