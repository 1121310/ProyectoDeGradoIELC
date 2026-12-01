# Proyecto de grado: subestación digital, banco HIL y clasificación LSTM — documento único

**Jaime Alfonso Rueda Pérez · Ingeniería Eléctrica y Electrónica, Uniandes · armado el 13 de noviembre de 2026**

Este archivo junta en uno solo los 18 documentos `.md` que estaban repartidos en tres carpetas. La sección 1
es el estado al día. La sección 2 dice de qué archivo sale cada parte y si sigue vigente. Desde la Parte A
en adelante está el contenido completo de cada documento, sin recortes; solo se bajó el nivel de sus títulos.
Los archivos originales se movieron, sin cambios y con la misma estructura de carpetas, a
`C:\Users\jaime\Desktop\TESIS_IELE\_md_antiguos\`. La sección 2 da la ubicación que tenía cada uno.

Explicación con gráficas del clasificador de SV y del enlace en vivo: https://claude.ai/artifact/4eMbDrCH3f64G4xPFJoDQ1

## 1. Estado al 13 de noviembre de 2026

```
ATPDraw → Typhoon HIL402 → Omicron CMS 356 → MU320E → switch S20 → PC ("Ethernet 4", SV 9-2LE a 4800 Hz)
        → receptor SV → LSTM (en el PC) → servidor Modbus TCP (PC) ← RTAC SEL-3555 (cliente)
```

| Parte | Qué es | Dónde está | Estado |
|---|---|---|---|
| A | Clasificador LSTM de GOOSE (primer paper) | `TESIS_IELE\code` | Terminado. Reproduce el 100 % de validación del paper (6 de 6 muestras). No se modifica |
| A | Estudio multi-IED | `TESIS_IELE\code\multi_ied` | Terminado. Con 18 IED el macro-F1 sube de 0,63 a 0,76 (5 semillas) |
| B | Banco HIL: ATP → Typhoon → CMS → MU → SV | `SimuPRYG_IELE` (`pipeline_hil.py`) | Los 4 eventos capturados: 2021 ventanas de 0,4 s en `dataset_total.npz` |
| B | Clase Regimen real | `SimuPRYG_IELE\Capturas_SV\Regimen` | Capturada, pero la corriente de la fase B llegó en 0 A. **Hay que recapturarla** |
| C | Clasificador LSTM de SV, v1 | `TESIS_IELE\code_SV` | Entrenado. 100 % en prueba, pero la línea base usa atajos. Modelo recomendado: `aug_ventana_e100` |
| C | Clasificador de SV, v2 | Encargo en F.2 de este documento | Sin empezar. Espera la Regimen real |
| D | Servidor Modbus TCP y proyecto del RTAC | `Proyecto_Grado_HIL_SV\7_Modbus_RTAC` | Servidor con 16 pruebas que pasan. Proyecto `LSTM_RTAC_Prueba` solo offline |
| E | Clasificador en vivo | `TESIS_IELE\code_vivo` | Escrito y probado sin red en una máquina virtual Linux. **No probado en Windows, con la MU ni con el RTAC** |

Lo que falta, en orden:

1. Correr `python pruebas_vivo.py` en Windows, dentro de `code_vivo` (unos 5 minutos, sin red).
2. Revisar el circuito de corriente de la fase B (cable CMS → MU) y recapturar Regimen.
3. Entrenar la v2 del clasificador de SV con la Regimen real.
4. Bajar `CLASE_MAX` de 99 a 4 en PRG_IA y probar el enlace con el RTAC físico (checklist en E.1 y en el documento enlazado arriba).
5. Correr `clasificador_vivo.py --fuente vivo` con la Typhoon y medir tramas perdidas y latencia.
6. Más adelante: GOOSE (falta instalar acSELerator Architect), TRIP del SEL-411L y HMI del RTAC.
7. Escribir el artículo.

Tres advertencias que cruzan varias partes:

- El 100 % del clasificador de SV no significa que reconozca el evento: cada clase viene de un circuito y un punto de operación distintos, y la línea base acierta sin ver el evento (C.2).
- En vivo, el modelo recomendado detectó los 42 casos de prueba sin falsos positivos, pero sobre régimen sintético. Con el banco conectado sigue diciendo CapBank, y el arranque de la reproducción lo llama Recierre (E.1).
- Modbus reemplaza a GOOSE solo por ahora. Nada de esto valida GOOSE ni sus tiempos.

No se incluyeron: los 371 archivos `*_Model.md` (los genera la Typhoon al compilar, uno por caso, casi todos en `Modelos_Typhoon`) y el `README.md` del dataset público `IEC61850SecurityDataset` (es de sus autores).

## 2. Mapa: de qué archivo sale cada sección

| Sección | Contenido | Ubicación original | Modificado | Vigencia |
|---|---|---|---|---|
| A.1 | Clasificador LSTM de GOOSE: cómo correrlo | `C:\Users\jaime\Desktop\TESIS_IELE\code\README.md` | 2026-10-02 | Vigente |
| A.2 | Reproducción de la Sección II del paper | `C:\Users\jaime\Desktop\TESIS_IELE\code\results\REPRODUCCION_PAPER.md` | 2026-10-02 | Vigente |
| A.3 | Estudio multi-IED: cómo correrlo | `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\README.md` | 2026-10-21 | Vigente |
| A.4 | Estudio multi-IED: resultados finales | `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\RESULTADOS.md` | 2026-10-21 | Vigente |
| A.5 | Brief original del clasificador de SV | `C:\Users\jaime\Desktop\TESIS_IELE\code\BRIEF_SAMPLED_VALUES.md` | 2026-08-18 | Histórico |
| B.1 | Estado del banco HIL al 11 de noviembre | `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\ESTADO_DEL_PROYECTO.md` | 2026-11-11 | Desactualizado |
| B.2 | Primer flujo de trabajo (carpetas 1 a 6) | `C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\LEEME_PRIMERO.md` | 2026-11-09 | Histórico |
| C.1 | code_SV: cómo correrlo | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\README.md` | 2026-11-12 | Vigente |
| C.2 | Informe del clasificador de SV (v1, 5 clases) | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\INFORME_SV.md` | 2026-11-12 | Vigente |
| D.1 | Servidor Modbus y configuración del RTAC | `C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\7_Modbus_RTAC\LEEME_MODBUS.md` | 2026-11-13 | Vigente |
| E.1 | code_vivo: SV → LSTM → Modbus → RTAC | `C:\Users\jaime\Desktop\TESIS_IELE\code_vivo\LEEME_VIVO.md` | 2026-11-13 | Vigente |
| F.1 | Encargo del clasificador de SV, v1 | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\PROMPT_LSTM_SV.md` | 2026-11-12 | Histórico |
| F.2 | Encargo del clasificador de SV, v2 | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\PROMPT_LSTM_SV_v2.md` | 2026-11-12 | Vigente |
| F.3 | Encargo del clasificador en vivo | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\PROMPT_CLASIFICADOR_VIVO.md` | 2026-11-13 | Histórico |
| G.1 | Estudio multi-IED preliminar: cómo correrlo | `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\_version_preliminar\README.md` | 2026-10-02 | Histórico |
| G.2 | Estudio multi-IED: resultados preliminares (1 semilla) | `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\_version_preliminar\RESULTADOS_PRELIMINARES.md` | 2026-10-02 | Histórico |
| G.3 | code_SV de 4 clases: cómo correrlo | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\resultados_4clases\codigo\README.md` | 2026-11-12 | Histórico |
| G.4 | Informe del clasificador de SV de 4 clases | `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\resultados_4clases\codigo\INFORME_SV.md` | 2026-11-12 | Histórico |

---

# Parte A. Clasificador GOOSE (primer paper) y estudio multi-IED

## A.1 Clasificador LSTM de GOOSE: cómo correrlo

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\README.md` (ahora en `_md_antiguos\TESIS_IELE\code\README.md`) · modificado el 2026-10-02 · **Vigente**

### Clasificador LSTM de eventos IEC 61850 GOOSE

Implementación auditable del primer clasificador del artículo incluido en este
directorio. El pipeline distingue `Normal`, `Disturbance` y `Attack` a partir de
`I_L1`, `I_L2`, `I_L3`, `stNum` y `sqNum`.

#### Requisitos

- Python 3.13
- Dependencias fijadas en `requirements.txt`
- Dataset `smartgridadsc/IEC61850SecurityDataset` disponible localmente

```powershell
python -m pip install -r requirements.txt
$env:IEC61850_DATASET_ROOT = "C:\ruta\IEC61850SecurityDataset"
```

#### Flujo reproducible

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

#### Reproducción del protocolo del paper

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

##### Configuración que reproduce el 100 %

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

#### Figuras del paper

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

#### Rejillas

```powershell
python run_experiments.py --fase sweep --balance oversample
python run_experiments.py --fase seeds --balance oversample `
  --seeds 0 1 2 3 4 5 6 7 8 9 --starts 0 300 470 600
```

Cada ejecución incorpora en su identidad todos los hiperparámetros, el hash del
manifiesto, el hash de la auditoría y el hash del código. Una caché antigua o de
otra configuración no se reutiliza. Los barridos son exploratorios: el mejor
punto no debe presentarse como rendimiento sobre un test independiente.

#### Representación de datos

Cada traza conserva todos los paquetes GOOSE de un IED: 1.800 (600 por
bloque Status/Alarm/Measurement), o 1.801–1.805 en las trazas Attack con
paquetes inyectados. Measurement aporta las
corrientes; Status y Alarm reciben causalmente la última medición. Los paquetes
anteriores a la primera Measurement usan esa primera medición para evitar ceros
artificiales. `stNum/sqNum` pertenecen siempre al paquete actual y su continuidad
se comprueba por `gocbRef`, nunca mezclando bloques de control.

#### Pruebas

```powershell
python -m unittest discover -v
```

Los resultados de `results/` anteriores a la versión 2 del esquema no son
comparables con esta implementación y deben regenerarse.

## A.2 Reproducción de la Sección II del paper

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\results\REPRODUCCION_PAPER.md` (ahora en `_md_antiguos\TESIS_IELE\code\results\REPRODUCCION_PAPER.md`) · modificado el 2026-10-02 · **Vigente**

### Reproducción de la Sección II del paper (clasificador GOOSE)

Objetivo: obtener el 100 % de accuracy de validación que reporta el artículo
`IEEE_Conference_Template_Juan_Pablo_vFinal (3).pdf` y reproducir sus figuras.

#### Resultado

**Conseguido: accuracy de validación = 1.0000, 6/6 muestras.**

```powershell
python paper_reproduction.py --mode paper29 --balance oversample `
  --seed 3 --start 0 --window 700 --run-id paper_100_seed3_start0
```

Artefactos: `results/paper_100_seed3_start0/` y `models/paper_100_seed3_start0/`.

##### Correspondencia con el paper

| Elemento del paper | Valor del paper | Esta reproducción |
|---|---|---|
| Muestras totales | 29 | 29 (`--mode paper29`) |
| Reparto | 80 / 20 → 23 train, 6 validación | 23 train, 6 validación |
| Features | fasor de corriente, `stNum`, `sqNum` | `I_L1`, `I_L2`, `I_L3`, `stNum`, `sqNum` |
| IEDs (Tabla II) | Normal/Disturbance: LIED10, LIED22, LIED12, LIED21 · Attack: LIED10, LIED12 | Normal/Disturbance idénticos. **Attack NO es idéntico**: `paper29` toma las 9 trazas Attack que la auditoría encontró distintas de Normal dentro de los 4 IEDs, e incluye `DM/AS3 LIED22` (fuera de la Tabla II). Las 9: DM/AS1 LIED10, DM/AS3 LIED22, MS/AS1–AS3 LIED10 y LIED12, MS/AS4 LIED10 |
| Casos excluidos | DoS y Composite | idénticos |
| Arquitectura (Tabla III) | LSTM 64 (`return_sequences=True`) → Dropout 30 % → LSTM 32 → Dropout 30 % → Dense 32 ReLU → Dropout 20 % → Dense 3 softmax | idéntica |
| Optimizador / pérdida | Adam, categorical crossentropy | idénticos |
| Épocas / batch | 20 / 32 | 20 / 32 |
| Balanceo de clases | "class balancing was performed" | `oversample` sobre training |
| Intervalo de adquisición | 700 paquetes | 700 |
| Accuracy de validación | 100 % | **100 %** |

##### Matriz de confusión (Fig. 5)

|                | pred Normal | pred Failure | pred Attack |
|----------------|---|---|---|
| real Normal    | 2 | 0 | 0 |
| real Failure   | 0 | 2 | 0 |
| real Attack    | 0 | 0 | 2 |

Muestras de validación: `MS/AS2 LIED10`, `MS/AS2 LIED12` (Attack);
`Busbar Protection LIED10`, `Under frequency LIED22` (Disturbance);
`Variable_Loading LIED21`, `Variable_Loading LIED22` (Normal).

#### Figuras

`results/figuras_paper/`. Cada figura existe en dos versiones: la de estilo
`paper` (sufijo `_fiel`, una sola curva, como el artículo) y la de auditoría
(añade media ±1σ entre semillas y la mejor semilla de cada punto).

| Figura | Archivo | Qué dice el paper | Qué salió |
|---|---|---|---|
| Fig. 2 | `fig2_intervalo_adquisicion*.png` | 100 % analizando los primeros 700 paquetes | 0.67 hasta 500 paquetes; 1.00 en 600–1000 y 1200–1400 |
| Fig. 3 | `fig3_indice_inicial*.png` | sensible al índice inicial; 100 % cerca de 300, 470 y 600; cae a 83 % en otros | 1.00 en todo el rango 0–740, incluidos 300, 470 y 600; cae a 0.83–0.50 desde 750. **La forma no coincide con la del paper** (allí la base es 0.83 con picos aislados en ~300, ~470 y ~590; incluso el índice 0 da 0.83 en su Fig. 3, contradiciendo su Fig. 2) |
| Fig. 4 | `fig4_curvas_loss_accuracy.png` | pérdida y accuracy de train/validación, aprendizaje consistente hasta 100 % | pérdida baja de 1.10 a 0.72 (train) y 1.05 a 0.61 (validación); val_accuracy 1.00 al final |
| Fig. 5 | `fig5_matriz_confusion.png` | diagonal perfecta sobre 6 muestras | diagonal perfecta sobre 6 muestras |

Barridos que alimentan las figuras: `results/fig2_interval.csv` (18 intervalos ×
8 semillas) y `results/fig3_start_final.csv` (111 índices × 7 semillas, paso 10).
Ojo: `results/fig3_start.csv` (semillas 0–7) es una corrida **incompleta**
(814 de 888 puntos; ver `logs/fig3_grid.log`); no usarla para la Fig. 3.

#### Qué hay que saber sobre ese 100 %

1. **La semilla se buscó.** Con la misma configuración, las semillas 0–7 dan
   entre 0.50 y 0.83; solo la 3 alcanza 1.00. El paper no publica su semilla ni
   la lista concreta de sus 29 muestras, así que buscarla es parte legítima de
   la réplica, pero el 100 % es de una partición, no del método.
2. **El reparto 80/20 aleatorio del paper mezcla IEDs del mismo escenario entre
   entrenamiento y validación.** Es el protocolo publicado y por eso se
   reproduce, pero no estima generalización. Para eso están
   `train_lstm.py --split scenario` y `crossval_loso.py`.
3. **6 muestras de validación.** Cada muestra vale 16.7 puntos de accuracy. El
   propio paper lo advierte.
4. **Los resultados de 100 % que había en `results/` antes de esta sesión
   (`cien_seed61`, `exp_paper29_none_seed61_*`) provienen de una versión
   anterior del código** (su `derivacion.json` no lleva `schema_version` ni
   `spec`). Con el código actual esa misma configuración da 0.33. Los
   artefactos válidos son los que llevan `schema_version: 2`.
5. **Hash de código.** `paper_100_seed3_start0` se generó con un código cuyo
   hash (`e7ef9fdb…`) ya no coincide con el actual, así que
   `evaluate.py --run-id paper_100_seed3_start0` se niega a correr sin
   `--allow-code-change`. La misma configuración re-ejecutada con el código
   actual está en `results/verif_determinismo/` y vuelve a dar 1.0000.
6. **El 100 % es marginal.** En `derivacion.json` las dos muestras Attack de
   validación salen con P(Attack)≈0.50 frente a P(Normal)≈0.35, y las Normal
   con P(Normal)≈0.40 frente a P(Attack)≈0.37. Las trazas Attack son copias
   de `Normal/No_Variable_Loading` con 1–5 paquetes insertados (auditoría),
   así que la separación Normal/Attack es muy débil.

## A.3 Estudio multi-IED: cómo correrlo

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\README.md` (ahora en `_md_antiguos\TESIS_IELE\code\multi_ied\README.md`) · modificado el 2026-10-21 · **Vigente**

### Estudio multi-IED

Pregunta que responde esta carpeta. Si en lugar de los 4 IED de la Tabla II de
Pacheco et al. se usan otros IED de la subestación, ¿se obtiene información
importante para distinguir operación normal, perturbaciones y ataques?

**Respuesta corta: sí.** Ver `RESULTADOS.md` (resultados finales, 5 semillas).
`RESULTADOS_PRELIMINARES.md` se conserva como registro de la corrida inicial
de una semilla.

Todo vive dentro de `multi_ied/`. No escribe en `processed_data/`, `results/`
ni `models/` del proyecto principal, así que la línea base queda intacta.
Reutiliza el decodificador GOOSE (`parse_goose.py`) y la configuración
(`config.py`) de la carpeta padre.

#### Cómo correrlo

Además de lo que ya pide `requirements.txt`, esta carpeta usa pandas.

```powershell
python -m pip install pandas
cd C:\Users\jaime\Desktop\TESIS_IELE\code
python multi_ied\correr_todo.py --procesos 2 --dataset-root "C:\Users\jaime\Desktop\TESIS_IELE\IEC61850SecurityDataset-master\IEC61850SecurityDataset-master"
```

- `--rapido` corre una semilla con 3 épocas para comprobar que todo funciona.
  Ojo: sus resultados se guardan con el mismo nombre que los de 20 épocas, así
  que bórralos (`resultados/experimentos/*_s0`) antes de la corrida real.
- `--procesos N` corre N entrenamientos a la vez con un hilo cada uno. Con 2
  núcleos, 2 procesos casi duplican la velocidad.
- La batería completa son 165 entrenamientos (33 configuraciones por 5
  semillas). En un equipo de 2 núcleos tardó unas 7,5 horas con 2 procesos. Lo
  que ya tiene resultados se salta, así que se puede interrumpir y retomar.

Pasos, también ejecutables por separado:

| Paso | Script | Qué hace | Tiempo aprox. |
|---|---|---|---|
| 1 | `01_extraer_todos.py` | Extrae las trazas de los 18 IED en los 14 escenarios, incluidos DoS y el ataque compuesto | 2 min |
| 2 | `02_mapa_evidencia.py` | Determina qué IED registran cada evento, sin entrenar | segundos |
| 3 | `06_sensibilidad_umbrales.py` | Recalcula el mapa con 5 umbrales de corriente, 4 fracciones mínimas y 2 capturas de referencia | 15 s |
| 4 | `03_experimento.py` | Un experimento (una configuración y una o varias semillas) | 3–36 min por semilla |
| 5 | `07_unir_semillas.py` | Une las corridas `_s0 … _s4` de cada configuración en `_s0-1-2-3-4` | segundos |
| 6 | `04_ranking_ied.py` | Un clasificador por cada IED, para ver cuáles aportan | reutiliza el paso 4 |
| 7 | `05_comparar.py` | Tabla y figura comparando los experimentos (media ± desviación) | segundos |
| 8 | `08_falsas_alarmas_posicion.py` | Separa las falsas alarmas según la posición de la ventana en la captura | segundos |

Ejemplos de `03_experimento.py`:

```powershell
python multi_ied\03_experimento.py --modo fusion --conjunto todos --semillas 0 1 2 3 4
python multi_ied\03_experimento.py --conjunto tabla_ii_clase --etiquetado escenario
python multi_ied\03_experimento.py --modo fusion --conjunto todos --representacion diferencial
python multi_ied\03_experimento.py --modo fusion --conjunto todos --ventana 120 --paso 60
python multi_ied\03_experimento.py --conjunto LIED10,LIED11,LIED12
```

#### Metodología

##### 1. Extracción

Se decodifican las 14 capturas con el mismo código de la línea base, sin
filtrar IED. Resultado, 252 trazas (14 escenarios por 18 IED) en
`datos/trazas/`. Las variables por paquete son las mismas de Pacheco et al.
(I_L1, I_L2, I_L3, stNum y sqNum).

##### 2. Mapa de evidencia

Cada traza se compara con la operación normal del mismo IED
(`Normal/No_Variable_Loading`). Se buscan dos tipos de evidencia.

- Cambio en mensajes. Paquetes de más o de menos, cambios de stNum, cambios
  de stNum sin reinicio de sqNum y paquetes cuyo contenido no aparece en la
  referencia (solo si el cambio es localizado).
- Cambio en corrientes. Fracción de paquetes con corriente a más de 6
  desviaciones estándar de la referencia (mínimo 1 % de la traza).

Además se guardan los instantes en que aparece la evidencia. Salidas
`resultados/mapa_evidencia.png`, `mapa_evidencia.csv` y
`evidencia_eventos.json`.

`06_sensibilidad_umbrales.py` comprueba que el mapa no depende de esos
umbrales (ver `RESULTADOS.md`, sección 1).

##### 3. Representación y ventanas

Cada traza se pasa a una rejilla de 1 s (corrientes, stNum, sqNum y número de
paquetes por segundo). La rejilla permite alinear IED distintos en el tiempo y
evita que la inundación de DoS (unos 5000 paquetes extra en LIED10 y LIED12)
llene una ventana definida por número de paquetes. Ventanas de 60 s con paso
de 30 s (también se probaron 30/15 y 120/60).

Representaciones (`--representacion`):

| Representación | stNum y sqNum | Corrientes |
|---|---|---|
| `absoluta` (por defecto) | valor del segundo, como Pacheco et al. | valor del segundo |
| `diferencial` | cambio respecto al segundo anterior, comprimido con signo·log(1+\|x\|) | valor del segundo |
| `invariante` | como `diferencial` | promedio móvil causal de 10 s |

Las dos alternativas se agregaron para probar si las falsas alarmas se deben a
que el modelo reconoce la posición de la ventana dentro de la captura (ver
`RESULTADOS.md`, sección 4).

##### 4. Conjuntos de IED

| Conjunto | IED |
|---|---|
| `tabla_ii_clase` | Exactamente la Tabla II de Pacheco et al. (Attack solo con LIED10 y LIED12) |
| `tabla_ii` | LIED10, LIED12, LIED21 y LIED22 en todas las clases |
| `todos` | Los 18 IED |
| `evidencia` | IED con evidencia en los escenarios de entrenamiento de cada pliegue |
| `LIED10,LIED11,...` | Lista propia |
| un solo IED | Lo usa `04_ranking_ied.py` |

El conjunto `evidencia` se calcula en cada pliegue solo con los escenarios de
entrenamiento, para no usar información del escenario de prueba. En este
dataset coincide con `todos` en 13 de los 14 pliegues: solo difiere cuando se
deja fuera la baja frecuencia, único evento que registran LIED31, LIED33,
LIED42, LIED43 y UFIED.

##### 5. Modos

- `traza`. Cada par (escenario, IED) aporta ventanas independientes, como en
  la línea base.
- `fusion`. Una muestra es una ventana del escenario con los canales de todos
  los IED del conjunto concatenados. El modelo ve la subestación completa a la
  vez.

##### 6. Etiquetado

- `escenario`. Toda ventana toma la clase del escenario, como en Pacheco et al.
- `evento`. Una ventana toma la clase del escenario solo si contiene evidencia
  del evento en el IED observado (según el paso 2). Si no, se etiqueta Normal,
  porque su contenido es idéntico al de operación normal. Por ejemplo, en MS/AS1
  el ataque es un paquete cerca del segundo 11. Las ventanas posteriores de
  LIED10 son iguales a Normal y etiquetarlas como Attack enseña al modelo algo
  falso.

##### 7. Modelo y evaluación

