# Estudio multi-IED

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

## Cómo correrlo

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

## Metodología

### 1. Extracción

Se decodifican las 14 capturas con el mismo código de la línea base, sin
filtrar IED. Resultado, 252 trazas (14 escenarios por 18 IED) en
`datos/trazas/`. Las variables por paquete son las mismas de Pacheco et al.
(I_L1, I_L2, I_L3, stNum y sqNum).

### 2. Mapa de evidencia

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

### 3. Representación y ventanas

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

### 4. Conjuntos de IED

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

### 5. Modos

- `traza`. Cada par (escenario, IED) aporta ventanas independientes, como en
  la línea base.
- `fusion`. Una muestra es una ventana del escenario con los canales de todos
  los IED del conjunto concatenados. El modelo ve la subestación completa a la
  vez.

### 6. Etiquetado

- `escenario`. Toda ventana toma la clase del escenario, como en Pacheco et al.
- `evento`. Una ventana toma la clase del escenario solo si contiene evidencia
  del evento en el IED observado (según el paso 2). Si no, se etiqueta Normal,
  porque su contenido es idéntico al de operación normal. Por ejemplo, en MS/AS1
  el ataque es un paquete cerca del segundo 11. Las ventanas posteriores de
  LIED10 son iguales a Normal y etiquetarlas como Attack enseña al modelo algo
  falso.

### 7. Modelo y evaluación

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

## Limitaciones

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
