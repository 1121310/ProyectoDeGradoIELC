# Brief para el clasificador de Sampled Values (Sección III del paper)

## Contexto: qué ya existe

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

## BLOQUEO PRINCIPAL: no hay datos públicos

El clasificador SV **no usa el dataset público**. El paper lo entrena con una
maqueta Hardware-in-the-Loop propia (Typhoon HIL 402, amplificador Omicron
CMS 356, merging unit GE Reason MU320, IED GE Multilin L90). Esos PCAP no se
publicaron. **Antes de escribir código, resolver de dónde salen los datos.**

Opciones: (a) acceso al laboratorio, (b) pedir los datos a los autores
(Uniandes), (c) generar SV sintéticos desde simulación ATPDraw/Simulink.

## Diferencias técnicas GOOSE vs SV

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

## Objetivo del clasificador SV

4 clases de eventos operativos (no ciberataques):
1. Conexión de banco de capacitores
2. Recierre monopolar de línea
3. Recierre tripolar de línea
4. Transferencia de carga

Cada simulación dura **0.4 s**, ángulo de inserción variado cada **5 grados**
→ 72 casos por evento. Matriz de confusión del paper (Fig. 10): 12+13+18+15 =
**58 muestras de validación**. Reporta 100 % de accuracy.

## Arquitectura (Tabla V — OJO, distinta a la del GOOSE)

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

## Plan sugerido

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

## Lección aprendida en el clasificador GOOSE

No dar por bueno un accuracy sin mirar las **probabilidades por muestra**. En
el clasificador de GOOSE se descubrió que el modelo emitía vectores idénticos
para trazas con y sin ataque: acertaba por sesgo de clase, no por detección.
Comprobar siempre que la salida cambie cuando cambia la evidencia de entrada.