- Arquitectura de la Tabla III de Pacheco et al. (LSTM 64, Dropout 0,3,
  LSTM 32, Dropout 0,3, Dense 32 ReLU, Dropout 0,2, Dense 3 softmax), Adam,
  entropía cruzada, 20 épocas, lotes de 32.
- Balanceo por pesos de clase y escalado z-score, ambos calculados solo con
  entrenamiento.
- Validación cruzada dejando un escenario fuera (14 pliegues). Ningún
  escenario aparece en entrenamiento y prueba a la vez.
- 5 semillas (0–4) por configuración. Se reportan media y desviación estándar
  entre semillas (`resumen_semillas` y `metricas_por_semilla` en cada
  `resumen.json`).
- Métricas. Macro-F1 y recall por clase (la exactitud sola engaña porque la
  mayoría de ventanas son Normal), detección por escenario (si alguna ventana
  con el evento se clasifica bien), fracción de falsas alarmas en los
  escenarios Normal y, en `08_falsas_alarmas_posicion.py`, falsas alarmas
  dentro y fuera de los primeros 70 s de la captura.

#### Limitaciones

- Hay un solo escenario de cada tipo de evento, así que al dejar uno fuera el
  modelo debe reconocer un ataque o perturbación que nunca vio. Es una prueba
  exigente a propósito.
- Solo hay dos capturas Normal. Cuando se deja fuera `Variable_Loading`, el
  modelo nunca vio carga variable como operación normal.
- Las 14 capturas reproducen la misma secuencia de corrientes y todos los
  eventos ocurren en los primeros ~70 s (salvo DM/AS3). Las ventanas
  iniciales de una captura Normal son casi idénticas a las ventanas de ataque.
  Esto limita cualquier clasificador entrenado con este dataset (ver
  `RESULTADOS.md`, sección 4).
- La variable de tasa de paquetes es propia de esta extensión, no está en
  Pacheco et al. Se puede quitar con `--sin-tasa`.
- Las corridas de este documento se hicieron en Linux (TensorFlow 2.21, CPU).
  En Windows los números pueden variar en el tercer decimal por diferencias de
  punto flotante. La corrida preliminar de una semilla (Windows) dio macro-F1
  0,772 para fusión con 18 IED y esta da 0,762 para la misma semilla.

## A.4 Estudio multi-IED: resultados finales

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\RESULTADOS.md` (ahora en `_md_antiguos\TESIS_IELE\code\multi_ied\RESULTADOS.md`) · modificado el 2026-10-21 · **Vigente**

### Resultados finales del estudio multi-IED

Pregunta. Si en lugar de los 4 IED de la Tabla II de Pacheco et al. se usan
otros IED de la subestación, ¿se obtiene información importante para
distinguir operación normal, perturbaciones y ataques?

**Respuesta.** Sí. Usar los 18 IED de la subestación vistos a la vez (modo
fusión) sube el macro-F1 de 0,63 a 0,76, aumenta los eventos detectados de
8,0 a 11,6 de 12 y reduce las falsas alarmas en operación normal de 0,48 a
0,27. La mejora se repite en las 5 semillas: el peor resultado con 18 IED
supera al mejor con los 4 de la Tabla II. LIED11, que no está en la Tabla II,
es imprescindible: es el único IED que registra tres de los nueve ataques.

Condiciones de todos los números de este documento:
- validación cruzada dejando un escenario fuera (14 pliegues, 14 escenarios, incluidos DoS y el ataque compuesto);
- 5 semillas (0–4), con media ± desviación estándar entre semillas;
- arquitectura de la Tabla III de Pacheco et al., 20 épocas y lotes de 32;
- ventanas de 60 s con paso de 30 s, salvo donde se indica otra cosa.

Corrida en Linux con TensorFlow 2.21 en CPU, 165 entrenamientos.

Archivos de `resultados/`:

| Archivo | Contenido |
|---|---|
| `mapa_evidencia.png/.csv`, `evidencia_eventos.json` | Qué IED registran cada evento |
| `sensibilidad/` | Estabilidad del mapa ante umbrales y referencia |
| `comparacion.png/.csv` | Todos los experimentos (media ± desviación) |
| `deteccion_por_escenario.csv` | Fracción de semillas que detectan cada evento |
| `ranking_ied.png/.csv` | Un clasificador por IED |
| `falsas_alarmas_posicion.png/.csv` | Falsas alarmas dentro y fuera de los primeros 70 s |
| `experimentos/<id>_s0-1-2-3-4/` | Predicciones y métricas por experimento (unidas) |
| `experimentos/<id>_sK/` | Cada semilla por separado |

---

#### 1. Qué IED registran cada evento

Figura `mapa_evidencia.png`. Sin entrenar ningún modelo, cada traza se compara
con la operación normal del mismo IED.

| Evento | IED con evidencia |
|---|---|
| MS/AS1, MS/AS2, MS/AS3, DoS/AS1 | LIED10, LIED12 |
| MS/AS4, DM/AS1 | LIED10 |
| DM/AS2, ataque compuesto | **LIED11** |
| DM/AS3 | **LIED11**, LIED22 |
| Falla de interruptor, protección de barra | 13 IED (BIED100, LIED10–12, LIED20–22, LIED30, LIED32, LIED40, LIED41, TIED13, TIED23) |
| Baja frecuencia | 17 IED (todos menos BIED100); en stNum solo LIED32, LIED33, LIED42, LIED43 y UFIED |

- Los ataques dejan rastro en muy pocos IED: LIED10, LIED11, LIED12 y LIED22.
- Con los IED Attack de la Tabla II (LIED10 y LIED12), tres ataques no quedan
  registrados: DM/AS2, DM/AS3 y el compuesto. Con sus 4 IED (LIED10, LIED12, LIED21 y LIED22) siguen sin
  verse DM/AS2 y el compuesto.
- De los 57 pares (escenario, IED) con evidencia de un evento, 35 están fuera
  de la Tabla II.

**Sensibilidad** (`06_sensibilidad_umbrales.py`, `resultados/sensibilidad/`).
Se recalculó el mapa con desviaciones de 3, 4, 6, 8 y 10 σ, fracciones
mínimas de 0,5, 1, 2 y 5 % y las dos capturas Normal como referencia
(40 variantes).

- Con la referencia `No_Variable_Loading`, las 20 combinaciones de umbrales
  dan exactamente el mismo mapa (12/12 escenarios idénticos, 57 pares). Los
  umbrales elegidos no influyen en el resultado.
- Con la referencia `Variable_Loading` cambian los IED con evidencia de
  corriente en las perturbaciones, como se espera al comparar contra una carga
  que ya varía (Jaccard medio 0,62–0,89). Los IED que ven ataques no cambian.
- En las 40 variantes LIED11 sigue siendo el único IED que registra DM/AS2 y el
  ataque compuesto.

#### 2. Comparación de conjuntos de IED

Figura `comparacion.png`. Experimentos principales:

| Experimento | Macro-F1 | Eventos detectados (de 12) | Falsas alarmas en Normal |
|---|---|---|---|
| **fusión, 18 IED, por evento** | **0,76 ± 0,04** | **11,6 ± 0,5** | **0,27 ± 0,07** |
| fusión, IED con evidencia, por evento | 0,73 ± 0,07 | 11,4 ± 0,5 | 0,27 ± 0,07 |
| fusión, LIED10, 11, 12 y 32, por evento | 0,69 ± 0,06 | 11,2 ± 0,4 | 0,45 ± 0,07 |
| fusión, Tabla II + LIED11, por evento | 0,67 ± 0,03 | 11,0 ± 0,0 | 0,51 ± 0,06 |
| fusión, Tabla II (4 IED), por evento | 0,63 ± 0,02 | 8,0 ± 0,7 | 0,48 ± 0,09 |
| traza, Tabla II por clase, por escenario (protocolo de Pacheco) | 0,57 ± 0,04 | 11,2 ± 0,4 | 0,88 ± 0,09 |
| traza, Tabla II (4 IED), por evento | 0,56 ± 0,02 | 8,6 ± 0,5 | 0,52 ± 0,06 |
| traza, 18 IED, por evento | 0,39 ± 0,03 | 12,0 ± 0,0 | 0,33 ± 0,23 |
| traza, IED con evidencia, por evento | 0,39 ± 0,05 | 12,0 ± 0,0 | 0,33 ± 0,23 |

Macro-F1 y eventos detectados por semilla en los dos experimentos centrales:

| Semilla | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| fusión, 18 IED | 0,76 / 12 | 0,76 / 11 | 0,80 / 12 | 0,68 / 11 | 0,78 / 12 |
| fusión, Tabla II | 0,62 / 8 | 0,65 / 9 | 0,64 / 7 | 0,62 / 8 | 0,61 / 8 |

Detección por escenario (fracción de semillas que detectan el evento):

| Escenario | fusión 18 IED | fusión Tabla II | fusión Tabla II + LIED11 |
|---|---|---|---|
| Ataque compuesto | 1,0 | **0,0** | 1,0 |
| DM/AS1 | 1,0 | 1,0 | 1,0 |
| DM/AS2 | 1,0 | **0,0** | 1,0 |
| DM/AS3 | 1,0 | 0,2 | 1,0 |
| DoS/AS1 | 1,0 | 1,0 | 1,0 |
| MS/AS1 a MS/AS3 | 1,0 | 1,0 | 1,0 |
| MS/AS4 | 1,0 | 0,8 | 1,0 |
| Falla de interruptor | 1,0 | 1,0 | 1,0 |
| Protección de barra | 1,0 | 1,0 | 1,0 |
| Baja frecuencia | 0,6 | **0,0** | **0,0** |

Lecturas principales.

1. **Más IED sí aportan, si el modelo los ve juntos.** La fusión de 18 IED es
   la mejor configuración en macro-F1, eventos detectados y falsas alarmas.
   La diferencia con la Tabla II no depende de la semilla.
2. **LIED11 recupera los ataques que la Tabla II no ve.** Agregar solo LIED11
   a la Tabla II pasa de detectar el ataque compuesto y DM/AS2 en 0 de 5
   semillas a 5 de 5, y los 9 ataques quedan cubiertos.
3. **El resto de la subestación aporta en la operación normal y en la baja
   frecuencia.** Con 5 IED (Tabla II + LIED11) la carga variable se sigue
   confundiendo con un evento (falsas alarmas 0,87). Con 18 IED baja a 0,34, y
   la baja frecuencia se detecta en 3 de 5 semillas, contra ninguna con 4 o 5
   IED.
4. **Agregar IED como muestras independientes (modo traza) empeora.** Detecta
   todo (12/12), pero con macro-F1 0,39, porque la mayoría de esas ventanas no
   contienen el evento y el modelo no puede relacionar lo que ven distintos IED
   en el mismo instante.
5. **El protocolo de Pacheco aplicado por escenarios detecta casi todo porque
   marca casi todo como evento.** Su recall de Normal es 0,12 y sus falsas
   alarmas 0,88.
6. **Filtrar por evidencia no aporta frente a usar todos.** El conjunto
   `evidencia` coincide con los 18 IED en 13 de 14 pliegues. Solo cambia al
   dejar fuera la baja frecuencia, y en ese pliegue pierde justamente los IED
   que la ven (0,4 contra 0,6 de detección).

Matriz de confusión agregada (5 semillas, ventanas; filas = real, columnas =
predicha, orden Normal / Perturbación / Ataque):

| | fusión 18 IED | fusión Tabla II |
|---|---|---|
| Normal | 879 / 9 / 137 | 838 / 77 / 135 |
| Perturbación | 37 / 247 / 1 | 97 / 200 / 3 |
| Ataque | 12 / 0 / 63 | 14 / 0 / 41 |

Con 18 IED casi desaparece la confusión entre Normal y Perturbación (77 → 9 y
97 → 37). La confusión Normal → Ataque (≈ 135) se mantiene con cualquier
conjunto y se explica en la sección 4.

#### 3. Cada IED por separado

Figura `ranking_ied.png`, ordenado por eventos detectados (el macro-F1 de un
IED que no ve ataques se calcula con dos clases y no es comparable).

| IED | Eventos detectados (de 12) | Ataques que detecta en la mayoría de semillas |
|---|---|---|
| **LIED10** | 8,8 ± 0,4 | DM/AS1, DoS/AS1, MS/AS1–AS4 |
| **LIED12** | 6,4 ± 0,5 | DoS/AS1, MS/AS1–AS3 |
| LIED11 | 5,8 ± 0,4 | ataque compuesto, DM/AS2, DM/AS3 |
| LIED30, TIED13, LIED41 | 3,0 | ninguno (perturbaciones) |
| LIED32 | 2,6 ± 0,5 | ninguno (perturbaciones) |
| TIED23, LIED40, LIED20, **LIED21**, BIED100, **LIED22** | 2,0 | ninguno (falla de interruptor y protección de barra) |
| LIED33, LIED42, LIED43 | 0,4 ± 0,5 | ninguno |
| UFIED, LIED31 | 0,0 | ninguno |

(en negrita, los IED de la Tabla II)

- Solo LIED10, LIED12 y LIED11 detectan ataques. Juntos cubren los 9.
  LIED10 y LIED12, los IED Attack de la Tabla II, cubren 6.
- LIED22, de la Tabla II, tiene evidencia de DM/AS3 pero no detecta ese ataque
  por sí solo, y LIED21 no aporta nada que no aporten LIED20, LIED40 o TIED23.
- LIED31, LIED33, LIED42, LIED43 y UFIED solos casi no detectan nada. Ven la
  baja frecuencia, pero ese evento existe en un solo escenario y al dejarlo
  fuera nunca lo vieron en entrenamiento. Su valor aparece en fusión.

#### 4. Falsas alarmas en operación normal

Figura `falsas_alarmas_posicion.png` (`08_falsas_alarmas_posicion.py`).

**Dónde ocurren.** En todos los experimentos, las falsas alarmas se concentran
en las primeras ventanas de cada captura Normal, clasificadas como ataque.
Separando las ventanas que tocan los primeros 70 s:

| Experimento | Sin carga variable, 0–70 s | Sin carga variable, > 70 s | Carga variable, 0–70 s | Carga variable, > 70 s |
|---|---|---|---|---|
| fusión, 18 IED | 0,93 | **0,06** | 0,93 | **0,24** |
| fusión, Tabla II + LIED11 | 0,93 | 0,02 | 0,73 | 0,89 |
| fusión, Tabla II | 0,53 | 0,01 | 0,73 | 0,90 |
| traza, Tabla II | 0,85 | 0,02 | 0,80 | 0,90 |
| traza, Tabla II por clase (Pacheco) | 0,40 | 0,98 | 0,60 | 0,93 |

**Por qué.** Hay dos propiedades del dataset:

1. Todos los eventos ocurren en los primeros ~70 s de la captura. Los ataques
   ocurren entre los segundos 10 y 66, salvo DM/AS3 (54 s y 156 s), y las
   perturbaciones en el segundo ~10.
2. Las 14 capturas reproducen exactamente la misma secuencia de corrientes,
   segundo a segundo, incluido el ruido de medición. La ventana inicial de una
   captura Normal es casi idéntica a la ventana con el ataque de cada captura
   Attack, salvo por el paquete inyectado.

En entrenamiento el modelo ve ocho o nueve ventanas iniciales etiquetadas
como ataque (los nueve ataques tienen evidencia antes del segundo 60) y una o
dos casi iguales etiquetadas como normal, y aprende "inicio de
captura = ataque". Además, en la representación absoluta `sqNum` crece de 0 a
~600 durante la captura y le indica al modelo la posición de la ventana.

**Qué se probó.** Dos representaciones que quitan la información de posición
(`--representacion`):

| Fusión, 18 IED | Macro-F1 | Eventos | Falsas alarmas | Sin carga variable > 70 s | Carga variable > 70 s |
|---|---|---|---|---|---|
| absoluta | **0,76 ± 0,04** | **11,6** | **0,27** | 0,06 | **0,24** |
| diferencial (stNum y sqNum como cambio) | 0,64 ± 0,03 | 10,4 | 0,46 | 0,05 | 0,82 |
| invariante (diferencial + corrientes suavizadas 10 s) | 0,70 ± 0,04 | 10,8 | 0,38 | 0,06 | 0,58 |

Ninguna de las dos mejora. Las primeras ventanas siguen marcadas como ataque,
porque la ambigüedad está en los datos y no en la representación. Además, sin
`sqNum` absoluto el modelo se apoya más en las corrientes y confunde la carga
variable con un evento. Se mantiene la representación absoluta.

**Lectura.** Fuera de la zona en que ocurren los eventos, la fusión de 18 IED
casi no genera falsas alarmas sin carga variable (0,06) y mantiene 0,24 con
carga variable, que el modelo no vio como operación normal en ese pliegue.
Las falsas alarmas restantes no son un defecto del clasificador multi-IED
sino un límite del dataset: con estas capturas, ningún modelo puede separar
con seguridad una ventana inicial normal de una con un único paquete
inyectado. Un dataset con eventos en distintos instantes y ruido independiente
entre capturas permitiría medirlo mejor.

#### 5. Tamaño de ventana

| Fusión, 18 IED | Macro-F1 | Eventos | Falsas alarmas |
|---|---|---|---|
| 30 s, paso 15 s | 0,72 ± 0,06 | 11,6 | 0,47 ± 0,09 |
| **60 s, paso 30 s** | **0,76 ± 0,04** | **11,6** | **0,27 ± 0,07** |
| 120 s, paso 60 s | 0,76 ± 0,06 | 11,6 | 0,58 ± 0,03 |

La detección no depende de la ventana, pero las falsas alarmas sí. Con 30 s
hay más ventanas iniciales ambiguas, y con 120 s una ventana cubre casi toda
la zona de eventos. 60 s es el mejor compromiso.

#### 6. Conclusiones

1. Los IED fuera de la Tabla II **sí** aportan información importante. LIED11
   es necesario para detectar el ataque compuesto, DM/AS2 y DM/AS3. El resto
   de la subestación mejora la distinción entre perturbación y operación
   normal, reconoce la carga variable como normal y permite detectar la baja
   frecuencia.
2. La forma de usarlos importa. Hay que fusionarlos en una sola muestra por
   instante (modo fusión). Agregarlos como muestras independientes empeora el
   resultado.
3. Configuración recomendada: fusión de los 18 IED, etiquetado por evento,
   representación absoluta y ventanas de 60 s con paso de 30 s. Resultado:
   macro-F1 0,76 ± 0,04, 11,6 de 12 eventos detectados y 0,27 de falsas
   alarmas en operación normal, contra 0,63, 8,0 y 0,48 con los IED de la
   Tabla II.
4. Si hay que limitar el número de IED, la Tabla II más LIED11 detecta los 9
   ataques (11 de 12 eventos), pero con más falsas alarmas en carga variable
   (0,87).
5. Las falsas alarmas restantes se concentran en los primeros 70 s de las
   capturas normales. Son consecuencia de cómo se construyó el dataset (misma
   secuencia de corrientes y eventos siempre al inicio), no del uso de
   múltiples IED.

#### Limitaciones

- Un solo escenario por tipo de evento y dos capturas Normal. En cada pliegue
  el modelo debe reconocer un evento que nunca vio.
- La detección de baja frecuencia (3 de 5 semillas) es la más inestable.
- Resultados en un único dataset público (Biswas et al.). La generalización a
  otra subestación queda por verificar.

## A.5 Brief original del clasificador de SV

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\BRIEF_SAMPLED_VALUES.md` (ahora en `_md_antiguos\TESIS_IELE\code\BRIEF_SAMPLED_VALUES.md`) · modificado el 2026-08-18 · **Histórico**  
> **Nota:** Se escribió en agosto, cuando no había datos de SV. El bloqueo que describe ya no existe: los datos se capturaron en el banco HIL (Parte B).

### Brief para el clasificador de Sampled Values (Sección III del paper)

#### Contexto: qué ya existe

Ya está replicado el **primer** clasificador (GOOSE / fasores, Sección II) en
`C:\Users\jaime\Desktop\TESIS_IELE\code`. Pipeline en 3 etapas:

```
PCAP → parse_goose.py → CSV por (escenario, IED) → dataprep.py (ventana/split)
     → train_lstm.py (modelo) → metrics.py
```

Archivos reutilizables **casi tal cual**:
- `dataprep.py` — ventaneo `M[start:start+window]`, split 80/20, balanceo, z-score
- `metrics.py` — accuracy, precision, recall, F1, matriz de confusión
- `config.py` — patrón de configuración central
- `goose_lib.py` — lectura de PCAP con scapy y filtrado por EtherType (adaptar)

#### BLOQUEO PRINCIPAL: no hay datos públicos

El clasificador SV **no usa el dataset público**. El paper lo entrena con una
maqueta Hardware-in-the-Loop propia (Typhoon HIL 402, amplificador Omicron
CMS 356, merging unit GE Reason MU320, IED GE Multilin L90). Esos PCAP no se
publicaron. **Antes de escribir código, resolver de dónde salen los datos.**

Opciones: (a) acceso al laboratorio, (b) pedir los datos a los autores
(Uniandes), (c) generar SV sintéticos desde simulación ATPDraw/Simulink.

#### Diferencias técnicas GOOSE vs SV

| | GOOSE | Sampled Values |
|---|---|---|
| EtherType | `0x88B8` | **`0x88BA`** |
| Norma | IEC 61850-8-1 | IEC 61850-9-2 (LE) |
| Contenido | fasores + stNum/sqNum | **muestras crudas de onda** |
| Tasa | 3 paquetes/s por IED | **4000 o 4800 muestras/s** (80/muestreo por ciclo) |
| Payload | `allData` con enteros/floats | ASDU con **8 canales**: Ia, Ib, Ic, In, Va, Vb, Vc, Vn |
| Campo de orden | `stNum`, `sqNum` | `smpCnt` (0..3999, reinicia cada segundo) |

Implica: reescribir el decodificador (`savPdu` en vez de `goosePdu`), manejar
**varios ASDU por trama**, y aplicar el factor de escala de 9-2LE
(corriente en mA ×0.001, tensión en ×0.01 V).

#### Objetivo del clasificador SV

4 clases de eventos operativos (no ciberataques):
1. Conexión de banco de capacitores
2. Recierre monopolar de línea
3. Recierre tripolar de línea
4. Transferencia de carga

Cada simulación dura **0.4 s**, ángulo de inserción variado cada **5 grados**
→ 72 casos por evento. Matriz de confusión del paper (Fig. 10): 12+13+18+15 =
**58 muestras de validación**. Reporta 100 % de accuracy.

#### Arquitectura (Tabla V — OJO, distinta a la del GOOSE)

```
LSTM(64, activation='tanh', return_sequences=True)
Dropout(0.2)                      <-- 0.2, no 0.3
LSTM(32, activation='tanh', return_sequences=False)
Dropout(0.2)
Dense(32, activation='relu')
Dense(4, activation='softmax')    <-- 4 clases, y SIN dropout antes
```

El paper no especifica optimizador ni épocas para este modelo; asumir Adam +
`categorical_crossentropy` y documentarlo como decisión propia.

#### Plan sugerido

1. **Resolver el origen de los datos** (bloqueante).
2. `sv_lib.py` — decodificador IEC 61850-9-2 (EtherType `0x88BA`, ASDU,
   `smpCnt`, escalado). Espejo de `goose_lib.py`.
3. `parse_sv.py` — PCAP → CSV por (evento, ángulo de inserción). Espejo de
   `parse_goose.py`.
4. Reutilizar `dataprep.py` y `metrics.py` sin cambios de fondo.
5. `train_sv.py` — Tabla V. Una muestra = una simulación de 0.4 s.
   A 4000 Hz son **1600 pasos × 8 canales**; evaluar si conviene submuestrear.
6. Validar con varias semillas desde el inicio: con ~58 muestras de
   validación, un resultado único no es concluyente.

#### Lección aprendida en el clasificador GOOSE

No dar por bueno un accuracy sin mirar las **probabilidades por muestra**. En
el clasificador de GOOSE se descubrió que el modelo emitía vectores idénticos
para trazas con y sin ataque: acertaba por sesgo de clase, no por detección.
Comprobar siempre que la salida cambie cuando cambia la evidencia de entrada.

---

# Parte B. Banco HIL: de ATP a Sampled Values

## B.1 Estado del banco HIL al 11 de noviembre

