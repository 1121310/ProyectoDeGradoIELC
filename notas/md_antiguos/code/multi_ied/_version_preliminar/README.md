# Estudio multi-IED (preliminar)

Pregunta que responde esta carpeta. Si en lugar de los 4 IED de la Tabla II de
Pacheco et al. se usan otros IED de la subestación, ¿se obtiene información
importante para distinguir operación normal, perturbaciones y ataques?

Todo vive dentro de `multi_ied/`. No escribe en `processed_data/`, `results/`
ni `models/` del proyecto principal, así que la línea base queda intacta.
Reutiliza el decodificador GOOSE (`parse_goose.py`) y la configuración
(`config.py`) de la carpeta padre.

## Cómo correrlo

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

### 3. Representación y ventanas

Cada traza se pasa a una rejilla de 1 s (corrientes, stNum, sqNum y número de
paquetes por segundo). La rejilla permite alinear IED distintos en el tiempo y
evita que la inundación de DoS (unos 5000 paquetes extra en LIED10 y LIED12)
llene una ventana definida por número de paquetes. Ventanas de 60 s con paso
de 30 s.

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
entrenamiento, para no usar información del escenario de prueba.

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
- Métricas. Macro-F1 y recall por clase (la exactitud sola engaña porque la
  mayoría de ventanas son Normal), detección por escenario (si alguna ventana
  con el evento se clasifica bien) y fracción de falsas alarmas en los
  escenarios Normal.

## Limitaciones conocidas

- Hay un solo escenario de cada tipo de evento, así que al dejar uno fuera el
  modelo debe reconocer un ataque o perturbación que nunca vio. Es una prueba
  exigente a propósito.
- Los umbrales del paso 2 (6 desviaciones, 1 %) son una primera elección y
  conviene revisar su sensibilidad.
- Resultados preliminares con una sola semilla. Para el documento final usar
  `--semillas 0 1 2 3 4`.
- La variable de tasa de paquetes es propia de esta extensión, no está en
  Pacheco et al. Se puede quitar con `--sin-tasa`.
