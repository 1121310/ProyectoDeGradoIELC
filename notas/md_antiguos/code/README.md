# Clasificador LSTM de eventos IEC 61850 GOOSE

Implementación auditable del primer clasificador del artículo incluido en este
directorio. El pipeline distingue `Normal`, `Disturbance` y `Attack` a partir de
`I_L1`, `I_L2`, `I_L3`, `stNum` y `sqNum`.

## Requisitos

- Python 3.13
- Dependencias fijadas en `requirements.txt`
- Dataset `smartgridadsc/IEC61850SecurityDataset` disponible localmente

```powershell
python -m pip install -r requirements.txt
$env:IEC61850_DATASET_ROOT = "C:\ruta\IEC61850SecurityDataset"
```

## Flujo reproducible

1. Inventariar y parsear los PCAP. El dataset fuente nunca se modifica.

   ```powershell
   python parse_goose.py --dataset-root $env:IEC61850_DATASET_ROOT
   ```

2. Auditar las diferencias entre Attack y la captura Normal de referencia.

   ```powershell
   python audit_muestras.py --dataset-root $env:IEC61850_DATASET_ROOT
   ```

3. Validar el reparto sin entrenar.

   ```powershell
   python diagnostics.py --split scenario --breve
   ```

4. Entrenar con escenarios completos separados.

   ```powershell
   python train_lstm.py --split scenario --run-id modelo_scenario
   ```

5. Reproducir exactamente la evaluación guardada.

   ```powershell
   python evaluate.py --run-id modelo_scenario
   ```

6. Obtener una estimación más robusta dejando un escenario fuera cada vez.

   ```powershell
   python crossval_loso.py --run-id loso_principal
   ```

> **Cuidado con los pasos 3–6.** `train_lstm.py`, `diagnostics.py` y
> `crossval_loso.py` usan **todas** las trazas del manifiesto: 4 IED por
> escenario Attack (28 trazas). Según `logs/auditoria_muestras.json`, solo 9
> de ellas difieren de `Normal/No_Variable_Loading`; las otras 19 tienen el
> mismo contenido GOOSE que la captura Normal pero llevan etiqueta Attack.
> `results/loso_w700_s0/` es anterior al manifiesto actual (2 ventanas por
> escenario Attack en vez de 4) y no es comparable.

## Reproducción del protocolo del paper

El paper divide aleatoriamente 29 muestras. Esto mezcla IED del mismo escenario
entre entrenamiento y validación y **no estima generalización**. Se conserva
únicamente para contrastar el resultado publicado:

```powershell
python paper_reproduction.py --mode paper29 --balance oversample `
  --run-id reproduccion_paper29
```

Las hipótesis disponibles son:

- `full`: 34 muestras, Tabla II literal a nivel de captura.
- `documented`: 28, IED involucrados según el README del dataset.
- `paper29`: exige exactamente 29 usando diferencias verificadas por la auditoría.
- `minimal`: 24, un PCAP por tipo de ataque y los dos IED Attack de Tabla II.

La auditoría debe existir y corresponder a los mismos archivos PCAP. Sus hashes
se verifican antes de entrenar.

### Configuración que reproduce el 100 %

```powershell
python paper_reproduction.py --mode paper29 --balance oversample `
  --seed 3 --start 0 --window 700 --run-id paper_100_seed3_start0
```

29 muestras, 23 de entrenamiento y 6 de validación, ventana de 700 paquetes
desde el índice 0, arquitectura de la Tabla III, Adam, 20 épocas, batch 32 y
balanceo de clases: accuracy de validación 1.0000, igual que la Figura 5 del
paper. La semilla se encontró por búsqueda (`paper_grid.py`); otras semillas
dan entre 0.50 y 0.83 con la misma configuración.

Ojo: aunque la Tabla II lista solo LIED10 y LIED12 para Attack, `paper29`
incluye `DM/AS3 LIED22`, porque toma las trazas Attack con diferencias
verificadas entre los 4 IED. El artefacto `paper_100_seed3_start0` lleva un
hash de código anterior; la re-ejecución con el código actual está en
`results/verif_determinismo/` (también 1.0000).

## Figuras del paper

```powershell
python paper_grid.py --modos paper29 --balances oversample --seeds 0-7 `
  --starts 0 --windows 100 200 300 400 500 600 700 800 900 1000 1100 1200 `
  1300 1400 1500 1600 1700 1800 --out fig2_interval.csv
python paper_grid.py --modos paper29 --balances oversample --seeds 0-7 `
  --starts 0-1100:10 --windows 700 --out fig3_start.csv
python paper_figures.py --fig2-csv results/fig2_interval.csv `
  --fig3-csv results/fig3_start.csv --run results/paper_100_seed3_start0
```

`paper_grid.py` entrena en memoria y solo guarda una fila por punto; sirve para
barrer miles de combinaciones. `paper_figures.py` dibuja las Figuras 2 a 5 en
`results/figuras_paper/`. En las Figuras 2 y 3 la curva del paper es la de una
sola configuración (semilla fija); alrededor se dibuja la dispersión entre
semillas, que el paper no reporta.

Las figuras existentes en `results/figuras_paper/` se hicieron con
`results/fig3_start_final.csv` (semillas 0–6, completo). El
`results/fig3_start.csv` que hay en disco quedó incompleto (814 de 888
puntos); si se regenera con el comando de arriba, debe terminar entero.

## Rejillas

```powershell
python run_experiments.py --fase sweep --balance oversample
python run_experiments.py --fase seeds --balance oversample `
  --seeds 0 1 2 3 4 5 6 7 8 9 --starts 0 300 470 600
```

Cada ejecución incorpora en su identidad todos los hiperparámetros, el hash del
manifiesto, el hash de la auditoría y el hash del código. Una caché antigua o de
otra configuración no se reutiliza. Los barridos son exploratorios: el mejor
punto no debe presentarse como rendimiento sobre un test independiente.

## Representación de datos

Cada traza conserva todos los paquetes GOOSE de un IED: 1.800 (600 por
bloque Status/Alarm/Measurement), o 1.801–1.805 en las trazas Attack con
paquetes inyectados. Measurement aporta las
corrientes; Status y Alarm reciben causalmente la última medición. Los paquetes
anteriores a la primera Measurement usan esa primera medición para evitar ceros
artificiales. `stNum/sqNum` pertenecen siempre al paquete actual y su continuidad
se comprueba por `gocbRef`, nunca mezclando bloques de control.

## Pruebas

```powershell
python -m unittest discover -v
```

Los resultados de `results/` anteriores a la versión 2 del esquema no son
comparables con esta implementación y deben regenerarse.