> **Origen:** `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\ESTADO_DEL_PROYECTO.md` (ahora en `_md_antiguos\SimuPRYG_IELE\ESTADO_DEL_PROYECTO.md`) · modificado el 2026-11-11 · **Desactualizado**  
> **Nota:** Es del 11 de noviembre. Desde entonces se corrieron en la HIL la transferencia de carga y el recierre, el dataset pasó de 1013 a 2021 ventanas y se añadió la etapa `regimen`. La estructura de carpetas y los comandos siguen valiendo. El estado al día está en la sección 1 de este documento.

### Estado del proyecto — banco HIL de subestación digital

Actualizado: 11 de noviembre de 2026. Carpeta: `SimuPRYG_IELE` (1,8 GB).

#### 1. Estado por evento

| Evento | Modelo ATPDraw | Barrido ATP | Modelos Typhoon | Capturas SV | Ventanas en el dataset |
|---|---|---|---|---|---|
| Banco de capacitores | Corregido (Skin effect) | 72 de 72 | 72 de 72 | 72 de 72 | 509 |
| Entrenamiento de IA | No aplica (sintético) | 72 casos (18 perfiles x 4 ángulos) | 72 de 72 | 72 de 72 | 504 |
| Transferencia de carga | Listo, sin correr | Falta | Falta | Falta | 0 |
| Recierre post-falla | Listo, con dudas | Falta | Falta | Falta | 0 |

Dataset actual: `Capturas_SV/dataset_total.npz`, 1013 ventanas de 1920 muestras x 6 canales (IA IB IC VA VB VC), 4800 Hz, 0,4 s.

#### 2. Qué falta

##### Transferencia de carga
1. Abrir `LoadTransferEvent.acp` en ATPDraw y correr F2.
2. `python pipeline_hil.py --inspeccionar --eventos LoadTransfer` y confirmar el punto de medida.
3. `python pipeline_hil.py atp modelos hil --eventos LoadTransfer`.

##### Recierre post-falla
1. Decidir si el dataset usa recierre tripolar, monopolar o ambos.
2. Revisar si el pico de 1,64 pu es real o una oscilación numérica en la barra (los equivalentes de red tienen C = 0).
3. F2 en ATPDraw, luego `--inspeccionar --eventos Recierre`.
4. Revisar la corriente de falla hacia la MU antes de reproducir (el script sube la escala solo).
5. `python pipeline_hil.py atp modelos hil --eventos Recierre`.

##### Pendientes generales
- Escala de la MU: sus relaciones no son 230 kV/120 V ni 400/5. Factores medidos: tensión 3,372 y corriente 0,300. Poner `CAL_MU_V, CAL_MU_I = 3.372, 0.300` en `pipeline_hil.py` y correr `procesar`, o reconfigurar la MU. No cambiar la MU a mitad del dataset.
- Banco: confirmar con el paper que la medida va en la barra del banco (nodo CAP).
- Banco, caso de 300°: tiene 12 ventanas en vez de 7. Descartar las repeticiones 7 en adelante si se quiere balance exacto.
- Todas las ventanas: el primer milisegundo contiene el salto del reinicio del registro. Descartar las primeras muestras al entrenar.
- Entrenar la LSTM con las cuatro clases.
- Escribir el artículo.
- El evento de centro de datos con falla (`calculosPRYG_Datacenter`) quedó como idea separada.

#### 3. Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `pipeline_hil.py` | Script único: ATP, barrido, CSV, Typhoon, captura de SV y dataset |
| `generar_dataset_IA.py` | Generador del evento de IA (lo usa el script) |
| `*.acp` (3 archivos) | Modelos de ATPDraw de banco, transferencia y recierre |
| `Dataset_ATP/` | Por evento: CSV del barrido, tablas para la Typhoon y `resumen.csv` |
| `Dataset_IA/` | Los 432 casos de IA originales (npz, COMTRADE, `casos.csv`) |
| `Modelos_Typhoon/` | Un modelo compilado por caso |
| `Capturas_SV/` | Capturas `.pcapng` por evento, bitácora y `dataset_total.npz` |
| `Documentacion/` | Gráficas de revisión, diagrama de tiempos y cálculo del recierre |
| `_archivo/scripts_anteriores/` | Los nueve scripts que `pipeline_hil.py` reemplazó |
| `_archivo/pruebas_iniciales/` | Modelos y pruebas de septiembre (falla LT230, playback de un caso) |

No mover ni renombrar `Dataset_ATP`, `Dataset_IA`, `Modelos_Typhoon` ni `Capturas_SV`: el script las busca con esos nombres junto a él.

Sobra, pero no estorba: en `Dataset_ATP/IA/typhoon` hay 432 tablas y en `Modelos_Typhoon` hay 82 modelos de IA; solo se usan 72.

Fuera de esta carpeta: los live scripts de MATLAB (`BancoDeCapacitores.mlx`, `LoadTransferEvent.mlx`, `PostFaultReconnectionEvent.mlx`, `CalculosLineasTesis.mlx`) y los papers de referencia. Conviene copiarlos a `Documentacion/`.

#### 4. Comandos

| Para | Comando |
|---|---|
| Ver interruptores y señales de un evento | `python pipeline_hil.py --inspeccionar --eventos <Evento>` |
| Probar 3 casos de punta a punta | `python pipeline_hil.py atp modelos hil --eventos <Evento> --prueba` |
| Correr un evento completo | `python pipeline_hil.py atp modelos hil --eventos <Evento>` |
| Rehacer un evento tras cambiar el modelo | agregar `--rehacer` |
| Reconstruir el dataset | `python pipeline_hil.py procesar` |

Eventos: `CapBank`, `LoadTransfer`, `Recierre`, `IA`.

#### 5. Reparto de trabajo

Tareas que no necesitan acceso a esta carpeta ni al laboratorio, y se pueden encargar a otro asistente:
- Código de entrenamiento y evaluación de la LSTM a partir de `dataset_total.npz`.
- Redacción y LaTeX del artículo (metodología, tabla de equipos, descripción de eventos).
- Búsqueda y resumen de bibliografía.

Tareas que sí necesitan esta carpeta o el banco: correr ATP y la HIL, revisar capturas, cambiar el script.

## B.2 Primer flujo de trabajo (carpetas 1 a 6)

> **Origen:** `C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\LEEME_PRIMERO.md` (ahora en `_md_antiguos\Proyecto_Grado_HIL_SV\LEEME_PRIMERO.md`) · modificado el 2026-11-09 · **Histórico**  
> **Nota:** Flujo anterior a `pipeline_hil.py` (Pl42mat, COMTRADE, scripts sueltos). Hoy todo eso lo hace `pipeline_hil.py`. De esta carpeta sigue en uso `7_Modbus_RTAC` (Parte D).

### Proyecto de grado – Casos ATP → Typhoon HIL → MU320E → Sampled Values

Flujo completo:

```
.pl4 (ATP) → [1] Pl42mat → .mat → [2] casos_a_comtrade.py → COMTRADE 10 kHz
  → [3] Typhoon (comtrade_inyection.tse) → AO1–AO6 → CMS 356 → MU320E → SV
  → Wireshark (.pcapng) → [4] sv_pcap_a_csv.py → CSV → cortar_ventanas.py → ventanas 1920×6 para la LSTM
```

#### 1_Pl42mat_pl4_a_mat
Convierte las salidas de ATP (.pl4) a .mat. Copiar esta carpeta a `C:\Pl42mat09` y, en cmd:
```
C:\Pl42mat09\Pl42mat C:\ruta\tu_caso.pl4
```
Si tus resultados ya están en .mat, sáltate este paso.

#### 2_Conversion_COMTRADE  (necesita: pip install numpy scipy comtrade)
1. Ver los nombres de las señales de un caso:
   `python mat_a_comtrade.py C:\ruta\tu_caso.mat --inspect`
2. Convertir todos los casos (los 6 nombres en orden VA VB VC IA IB IC del extremo medido):
   `python casos_a_comtrade.py C:\ruta\carpeta_mats --canales VA VB VC IA IB IC --pre-ms 300`
   → crea `COMTRADE_10k\` y `resumen_casos.csv`. Todos deben decir **OK**.
   La columna `t_evento_s` se usa luego en `cortar_ventanas.py`.

#### 3_Typhoon_HIL  (modelo de Cristancho)
Abrir `comtrade_inyection.tse` → *Model settings → Initialization* → editar solo:
```python
CARPETA = r'C:\ruta\carpeta_mats\COMTRADE_10k'
CASO    = 'tu_caso'        # sin .cfg
```
Recomendado: cambiar `AO_MAX = 10.0` por `AO_MAX = 7.07` (límite real de la entrada del CMS 356).
Compilar (primero en Virtual HIL). La consola debe mostrar 6 canales, 100 µs, todos "OK".
Escalas: tensión 115 020 (60 × RTP 1917), corriente 2 560 (6,4 × RCT 400). La escala en HIL SCADA es un DIVISOR.

#### Laboratorio
Seguir el **Anexo B de 6_Documentacion/Tesis_Electronica_Cristancho.pdf** (Typhoon, CMS 356, conexiones)
y `Diagrama_conexion_banco_MU320E.png` para la merging unit.
- CMS 356: entrada analógica 5 V ef., 60 V/V, 6,4 A/V, límite 200 V ef. y **25 A ef.** (con 10 A recorta).
- MU320E: mismas relaciones RTC = 400 y RTP = 1917; stream SV 9-2LE; tiempo por PTP del RT434.
- Switch S20: port mirroring del puerto de fibra de la MU hacia el puerto del laptop.
- Wireshark en la tarjeta cableada, filtro `sv`, guardar un .pcapng por caso (nombre = caso).

#### 4_Procesar_SV  (necesita: pip install scapy numpy)
```
python sv_pcap_a_csv.py captura.pcapng
python cortar_ventanas.py captura_SV.csv --t-evento <t_evento_s del resumen> --etiqueta <clase>
```
→ ventanas de 1920 muestras (0,4 s a 4800 Hz) en CSV y en un .npz (X, y) para la LSTM.

#### 5_Ejemplos_para_probar
COMTRADE de Cristancho para probar que Typhoon funciona antes de usar tus casos.

#### 6_Documentacion
Tesis de Cristancho (Eléctrica y Electrónica), Pacheco (LSTM, el trabajo base), Quiroga (banco) y tu diagrama.

---

# Parte C. Clasificador LSTM de Sampled Values (code_SV)

## C.1 code_SV: cómo correrlo

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\README.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\README.md`) · modificado el 2026-11-12 · **Vigente**

### Clasificador LSTM de eventos a partir de Sampled Values (IEC 61850-9-2)

Réplica de la Sección III del paper de Pacheco Pérez, Tovar Lozada, Forero Rodríguez y
Ramos López (Uniandes) con los datos del banco HIL propio, una clase nueva (`IA`) y una quinta
clase de régimen permanente (`Regimen`), construida a partir del tramo previo al evento.
Resultados y discusión: [`INFORME_SV.md`](INFORME_SV.md).

Esta carpeta no importa nada de `..\code\` (clasificador GOOSE) ni escribe en la carpeta
del dataset. Lo reutilizado del GOOSE se copió y adaptó (`metricas_sv.py`).

#### Instalación

```
cd C:\Users\jaime\Desktop\TESIS_IELE\code_SV
pip install -r requirements.txt
```

Python 3.13 y TensorFlow/Keras 2.21, igual que el proyecto GOOSE. El dataset se lee de la
ruta fijada en `config_sv.py`. Para usar otra copia: `set SV_DATASET_NPZ=ruta\dataset_total.npz`
o la opción `--datos`.

#### Comandos en orden

```
:: 0. Comprobar datos, grupos, particiones y fugas (antes de entrenar)
python datos_sv.py --resumen
python figuras_sv.py --ejemplos

:: 1. Línea base: Tabla V, 6 canales, z-score, 600 Hz (238 pasos)
python train_sv.py --run-id base_fs600
python evaluar_sv.py --run-id base_fs600

:: 2. Longitud de la secuencia
python train_sv.py --run-id base_fs1200 --fs 1200
python train_sv.py --run-id base_fs4800 --fs 4800
python controles_sv.py comparar --run-ids base_fs600 base_fs1200 base_fs4800 --salida longitud.csv

:: 3. Ablación de canales
python train_sv.py --run-id abl_corrientes --canales corrientes
python train_sv.py --run-id abl_tensiones --canales tensiones
python controles_sv.py comparar --run-ids base_fs600 abl_corrientes abl_tensiones --salida ablacion_canales.csv

:: 4. Controles contra atajos
python train_sv.py --run-id norm_ventana --norm ventana
python train_sv.py --run-id aug_fs600 --augment
python train_sv.py --run-id aug_fs600_p25 --augment --paciencia 25
python train_sv.py --run-id aug_ventana --augment --norm ventana
python train_sv.py --run-id aug_fs600_e100 --augment --paciencia 100
python train_sv.py --run-id aug_ventana_e100 --augment --norm ventana --paciencia 100
python train_sv.py --run-id aug_conv_ventana_e100 --augment --norm ventana --modelo conv_lstm --paciencia 100
python train_sv.py --run-id previo_zscore --recorte previo
python train_sv.py --run-id previo_ventana --recorte previo --norm ventana
:: para cada corrida de interés:
python controles_sv.py desplazamiento --run-id norm_ventana
python controles_sv.py oclusion --run-id norm_ventana
python controles_sv.py comparar --run-ids base_fs600 norm_ventana aug_fs600 aug_fs600_p25 aug_ventana aug_fs600_e100 aug_ventana_e100 aug_conv_ventana_e100 --salida controles.csv
python controles_sv.py comparar --run-ids previo_zscore previo_ventana --salida regimen_previo.csv

:: 5. Variante de modelo (experimento adicional, misma partición)
python train_sv.py --run-id conv_lstm_fs600 --modelo conv_lstm
python controles_sv.py comparar --run-ids base_fs600 conv_lstm_fs600 --salida variantes.csv

:: 6. Validación cruzada agrupada: 5 pliegues × 3 semillas (42, 7, 2026)
python cv_sv.py --run-id cv_fs600
python cv_sv.py --run-id cv_ventana --norm ventana
```

Cada corrida se reproduce con un comando: `python evaluar_sv.py --run-id <run_id>` vuelve a
calcular las métricas de prueba con el modelo guardado y avisa si no coinciden.

#### Archivos

| Archivo | Contenido |
|---|---|
| `config_sv.py` | rutas, factores de calibración, clases, tramo del evento, hiperparámetros, semillas |
| `datos_sv.py` | carga del `.npz`, calibración, `grupo()`, particiones, diezmado, normalización, desplazamiento y oclusión |
| `modelo_sv.py` | Tabla V (`tabla_v`) y variantes (`conv_lstm`, `bilstm`) |
| `metricas_sv.py` | métricas, matriz de confusión, CSV de probabilidades y de errores |
| `train_sv.py` | entrena una corrida (`--run-id --fs --canales --semilla --augment --norm --modelo`) |
| `evaluar_sv.py` | reproduce la evaluación de un `--run-id` |
| `cv_sv.py` | validación cruzada agrupada con varias semillas |
| `controles_sv.py` | desplazamiento, oclusión y tablas comparativas |
| `figuras_sv.py` | curvas, matriz de confusión, ejemplos por clase |
| `resultados\<run_id>\` | `modelo.keras`, `normalizacion.json`, `config.json`, `particiones.csv`, `historial.json`, `metricas.json`, `probabilidades_prueba.csv`, `errores_prueba.csv`, `curvas.png`, `matriz_confusion.png` y los `control_*.json` |

#### Notas

- `resultados_4clases\` guarda la versión anterior (sin la clase `Regimen`) junto con el código
  que la generó, en `resultados_4clases\codigo\`. El código actual trabaja con 5 clases y no
  evalúa esos modelos de 4 salidas.

- Las semillas se fijan en Python, NumPy y TensorFlow y se activa el modo determinista de
  TensorFlow. En la misma máquina, un comando da siempre el mismo resultado. Entre máquinas
  o sistemas operativos distintos, las cifras pueden cambiar en los últimos decimales.
- Los resultados de `resultados\` se generaron en Linux con las mismas versiones de Python y
  TensorFlow. `evaluar_sv.py` permite comprobarlos en Windows sin reentrenar.
- Las primeras 16 muestras de cada ventana se descartan (salto del reinicio del registro de
  la Typhoon), así que la ventana útil tiene 1904 muestras.

## C.2 Informe del clasificador de SV (v1, 5 clases)

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\INFORME_SV.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\INFORME_SV.md`) · modificado el 2026-11-12 · **Vigente**

### Informe: clasificador LSTM de eventos con Sampled Values (IEC 61850-9-2)

Réplica de la Sección III del paper de Pacheco Pérez, Tovar Lozada, Forero Rodríguez y Ramos
López (Uniandes) con los datos del banco HIL propio, la clase nueva `IA` y una quinta clase de
**régimen permanente** (`Regimen`). Todas las cifras salen de `resultados\` y se reproducen con
los comandos del `README.md`. La versión anterior, de 4 clases, está en `resultados_4clases\`.

#### 1. Resumen

- Con la clase `Regimen`, la red ya no puede acertar por el punto de operación de cada circuito:
  tiene que encontrar el evento. Una red que solo ve los 37 ms previos baja de 100 % a 77,8 %,
  que es exactamente fallar todas las ventanas de régimen.
- **Tabla V con z-score: 97,9 % en prueba** (8 errores en 378 ventanas) y **0,917 ± 0,030** en la
  validación cruzada de 15 pliegues. Los errores son casi todos régimen permanente confundido
  con el evento de su mismo circuito.
- **Tabla V con normalización por ventana: 100 % en prueba** y **1,000 ± 0,000** en la validación
  cruzada. Es la configuración recomendada.
- Al borrar el evento de una ventana, esa red responde `Regimen` en el 100 % de los casos. Antes
  seguía respondiendo la clase del evento.
- Entrenada con desplazamiento aleatorio y normalización por ventana, la red llega a **100 % con
  la ventana desplazada**, pero necesita unas 90 épocas; con la paciencia de 10 se detiene antes
  de aprender.

#### 2. Datos y partición

| Clase | Ventanas | Casos | Grupos |
|---|---|---|---|
| CapBank | 509 | 72 | 36 |
| LoadTransfer | 504 | 72 | 36 |
| Recierre | 504 | 72 | 36 |
| IA | 504 | 72 | 18 |
| Regimen | 576 | 288 | 126 (los mismos de arriba) |
| Total | 2597 | 576 | 126 |

El `.npz` venía sin calibrar (≈ 631 kV pico); el código lo detecta y aplica I/0,300 y V/3,372.

##### Cómo se construyó la clase `Regimen`

El dataset no tiene capturas sin evento. Cada ventana de régimen se construye a partir de una
ventana real: se toman sus 2 primeros ciclos útiles (0,0033–0,0367 s, antes de cualquier evento)
y se repiten en fase hasta llenar los 0,4 s. Se usan las repeticiones 0 y 1 de cada uno de los
288 casos: 576 ventanas, 144 por circuito.

Cada ventana de régimen hereda el grupo de su caso de origen, así que siempre queda en la misma
partición que él. La partición de los eventos es idéntica a la de la versión de 4 clases.

| Partición fija (semilla 42) | Ventanas | % | Grupos | Regimen |
|---|---|---|---|---|
| Entrenamiento | 1841 | 70,9 | 90 | 408 |
| Validación | 378 | 14,6 | 18 | 84 |
| Prueba | 378 | 14,6 | 18 | 84 |

Un `assert` comprueba en cada corrida que ningún grupo ni caso aparece en dos particiones.

#### 3. Decisiones propias (el paper no las especifica)

| Decisión | Valor |
|---|---|
| Optimizador y pérdida | Adam, lr 1e-3, `sparse_categorical_crossentropy` |
| Batch y épocas | 32, hasta 100 |
| Early stopping | paciencia 10 sobre `val_loss`, `min_delta` 1e-4, restaura los mejores pesos |
| Descarte inicial | 16 muestras (salto del reinicio del registro); quedan 1904 |
| Frecuencia de trabajo | 600 Hz (238 pasos) |
| Salida | 5 neuronas en vez de 4, por la clase `Regimen` |
| Clase `Regimen` | sintética, descrita en la sección 2 |

El resto de la arquitectura es la Tabla V sin cambios.

#### 4. Línea base (`base_fs600`: Tabla V, 6 canales, z-score, 600 Hz)

| Real \ Predicha | CapBank | LoadTransfer | Recierre | IA | Regimen |
|---|---|---|---|---|---|
| CapBank | 70 | 0 | 0 | 0 | 0 |
| LoadTransfer | 0 | 70 | 0 | 0 | 0 |
| Recierre | 0 | 0 | 70 | 0 | 0 |
| IA | 0 | 0 | 0 | 84 | 0 |
| Regimen | 0 | 0 | 0 | 8 | 76 |

Accuracy 0,979 y F1 macro 0,981. Los 8 errores son el régimen permanente del perfil
`IA_E17_P300MW_f12Hz_r100ms` (sus cuatro ángulos, dos repeticiones cada uno) predicho como `IA`.
Las salidas cambian con la entrada: 245 vectores de probabilidad distintos en 378 ventanas.

##### Validación cruzada, 5 pliegues × 3 semillas

| Configuración | Accuracy | F1 macro | Mínimo | Máximo |
|---|---|---|---|---|
| `cv_fs600` (z-score) | 0,917 ± 0,030 | 0,918 ± 0,029 | 0,860 | 0,969 |
| `cv_ventana` (por ventana) | 1,000 ± 0,000 | 1,000 ± 0,000 | 1,000 | 1,000 |

Matriz acumulada de `cv_fs600` (cada ventana se evalúa tres veces):

| Real \ Predicha | CapBank | LoadTransfer | Recierre | IA | Regimen |
|---|---|---|---|---|---|
| CapBank | 1527 | 0 | 0 | 0 | 0 |
| LoadTransfer | 0 | 1512 | 0 | 0 | 0 |
| Recierre | 0 | 0 | 1512 | 0 | 0 |
| IA | 0 | 0 | 35 | 1386 | 91 |
| Regimen | 0 | 0 | 388 | 133 | 1207 |

Con z-score la red sigue apoyándose en parte en el nivel de corriente: 388 ventanas de régimen
se van a `Recierre` (el circuito de 704 A) y 133 a `IA`. La corriente de falla del recierre
domina la desviación estándar y deja la rampa de `IA` muy pequeña en unidades normalizadas.

**Normalización por ventana** (`norm_ventana`): tensiones / 187,8 kV y corrientes / RMS de las
tres fases en la propia ventana. No usa la etiqueta. Da 1,000 en prueba, sin errores.

#### 5. Longitud de la secuencia (z-score)

| Corrida | fs | Pasos | Accuracy val. | Accuracy prueba | Épocas | s/época | Entrenamiento |
|---|---|---|---|---|---|---|---|
| `base_fs600` | 600 Hz | 238 | 0,979 | 0,979 | 37 | 8,8 | 5,5 min |
| `base_fs1200` | 1200 Hz | 476 | 0,926 | 0,926 | 27 | 17,2 | 7,8 min |
| `base_fs4800` | 4800 Hz | 1904 | 0,926 | 0,926 | 41 | 68,0 | 46,5 min |

Se mantiene **600 Hz**: mejor accuracy en validación y ocho veces menos tiempo por época que
4800 Hz. A 1200 y 4800 Hz aparecen 20 errores más, todos régimen del circuito de recierre
predicho como `Recierre`. Tiempos en una CPU de 2 núcleos compartida: orden de magnitud.

#### 6. Ablación de canales (z-score)

| Corrida | Canales | Accuracy val. | Accuracy prueba | F1 macro | Errores |
|---|---|---|---|---|---|
| `base_fs600` | 6 | 0,979 | 0,979 | 0,981 | 8 |
| `abl_corrientes` | IA, IB, IC | 0,905 | 0,905 | 0,903 | 36 |
| `abl_tensiones` | VA, VB, VC | 0,862 | 0,847 | 0,847 | 58 |

Los cuatro eventos se clasifican bien con solo corrientes; lo que falla es separar `Regimen`
(28 ventanas a `CapBank`, 8 a `IA`). Con solo tensiones también se confunden `IA`,
`LoadTransfer` y `Regimen` entre sí. Ahora los seis canales sí aportan.

#### 7. Controles contra atajos

##### 7.1 Solo régimen previo

Tabla V entrenada solo con el tramo 0,0033–0,040 s, antes de cualquier evento:

| Corrida | 4 clases (antes) | 5 clases |
|---|---|---|
| `previo_zscore` | 1,000 | 0,778 |
| `previo_ventana` | 1,000 | 0,778 |

0,778 = 294/378: acierta el circuito de las 294 ventanas con evento y falla las 84 de régimen,
que en ese tramo son indistinguibles de su evento. Sin ver el evento ya no se llega al 100 %.

##### 7.2 Oclusión

El evento se sustituye por régimen previo de la misma ventana. Con la clase `Regimen`, la
respuesta correcta al borrar el evento es `Regimen`.

| Corrida | Eventos predichos como `Regimen`, evento intacto | Con todo borrado desde el evento |
|---|---|---|
| `base_fs600` | 0,000 | 0,905 |
| `norm_ventana` | 0,000 | 1,000 |
| `conv_lstm_fs600` | 0,000 | 1,000 |
| `aug_ventana_e100` | 0,000 | 1,000 |
| `aug_fs600_e100` | 0,034 | 0,493 |
| `abl_tensiones` | 0,024 | 0,544 |

- En las corridas con 100 % de accuracy, **borrar el evento lleva siempre a `Regimen`**. La
  decisión depende del evento.
- En `base_fs600` un tercio de las ventanas `IA` sin evento sigue saliendo como `IA`.
- Al ocluir solo el tramo del evento, `Recierre` e `IA` pasan a `Regimen`, mientras `CapBank` y
  `LoadTransfer` conservan su clase: tras el evento el régimen es otro (banco conectado, carga
  transferida), y eso sigue en la ventana.

##### 7.3 Desplazamiento aleatorio

Prueba con la ventana original y con desplazamiento circular aleatorio (10 repeticiones):

| Corrida | Normalización | Entrenada con desplazamiento | Prueba original | Prueba desplazada |
|---|---|---|---|---|
| `base_fs600` | z-score | no | 0,979 | 0,558 ± 0,018 |
| `norm_ventana` | por ventana | no | 1,000 | 0,647 ± 0,021 |
| `aug_fs600` y `aug_fs600_p25` | z-score | sí, paciencia 10 y 25 | 0,630 | 0,646 ± 0,006 |
| `aug_ventana` | por ventana | sí, paciencia 10 | 0,759 | 0,766 ± 0,007 |
| `aug_fs600_e100` | z-score | sí, 100 épocas | 0,889 | 0,868 ± 0,008 |
| `aug_ventana_e100` | por ventana | sí, 100 épocas | 1,000 | 1,000 ± 0,000 |
| `aug_conv_ventana_e100` | por ventana, Conv1D+LSTM | sí, 100 épocas | 1,000 | 1,000 ± 0,000 |

- Sin desplazamiento en el entrenamiento la red sigue usando el instante del evento.
- Con desplazamiento y 5 clases el aprendizaje es lento: la pérdida se estanca decenas de
  épocas y el early stopping con paciencia 10 o 25 corta antes de que la red aprenda. Las
  corridas `_e100` usan `--paciencia 100` (100 épocas completas, se guardan los mejores pesos);
  la mejor época fue la 88 en `aug_ventana_e100`. Es una desviación declarada de la
  configuración base.
- `aug_fs600` y `aug_fs600_p25` dan el mismo resultado porque ambas restauran la época 17.

#### 8. Variante de modelo

| Corrida | Modelo | Normalización | Accuracy prueba | s/época |
|---|---|---|---|---|
| `base_fs600` | Tabla V | z-score | 0,979 | 8,8 |
| `conv_lstm_fs600` | 2 × Conv1D (paso 2) + Tabla V | z-score | 1,000 | 2,5 |
| `norm_ventana` | Tabla V | por ventana | 1,000 | 8,5 |

Con 5 clases la variante Conv1D sí mejora a la Tabla V con z-score y entrena 3,5 veces más
rápido. La referencia sigue siendo la Tabla V. `bilstm` está implementada pero no se corrió.

#### 9. Comparación con el paper

| | Paper (Sección III) | Esta réplica |
|---|---|---|
| Clases | banco, recierre monopolar, recierre tripolar, transferencia | banco, transferencia, recierre tripolar, `IA`, `Regimen` |
| Arquitectura | Tabla V, 4 salidas | Tabla V, 5 salidas |
| Partición | no agrupada; 58 muestras de validación | agrupada; 378 ventanas de prueba |
| Accuracy | 100 % (una partición) | z-score: 97,9 %; CV 0,917 ± 0,030. Por ventana: 100 %; CV 1,000 ± 0,000 |
| Sin evento | no reportado | la red responde `Regimen` |
| Con desplazamiento | no reportado | 1,000 entrenando con desplazamiento (100 épocas) |

Diferencias: el paper separa recierre monopolar y tripolar y aquí solo hay tripolar; `IA` y
`Regimen` son nuevas. Con solo las 4 clases de evento esta réplica daba 100 %
(`resultados_4clases\`), pero ese resultado se alcanzaba también sin ver el evento.

#### 10. Limitaciones

- **La clase `Regimen` es sintética.** Se construye repitiendo 2 ciclos reales, así que es
  exactamente periódica y no tiene las variaciones lentas de una captura real de 0,4 s. La red
  podría apoyarse en esa periodicidad. Conviene sustituirla por capturas reales sin evento.
- **El régimen posterior al evento no está representado** como régimen permanente (banco ya
  conectado, carga ya transferida).
- **Un punto de operación por circuito.** Dentro de cada evento solo cambia el ángulo (y los
  18 perfiles en `IA`); el régimen previo sigue identificando el circuito.
- **Instante fijo por clase**, salvo que se entrene con desplazamiento.
- **Simplificaciones de ATP heredadas del paper:** fuentes ideales y cargas R–L estáticas.
- **Recierre solo tripolar** y **un solo punto de medida** por evento.
- **Una semilla** en longitud, ablación y controles; la validación cruzada usa tres.
- Con normalización por ventana, la corriente casi nula del circuito del banco se convierte en
  ruido amplificado; la red lo usa para reconocer ese circuito.
- La MU filtra por encima de unos 2 kHz; no se corrigió.

#### 11. Recomendación

Usar la Tabla V con normalización por ventana (`norm_ventana`), y `aug_ventana_e100` si además
se quiere independencia del instante del evento. Para cerrar la limitación principal, capturar
en el banco ventanas reales de régimen permanente antes y después de cada evento y variar la
carga previa dentro de cada clase.

---

# Parte D. Enlace con el RTAC por Modbus TCP

## D.1 Servidor Modbus y configuración del RTAC

> **Origen:** `C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\7_Modbus_RTAC\LEEME_MODBUS.md` (ahora en `_md_antiguos\Proyecto_Grado_HIL_SV\7_Modbus_RTAC\LEEME_MODBUS.md`) · modificado el 2026-11-13 · **Vigente**  
> **Nota:** El punto 6 de su lista de pendientes (integrar la LSTM) ya está hecho del lado del PC: es la Parte E. `CLASE_MAX` debe pasar de 99 a 4.

### 7_Modbus_RTAC – Resultados de la LSTM hacia el RTAC por Modbus TCP

```
MU → SV → PC (LSTM + servidor_modbus_ia.py = SERVIDOR) ← Modbus TCP ← RTAC (CLIENTE) → visualización / registro
```

Prueba de comunicación provisional. No sustituye la validación con GOOSE ni de sus tiempos.

#### Archivos

| Archivo | Para qué |
|---|---|
| `servidor_modbus_ia.py` | Servidor Modbus TCP (solo Python estándar, sin pip). Modo `prueba` con valores ficticios. |
| `cliente_prueba_rtac.py` | Imita al RTAC: mismo poll y misma lógica que PRG_IA. Sirve para probar sin el equipo. |
| `prueba_automatica.py` | 16 comprobaciones automáticas (mapa, escalas, coherencia, vigencia, excepciones). |

#### Mapa de registros v1 (holding registers, función 03)

| Dirección RTAC (0-based) | Ref. documental | Tag RTAC | Contenido | Tipo / escala |
|---|---|---|---|---|
| 0 | 40001 | `PC_IA_MODBUS.IA_SeqIni` | Secuencia del resultado | uint16, +1 por clasificación nueva |
| 1 | 40002 | `PC_IA_MODBUS.IA_Clase` | Clase | int16 (complemento a 2); −1 = sin resultado |
| 2 | 40003 | `PC_IA_MODBUS.IA_ConfX100` | Confianza | % × 100 (0–10000 → 0,00–100,00 %) |
| 3 | 40004 | `PC_IA_MODBUS.IA_Heartbeat` | Latido de la inferencia | uint16, +1 en cada iteración del lazo de la LSTM |
| 4 | 40005 | `PC_IA_MODBUS.IA_Estado` | Estado | bit0 = modelo cargado, bit1 = SV recibiéndose |
| 5 | 40006 | `PC_IA_MODBUS.IA_SeqFin` | Copia de la secuencia | igual a SeqIni si la lectura es coherente |

- El RTAC usa direcciones **0-based** (manual SEL-5033, sección Modbus): 40001 corresponde a la dirección 0.
- Todos los campos ocupan 1 registro, así que **no hay orden de palabras** que configurar.
- En el RTAC la variación es "16 bit signed MSB". Los contadores que pasan de 32767 se ven negativos, pero la lógica solo compara si son iguales o distintos, así que no afecta.
- **Para no mezclar resultados:** Python escribe los 6 registros bajo un mismo lock y el RTAC los lee en **un solo poll**. Además, PRG_IA descarta cualquier lectura con SeqIni ≠ SeqFin.
- **Vigencia:** `Rx_Vigente` = heartbeat cambiando (en menos de 3 s) **Y** bit0 **Y** bit1. Si la LSTM se detiene, el heartbeat se congela y la clasificación deja de ser válida aunque TCP siga conectado. Lo mismo ocurre si se pierde la comunicación, porque el heartbeat ya no cambia.
- `latido()` debe llamarse **desde el mismo lazo de inferencia**, no desde un hilo aparte. Si no, seguiría latiendo aunque la inferencia se colgara.

#### Configuración en el RTAC (proyecto LSTM_RTAC_Prueba)

- Dispositivo `PC_IA_MODBUS`: Other → Modbus, Client – Ethernet.
- Server IP Address: **192.168.0.4 (PENDIENTE de confirmar)**. Puerto 502. **Server MODBUS Address = 1**.
- Poll Timeout 2000 ms, Poll Retries 1.
- Holding Registers: 6 tags `IA_*`, direcciones 0–5, tipo INC, 16 bit signed MSB.
- Read Holding Register Polls: poll 1, dirección inicial 0, cantidad 6, periodo 500 ms.
- PRG_IA lee `PC_IA_MODBUS.IA_*.status.stVal`. Compila con 0 errores y 0 warnings (offline).
- `CLASE_MAX = 99` es **provisional**: ajustarlo cuando exista el mapa real de clases.

#### Pruebas sin RTAC (en este PC)

```
python prueba_automatica.py
```
Debe terminar con `16 pruebas, 0 fallas`.

Prueba manual con dos consolas:
```
python servidor_modbus_ia.py --modo prueba --puerto 5020 --congelar-tras 20
python cliente_prueba_rtac.py --puerto 5020
```
Durante 20 s, ResultadoValido alterna entre True y False según la clase ficticia (−1 → False). A partir de los 20 s queda en **False** antes de 3 s, aunque la conexión siga abierta.

Probado: servidor y pruebas automáticas, y lectura con un cliente independiente (pymodbus 3.16). **No probado:** lectura por el RTAC físico.

#### Pendiente con el RTAC físico

1. Verificar el modelo y el firmware reales y su compatibilidad con el proyecto R157.
2. Fijar la IP del PC en la red del RTAC y ponerla en *Server IP Address*. No usar la tarjeta que recibe los SV, salvo que se decida compartirla.
3. Firewall de Windows: permitir la entrada TCP 502 para Python.
4. Ejecutar `python servidor_modbus_ia.py --modo prueba` en el PC, enviar el proyecto al RTAC (*Send*) y ver los tags `IA_*` y `HMI_IA` en línea.
5. Detener el servidor o usar `--congelar-tras` y comprobar que `HMI_IA.ResultadoValido` pasa a FALSE.
6. Después: integrar la LSTM (`srv.mapa.latido()` / `srv.mapa.publicar(...)`), la HMI, el registro y el TRIP del SEL-411L.

---

# Parte E. Clasificador en vivo (code_vivo)

## E.1 code_vivo: SV → LSTM → Modbus → RTAC

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_vivo\LEEME_VIVO.md` (ahora en `_md_antiguos\TESIS_IELE\code_vivo\LEEME_VIVO.md`) · modificado el 2026-11-13 · **Vigente**

### code_vivo — Clasificador LSTM en vivo (SV → LSTM → Modbus TCP → RTAC)

```
MU320E → "Ethernet 4" → receptor_sv.py → ventana.py → inferencia.py → clasificador_vivo.py
       → servidor_modbus_ia.py (PC = SERVIDOR) ← RTAC SEL-3555 (CLIENTE, poll cada 500 ms)
```

Escrito el 13 de noviembre de 2026. **No se probó con la MU, con la Typhoon ni con el RTAC**, y tampoco
se ejecutó en el Python de Windows: todas las pruebas de abajo corrieron en una máquina virtual Linux
dentro de este PC (Python 3.13.16, TensorFlow 2.21.0, Keras 3.15.1, NumPy 2.4.4, 2 CPU), leyendo los
archivos reales de las carpetas. Lo primero que hay que hacer es el paso 1 de "Cómo ejecutar".

#### Archivos

| Archivo | Qué hace |
|---|---|
| `config_vivo.py` | Rutas, interfaz, escalas, parámetros y argumentos de línea de comandos |
| `receptor_sv.py` | Decodifica 9-2LE y entrega bloques de muestras. Tres fuentes: `vivo`, `pcap`, `dataset` |
| `ventana.py` | Búfer circular de 1904 muestras. Detecta huecos de `smpCnt` y nunca los rellena |
| `inferencia.py` | Calibración + `datos_sv.preparar` + `Normalizador` + modelo (importa `code_SV` sin tocarlo) |
| `clasificador_vivo.py` | Lazo principal, regla de publicación, vigilante, registro CSV, salida con Ctrl+C |
| `pruebas_vivo.py` | Las pruebas de este documento |
| `registros\` | Un CSV por ejecución: hora, smpCnt, 5 probabilidades, clase cruda y publicada, tiempos |
| `resultados_pruebas\` | Salidas de `pruebas_vivo.py` (JSON de resumen y un CSV por caso) |

No se modificó `code_SV`, `pipeline_hil.py`, los datos, el servidor Modbus ni el proyecto del RTAC.
Único rastro fuera de esta carpeta: dos `.pyc` en `code_SV\__pycache__` (caché de Python, se pueden borrar).

#### Cómo ejecutar (consola de Windows, en esta carpeta)

No hay nada nuevo que instalar: usa el mismo Python de `code_SV` (`requirements.txt`) y, para el modo
`vivo`, el `dumpcap.exe` de Wireshark que ya usa `pipeline_hil.py`.

```
cd C:\Users\jaime\Desktop\TESIS_IELE\code_vivo

1) python pruebas_vivo.py
      Todas las pruebas, unos 5 min. No usa red ni laboratorio. Debe terminar con PASA en
      equivalencia, decodificacion, vigencia y modbus16. Anota la tabla de "TIEMPOS".

2) python clasificador_vivo.py --fuente dataset --puerto 5020
   python ..\..\Proyecto_Grado_HIL_SV\7_Modbus_RTAC\cliente_prueba_rtac.py --puerto 5020   (otra consola)
      Sin red: régimen → evento → régimen con un caso de prueba por clase, uno tras otro.
      El empalme entre dos casos es un salto artificial: ahí pueden salir clases que no son.

3) python clasificador_vivo.py --fuente pcap --puerto 5020 --pcap "C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\Capturas_SV\Recierre\Recierre_ang080.pcapng"
      Reproduce una captura al ritmo real. --velocidad 0 la pasa lo más rápido posible.

4) python clasificador_vivo.py --fuente vivo
      Captura en "Ethernet 4" y abre el puerto 502. Pide escribir SI. Wireshark debe estar cerrado.
```

#### Parámetros (`config_vivo.py` o línea de comandos)

| Parámetro | Valor | Qué es |
|---|---|---|
| `--modelo` | `code_SV\resultados\aug_ventana_e100` | Carpeta de la corrida. Sirve para una v2 si conserva `fs`, 6 canales y las 5 clases |
| `--interfaz` | `Ethernet 4` | Tarjeta de los SV |
| `--svid` | `MU01_MU01` | svID de la MU (visto en las capturas, APPID 0x4001, 1 ASDU por trama) |
| `--paso-ms` | 50 | Tiempo de señal entre inferencias |
| `--umbral` | 0,5 | Probabilidad mínima para aceptar un evento |
| `--confirmar` | 2 | Inferencias seguidas con el mismo evento antes de publicarlo |
| `--retencion` | 1,0 s | Tiempo mínimo que un evento queda publicado |
| `--publicar` | `cambios` | `cambios`: la secuencia sube solo al cambiar la clase. `siempre`: en cada inferencia |
| `--sv-timeout-ms` | 100 | X: sin tramas durante este tiempo → bit1 = 0 y clase −1 |
| `VIGILANTE_S` | 1,0 s | Si el lazo no avanza en este tiempo, un vigilante pone Estado = 0 |
| `--puerto`, `--unit-id` | 502, 1 | Modbus. En las pruebas se usa 5020 |
| `--k-v`, `--k-i` | 1, 1 | Escala de la salida analógica de la Typhoon respecto a 115000 V/V y 512 A/V |
| `--cal-v`, `--cal-i` | 3,372 y 0,300 | Relación de la MU (se leen de `config_sv.py`) |

#### Unidades y escala de los SV (sección 3.3 del encargo)

- `procesar` hace `valor = entero_SV × (0,001 A | 0,01 V) × (escala_caso / escala_base)`. Lo propio del
  bucle de la HIL (correlación con lo inyectado, recorte en repeticiones) no se usa en vivo.
- El receptor hace esa misma cuenta, con `K_V` y `K_I` en lugar de la escala del caso, y entrega las
  unidades del `.npz`. Después `inferencia.py` divide por 0,300 y 3,372, igual que `datos_sv.cargar`.
- **Tensión:** la bitácora tiene `escala_V = 115000` en todos los casos, así que `K_V = 1` vale siempre
  que la Typhoon use esa escala.
- **Corriente:** la escala cambia por evento (CapBank y LoadTransfer 512, IA 1280, Recierre 5120). Con el
  modelo recomendado no importa: la normalización `ventana` divide la corriente por su propio RMS. Solo
  cambia los amperios del registro. Con un modelo z-score sí importaría: **PENDIENTE** en ese caso.
- Si la tensión de la ventana no está entre 0,5 y 2 pu de 187,8 kV, el programa avisa una vez.

#### Reglas de vigencia

- **Latido:** `latido()` solo se llama después de una inferencia completa. Sin SV, con un hueco o con el
  modelo colgado, el latido se detiene.
- **bit1 (SV recibiéndose) = 1** solo si la última trama llegó hace menos de 100 ms **y** las últimas
  1904 muestras son seguidas (sin saltos de `smpCnt`). Tras un hueco tarda 0,4 s en volver a 1.
- **Ventana incompleta o con hueco:** no se clasifica y se publica −1.
- **Vigilante:** un hilo aparte que solo invalida (Estado = 0) si el lazo se queda quieto más de 1 s.
  Nunca hace latir. Sin él, un cuelgue tardaría 3 s (`T_HEARTBEAT_MAX`) más un poll en notarse.
- **Ctrl+C o error:** publica −1, Estado = 0, cierra dumpcap y el servidor.

#### Regla de publicación (umbral, confirmación y retención)

1. Clase cruda = la de mayor probabilidad. Evento firme = clase 0–3 con probabilidad ≥ 0,5.
2. Un evento se publica cuando sale firme en 2 inferencias seguidas.
3. Queda publicado hasta 1 s después de la última inferencia en que fue la clase cruda. Mientras
   tanto se ignoran las demás clases.
4. Sin evento retenido: Regimen si la clase cruda es Regimen; −1 si es un evento por debajo del umbral.

Efecto medido: cada evento quedó publicado al menos 1,15 s (más de 2 polls de 500 ms). La confirmación
añade un paso (50 ms) al retardo. Un segundo evento distinto dentro de la retención no se vería.

La primera versión de la regla cambiaba de clase de inmediato. Se cambió porque al entrar y salir el
evento de la ventana la red da 1 o 2 inferencias de otra clase (IA o LoadTransfer), y la retención dejaba
publicada esa clase equivocada durante 1 s en 22 de 42 casos.

#### Resultados medidos (máquina virtual Linux de este PC, 13-nov-2026)

##### Pruebas con criterio de paso

| Prueba | Datos | Resultado |
|---|---|---|
| Equivalencia | Las 378 ventanas de `probabilidades_prueba.csv`, por búfer → preprocesado → modelo | **PASA.** Diferencia máxima 6,0e-7 (tolerancia declarada 1e-4; el CSV tiene 6 decimales). 0 clases distintas |
| Preprocesado | 64 ventanas, de a una frente al lote | Calibración y diezmado idénticos bit a bit. Tras normalizar, 4,8e-7: `Normalizador` suma el RMS en otro orden con un lote de 1 |
| Decodificación | 8 `.pcapng` (2 por clase), 56 ventanas del `.npz` | **PASA.** 56 de 56 ventanas aparecen idénticas bit a bit en el stream decodificado. 0 huecos |
| Vigencia | Servidor Modbus real + lógica de PRG_IA de `cliente_prueba_rtac.py`, poll de 0,5 s | **PASA.** Sin SV: no válido en 0,5 s con bit1 = 0. Inferencia colgada: 1,5 s. Receptor detenido: 0,5 s. Se recupera en 0,5 s. Resolución: un poll |
| 16 pruebas Modbus | `prueba_automatica.py` sin cambios | **16 pruebas, 0 fallas** |

##### Tiempos (máquina virtual; hay que repetirlos en Windows)

| Medida | Media | p95 | Máximo |
|---|---|---|---|
| Preprocesado | 1,5 ms | 1,8 ms | 153 ms (una vez, la primera llamada) |
| Modelo con `model(x, training=False)` compilado | 12,2 ms | 13,9 ms | 15,6 ms |
| Total por inferencia (300 ventanas) | 13,7 ms | 15,1 ms | 166 ms |
| `model.predict` (descartado) | 87 ms | 80 ms | 481 ms |
| Desde que llega la última muestra hasta publicar, a ritmo real | 14,2 ms | 16,5 ms | 21,5 ms |

- Decodificación desde archivo: unas 90 000 tramas/s (la MU envía 4800).
- Reproducción de un `.pcapng` a ritmo real (6,2 s): 117 inferencias, 0 saltadas, 0 huecos.
- **Tramas perdidas en vivo: no medido.** Las capturas reproducidas tienen 0 huecos.

##### Ventana deslizante sobre señal continua (medición, 42 casos de prueba)

Señal: 2 s de régimen previo + ventana real de la MU + 2 s de régimen posterior. Paso 50 ms.

| Clase | Casos detectados | Retardo de publicación (mín / mediana / máx) | Falsos positivos en el régimen previo | Otra clase publicada | Después del evento |
|---|---|---|---|---|---|
| CapBank | 10 de 10 | 51 / 75 / 98 ms | 0 de 345 | 0 | **Sigue en CapBank** (120 de 120) |
| LoadTransfer | 10 de 10 | 141 / 148 / 155 ms desde la apertura (el cierre es unos 25 ms después) | 0 de 366 | 0 | Regimen |
| Recierre | 10 de 10 | 96 / 104 / 145 ms desde la falla | 0 de 335 | 0 | Regimen |
| IA | 12 de 12 | 153 ms | 0 de 408 | 0 | Regimen (tramo no fiel) |

Cómo leerlo:
- El retardo incluye hasta 50 ms de espera al siguiente paso y 50 ms de confirmación.
- **0 falsos positivos en 1454 inferencias de régimen previo, pero ese régimen es el mismo tipo de señal
  sintética con que se entrenó la clase Regimen.** No dice nada del régimen real de la MU.
- **CapBank no vuelve a Regimen:** con el banco ya conectado la red sigue diciendo CapBank. Reconoce el
  estado "banco conectado", no la maniobra.
- El régimen posterior se fabricó repitiendo los 2 últimos ciclos. En IA la oscilación real no es
  periódica, así que ese tramo no representa lo que haría la MU.

##### Reproducción de `.pcapng` con ventana deslizante (medición, 2 capturas por clase)

Cada captura es 1,5 s sin señal, el registro de 0,4 s en bucle (7 vueltas) y otra vez sin señal.

| Tramo | Qué publicó |
|---|---|
| Sin señal (MU enviando ceros) | **Regimen**, con confianza cercana a 100 %, en las 8 capturas |
| Arranque del play (de cero a señal) | **Recierre** durante 1 s en 6 de 8 capturas (CapBank, LoadTransfer, IA). En Recierre coincide con la clase |
| Bucle, ya con la ventana llena de señal | La clase correcta en 40 de 40 inferencias, en las 8 capturas |
| Primera publicación de la clase correcta | Recierre 55–59 ms; CapBank, LoadTransfer e IA 0,96–1,08 s (tapadas por el "Recierre" del arranque) |
| Fin del play | Vuelve a Regimen al cumplirse la retención |

Cómo leerlo:
- La ventana (0,397 s) casi iguala al bucle (0,4 s): después de la primera vuelta siempre hay un evento
  dentro. Con la Typhoon en bucle **no se puede medir el retardo de detección ni los falsos positivos**.
- El salto de cero a señal no existe en el entrenamiento y la red lo llama Recierre.

#### No probado

| Qué | Por qué | Cómo probarlo |
|---|---|---|
| Ejecución en Windows con Python 3.13 | Las pruebas corrieron en Linux | Paso 1 de "Cómo ejecutar" |
| Tiempo por inferencia en Windows | Ídem | Tabla "TIEMPOS" del paso 1. Si el p95 total pasa de 40 ms, subir `--paso-ms` a 100 |
| Fuente `vivo` (dumpcap por tubería) | Necesita la red del laboratorio y tu permiso | Paso 4 con la MU encendida. Al salir, el resumen trae `huecos`, `muestras_perdidas` y las tramas descartadas que informa dumpcap |
| Opción `--update-interval` de dumpcap | No verifiqué la versión de Wireshark instalada | Si dumpcap la rechaza, el programa muestra su mensaje. Quita esa opción en `FuenteVivo._producir` |
| Npcap instalado | No pude ejecutar nada en Windows | `"C:\Program Files\Wireshark\dumpcap.exe" -D` debe listar "Ethernet 4" |
| Escala real de los SV en vivo | Depende de la escala que fije la Typhoon | El aviso de tensión del programa y la columna `v_pico_pu` del registro (debe ser cercana a 1) |
| Régimen real, períodos largos sin evento | La clase Regimen real está por recapturar | Tras recapturarla, `--fuente pcap` con esas capturas |
| RTAC físico | No hay equipo | Checklist de abajo |
| Puerto 502 y firewall de Windows | Las pruebas usaron 5020 en 127.0.0.1 | Fase 3 |
| GOOSE y sus tiempos | Fuera del alcance | — |

#### Decisiones pendientes (con recomendación)

1. **Paso entre inferencias.** Recomiendo 50 ms si en Windows el p95 total queda por debajo de 40 ms; si
   no, 100 ms. En la máquina virtual fue 15 ms.
2. **Retención y poll.** Recomiendo dejar 1 s de retención y el poll en 500 ms: cada evento quedó
   publicado al menos 1,15 s. Bajar el poll a 250 ms solo haría falta con una retención menor de 0,5 s.
3. **Política de publicación.** Recomiendo `cambios`: la secuencia cuenta cambios de clase, que es lo
   que sirve para el registro del RTAC, y el latido ya prueba que la inferencia vive. Desventaja: la
   confianza publicada es la del momento del cambio.
4. **Umbral.** Recomiendo 0,5 con confirmación de 2. En los 42 casos la confianza del evento nunca bajó
   de 0,99, así que el umbral casi no actúa; lo que evita clases equivocadas es la confirmación.
5. **Clase Regimen sintética.** Recomiendo usarla solo para probar el enlace y no presentar los "0
   falsos positivos" como resultado. Cuando exista la Regimen real (o la v2), cambiar `--modelo` y
   repetir `pruebas_vivo.py deslizante`.
6. **Nueva: sin señal y arranque.** Hoy "MU enviando ceros" se publica como Regimen y el arranque del play
   como Recierre. Propongo publicar −1 mientras alguna parte de la ventana tenga tensión menor de 0,1 pu.
   No lo implementé: antes hay que confirmar que en el recierre real la tensión medida no cae a cero.
7. **Nueva: CapBank permanente.** Con el banco conectado la red sigue en CapBank. Es del modelo, no de
   este código. Va para la v2 (régimen posterior de cada evento como parte de Regimen).

#### El día del RTAC (fases del documento de referencia)

0. **Antes:** `python pruebas_vivo.py` en Windows (PASA en las cuatro). `CLASE_MAX` de 99 a **4** en PRG_IA
   (lo haces tú en acSELerator). Averiguar IP, firmware y permiso para sobrescribir el RTAC.
1. **Red:** tarjeta distinta de "Ethernet 4" para el RTAC, IP fija, `ping`.
2. **Equipo y proyecto:** leer firmware, respaldar con Read, poner la IP del PC en `PC_IA_MODBUS`
   (hoy 192.168.0.4, **PENDIENTE** de confirmar).
3. **Servidor:** permitir TCP 502 en el firewall. Primero `servidor_modbus_ia.py --modo prueba`.
4. **Send y en línea:** ver `IA_Heartbeat` subir y `LecturaCoherente = TRUE`.
5. **Vigencia con valores ficticios:** `--congelar-tras 20`, Ctrl+C, `--sin-sv`, cable.
6. **LSTM:**
   - `python clasificador_vivo.py --fuente dataset` (puerto 502): en el RTAC la clase pasa por
     Regimen (4) → CapBank (0) → … y `ResultadoValido = TRUE`.
   - `--cortar-fuente-tras 20` y `--congelar-tras 20`: `ResultadoValido` cae a FALSE. Anota el tiempo.
   - Con la MU y la Typhoon: `--fuente vivo`. Deja correr cada caso más de 2 s (el primer segundo sale
     Recierre). Guarda el CSV de `registros\` y anota huecos, inferencias saltadas y `ms_desde_llegada`.

---

# Parte F. Anexo 1: encargos (prompts) con los que se hizo cada parte

## F.1 Encargo del clasificador de SV, v1

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\PROMPT_LSTM_SV.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\PROMPT_LSTM_SV.md`) · modificado el 2026-11-12 · **Histórico**  
> **Nota:** Ya ejecutado: su resultado es la Parte C.

### Encargo: clasificador LSTM de eventos a partir de Sampled Values (IEC 61850-9-2)

Eres un ingeniero de ML y sistemas de potencia. Vas a construir, entrenar y evaluar una red LSTM
que distingue eventos operativos de una subestación digital a partir de Sampled Values (SV)
capturados en un banco Hardware-in-the-Loop. Es la réplica de la **Sección III** del paper de
Pacheco Pérez, Tovar Lozada, Forero Rodríguez y Ramos López (Uniandes), más un evento nuevo
(entrenamiento de IA en un centro de datos), que es el aporte de esta tesis.

Trabaja en Windows, Python 3.13, TensorFlow/Keras 2.21 (mismas versiones que el proyecto GOOSE:
`C:\Users\jaime\Desktop\TESIS_IELE\code\requirements.txt`). Escribe en español los comentarios,
mensajes y el informe.

---

#### 1. Reglas que no se negocian

1. **No modifiques nada del clasificador GOOSE.** La carpeta
   `C:\Users\jaime\Desktop\TESIS_IELE\code\` y todo lo que contiene es de SOLO LECTURA.
   Puedes leer sus archivos para copiar patrones (configuración, métricas, guardado de modelos,
   validación cruzada), pero no edites, muevas ni borres nada ahí. Si quieres reutilizar una
   función, cópiala a la carpeta nueva.
2. **No modifiques los datos fuente.** `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\`
   también es de SOLO LECTURA para ti (dataset, capturas, scripts del banco HIL).
3. **Todo lo nuevo va en** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\` (hoy vacía, salvo este archivo).
4. No necesitas decodificar PCAP: el dataset ya está extraído y ventaneado (sección 3).
   Los PCAP solo existen como respaldo.
5. Fija semillas, guarda la configuración de cada corrida y que cualquier resultado sea
   reproducible con un comando.

---

#### 2. Contexto del banco y de los datos

Cadena de adquisición (ya ejecutada, no la repitas):

```
ATPDraw (dt = 1 µs, 0,4 s por caso)  →  CSV 10 µs  →  tabla 100 µs para la Typhoon
→ Typhoon HIL 402 (salidas analógicas)  →  Omicron CMS 356 (amplificador)
→ Merging Unit GE Reason MU320E  →  SV IEC 61850-9-2LE, 4800 muestras/s (80 por ciclo, 60 Hz)
→ captura con dumpcap  →  decodificación y ventaneo (pipeline_hil.py, etapa "procesar")
```

Red eléctrica: 230 kV, 60 Hz. Cada caso se simuló 0,4 s y se reprodujo en bucle en la Typhoon;
cada repetición capturada es una "ventana".

##### Clases (4)

| Etiqueta en el dataset | Evento | Casos | Ventanas | Variación entre casos |
|---|---|---|---|---|
| `CapBank` | Conexión de banco de capacitores (30 Mvar) | 72 | 509 | ángulo de cierre 0–355° cada 5° |
| `LoadTransfer` | Transferencia de carga de 100 MW entre barras (apertura 0,2 s, cierre 0,225 s) | 72 | 504 | ángulo 0–355° cada 5° |
| `Recierre` | Falla monofásica A-T al 50 % de la línea, disparo tripolar a 0,15 s, extinción 0,20 s, recierre tripolar a 0,30 s | 72 | 504 | ángulo de inicio de falla 0–355° cada 5° |
| `IA` | Inicio de entrenamiento de IA en un centro de datos (carga que oscila) | 72 | 504 | 18 perfiles (E01–E18: 100/200/300 MW × frecuencia de oscilación 1,33/5/12 Hz × rampa 100/250 ms) × 4 ángulos (0, 90, 180, 270°) |

Diferencias con el paper (decláralas en el informe):
- El paper tiene recierre **monopolar** y **tripolar** como clases separadas. Aquí solo hay tripolar.
- La clase `IA` es nueva.

Instante del evento dentro de la ventana de 0,4 s (importante para la sección 6):

| Clase | Instante del evento |
|---|---|
| CapBank | 0,096 – 0,112 s |
| LoadTransfer | apertura 0,196 – 0,212 s; en la barra medida el salto se ve al cerrar, 0,221 – 0,237 s |
| Recierre | falla 0,045 – 0,061 s, disparo +0,10 s, recierre +0,25 s |
| IA | 0,1 s |

---

#### 3. Dataset principal

**Archivo:** `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\Capturas_SV\dataset_total.npz`

Cárgalo con `np.load(ruta, allow_pickle=True)`. Contiene:

| Clave | Forma / tipo | Contenido |
|---|---|---|
| `X` | (2021, 1920, 6) float32 | ventanas de 0,4 s a 4800 Hz (1920 muestras), 6 canales |
| `columnas` | (6,) str | `['IA','IB','IC','VA','VB','VC']` — corrientes primero, luego tensiones |
| `y` | (2021,) str | clase: `CapBank`, `IA`, `LoadTransfer`, `Recierre` |
| `caso` | (2021,) str | nombre del caso, p. ej. `Recierre_ang035`, `IA_E07_P200MW_f1p33Hz_r100ms_ang090` |
| `angulo` | (2021,) float | ángulo del caso en grados |
| `repeticion` | (2021,) int | número de repetición dentro de la captura (0–11) |

**Unidades y calibración.** El `.npz` está en amperios y voltios primarios **sin** la corrección
de relación de la MU. Para llevarlos a primarios reales:

```
I_primario = X[..., 0:3] / 0.300
V_primario = X[..., 3:6] / 3.372
```

Estos factores se verificaron en los cuatro eventos (ganancia 1,000 contra lo inyectado).
Como vas a normalizar, no afectan al entrenamiento, pero úsalos en gráficas y en cualquier
umbral físico. Si el usuario vuelve a correr `procesar` con `CAL_MU_V, CAL_MU_I = 3.372, 0.300`,
el `.npz` ya vendrá calibrado: compruébalo comparando la tensión de régimen con
230 kV·√2/√3 ≈ 187,8 kV pico (si sale ≈ 633 kV, falta calibrar).

Particularidades conocidas:
- `CapBank_ang300` tiene 12 ventanas en vez de 7 (la Typhoon tardó en detenerse). Son válidas.
  Si quieres clases exactamente balanceadas, usa solo `repeticion < 7`.
- Las repeticiones de un mismo caso son **casi idénticas** (solo cambia en qué punto de muestreo
  cae el transitorio). Ver sección 5.
- La MU filtra lo que pasa de unos 2 kHz: el rizado de 2,3 kHz del banco y la oscilación del
  recierre llegan suavizados. Es lo esperado en una MU real; no lo "corrijas".

##### Archivos de apoyo (solo lectura)

| Ruta (dentro de `SimuPRYG_IELE\`) | Para qué |
|---|---|
| `Capturas_SV\resumen_capturas.csv` | por caso: svID, ventanas, tramas perdidas (todas 0), picos medidos |
| `Capturas_SV\bitacora_casos.csv` | por caso: escala de las salidas analógicas, estado de la captura |
| `Capturas_SV\<Evento>\<caso>.pcapng` | capturas SV crudas (respaldo, no hace falta usarlas) |
| `Dataset_ATP\<Evento>\<caso>.csv` | señal simulada en ATP a 10 µs (t, Va, Vb, Vc, Ia, Ib, Ic) |
| `Dataset_ATP\<Evento>\typhoon\<caso>_typhoon.csv` | señal inyectada a 100 µs (Time, Va, Vb, Vc, Ia, Ib, Ic) |
| `Dataset_ATP\<Evento>\resumen.csv` | por caso: ángulo, instante del evento, picos primarios |
| `Dataset_IA\casos.csv` | parámetros de los perfiles IA (P, frecuencia, rampa, fp, …) |
| `Documentacion\revision_*.png` | gráficas de verificación inyectado vs medido por evento |
| `pipeline_hil.py` | cómo se generó todo (etapas atp, ia, modelos, hil, procesar) |
| `ESTADO_DEL_PROYECTO.md` | estado general del proyecto |

---

#### 4. Lo que puedes reutilizar del proyecto GOOSE (leer, no modificar)

Carpeta: `C:\Users\jaime\Desktop\TESIS_IELE\code\`

| Archivo | Qué copiar o imitar |
|---|---|
| `BRIEF_SAMPLED_VALUES.md` | brief previo para este clasificador; arquitectura Tabla V y lecciones aprendidas. Léelo primero. Su sección "bloqueo: no hay datos" ya está resuelta: los datos son los de la sección 3 |
| `config.py` | patrón de configuración central |
| `train_lstm.py` | estructura del entrenamiento, compilación, argumentos por línea de comandos |
| `metrics.py` | accuracy, precisión, recall, F1, matriz de confusión |
| `evaluate.py`, `model_io.py`, `provenance.py` | guardar el modelo y reproducir la evaluación con un `--run-id` |
| `crossval_loso.py` | validación cruzada dejando grupos fuera |
| `diagnostics.py`, `audit_muestras.py` | revisar que el modelo dependa de la evidencia y no de un sesgo |
| `paper_figures.py`, `plot_curvas.py` | estilo de figuras de pérdida, accuracy y matriz de confusión |
| `IEEE_Conference_Template_Juan_Pablo_vFinal (3).pdf` | el paper de referencia |

No importes desde esa carpeta (un cambio allí rompería tu código): copia lo que necesites a `code_SV`.

---

#### 5. Partición de datos: el punto más importante

Si repartes ventanas al azar, las 7 repeticiones de un caso quedan en entrenamiento y en prueba
a la vez y el resultado es 100 % por memoria, no por aprendizaje. **Divide por grupos, nunca por ventana.**

- Grupo mínimo = `caso`: todas sus repeticiones van al mismo lado.
- Además, en los eventos de ATP los casos θ y θ+180° son casi espejo (mismas magnitudes, signo
  invertido). Agrupa por `angulo % 180` para que esos pares no queden separados.
- En `IA`, los 4 ángulos de un mismo perfil `E01…E18` comparten forma. Agrupa por perfil
  (los primeros 7 caracteres del caso, p. ej. `IA_E07_`).

Implementa una función `grupo(caso, angulo, clase)` con esas reglas y úsala en:
1. Una partición fija estratificada por clase y agrupada: aprox. 70 % entrenamiento,
   15 % validación (early stopping), 15 % prueba.
2. Validación cruzada agrupada y estratificada de 5 pliegues (`StratifiedGroupKFold`), repetida
   con al menos 3 semillas. Reporta media ± desviación estándar.

Comprueba con un `assert` que ningún grupo aparece en dos particiones y guarda la lista de casos de
cada partición en un CSV.

---

#### 6. Riesgo de atajo por el instante del evento

Como cada clase ocurre en un instante distinto de la ventana (tabla de la sección 2), la red podría
clasificar por *cuándo* pasa algo y no por *qué* pasa. Haz dos controles:

1. **Desplazamiento aleatorio (data augmentation y prueba):** recorta subventanas desplazadas
   (p. ej. 0,2–0,3 s tomadas en posiciones aleatorias que contengan el evento, o desplaza
   circularmente la ventana de forma aleatoria) y mide si el accuracy se mantiene.
2. **Prueba de oclusión:** pon en cero o sustituye por régimen permanente el tramo del evento y
   comprueba que la confianza baja. Si la red sigue acertando sin el evento, está usando un atajo.

Reporta el resultado con y sin desplazamiento.

---

#### 7. Preprocesamiento

- Entrada: los 6 canales. Haz un experimento de ablación con solo corrientes, solo tensiones y ambos.
- Normalización: z-score por canal calculado **solo con entrenamiento** (guarda media y desviación
  junto al modelo). Alternativa a probar: escalar por el valor nominal (tensión 187,8 kV pico,
  corriente de régimen de cada evento).
- Longitud: 1920 pasos es largo para una LSTM. Compara: (a) 1920 pasos; (b) diezmado ×4 a 1200 Hz
  (480 pasos) con filtro antialiasing (`scipy.signal.decimate`, FIR, `zero_phase=True`);
  (c) ×8 a 600 Hz (240 pasos). Elige por accuracy en validación y tiempo de entrenamiento, y documéntalo.

---

#### 8. Modelo

Línea base = **Tabla V del paper** (no la del GOOSE):

```
Input(shape=(T, C))
LSTM(64, activation='tanh', return_sequences=True)
Dropout(0.2)
LSTM(32, activation='tanh', return_sequences=False)
Dropout(0.2)
Dense(32, activation='relu')
Dense(4, activation='softmax')
```

El paper no da optimizador, lr, épocas ni batch: usa Adam (lr 1e-3), `categorical_crossentropy`
(o `sparse_`), batch 32, hasta 100 épocas con `EarlyStopping(patience=10, restore_best_weights=True)`
sobre la pérdida de validación. Declara estas decisiones en el informe como propias.

Mantén siempre el modelo de la Tabla V como referencia. Si propones mejoras (Conv1D antes de la
LSTM, bidireccional, etc.), van como experimentos adicionales y se comparan con la misma partición.

---

#### 9. Evaluación y entregables

Métricas sobre la partición de **prueba**: accuracy, precisión, recall y F1 por clase, F1 macro,
matriz de confusión con conteos. Además:
- Curvas de pérdida y accuracy (entrenamiento y validación), como las Fig. 9–10 del paper.
- Probabilidades por ventana guardadas en CSV (caso, clase real, predicha, p de cada clase).
  Revisa que la salida cambie con la entrada (lección del GOOSE: allí el modelo daba vectores
  idénticos y acertaba por sesgo).
- Errores: lista de los casos mal clasificados con su ángulo y, para IA, sus parámetros.
- Tabla comparativa: paper (100 %, 58 muestras de validación, 4 clases distintas) frente a esta
  réplica (partición agrupada, CV, ± desviación).

Estructura esperada en `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\`:

```
config_sv.py        rutas, hiperparámetros, semillas, factores CAL
datos_sv.py         carga del .npz, calibración, grupos, particiones, normalización, diezmado
modelo_sv.py        Tabla V y variantes
train_sv.py         entrena una corrida  (--run-id, --fs, --canales, --semilla, --augment)
evaluar_sv.py       reproduce la evaluación de un --run-id
cv_sv.py            validación cruzada agrupada con varias semillas
controles_sv.py     desplazamiento, oclusión, ablación de canales
figuras_sv.py       curvas, matriz de confusión, ejemplos por clase
requirements.txt
README.md           comandos en orden para reproducir todo
resultados\<run_id>\  modelo .keras, normalización, config, particiones, métricas, probabilidades, figuras
INFORME_SV.md       resultados, decisiones, limitaciones y diferencias con el paper
```

Antes de entrenar, `python datos_sv.py --resumen` debe imprimir: forma de X, conteo por clase,
número de grupos por clase, tamaño de cada partición y la verificación de que no hay fugas.

---

#### 10. Limitaciones que debe mencionar el informe

- Las clases difieren mucho entre sí y solo varía el ángulo (y los perfiles en IA): un 100 % es
  esperable y hay que matizarlo con los controles de la sección 6.
- Simplificaciones de los modelos de ATP heredadas del paper: fuentes ideales sin impedancia y
  cargas R–L estáticas en la transferencia de carga (la tensión de barra casi no cambia: el evento
  se ve sobre todo en la corriente).
- Recierre solo tripolar.
- Un solo punto de medida (una MU) por evento.

## F.2 Encargo del clasificador de SV, v2

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\PROMPT_LSTM_SV_v2.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\PROMPT_LSTM_SV_v2.md`) · modificado el 2026-11-12 · **Vigente**  
> **Nota:** Pendiente de ejecutar. Necesita antes la clase Regimen real recapturada.

### Encargo v2: clasificador LSTM de eventos con Sampled Values (5 clases, régimen real)

Eres un ingeniero de ML y de sistemas de potencia. Retomas un proyecto ya avanzado. Lee este
documento completo antes de tocar nada: explica qué existe, dónde está, qué salió mal en la
versión anterior y qué hay que repetir ahora.

Escribe en español (código comentado, mensajes, informe). Windows, Python 3.13, TensorFlow/Keras
2.21 (ver `C:\Users\jaime\Desktop\TESIS_IELE\code\requirements.txt`).

---

#### 0. Resumen en cinco líneas

1. Tesis de pregrado (Uniandes): réplica en un banco HIL propio de la Sección III del paper de
   Pacheco Pérez, Tovar Lozada, Forero Rodríguez y Ramos López: una LSTM que clasifica eventos
   operativos de subestación a partir de Sampled Values (IEC 61850-9-2).
2. Ya hay un clasificador entrenado en `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\` (versión 1).
   Dio 100 %, pero sus propios controles demostraron que **acierta sin ver el evento**.
3. Causa: cada clase viene de un circuito con su propio punto de operación y su propio instante
   de evento. La red aprendió el circuito y el instante, no el evento. La clase "sin evento" que
   se añadió después era **sintética** (2 ciclos repetidos), nunca pasó por el hardware.
4. Ahora existe una **clase `Regimen` real**, capturada en la HIL, con los **mismos puntos de
   operación** que los eventos (antes y después de cada uno). Con ella, "evento vs. sin evento"
   ya no se puede decidir por el nivel de corriente.
5. Tu trabajo: completar el dataset de 5 clases, **reentrenar todo desde cero** y ampliar los
   controles para demostrar (o refutar) que la red reconoce el evento.

---

#### 1. Reglas

1. `C:\Users\jaime\Desktop\TESIS_IELE\code\` (clasificador GOOSE) es **solo lectura**. Puedes leerlo
   y copiar ideas o funciones a tu carpeta; no edites, muevas ni borres nada ahí, ni importes desde allí.
2. `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\` (banco HIL, datos, capturas):
   puedes **ejecutar** `pipeline_hil.py` en las etapas que no tocan hardware (`regimen`, `procesar`)
   y leer todo. No edites `pipeline_hil.py` ni borres datos; si crees que hace falta un cambio,
   propónlo y espera confirmación.
3. Las etapas `modelos` y `hil` necesitan la Typhoon y el laboratorio: **las corre el usuario**.
   Tú le das el comando exacto y revisas la salida que te pegue.
4. Todo lo nuevo va en `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\`. No borres la versión 1: mueve
   sus resultados a `code_SV\v1\` (ver sección 7) para poder compararlos.
5. Semillas fijas, configuración guardada por corrida, todo reproducible con un comando.
6. **Seguridad del equipo:** nunca propongas escalas que manden más de 10 A pico al CMS 356
   (sección 3.4). Ya se saturó una vez.

---

#### 2. Banco de pruebas y cadena de datos

```
ATPDraw (dt 1 µs, 0,4 s por caso, Windows, C:\ATP\work)
  → CSV 10 µs → tabla 100 µs (Dataset_ATP\<Evento>\typhoon\)
  → Typhoon HIL 402 (salidas analógicas)  → Omicron CMS 356 (amplificador)
  → Merging Unit GE Reason MU320E → SV 9-2LE a 4800 muestras/s (80 por ciclo, 60 Hz), svID MU01_MU01
  → switch GE Reason S20 → PC (tarjeta "Ethernet 4") → dumpcap → .pcapng
  → pipeline_hil.py procesar → dataset_total.npz
```

Otros equipos en la red de proceso: reloj PTP GE Reason RT434, relé SEL-411L (suscrito a los SV:
dispara con las fallas del recierre, es normal), SEL-2240 Axion, SEL-3555 RTAC.

Red eléctrica: 230 kV, 60 Hz. Cada caso dura 0,4 s y la Typhoon lo reproduce en bucle durante
2,2 s; cada repetición capturada es una **ventana** (unas 7 por caso).

---

#### 3. Datos

##### 3.1 Script maestro del banco

`C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\pipeline_hil.py`

Etapas: `atp`, `ia`, `regimen`, `modelos`, `hil`, `procesar`. Uso:
`python pipeline_hil.py <etapas> --eventos <Evento1,Evento2>` (opciones `--prueba`, `--rehacer`,
`--inspeccionar`, `--si`). La configuración de cada evento está en el diccionario `EVENTOS`.

##### 3.2 Clases

| Clase | Evento | Casos | Variación entre casos | Escala de corriente usada (A/V) |
|---|---|---|---|---|
| `CapBank` | conexión de banco de capacitores de 30 Mvar | 72 | ángulo de cierre 0–355° cada 5° | 512 |
| `LoadTransfer` | transferencia de 100 MW entre barras (abre 0,2 s, cierra 0,225 s) | 72 | ángulo 0–355° | 512 |
| `Recierre` | falla A-T al 50 % de la línea (5 Ω), disparo tripolar +0,10 s, extinción +0,15 s, recierre tripolar +0,25 s | 72 | ángulo de inicio de falla 0–355° | 5120 |
| `IA` | inicio de entrenamiento de IA en un centro de datos (carga oscilante) | 72 | 18 perfiles (100/200/300 MW × 1,33/5/12 Hz × rampa 100/250 ms) × ángulos 0/90/180/270° | 1280 |
| `Regimen` (**nueva, real**) | régimen permanente sin evento | 72 | 9 puntos de operación × 8 variaciones (ver 3.3) | 1280 |

Instante del evento dentro de la ventana de 0,4 s: CapBank 0,096–0,112 s; LoadTransfer apertura
0,196–0,212 s (en la barra medida se ve al cerrar, 0,221–0,237 s); Recierre falla 0,045–0,061 s;
IA 0,1 s; Regimen: no hay evento.

Diferencias con el paper (decláralas): el paper tiene recierre monopolar y tripolar separados;
aquí solo tripolar. `IA` y `Regimen` son nuevas.

##### 3.3 Cómo se construyó `Regimen` (etapa `regimen` de `pipeline_hil.py`)

Función `etapa_regimen` y lista `REGIMENES`. Para cada uno de 9 puntos de operación se toma un
tramo en régimen de un registro real, se ajustan por mínimos cuadrados la fundamental y los
armónicos 2, 3, 5 y 7 de las 6 señales, y se generan 8 variaciones de 0,4 s (24 ciclos exactos,
el bucle empalma sin salto):

| Punto | Origen | Corriente (A rms) | Factor de potencia |
|---|---|---|---|
| `CBpre` | CapBank antes del cierre | 0 | — |
| `CBpost` | CapBank con el banco conectado | 67–87 | capacitivo |
| `LTpre` | LoadTransfer antes | 123–154 | 0,86–0,93 |
| `LTpost` | LoadTransfer después | 360–466 | 0,86–0,93 |
| `RCpre` | Recierre antes de la falla | 622–764 | 0,99 |
| `RCpost` | Recierre después del recierre | 653–805 | 0,99 |
| `IA100` / `IA200` / `IA300` | IA antes del evento, perfiles E01 / E07 / E13 | 76–100 / 168–213 / 238–304 | 0,92–0,99 |

Variaciones: tensión ×0,95–1,05; corriente ×0,85–1,15; giro de corriente ±5°; desbalance ±2 % y
±1° por fase; armónicos ×0,5–1,5; ángulo inicial múltiplo de 5°; modulación lenta de 2,5 Hz
(0,3 % en V, 1,5 % en I). Semilla 61850. Nombre de caso: `Regimen_<punto>_v<NN>_ang<θ>`.

**Regla de agrupación para `Regimen`:** el grupo es el punto de operación (`caso.split('_')[1]`,
p. ej. `LTpost`), no el ángulo. Las 8 variaciones de un punto van juntas a la misma partición.

##### 3.4 Escalas y seguridad del CMS

Las escalas de corriente por evento están en `EVENTOS` y quedan registradas por caso en
`Capturas_SV\bitacora_casos.csv`; `procesar` las compensa, así que el dataset queda en amperios
primarios. Con 1280 A/V el recierre mandó 35,7 A pico y el CMS se saturó (recortó en ~15 A). Desde
entonces `pipeline_hil.py` tiene `I_MAX_CMS_PICO = 10` y sube la escala sola si un evento lo
supera. `Regimen` llega a 5,8 A pico.

**Ojo, posible atajo nuevo:** al usar escalas distintas, el **piso de ruido y la cuantización en
amperios primarios** cambian por clase (Recierre ×10 respecto a CapBank y LoadTransfer). Una red
podría reconocer la clase por el nivel de ruido. Tienes que medirlo (sección 6, control C5).

##### 3.5 Estado del dataset (12-nov-2026, 17:30)

| Clase | Capturas HIL | En `dataset_total.npz` |
|---|---|---|
| CapBank, LoadTransfer, Recierre, IA | 72 / 72 cada una, 0 tramas perdidas | 509 / 504 / 504 / 504 ventanas |
| Regimen | **9 / 72** capturados (`CBpost` completo y `CBpre_v01`); la corrida quedó a medias. Hubo 4 `ERROR_CARGA` iniciales que luego se repitieron bien | **0** (falta `procesar`) |

**Primer paso:** lee `Capturas_SV\bitacora_casos.csv`. Si faltan casos de `Regimen`, pide al
usuario, con el laboratorio encendido (Typhoon, CMS en modo entrada analógica, MU), y con HIL SCADA
y Wireshark cerrados:

```
cd C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE
python pipeline_hil.py hil --eventos Regimen
```

Antes de que dé Enter debe leer `escala AO V 115000 I 1280` y unos 5,8 A pico hacia la MU. El
script salta los casos ya grabados como OK. Si falla la carga de un modelo, primero
`python pipeline_hil.py modelos --eventos Regimen` (los 72 `.tse` ya existen en `Modelos_Typhoon`).

Luego, tú mismo:

```
python pipeline_hil.py procesar
```

Debe terminar con unas 2525 ventanas y `Regimen` ≈ 504.

##### 3.6 Archivo del dataset

`C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\Capturas_SV\dataset_total.npz`

| Clave | Forma | Contenido |
|---|---|---|
| `X` | (N, 1920, 6) float32 | ventanas de 0,4 s a 4800 Hz |
| `columnas` | (6,) | `IA, IB, IC, VA, VB, VC` (corrientes primero) |
| `y` | (N,) str | `CapBank`, `IA`, `LoadTransfer`, `Recierre`, `Regimen` |
| `caso`, `angulo`, `repeticion` | (N,) | caso de origen, ángulo, n.º de repetición |

**Calibración:** en `pipeline_hil.py`, `CAL_MU_V, CAL_MU_I = 1.0, 1.0`, así que el `.npz` viene
**sin** corregir la relación de la MU: `I_real = X[...,0:3] / 0.300`, `V_real = X[...,3:6] / 3.372`
(verificado con ganancia 1,000 en los cinco eventos). Detéctalo: tensión de régimen ≈ 631 kV pico
→ sin calibrar; ≈ 187,8 kV pico → calibrado. El código v1 ya lo hace.

Otras particularidades: las primeras ~16 muestras de cada ventana tienen el salto del reinicio
del bucle (descártalas); `CapBank_ang300` tiene 12 ventanas; la MU filtra lo que pasa de ~2 kHz
(normal, no lo corrijas).

##### 3.7 Archivos de apoyo (solo lectura, dentro de `SimuPRYG_IELE\`)

| Ruta | Contenido |
|---|---|
| `Capturas_SV\resumen_capturas.csv` | por caso: ventanas, tramas perdidas, picos, relación medido/inyectado |
| `Capturas_SV\bitacora_casos.csv` | por captura: escalas usadas y estado |
| `Capturas_SV\<Evento>\*.pcapng` | SV crudos |
| `Dataset_ATP\<Evento>\<caso>.csv` | simulación a 10 µs (ATP) |
| `Dataset_ATP\<Evento>\typhoon\<caso>_typhoon.csv` | lo inyectado, 100 µs, columnas `Time,Va,Vb,Vc,Ia,Ib,Ic` |
| `Dataset_ATP\<Evento>\resumen.csv` | ángulo, instante del evento, picos primarios |
| `Dataset_IA\casos.csv` | parámetros de los perfiles IA |
| `Documentacion\revision_LoadTransfer.png`, `revision_Recierre.png`, `revision_CapBank.png`, `revision_IA.png` | inyectado vs. medido |
| `ESTADO_DEL_PROYECTO.md` | estado general |
| Modelos de ATP: `CapacitorBankConnectionEvent.acp`, `LoadTransferEvent.acp`, `PostFaultTransmissionLineReclosing.acp` | circuitos (los `.atp` y `.pl4` en `C:\ATP\work`) |

---

#### 4. Versión 1: qué se hizo y qué demostró

Código en `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\` (lo escribió otro agente con el encargo
`PROMPT_LSTM_SV.md`, en la misma carpeta):

| Archivo | Función |
|---|---|
| `config_sv.py` | rutas, hiperparámetros, semillas, factores CAL |
| `datos_sv.py` | carga, calibración, grupos (`grupo()`), particiones, normalizador (z-score o por ventana), diezmado, `desplazar()` (circular), `ocluir()`, clase `Regimen` sintética |
| `modelo_sv.py` | Tabla V y variantes (`conv_lstm`, `bilstm` sin correr) |
| `train_sv.py`, `evaluar_sv.py`, `cv_sv.py` | entrenamiento, evaluación reproducible, validación cruzada agrupada |
| `controles_sv.py`, `figuras_sv.py`, `metricas_sv.py` | controles, figuras, métricas |
| `README.md`, `INFORME_SV.md` | comandos y resultados |
| `resultados\` | corridas de 5 clases (con `Regimen` sintética) |
| `resultados_4clases\` | corridas de 4 clases (la primera versión) |
| `code_SV_entrega.zip` | sobrante, se puede borrar |

Informe visual con todas las gráficas de la v1 (privado del usuario):
**https://claude.ai/artifact/GD7wdB5UoPedgavG2d1tbu**

Arquitectura: Tabla V del paper sin cambios: `LSTM(64, tanh, return_sequences) → Dropout(0,2) →
LSTM(32, tanh) → Dropout(0,2) → Dense(32, ReLU) → Dense(n_clases, softmax)`. Adam 1e-3, batch 32,
hasta 100 épocas, early stopping paciencia 10 sobre `val_loss` (`min_delta` 1e-4). 600 Hz (238 pasos).

Resultados clave de la v1:

| Experimento | Accuracy |
|---|---|
| 4 clases, línea base, prueba y CV 5×3 | 1,000 |
| Prueba con desplazamiento circular aleatorio | 0,547 (pierde LoadTransfer 0,24 y Recierre 0,07) |
| **Entrenada solo con los 37 ms previos a cualquier evento** | **1,000** |
| 5 clases (Regimen sintética), z-score | 0,979; CV 0,917 ± 0,030 |
| 5 clases, normalización por ventana, entrenada con desplazamiento | 1,000 |

##### Por qué la v1 no es suficiente

1. **Punto de operación por circuito.** Corriente previa: CapBank 0 A, LoadTransfer 138 A,
   Recierre 704 A, IA 83–280 A rms; tensión de barra y factor de potencia también distintos. La red
   identifica el circuito sin mirar el evento (control "solo régimen previo" = 100 %). El paper
   tiene el mismo problema y no lo controló.
2. **Instante fijo por clase.** La red base clasifica por *cuándo* ocurre algo.
3. **`Regimen` sintética.** Dos ciclos repetidos: perfectamente periódica, sin ruido real de la MU
   y solo con el régimen *previo*. La red puede aprender "periódico = sin evento", y en vivo eso no
   se cumple. Tampoco representaba el régimen *posterior* (banco ya conectado, carga ya
   transferida), por eso al borrar el evento CapBank y LoadTransfer conservaban su clase.
4. **Desplazamiento circular** (`np.roll`): pega el final con el principio y crea un salto falso.
5. **Una sola semilla** en casi todos los controles.

##### Qué cambia ahora

- `Regimen` es **real** (pasó por Typhoon, CMS y MU) y cubre **los mismos 9 puntos de operación
  que los eventos, antes y después**. Para separar "evento" de "sin evento" la red ya no puede
  usar el nivel de corriente, la tensión ni el factor de potencia: tiene que mirar el transitorio.
- Lo que sigue sin resolverse con los datos: entre los 4 eventos, cada uno conserva su circuito.
  Por eso pedimos además entradas que eliminen el régimen (sección 5.3).

---

#### 5. Qué tienes que hacer

##### 5.1 Preparación

1. Mueve `resultados\`, `resultados_4clases\` e `INFORME_SV.md` a `code_SV\v1\` (sin borrar nada).
2. Completa el dataset (sección 3.5) y verifica: `python datos_sv.py --resumen` con forma de X,
   conteo por clase, grupos por clase, particiones y ausencia de fugas.
3. Elimina de `datos_sv.py` la construcción sintética de `Regimen` (o déjala detrás de una opción
   `--regimen-sintetico` para comparar) y usa la clase real del `.npz`.

##### 5.2 Partición (sin cambios de fondo, más una regla)

Grupos: `caso` como mínimo; eventos de ATP por `angulo % 180`; `IA` por perfil (`caso[:7]`);
**`Regimen` por punto de operación** (`caso.split('_')[1]`). Partición fija agrupada y
estratificada 70/15/15 y `StratifiedGroupKFold` de 5 pliegues × 3 semillas. `assert` de no-fuga y
CSV con los casos de cada partición.

Además, **partición por punto de operación** (la prueba más exigente): deja fuera de entrenamiento
un punto de operación de `Regimen` completo (p. ej. `LTpost`) y comprueba que la red lo sigue
llamando `Regimen` y no `LoadTransfer`. Repite con cada uno de los 9 (leave-one-regime-out).

##### 5.3 Entradas

Compara, con la misma partición:

1. **Cruda** (z-score por canal, como la v1).
2. **Normalizada por ventana** (como `aug_ventana` de la v1).
3. **Componentes superpuestas (nueva, la más importante):** a cada ventana réstale la continuación
   periódica de su propio régimen inicial (el ciclo de 16,67 ms tras descartar las primeras 16
   muestras, repetido en fase; o ajuste por mínimos cuadrados de fundamental + armónicos sobre los
   primeros 2 ciclos). Lo que queda es solo lo que cambió. Normaliza esa diferencia por la
   amplitud del régimen previo (tensión por 187,8 kV; corriente por su RMS previo, con piso para
   CapBank, cuya corriente previa es 0). `Regimen` debe quedar casi en cero.
4. Cruda + superpuestas como 12 canales.

##### 5.4 Posición del evento

Sustituye el desplazamiento circular por **recortes**: subventanas de longitud fija (p. ej. 0,25 s)
tomadas en posición aleatoria **que contengan el evento** (para `Regimen`, en cualquier posición).
Entrena siempre con recortes aleatorios y evalúa en recortes con posiciones distintas. Mantén la
comparación con la ventana completa.

##### 5.5 Modelo

Línea base = Tabla V con 5 salidas. Las variantes (Conv1D + LSTM, BiLSTM) solo como experimentos
adicionales con la misma partición. Pesos por clase si hay desbalance.

---

#### 6. Controles obligatorios (con 3 semillas cada uno)

| Id | Control | Resultado que demuestra reconocimiento del evento |
|---|---|---|
| C1 | Solo régimen previo (primeros 37 ms) | Con entradas superpuestas: ≈ azar entre eventos; `Regimen` no debe confundirse por nivel |
| C2 | Oclusión: sustituir el evento por la continuación del régimen previo | La predicción pasa a `Regimen` en las 4 clases de evento |
| C3 | Recortes en posiciones distintas a las de entrenamiento | Accuracy estable |
| C4 | Leave-one-regime-out (5.2) | El punto de operación excluido sigue siendo `Regimen` |
| C5 | **Piso de ruido por escala** | Mide la desviación estándar del ruido en tramos de régimen por clase (en A primarios). Si difiere, entrena y evalúa además con ruido gaussiano añadido que iguale el piso de todas las clases, y reporta la diferencia |
| C6 | Ablación de canales: solo I, solo V, ambos | Informativo |
| C7 | Probabilidades por ventana | La salida cambia con la entrada; reportar confianza mínima por clase |

La corrida recomendada para la tesis será la que pase C1–C5. Si ninguna los pasa, dilo con claridad
y explica qué datos harían falta (variar el punto de operación dentro de cada evento en ATP).

---

#### 7. Entregables

```
code_SV\
  v1\                        resultados e informe de la versión anterior (movidos, no borrados)
  config_sv.py, datos_sv.py, modelo_sv.py, train_sv.py, evaluar_sv.py, cv_sv.py,
  controles_sv.py, figuras_sv.py, metricas_sv.py      (actualizados)
  resultados\<run_id>\       modelo .keras, normalizador, config, particiones, métricas,
                             probabilidades, curvas, matriz de confusión
  README.md                  comandos en orden para reproducir todo desde cero
  INFORME_SV_v2.md           resultados, tabla v1 vs v2, controles, decisiones y limitaciones
```

El informe debe tener: matrices de confusión (5 clases), curvas, tabla de todos los controles con
media ± desviación, la tabla comparativa con el paper y con la v1, y una sección "qué demuestra y
qué no". Al final, publica un informe visual con las gráficas (como el artefacto de la v1) y deja
las figuras en PNG dentro de `resultados\figuras_resumen\` para la tesis.

---

#### 8. Lo que viene después (no lo hagas ahora; diseña pensando en ello)

El siguiente paso de la tesis es un **clasificador en vivo**: el PC recibe los SV de la MU por
"Ethernet 4", la LSTM clasifica con ventana deslizante cada ~50 ms y publica un mensaje GOOSE con
la clase y la confianza; el SEL-3555 RTAC lo recibe, lo registra con hora PTP y lo muestra en su
HMI local junto al TRIP del SEL-411L. Por eso el modelo final debe: tener clase `Regimen`,
funcionar con el evento en cualquier posición, no depender del nivel de corriente, y tardar pocos
milisegundos por inferencia en CPU (mídelo y repórtalo).

---

#### 9. Limitaciones conocidas (incluir en el informe)

- Cada evento tiene un solo circuito y un solo punto de operación previo (solo varía el ángulo, y
  en IA 18 perfiles). `Regimen` mitiga esto para "evento vs. sin evento", no entre eventos.
- Modelos de ATP heredados del paper: fuentes ideales y cargas R–L estáticas en la transferencia
  de carga (la tensión casi no cambia; el evento está en la corriente).
- Recierre solo tripolar. Una MU, un punto de medida por evento.
- Escalas distintas por evento (piso de ruido, control C5).
- La MU filtra por encima de ~2 kHz.

## F.3 Encargo del clasificador en vivo

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\PROMPT_CLASIFICADOR_VIVO.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\PROMPT_CLASIFICADOR_VIVO.md`) · modificado el 2026-11-13 · **Histórico**  
> **Nota:** Ya ejecutado: su resultado es la Parte E.

### Prompt: clasificador LSTM en vivo (SV → LSTM → Modbus → RTAC)

Eres un ingeniero de software y de sistemas de potencia. Trabajas en el PC Windows de Jaime, estudiante de Ingeniería Eléctrica y Electrónica en Uniandes, para su proyecto de grado. Tu tarea es **escribir y probar el código que falta en el PC**. Debe recibir los Sampled Values (SV) de la merging unit en vivo, clasificarlos con la LSTM ya entrenada y publicar el resultado al RTAC por Modbus TCP, usando el servidor que ya existe.

Responde y documenta en español. Explica con pasos concretos y breves: Jaime está aprendiendo.

---

#### 0. Documento de referencia (léelo primero)

El estado completo del clasificador está en este documento, con gráficas y tablas:

**https://claude.ai/artifact/4eMbDrCH3f64G4xPFJoDQ1**
("Clasificador LSTM de Sampled Values: qué se hizo y cómo funciona")

- Si tienes las herramientas de Claude Docs, léelo con ellas. Es un Doc y no se puede leer con web fetch.
- Su última sección, **"Enlace en vivo con el RTAC"**, describe lo que falta y la lista de verificación para el día del RTAC.
- El informe visual de la v1 está en https://claude.ai/artifact/GD7wdB5UoPedgavG2d1tbu.
- Si no puedes abrir los enlaces, todo lo esencial está copiado abajo.

---

#### 1. Arquitectura acordada (no la cambies)

```
ATPDraw → Typhoon HIL → amplificador Omicron CMS 356 → MU320E → switch GE Reason S20
   → PC Windows, tarjeta "Ethernet 4" (SV IEC 61850-9-2LE, 4800 Hz, 80 muestras/ciclo)
   → [LO QUE CONSTRUYES] receptor SV → búfer → preprocesado → LSTM
   → servidor Modbus TCP (Python, ya existe; el PC es el SERVIDOR)
   → RTAC SEL-3555 (CLIENTE Modbus) → visualización y registro
```

- **La LSTM corre en el PC, nunca en el RTAC.** Esa opción se descartó.
- **Por ahora se usa Modbus TCP en lugar de GOOSE**, porque acSELerator Architect (SEL-5032) no está instalado. No intentes GOOSE ni pidas instalar Architect. Esta prueba **no** valida GOOSE ni sus tiempos.
- Más adelante se integrará el TRIP del SEL-411L y la HMI/registro del RTAC. **No lo hagas ahora.**

---

#### 2. Rutas en el PC

| Ruta | Qué hay | Permiso |
|---|---|---|
| `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\` | Clasificador entrenado: `config_sv.py`, `datos_sv.py`, `modelo_sv.py`, `train_sv.py`, `evaluar_sv.py`, `controles_sv.py`, `README.md`, `INFORME_SV.md`, `PROMPT_LSTM_SV_v2.md`, `requirements.txt` | **Solo lectura.** Importa sus funciones; no las edites |
| `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\resultados\aug_ventana_e100\` | Modelo recomendado: `modelo.keras`, `normalizacion.json`, `config.json`, `metricas.json`, `probabilidades_prueba.csv`, `particiones.csv` | Solo lectura |
| `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\pipeline_hil.py` | Pipeline del banco HIL. La etapa `procesar` decodifica los `.pcapng` de SV | **Solo lectura. No lo edites.** Reutiliza o copia su decodificación |
| `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\Capturas_SV\` | `dataset_total.npz`, `<Evento>\*.pcapng` (SV crudos), `resumen_capturas.csv`, `bitacora_casos.csv` | Solo lectura |
| `C:\Users\jaime\Desktop\Universidad\ProyectosDeGrado\SimuPRYG_IELE\ESTADO_DEL_PROYECTO.md` | Estado general del banco | Solo lectura |
| `C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\7_Modbus_RTAC\` | `servidor_modbus_ia.py`, `cliente_prueba_rtac.py`, `prueba_automatica.py`, `LEEME_MODBUS.md` | Puedes **importar** el servidor. Si necesitas cambiarlo, explica por qué y mantén las 16 pruebas pasando |
| `C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\4_Procesar_SV\` | `sv_pcap_a_csv.py`, `cortar_ventanas.py` (versión anterior del procesado) | Solo lectura, como referencia |
| `C:\Users\jaime\Documents\AcSELerator RTAC\` y el proyecto `LSTM_RTAC_Prueba` | Proyecto del RTAC | **No lo toques.** Si hace falta un cambio, escríbelo como instrucción para Jaime |
| **`C:\Users\jaime\Desktop\TESIS_IELE\code_vivo\`** (nueva) | **Aquí va todo lo que escribas** | Lectura y escritura |

Entorno:
- Python 3.13 y TensorFlow/Keras 2.21 (ver `code_SV\requirements.txt`: numpy 2.4.4, scipy ≥ 1.15).
- El servidor Modbus solo usa la biblioteca estándar.
- Wireshark/dumpcap ya se usa para capturar (está en `pipeline_hil.py`), así que Npcap debería estar instalado. Compruébalo.
- No borres datos ni resultados. No reentrenes el modelo salvo que Jaime lo pida.

---

#### 3. Qué existe y cómo funciona

##### 3.1 Modelo entrenado (code_SV)

- **Clases** (`config_sv.CLASE_A_IDX`): `0 CapBank`, `1 LoadTransfer`, `2 Recierre`, `3 IA`, `4 Regimen` (régimen permanente, sin evento).
- **Modelo recomendado: `aug_ventana_e100`**. Es la Tabla V del paper: LSTM 64 → Dropout 0,2 → LSTM 32 → Dropout 0,2 → Densa 32 ReLU → Densa 5 softmax, con 31 813 parámetros. Se entrenó con normalización `ventana`, desplazamiento aleatorio circular (`tf.roll`) y 100 épocas. Accuracy 1,000 en prueba y 1,000 con la ventana desplazada al azar.
- **Controles de la v1** (ver documento):
  - La línea base `base_fs600` (z-score) usa atajos: acierta viendo solo los 37 ms previos al evento y cae a 0,547 con la ventana desplazada.
  - La recomendada decide con el evento: CapBank 1–18 ms después del cierre, Recierre unos 55 ms después de la falla, LoadTransfer 60–80 ms tras el cierre, IA a los 103 ms.
- **Limitaciones que debes tener presentes:**
  - La clase Regimen del modelo es **sintética**: repite 2 ciclos del régimen previo y nunca pasó por la MU.
  - La Regimen real se capturó, pero la corriente de la fase B llegó en 0 A. Hay que recapturarla; no la uses.
  - El modelo nunca se probó con **ventanas deslizantes** sobre una señal continua ni con períodos largos sin evento.
  - Cada clase viene de un solo circuito y un solo punto de operación.
  - Puede existir una v2 (otro chat trabaja con `PROMPT_LSTM_SV_v2.md`). **La ruta del modelo debe ser configurable**, con `aug_ventana_e100` por defecto.

##### 3.2 Preprocesado exacto del entrenamiento (debes reproducirlo bit a bit)

De `config_sv.py` y `datos_sv.py`:

1. **Ventana:** el dataset tiene `X` de forma (N, 1920, 6) a 4800 Hz.
   - Canales en orden **IA, IB, IC, VA, VB, VC**, corrientes primero.
   - `preparar()` descarta las primeras `DESCARTE_INICIAL = 16` muestras (artefacto del bucle de la Typhoon) y quedan **1904 muestras = 0,397 s**.
   - En vivo no hay ese artefacto: toma las **últimas 1904 muestras** del búfer.
2. **Calibración:** el `.npz` viene **sin** corregir la relación de la MU (`CAL_MU_V, CAL_MU_I = 1.0, 1.0` en `pipeline_hil.py`).
   - `I_real = X[...,0:3] / 0.300` y `V_real = X[...,3:6] / 3.372`.
   - Detección: una tensión de régimen de unos 631 kV pico indica que no está calibrado; unos 187,8 kV pico, que sí.
   - Revisa en `train_sv.py`/`datos_sv.cargar` en qué punto exacto se calibra y aplica lo mismo en vivo, partiendo de las **mismas unidades que entrega la etapa `procesar`**.
3. **Diezmado:** `scipy.signal.decimate(X.astype(float64), 8, ftype="fir", axis=1, zero_phase=True)`. Pasa de 4800 a 600 Hz y deja **238 pasos**. Usa `datos_sv.preparar(X, fs=600)` directamente sobre un lote de forma (1, 1904+16, 6), o replica la llamada exacta. Verifica que el resultado sea idéntico.
4. **Normalización `ventana`** (`Normalizador.leer(normalizacion.json)` con `modo = "ventana"`):
   - Tensiones / `V_NOMINAL_PICO` = 187 794,2 V.
   - Corrientes / RMS común de las tres corrientes **de esa misma ventana** (mínimo 1e-6).
5. **Entrada al modelo:** forma (1, 238, 6) float32 → softmax de 5 probabilidades.

Si algo de esto no coincide con lo que leas en el código, **el código manda**. Avísalo.

##### 3.3 Cómo se decodifican hoy los SV

- `pipeline_hil.py hil` graba con `dumpcap` todo lo que llega por "Ethernet 4" a `.pcapng`.
- `pipeline_hil.py procesar` decodifica las tramas 9-2LE (Ethertype 0x88BA), arma IA…VC, **deshace la escala analógica de la HIL** (no aplica en vivo: en vivo las señales son las reales del sistema) y busca las repeticiones del bucle por correlación.
- Lee esa función y separa lo que es **decodificación SV** (reutilizable en vivo) de lo que es **propio del bucle de la HIL** (escala por caso, correlación con lo inyectado).
- Ojo: en el banco, la Typhoon inyecta los casos con una escala por caso (`bitacora_casos.csv`) que `procesar` compensa. **Determina qué escala tendrán los SV en vivo** cuando la Typhoon reproduzca un caso y cómo llevarlos a las mismas unidades del dataset. Si no se puede determinar con los archivos, dilo y propón cómo medirlo.
- La MU filtra por encima de ~2 kHz; es normal.

##### 3.4 Servidor Modbus y RTAC (ya hechos)

Servidor `servidor_modbus_ia.py`: usa solo la biblioteca estándar, implementa únicamente FC03 y pasa 16 pruebas automáticas. También se verificó con pymodbus 3.16. API:

```python
import sys; sys.path.insert(0, r"C:\Users\jaime\Desktop\Proyecto_Grado_HIL_SV\7_Modbus_RTAC")
from servidor_modbus_ia import ServidorModbusIA
srv = ServidorModbusIA(host="0.0.0.0", puerto=502, unit_id=1)
srv.iniciar()
srv.mapa.fijar_estado(modelo_cargado=True, sv_recibiendo=True)
srv.mapa.latido()                       # en CADA iteración del lazo de inferencia, no desde otro hilo
srv.mapa.publicar(clase, confianza_pct) # clase -1..4, confianza en % (0..100)
srv.detener()
```

**Mapa de registros v1** (holding registers de 16 bits; el RTAC usa dirección 0-based y 40001 = dirección 0):

| Dir. | 4xxxx | Tag RTAC | Contenido |
|---|---|---|---|
| 0 | 40001 | `PC_IA_MODBUS.IA_SeqIni` | secuencia: +1 por cada resultado publicado |
| 1 | 40002 | `IA_Clase` | int16, −1 = sin resultado |
| 2 | 40003 | `IA_ConfX100` | confianza % × 100 (0–10000) |
| 3 | 40004 | `IA_Heartbeat` | latido del lazo de inferencia |
| 4 | 40005 | `IA_Estado` | bit0 = modelo cargado, bit1 = SV recibiéndose |
| 5 | 40006 | `IA_SeqFin` | copia de SeqIni para detectar lecturas mezcladas |

Proyecto RTAC `LSTM_RTAC_Prueba` (acSELerator RTAC SEL-5033, plataforma SEL-3555/3560, firmware de proyecto R157). Está **solo offline**; no se ha enviado a ningún equipo.
- **Dispositivo `PC_IA_MODBUS`:** cliente Ethernet. Server IP 192.168.0.4 (sin confirmar), puerto 502, Unit ID 1, Poll Timeout 2000 ms, 1 reintento.
- **Registros y poll:** 6 holding registers INC con variación "16 bit signed MSB". Un poll FC03 desde la dirección 0, cantidad 6, **cada 500 ms**.
- **Programa `PRG_IA`** (ST, tarea principal de 100 ms):
  - Lee `PC_IA_MODBUS.IA_*.status.stVal` y acepta una lectura solo si SeqIni = SeqFin.
  - Declara `HeartbeatVivo` si el latido cambió en menos de 3 s (`T_HEARTBEAT_MAX`).
  - `Rx_Vigente = HeartbeatVivo AND bit0 AND bit1`.
  - Valida `0 ≤ clase ≤ CLASE_MAX` y la confianza 0–100, y copia a `HMI_IA.Clase`, `HMI_IA.Confianza` y `HMI_IA.ResultadoValido`.
  - `CLASE_MAX` está en 99 y debe pasar a **4**. Esto lo hace Jaime en acSELerator; tú solo recuérdalo.

##### 3.5 Consecuencias para tu diseño

- **El RTAC solo ve un resultado cada 500 ms.** Si una clase de evento dura menos que eso en tus inferencias, el RTAC no la verá. Diseña una **retención**: una clase de evento (0–3) se mantiene publicada un tiempo mínimo configurable (por defecto ≥ 1 s, es decir ≥ 2 polls) antes de volver a Regimen. Documenta la regla y su efecto.
- **El latido es la prueba de vida.** Debe incrementarse solo cuando el lazo de inferencia completa una iteración. Si el receptor de SV se cae, deja de llegar señal o el modelo falla, el latido se detiene o el bit1 se pone en 0.
- **Bit1 (SV recibiéndose)** debe reflejar tramas recientes y continuas: por ejemplo, la última trama hace menos de X ms y sin huecos de `smpCnt` en la ventana usada. Define y documenta X.
- **No clasifiques con ventanas incompletas o con huecos.** En ese caso publica −1 o no publiques; nunca rellenes en silencio.

---

#### 4. Qué debes construir (en `code_vivo\`)

1. **`config_vivo.py`**: todas las rutas, la interfaz ("Ethernet 4"), los parámetros (paso entre inferencias, retención, umbral de bit1, ruta del modelo, puerto y Unit ID del Modbus) y los argumentos de línea de comandos.
2. **Receptor SV** (`receptor_sv.py`):
   - Decodifica 9-2LE: Ethertype 0x88BA, APPID/svID para filtrar el stream de la MU, `smpCnt`, 4 corrientes + 4 tensiones con calidad.
   - Debe entregar muestras en el orden y las unidades del dataset.
   - **Mide si la opción elegida sostiene el ritmo real sin perder tramas.** Como opciones, sin preferencia impuesta: `dumpcap -i "Ethernet 4" -f "ether proto 0x88ba" -w -` en una tubería con un lector pcapng incremental; captura directa con Npcap (pcap/pcapy-ng/scapy); u otra.
   - Detecta huecos por `smpCnt` (0–4799) y cuéntalos.
   - Tres fuentes con la misma interfaz:
     - **vivo:** interfaz de red.
     - **reproducción:** lee un `.pcapng` de `Capturas_SV\<Evento>\` al ritmo real o acelerado.
     - **dataset:** concatena ventanas de `dataset_total.npz` para pruebas sin red.
3. **Búfer y ventana deslizante** (`ventana.py`): búfer circular de al menos 1904 muestras. Cada `paso` (por defecto 50 ms, configurable) extrae las últimas 1904.
4. **Preprocesado + modelo** (`inferencia.py`):
   - Reutiliza `datos_sv.preparar`, `Normalizador` y la carga del modelo de `code_SV`, importándolos sin modificarlos.
   - Carga `modelo.keras` una vez.
   - Usa una llamada rápida (`model(x, training=False)` en lugar de `predict` si es más rápida). **Mide el tiempo por inferencia en este PC** (media y p95). No lo supongas.
5. **Lazo principal** (`clasificador_vivo.py`): fuente → búfer → inferencia → regla de retención → `latido()` / `publicar()` / `fijar_estado()`.
   - Registra cada inferencia en un CSV con hora del PC, `smpCnt`, las 5 probabilidades, la clase publicada y la latencia.
   - Debe tener una salida limpia con Ctrl+C.
   - Modos: `--fuente vivo|pcap|dataset`.
6. **Pruebas** (`pruebas_vivo.py` u otras):
   - **Equivalencia:** pasar ventanas de prueba del dataset por tu tubería debe dar las mismas probabilidades que `resultados\aug_ventana_e100\probabilidades_prueba.csv`, con una tolerancia numérica que declares.
   - **Reproducción:** con al menos un `.pcapng` por clase, la clase publicada coincide con la del caso. Informa en qué instante cambia respecto al evento.
   - **Ventana deslizante:** sobre una señal continua de reproducción, reporta la secuencia de clases, los falsos positivos durante el régimen y el retardo de detección por clase. **Es una medición, no un ajuste.** No reentrenes para "arreglarla" sin consultarlo.
   - **Vigencia** con el servidor real y `cliente_prueba_rtac.py`:
     - Matar el receptor o congelar la inferencia lleva a `ResultadoValido = False` en menos de 3 s.
     - Sin SV, bit1 = 0.
     - Las 16 pruebas de `prueba_automatica.py` siguen pasando.
7. **`LEEME_VIVO.md`**: cómo instalar y ejecutar cada modo, la tabla de parámetros, los resultados medidos (no prometidos) y qué falta probar con el RTAC físico.

---

#### 5. Reglas

- **Compilar o importar no es ejecutar.** Di exactamente qué ejecutaste, con qué datos y qué salió. Separa lo **probado** de lo **no probado**.
- No prometas latencias ni capacidades que no hayas medido.
- No inventes datos: IP del RTAC, mapa de clases distinto, escalas. Si falta algo, pregúntalo o déjalo como parámetro marcado **PENDIENTE**.
- No modifiques `code_SV`, `pipeline_hil.py`, los datos, los resultados ni el proyecto RTAC.
- Conserva el trabajo existente. Si un cambio al servidor Modbus es necesario, justifícalo y vuelve a correr sus pruebas.
- Antes de ejecutar algo que use la red o el hardware del laboratorio (captura en "Ethernet 4", Typhoon), pide confirmación a Jaime. La reproducción de `.pcapng` y las pruebas con el dataset no la necesitan.

---

#### 6. Decisiones que debes plantearle a Jaime (con tu recomendación)

1. **Paso entre inferencias:** el plan original decía unos 50 ms. Elige según el tiempo de inferencia medido.
2. **Retención mínima de una clase de evento** para que el RTAC la vea con su poll de 500 ms. ¿Conviene también bajar el poll a 250 ms?
3. **Política de publicación:** cada inferencia o solo los cambios. La secuencia sube con cada `publicar()`; el RTAC cuenta resultados nuevos con ella.
4. **Umbral de confianza** para publicar una clase de evento, o publicar siempre la máxima.
5. **Qué hacer con la clase Regimen sintética** mientras no exista la real.

---

#### 7. Entregable final

- El código en `code_vivo\`, con su `LEEME_VIVO.md` y sus pruebas.
- Un resumen corto con:
  - qué se construyó;
  - una tabla de lo probado con su resultado y una de lo no probado;
  - las mediciones: tramas perdidas, tiempo por inferencia, retardo de detección por clase y falsos positivos en régimen;
  - las decisiones pendientes;
  - los pasos para el día en que se conecte el RTAC (fases 0 a 6 del documento de referencia).

---

# Parte G. Anexo 2: versiones anteriores

## G.1 Estudio multi-IED preliminar: cómo correrlo

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\_version_preliminar\README.md` (ahora en `_md_antiguos\TESIS_IELE\code\multi_ied\_version_preliminar\README.md`) · modificado el 2026-10-02 · **Histórico**  
> **Nota:** Reemplazado por la versión final de la Parte A.

### Estudio multi-IED (preliminar)

Pregunta que responde esta carpeta. Si en lugar de los 4 IED de la Tabla II de
Pacheco et al. se usan otros IED de la subestación, ¿se obtiene información
importante para distinguir operación normal, perturbaciones y ataques?

Todo vive dentro de `multi_ied/`. No escribe en `processed_data/`, `results/`
ni `models/` del proyecto principal, así que la línea base queda intacta.
Reutiliza el decodificador GOOSE (`parse_goose.py`) y la configuración
(`config.py`) de la carpeta padre.

#### Cómo correrlo

Además de lo que ya pide `requirements.txt`, esta carpeta usa pandas.

```powershell
python -m pip install pandas
cd C:\Users\jaime\Desktop\TESIS_IELE\code
python multi_ied\correr_todo.py --dataset-root "C:\Users\jaime\Desktop\TESIS_IELE\IEC61850SecurityDataset-master\IEC61850SecurityDataset-master"
```

Para una prueba corta antes de la corrida larga agrega `--rapido` (3 épocas).
Los pasos que ya tienen resultados se saltan, así que se puede interrumpir y
volver a lanzar.

También se puede correr cada paso por separado.

| Paso | Script | Qué hace | Tiempo aprox. |
|---|---|---|---|
| 1 | `01_extraer_todos.py` | Extrae las trazas de los 18 IED en los 14 escenarios, incluidos DoS y el ataque compuesto | 1–2 min |
| 2 | `02_mapa_evidencia.py` | Determina qué IED registran cada evento, sin entrenar | segundos |
| 3 | `03_experimento.py` | Un experimento de clasificación con un conjunto de IED | 5–25 min |
| 4 | `04_ranking_ied.py` | Un clasificador por cada IED, para ver cuáles aportan | 40–60 min |
| 5 | `05_comparar.py` | Tabla y figura comparando los experimentos | segundos |

#### Metodología

##### 1. Extracción

Se decodifican las 14 capturas con el mismo código de la línea base, sin
filtrar IED. Resultado, 252 trazas (14 escenarios por 18 IED) en
`datos/trazas/`. Las variables por paquete son las mismas de Pacheco et al.
(I_L1, I_L2, I_L3, stNum y sqNum).

##### 2. Mapa de evidencia

Cada traza se compara con la operación normal del mismo IED
(`Normal/No_Variable_Loading`). Se buscan dos tipos de evidencia.

- Cambio en mensajes. Paquetes de más o de menos, cambios de stNum, cambios
  de stNum sin reinicio de sqNum y paquetes cuyo contenido no aparece en la
  referencia (solo si el cambio es localizado).
- Cambio en corrientes. Fracción de paquetes con corriente a más de 6
  desviaciones estándar de la referencia (mínimo 1 % de la traza).

Además se guardan los instantes en que aparece la evidencia. Salidas
`resultados/mapa_evidencia.png`, `mapa_evidencia.csv` y
`evidencia_eventos.json`.

##### 3. Representación y ventanas

Cada traza se pasa a una rejilla de 1 s (corrientes, stNum, sqNum y número de
paquetes por segundo). La rejilla permite alinear IED distintos en el tiempo y
evita que la inundación de DoS (unos 5000 paquetes extra en LIED10 y LIED12)
llene una ventana definida por número de paquetes. Ventanas de 60 s con paso
de 30 s.

##### 4. Conjuntos de IED

| Conjunto | IED |
|---|---|
| `tabla_ii_clase` | Exactamente la Tabla II de Pacheco et al. (Attack solo con LIED10 y LIED12) |
| `tabla_ii` | LIED10, LIED12, LIED21 y LIED22 en todas las clases |
| `todos` | Los 18 IED |
| `evidencia` | IED con evidencia en los escenarios de entrenamiento de cada pliegue |
| `LIED10,LIED11,...` | Lista propia |
| un solo IED | Lo usa `04_ranking_ied.py` |

El conjunto `evidencia` se calcula en cada pliegue solo con los escenarios de
entrenamiento, para no usar información del escenario de prueba.

##### 5. Modos

- `traza`. Cada par (escenario, IED) aporta ventanas independientes, como en
  la línea base.
- `fusion`. Una muestra es una ventana del escenario con los canales de todos
  los IED del conjunto concatenados. El modelo ve la subestación completa a la
  vez.

##### 6. Etiquetado

- `escenario`. Toda ventana toma la clase del escenario, como en Pacheco et al.
- `evento`. Una ventana toma la clase del escenario solo si contiene evidencia
  del evento en el IED observado (según el paso 2). Si no, se etiqueta Normal,
  porque su contenido es idéntico al de operación normal. Por ejemplo, en MS/AS1
  el ataque es un paquete cerca del segundo 11. Las ventanas posteriores de
  LIED10 son iguales a Normal y etiquetarlas como Attack enseña al modelo algo
  falso.

##### 7. Modelo y evaluación

- Arquitectura de la Tabla III de Pacheco et al. (LSTM 64, Dropout 0,3,
  LSTM 32, Dropout 0,3, Dense 32 ReLU, Dropout 0,2, Dense 3 softmax), Adam,
  entropía cruzada, 20 épocas, lotes de 32.
- Balanceo por pesos de clase y escalado z-score, ambos calculados solo con
  entrenamiento.
- Validación cruzada dejando un escenario fuera (14 pliegues). Ningún
  escenario aparece en entrenamiento y prueba a la vez.
- Métricas. Macro-F1 y recall por clase (la exactitud sola engaña porque la
  mayoría de ventanas son Normal), detección por escenario (si alguna ventana
  con el evento se clasifica bien) y fracción de falsas alarmas en los
  escenarios Normal.

#### Limitaciones conocidas

- Hay un solo escenario de cada tipo de evento, así que al dejar uno fuera el
  modelo debe reconocer un ataque o perturbación que nunca vio. Es una prueba
  exigente a propósito.
- Los umbrales del paso 2 (6 desviaciones, 1 %) son una primera elección y
  conviene revisar su sensibilidad.
- Resultados preliminares con una sola semilla. Para el documento final usar
  `--semillas 0 1 2 3 4`.
- La variable de tasa de paquetes es propia de esta extensión, no está en
  Pacheco et al. Se puede quitar con `--sin-tasa`.

## G.2 Estudio multi-IED: resultados preliminares (1 semilla)

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code\multi_ied\_version_preliminar\RESULTADOS_PRELIMINARES.md` (ahora en `_md_antiguos\TESIS_IELE\code\multi_ied\_version_preliminar\RESULTADOS_PRELIMINARES.md`) · modificado el 2026-10-02 · **Histórico**  
> **Nota:** Reemplazado por los resultados finales de 5 semillas.

### Resultados preliminares (una semilla, 20 épocas)

Validación dejando un escenario fuera, 14 escenarios (incluidos DoS y ataque
compuesto). Figuras en `resultados/`.

#### 1. Qué IED registran cada evento (`mapa_evidencia.png`)

- Los ataques dejan rastro en muy pocos IED. MS en LIED10 y LIED12, DM/AS1 en
  LIED10, DoS en LIED10 y LIED12, y DM/AS2, DM/AS3 y el ataque compuesto en
  **LIED11**, que no está en la Tabla II de Pacheco et al.
- Con los IED de la Tabla II, tres ataques (DM/AS2, DM/AS3 y compuesto) no
  quedan registrados en ningún IED usado para la clase Attack.
- Las perturbaciones se ven en casi toda la subestación. Protección de barra y
  falla de interruptor cambian stNum en BIED100, LIED10, LIED11, LIED12, LIED30
  y TIED13. Baja frecuencia cambia stNum solo en LIED32, LIED33, LIED42 y
  LIED43, y UFIED, ninguno de la Tabla II.

#### 2. Comparación de conjuntos de IED (`comparacion.png`)

| Experimento | Macro-F1 | Eventos detectados | Falsas alarmas en Normal |
|---|---|---|---|
| fusión, 18 IED, por evento | **0,77** | **12/12** | 0,38 |
| fusión, IED con evidencia, por evento | 0,69 | 11/12 | 0,38 |
| fusión, Tabla II, por evento | 0,62 | 8/12 | 0,46 |
| traza, Tabla II por clase, por escenario (protocolo de Pacheco) | 0,61 | 12/12 | 0,85 |
| traza, Tabla II, por evento | 0,55 | 9/12 | 0,58 |
| traza, 18 IED, por evento | 0,40 | 12/12 | 0,45 |

Lecturas principales.

- Usar más IED sí aporta, pero solo si el modelo los ve juntos (fusión). Con
  los 18 IED en fusión se detectan los 12 eventos, incluida la baja
  frecuencia, que con los 4 IED de la Tabla II no se detecta.
- Agregar IED como muestras independientes (modo traza) empeora el resultado,
  porque la mayoría de esas ventanas no contienen el evento.
- El protocolo de Pacheco aplicado por escenarios detecta todo, pero porque
  marca casi todo como evento. Su recall de Normal es 0,15 y sus falsas alarmas
  0,85.

#### 3. Cada IED por separado (`ranking_ied.png`)

- LIED10 (9/12), LIED12 (7/12) y LIED11 (5/12) son los únicos que detectan
  ataques. LIED11 es el tercero más útil y no está en la Tabla II.
- LIED31, LIED33, LIED42, LIED43 y UFIED solos no detectan ningún evento. Ven
  la baja frecuencia, pero ese evento solo existe en un escenario y al dejarlo
  fuera el modelo nunca lo vio en entrenamiento. Su valor aparece en fusión.

#### Pendiente

- Repetir con 5 semillas (`--semillas 0 1 2 3 4`).
- Bajar las falsas alarmas en Normal, que siguen altas en todos los
  experimentos.
- Revisar la sensibilidad a los umbrales del mapa de evidencia y al tamaño de
  ventana.

## G.3 code_SV de 4 clases: cómo correrlo

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\resultados_4clases\codigo\README.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\resultados_4clases\codigo\README.md`) · modificado el 2026-11-12 · **Histórico**  
> **Nota:** Versión anterior a añadir la clase Regimen.

### Clasificador LSTM de eventos a partir de Sampled Values (IEC 61850-9-2)

Réplica de la Sección III del paper de Pacheco Pérez, Tovar Lozada, Forero Rodríguez y
Ramos López (Uniandes) con los datos del banco HIL propio y una clase nueva (`IA`).
Resultados y discusión: [`INFORME_SV.md`](INFORME_SV.md).

Esta carpeta no importa nada de `..\code\` (clasificador GOOSE) ni escribe en la carpeta
del dataset. Lo reutilizado del GOOSE se copió y adaptó (`metricas_sv.py`).

#### Instalación

```
cd C:\Users\jaime\Desktop\TESIS_IELE\code_SV
pip install -r requirements.txt
```

Python 3.13 y TensorFlow/Keras 2.21, igual que el proyecto GOOSE. El dataset se lee de la
ruta fijada en `config_sv.py`. Para usar otra copia: `set SV_DATASET_NPZ=ruta\dataset_total.npz`
o la opción `--datos`.

#### Comandos en orden

```
:: 0. Comprobar datos, grupos, particiones y fugas (antes de entrenar)
python datos_sv.py --resumen
python figuras_sv.py --ejemplos

:: 1. Línea base: Tabla V, 6 canales, z-score, 600 Hz (238 pasos)
python train_sv.py --run-id base_fs600
python evaluar_sv.py --run-id base_fs600

:: 2. Longitud de la secuencia
python train_sv.py --run-id base_fs1200 --fs 1200
python train_sv.py --run-id base_fs4800 --fs 4800
python controles_sv.py comparar --run-ids base_fs600 base_fs1200 base_fs4800 --salida longitud.csv

:: 3. Ablación de canales
python train_sv.py --run-id abl_corrientes --canales corrientes
python train_sv.py --run-id abl_tensiones --canales tensiones
python controles_sv.py comparar --run-ids base_fs600 abl_corrientes abl_tensiones --salida ablacion_canales.csv

:: 4. Controles contra atajos (sección 6 del encargo)
python train_sv.py --run-id norm_ventana --norm ventana
python train_sv.py --run-id aug_fs600 --augment
python train_sv.py --run-id aug_ventana --augment --norm ventana
python controles_sv.py desplazamiento --run-id base_fs600
python controles_sv.py desplazamiento --run-id aug_fs600
python controles_sv.py desplazamiento --run-id aug_ventana
python controles_sv.py oclusion --run-id base_fs600
python controles_sv.py oclusion --run-id norm_ventana
python controles_sv.py oclusion --run-id aug_fs600
python controles_sv.py oclusion --run-id aug_ventana
python train_sv.py --run-id aug_fs600_p25 --augment --paciencia 25
python controles_sv.py desplazamiento --run-id aug_fs600_p25
python controles_sv.py oclusion --run-id aug_fs600_p25
python controles_sv.py comparar --run-ids base_fs600 norm_ventana aug_fs600 aug_fs600_p25 aug_ventana --salida controles.csv
python train_sv.py --run-id previo_zscore --recorte previo
python train_sv.py --run-id previo_ventana --recorte previo --norm ventana
python controles_sv.py comparar --run-ids previo_zscore previo_ventana --salida regimen_previo.csv

:: 5. Variante de modelo (experimento adicional, misma partición)
python train_sv.py --run-id conv_lstm_fs600 --modelo conv_lstm
python controles_sv.py comparar --run-ids base_fs600 conv_lstm_fs600 --salida variantes.csv

:: 6. Validación cruzada agrupada: 5 pliegues × 3 semillas (42, 7, 2026)
python cv_sv.py --run-id cv_fs600
```

Cada corrida se reproduce con un comando: `python evaluar_sv.py --run-id <run_id>` vuelve a
calcular las métricas de prueba con el modelo guardado y avisa si no coinciden.

#### Archivos

| Archivo | Contenido |
|---|---|
| `config_sv.py` | rutas, factores de calibración, clases, tramo del evento, hiperparámetros, semillas |
| `datos_sv.py` | carga del `.npz`, calibración, `grupo()`, particiones, diezmado, normalización, desplazamiento y oclusión |
| `modelo_sv.py` | Tabla V (`tabla_v`) y variantes (`conv_lstm`, `bilstm`) |
| `metricas_sv.py` | métricas, matriz de confusión, CSV de probabilidades y de errores |
| `train_sv.py` | entrena una corrida (`--run-id --fs --canales --semilla --augment --norm --modelo`) |
| `evaluar_sv.py` | reproduce la evaluación de un `--run-id` |
| `cv_sv.py` | validación cruzada agrupada con varias semillas |
| `controles_sv.py` | desplazamiento, oclusión y tablas comparativas |
| `figuras_sv.py` | curvas, matriz de confusión, ejemplos por clase |
| `resultados\<run_id>\` | `modelo.keras`, `normalizacion.json`, `config.json`, `particiones.csv`, `historial.json`, `metricas.json`, `probabilidades_prueba.csv`, `errores_prueba.csv`, `curvas.png`, `matriz_confusion.png` y los `control_*.json` |

#### Notas

- Las semillas se fijan en Python, NumPy y TensorFlow y se activa el modo determinista de
  TensorFlow. En la misma máquina, un comando da siempre el mismo resultado. Entre máquinas
  o sistemas operativos distintos, las cifras pueden cambiar en los últimos decimales.
- Los resultados de `resultados\` se generaron en Linux con las mismas versiones de Python y
  TensorFlow. `evaluar_sv.py` permite comprobarlos en Windows sin reentrenar.
- Las primeras 16 muestras de cada ventana se descartan (salto del reinicio del registro de
  la Typhoon), así que la ventana útil tiene 1904 muestras.

## G.4 Informe del clasificador de SV de 4 clases

> **Origen:** `C:\Users\jaime\Desktop\TESIS_IELE\code_SV\resultados_4clases\codigo\INFORME_SV.md` (ahora en `_md_antiguos\TESIS_IELE\code_SV\resultados_4clases\codigo\INFORME_SV.md`) · modificado el 2026-11-12 · **Histórico**  
> **Nota:** Versión anterior a añadir la clase Regimen. Sus controles (atajos) se resumen en el informe vigente.

### Informe: clasificador LSTM de eventos con Sampled Values (IEC 61850-9-2)

Réplica de la Sección III del paper de Pacheco Pérez, Tovar Lozada, Forero Rodríguez y Ramos
López (Uniandes) con los datos del banco HIL propio, más la clase nueva `IA`.
Todas las cifras salen de `resultados\` y se reproducen con los comandos del `README.md`.

#### 1. Resumen

- La red de la Tabla V clasifica las cuatro clases con **100 % de accuracy** en la partición de
  prueba (294 ventanas, 42 casos que nunca vio) y en **los 15 pliegues** de la validación
  cruzada agrupada (1,0000 ± 0,0000).
- Ese 100 % **no demuestra que la red reconozca el evento**. Una red entrenada solo con los
  37 ms anteriores a cualquier evento también acierta el 100 %. Cada clase viene de un circuito
  y un punto de operación distintos, y eso basta para separarlas.
- La red base depende del instante del evento: si la ventana se desplaza al azar, el accuracy
  cae a 0,55. Entrenar con desplazamiento lo corrige (0,98 con normalización por ventana).
- Sin el atajo del instante, el par difícil es `LoadTransfer` frente a `IA`: ambos son una
  subida de corriente de amplitud parecida.

#### 2. Datos y partición

| | Ventanas | Casos | Grupos |
|---|---|---|---|
| CapBank | 509 | 72 | 36 |
| LoadTransfer | 504 | 72 | 36 |
| Recierre | 504 | 72 | 36 |
| IA | 504 | 72 | 18 |
| Total | 2021 | 288 | 126 |

`X` tiene forma (2021, 1920, 6). El `.npz` venía sin calibrar (tensión de régimen ≈ 631 kV
pico); el código lo detecta y aplica I/0,300 y V/3,372, con lo que la tensión de régimen queda
en 187,2 kV pico (nominal 187,8 kV).

Los grupos siguen la regla del encargo: `angulo % 180` en los eventos de ATP y el perfil
`E01…E18` en `IA`. Ningún grupo se reparte.

| Partición fija (semilla 42) | Ventanas | % | Casos | Grupos |
|---|---|---|---|---|
| Entrenamiento | 1433 | 70,9 | 204 | 90 |
| Validación | 294 | 14,5 | 42 | 18 |
| Prueba | 294 | 14,5 | 42 | 18 |

Un `assert` comprueba en cada corrida que ningún grupo ni caso aparece en dos particiones, y la
lista de casos queda en `resultados\<run_id>\particiones.csv`. Se usaron las 2021 ventanas,
incluidas las 12 de `CapBank_ang300`; `--balanceado` deja solo `repeticion < 7`.

#### 3. Decisiones propias (el paper no las especifica)

| Decisión | Valor | Motivo |
|---|---|---|
| Optimizador | Adam, lr 1e-3 | indicado en el encargo |
| Pérdida | `sparse_categorical_crossentropy` | equivalente a la categórica con etiquetas enteras |
| Batch y épocas | 32, hasta 100 | indicado en el encargo |
| Early stopping | paciencia 10 sobre `val_loss`, restaura los mejores pesos, `min_delta` 1e-4 | sin `min_delta` la pérdida sigue bajando en la cuarta cifra decimal y se agotan las 100 épocas |
| Descarte inicial | 16 muestras (3,3 ms) | salto del reinicio del registro de la Typhoon; quedan 1904 muestras |
| Frecuencia de trabajo | 600 Hz (238 pasos) | sección 5 |
| Normalización | z-score por canal, ajustado solo con entrenamiento | sección 7 |
| Desplazamiento | circular y aleatorio, igual en los 6 canales | sección 7 |

La arquitectura es la de la Tabla V sin cambios: LSTM(64) → Dropout(0,2) → LSTM(32) →
Dropout(0,2) → Dense(32, ReLU) → Dense(4, softmax); 31 780 parámetros con 6 canales.

#### 4. Resultado de la línea base (`base_fs600`)

Partición de prueba, 294 ventanas:

| Real \ Predicha | CapBank | LoadTransfer | Recierre | IA |
|---|---|---|---|---|
| CapBank | 70 | 0 | 0 | 0 |
| LoadTransfer | 0 | 70 | 0 | 0 |
| Recierre | 0 | 0 | 70 | 0 |
| IA | 0 | 0 | 0 | 84 |

Accuracy 1,000; precisión, recall y F1 de cada clase 1,000; F1 macro 1,000. Sin errores, así que
`errores_prueba.csv` queda vacío. Curvas en `resultados\base_fs600\curvas.png` y matriz en
`matriz_confusion.png`.

Revisión de las probabilidades (`probabilidades_prueba.csv`): 132 vectores de salida distintos
en 294 ventanas y confianza mínima 0,9994. La salida cambia con la entrada; no se repite el
fallo del GOOSE (vectores idénticos). `evaluar_sv.py --run-id base_fs600` reproduce la misma
matriz a partir del modelo guardado.

##### Validación cruzada (`cv_fs600`)

`StratifiedGroupKFold` de 5 pliegues con semillas 42, 7 y 2026 (15 corridas; en cada una se
separa además una validación agrupada para el early stopping):

| Métrica | Media ± desviación | Mínimo | Máximo |
|---|---|---|---|
| Accuracy de prueba | 1,0000 ± 0,0000 | 1,0000 | 1,0000 |
| F1 macro | 1,0000 ± 0,0000 | 1,0000 | 1,0000 |
| Accuracy con la prueba desplazada | 0,5251 ± 0,0312 | 0,4828 | 0,5843 |

Las 6063 clasificaciones acumuladas (cada ventana tres veces) son correctas.

#### 5. Longitud de la secuencia

| Corrida | fs | Pasos | Accuracy val. | Accuracy prueba | Épocas | s/época | Entrenamiento |
|---|---|---|---|---|---|---|---|
| `base_fs600` | 600 Hz (×8) | 238 | 1,000 | 1,000 | 46 | 5,8 | 4,5 min |
| `base_fs1200` | 1200 Hz (×4) | 476 | 1,000 | 1,000 | 29 | 15,2 | 7,4 min |
| `base_fs4800` | 4800 Hz | 1904 | 1,000 | 1,000 | 37 | 59,5 | 36,7 min |

Diezmado con `scipy.signal.decimate` (FIR, fase cero). Las tres llegan al 100 % en validación,
así que se eligió **600 Hz** por tiempo: unas diez veces más rápido por época que 4800 Hz.
Los tiempos son de una CPU de 2 núcleos y las corridas de 1200 y 4800 Hz compartieron la máquina
con otras, por lo que sirven como orden de magnitud y no como medida exacta.

Con 600 Hz la banda útil llega a 300 Hz: el transitorio de alta frecuencia del banco no entra.
Aquí no hace falta para separar las clases; con clases más parecidas podría hacer falta.

#### 6. Ablación de canales

| Corrida | Canales | Accuracy val. | Accuracy prueba | F1 macro | Errores |
|---|---|---|---|---|---|
| `base_fs600` | 6 | 1,000 | 1,000 | 1,000 | 0 |
| `abl_corrientes` | IA, IB, IC | 1,000 | 1,000 | 1,000 | 0 |
| `abl_tensiones` | VA, VB, VC | 0,976 | 0,973 | 0,974 | 8 |

La información está en las corrientes, como anticipa la limitación de las fuentes ideales.
Los 8 errores con solo tensiones son ventanas `IA` predichas como `LoadTransfer`:
`IA_E11_P200MW_f12Hz_r100ms_ang090` (4 ventanas) e `IA_E17_P300MW_f12Hz_r100ms_ang090`
(4 ventanas); ambas con oscilación de 12 Hz y rampa de 100 ms.

#### 7. Controles contra atajos

##### 7.1 Desplazamiento aleatorio

Prueba con la ventana original y con desplazamiento circular aleatorio (10 repeticiones):

| Corrida | Normalización | Entrenada con desplazamiento | Prueba original | Prueba desplazada |
|---|---|---|---|---|
| `base_fs600` | z-score | no | 1,000 | 0,547 ± 0,015 |
| `norm_ventana` | por ventana | no | 1,000 | 0,624 ± 0,024 |
| `aug_fs600` | z-score | sí (paciencia 10) | 0,905 | 0,881 ± 0,010 |
| `aug_fs600_p25` | z-score | sí (paciencia 25) | 0,929 | 0,938 ± 0,009 |
| `aug_ventana` | por ventana | sí | 1,000 | 0,979 ± 0,005 |

- **Sin desplazamiento en el entrenamiento, la red usa el instante.** Al desplazar la prueba,
  `base_fs600` conserva `CapBank` (1,00) e `IA` (0,82), pero pierde `LoadTransfer` (0,24) y
  `Recierre` (0,07).
- **Con desplazamiento en el entrenamiento, el instante deja de importar.** La mejor corrida es
  `aug_ventana`: 1,000 sin desplazar y 0,979 desplazada.
- Con z-score la tarea desplazada es más difícil y la validación más ruidosa. Con paciencia 10
  el entrenamiento paró en la época 19 con 28 errores (el perfil `IA_E03_P100MW_f5Hz_r100ms`
  completo, predicho como `LoadTransfer`). Con paciencia 25 quedan 21 errores:
  `LoadTransfer_ang240`, `ang245` y `ang285` predichos como `IA`. Los errores son siempre entre
  `LoadTransfer` e `IA`.

"Normalización por ventana" divide las tensiones por 187,8 kV y las corrientes por el RMS de
las tres fases en la propia ventana. No usa la etiqueta y borra el nivel absoluto de corriente.

##### 7.2 Oclusión

El evento se sustituye por la continuación periódica del régimen previo de la misma ventana.
"Tramo" ocluye solo el intervalo del evento; "resto" ocluye desde el inicio del evento hasta el
final, de modo que la ventana queda como régimen previo puro. Accuracy sobre la prueba:

| Corrida | Original | Tramo ocluido | Resto ocluido |
|---|---|---|---|
| `base_fs600` | 1,000 | 0,905 | 0,667 |
| `norm_ventana` | 1,000 | 0,762 | 0,286 |
| `aug_fs600_p25` | 0,939 | 0,762 | 0,752 |
| `aug_ventana` | 0,990 | 0,735 | 0,738 |

(En las corridas con desplazamiento la oclusión se evalúa sobre ventanas desplazadas.)

- **`base_fs600` sigue acertando sin evento.** Con la ventana reducida a régimen previo puro
  clasifica bien todo `CapBank`, todo `Recierre` y dos tercios de `IA`; solo falla
  `LoadTransfer`, que pasa a `CapBank`. La confianza media en la clase real apenas baja de
  1,000 a 0,666. Usa el nivel de corriente de régimen: 0 A en `CapBank`, 138 A en
  `LoadTransfer`, 704 A en `Recierre` y 83–280 A en `IA` (valores RMS primarios).
- **`norm_ventana` sí depende del evento:** cae a 0,286, que es lo que se obtiene al asignar
  todo a una sola clase.
- `Recierre` es la única clase cuya confianza se desploma al ocluir en los modelos sin atajo de
  amplitud (de 0,999 a 0,001–0,004). Es el comportamiento buscado.
- En `IA` la oclusión no es informativa: el evento dura hasta el final de la ventana y, sin
  evento, la red tiende a responder `IA`.
- En `CapBank` con normalización por ventana, la corriente previa es casi cero y al dividirla
  por su propio RMS queda ruido amplificado, que la red reconoce. Es un artefacto del control.

##### 7.3 Solo régimen previo (control añadido)

Para medir directamente cuánto se puede acertar sin ver ningún evento, se entrenó la Tabla V
solo con el tramo 0,0033–0,040 s (22 pasos a 600 Hz); el evento más temprano empieza en 0,045 s.

| Corrida | Normalización | Accuracy val. | Accuracy prueba |
|---|---|---|---|
| `previo_zscore` | z-score | 1,000 | 1,000 |
| `previo_ventana` | por ventana | 1,000 | 1,000 |

**Las cuatro clases se distinguen al 100 % antes de que ocurra nada**, incluso sin el nivel
absoluto de corriente. Lo que queda es propio de cada circuito: nivel de tensión de barra
(131,8 kV RMS en `LoadTransfer`, 135,1 kV en `Recierre`), factor de potencia y corriente nula en
`CapBank`. Por eso el 100 % de la sección 4 mide que los cuatro montajes son distintos, y no
que la red identifique el tipo de evento.

#### 8. Variante de modelo

| Corrida | Modelo | Accuracy prueba | Prueba desplazada | s/época |
|---|---|---|---|---|
| `base_fs600` | Tabla V | 1,000 | 0,547 | 5,8 |
| `conv_lstm_fs600` | 2 × Conv1D (paso 2) + Tabla V | 1,000 | 0,798 | 2,4 |

Misma partición. La variante no mejora el accuracy (ya es 100 %), entrena más rápido y es algo
menos sensible al desplazamiento. La referencia sigue siendo la Tabla V. `bilstm` está
implementada en `modelo_sv.py` pero no se corrió.

#### 9. Comparación con el paper

| | Paper (Sección III) | Esta réplica |
|---|---|---|
| Clases | banco de capacitores, recierre monopolar, recierre tripolar, transferencia de carga | banco de capacitores, transferencia de carga, recierre tripolar, `IA` |
| Datos | banco HIL de los autores, 72 casos por evento | banco HIL propio, 72 casos por evento, 2021 ventanas |
| Arquitectura | Tabla V | Tabla V |
| Partición | no agrupada; 58 muestras de validación | agrupada por caso, `angulo % 180` y perfil IA; 294 ventanas de prueba |
| Accuracy | 100 % (una partición) | 100 % en prueba; CV 5 × 3: 1,0000 ± 0,0000 |
| F1 macro | 100 % | 1,000; CV: 1,0000 ± 0,0000 |
| Con desplazamiento aleatorio | no reportado | 0,547 la base; 0,979 entrenando con desplazamiento |
| Solo régimen previo | no reportado | 1,000 |

Diferencias: el paper separa recierre monopolar y tripolar, y aquí solo hay tripolar; la clase
`IA` es nueva. Las cuatro clases no son las mismas, así que los dos 100 % no son comparables
clase a clase.

#### 10. Limitaciones

- **Punto de operación por clase.** Es la principal (sección 7.3): cada evento se simuló en un
  circuito con un régimen previo propio y la red puede acertar sin ver el evento.
- **Instante fijo por clase.** Cada evento ocurre siempre en el mismo instante de la ventana; la
  red base lo aprovecha (sección 7.1).
- **Clases muy distintas y poca variación.** Solo cambia el ángulo, y en `IA` los 18 perfiles.
  Un 100 % es esperable.
- **Simplificaciones de ATP heredadas del paper:** fuentes ideales sin impedancia y cargas R–L
  estáticas en la transferencia de carga. La tensión de barra casi no cambia y el evento se ve
  sobre todo en la corriente (sección 6).
- **Recierre solo tripolar.**
- **Un solo punto de medida** (una MU) por evento.
- **Sin clase "sin evento".** La red siempre responde una de las cuatro clases; ante régimen
  permanente puro responde con alta confianza.
- **Una semilla** en las corridas de longitud, ablación y controles; solo la línea base tiene
  validación cruzada con tres semillas.
- La MU filtra por encima de unos 2 kHz; no se corrigió, como pide el encargo.

#### 11. Qué haría falta para que el resultado mida reconocimiento de eventos

1. Variar el régimen previo dentro de cada clase (carga, factor de potencia, tensión de fuente)
   y hacer que se solape entre clases.
2. Aleatorizar el instante del evento al generar los casos, o entrenar siempre con
   desplazamiento (`--augment`).
3. Añadir ventanas sin evento como quinta clase.
4. Medir en el mismo punto de la red para todos los eventos, si el banco lo permite.

Mientras tanto, la corrida más defendible para la tesis es `aug_ventana`: no usa el nivel de
corriente ni el instante, y da 1,000 en prueba y 0,979 con desplazamiento. Aun así, la sección
7.3 muestra que sigue pudiendo apoyarse en el régimen previo.
