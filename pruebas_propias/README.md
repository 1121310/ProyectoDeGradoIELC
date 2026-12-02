# Pruebas propias (modelo extendido con varios IED)

Lo que no existe en Pacheco *et al.* y se desarrolló en este proyecto. Se busca saber qué IED registran cada evento, cuánto aporta cada IED por separado y cómo se comporta un clasificador que ve los 18 IED de la subestación a la vez.

Todos los entrenamientos usan la arquitectura de la línea base (Tabla III de Pacheco *et al.*), 20 épocas y lotes de 32, para que las diferencias se deban a los datos y no al modelo.

## Método en breve

- **Rejilla de 1 s.** Cada traza se pasa a una rejilla uniforme de 1 s con 6 canales por IED, que son las tres corrientes, stNum, sqNum y el número de paquetes por segundo. Así se alinean IED distintos en el tiempo y la inundación del ataque DoS no llena una ventana.
- **Modo fusión.** Una muestra es una ventana de la subestación con los canales de todos los IED lado a lado (60 × 108 con los 18 IED). En el **modo traza**, cada IED aporta sus ventanas como muestras independientes, como en la línea base.
- **Etiquetado por evento.** Una ventana lleva la clase del escenario solo si contiene evidencia del evento. Si no, es Normal, porque su contenido es igual al de operación normal.
- **Evaluación.** Validación cruzada dejando un escenario fuera (14 pliegues, incluidos DoS y el ataque compuesto) con 5 semillas (0 a 4). Se reportan macro-F1, recall por clase, eventos detectados de 12 y falsas alarmas en operación normal.

## Qué salió

### 1. Qué IED registran cada evento (sin entrenar)

Archivos `resultados/mapa_evidencia.png`, `mapa_evidencia.csv` y `evidencia_eventos.json`.

| Evento | IED con evidencia |
|---|---|
| MS/AS1, MS/AS2, MS/AS3 y DoS/AS1 | LIED10 y LIED12 |
| MS/AS4 y DM/AS1 | LIED10 |
| DM/AS2 y ataque compuesto | **LIED11** |
| DM/AS3 | **LIED11** y LIED22 |
| Falla de interruptor y protección de barra | 13 IED |
| Baja frecuencia | 17 IED (todos menos BIED100) |

Solo cuatro IED registran algún ataque. De los 57 pares de escenario e IED con evidencia de un evento, 35 están fuera de la Tabla II. El mapa se recalculó con 40 combinaciones de umbrales y de captura de referencia (`resultados/sensibilidad/`). Con la referencia sin carga variable las 20 combinaciones dan exactamente el mismo mapa. Con la referencia de carga variable y umbrales de 3 y 4 desviaciones estándar aparece además LIED41 en todos los ataques, por la diferencia de corriente entre las dos capturas normales. En las 40 combinaciones ningún IED de la Tabla II registra DM/AS2 ni el ataque compuesto, y LIED11 sí.

### 2. Cada IED por separado

Archivos `resultados/ranking_ied.png` y `ranking_ied.csv`, con un clasificador por IED en modo traza.

| IED | Eventos detectados (de 12) | Ataques detectados en la mayoría de semillas |
|---|---|---|
| LIED10 | 8,8 ± 0,4 | DM/AS1, DoS/AS1 y MS/AS1 a MS/AS4 |
| LIED12 | 6,4 ± 0,5 | DoS/AS1 y MS/AS1 a MS/AS3 |
| LIED11 | 5,8 ± 0,4 | Ataque compuesto, DM/AS2 y DM/AS3 |
| LIED30, TIED13 y LIED41 | 3,0 | Ninguno |
| LIED32 | 2,6 ± 0,5 | Ninguno |
| TIED23, LIED40, LIED20, LIED21, BIED100 y LIED22 | 2,0 | Ninguno |
| LIED33, LIED42 y LIED43 | 0,4 ± 0,5 | Ninguno |
| UFIED y LIED31 | 0,0 | Ninguno |

Solo LIED10, LIED12 y LIED11 detectan ataques, y entre los tres cubren los 9.

### 3. Modelo extendido con los 18 IED

| Configuración | Macro-F1 | Eventos detectados (de 12) | Falsas alarmas en Normal |
|---|---|---|---|
| **Fusión, 18 IED** | **0,756 ± 0,045** | **11,6 ± 0,5** | **26,5 %** |
| Fusión, IED con evidencia | 0,734 ± 0,072 | 11,4 ± 0,5 | 26,5 % |
| Fusión, LIED10, 11, 12 y 32 | 0,690 ± 0,060 | 11,2 ± 0,4 | 44,5 % |
| Fusión, Tabla II más LIED11 | 0,670 ± 0,031 | 11,0 ± 0,0 | 51,3 % |
| Traza, IED con evidencia | 0,389 ± 0,050 | 12,0 ± 0,0 | 33,2 % |
| Traza, 18 IED | 0,387 ± 0,031 | 12,0 ± 0,0 | 33,2 % |

Los mismos IED rinden mucho mejor en fusión que como muestras independientes. La comparación con la línea base está en `pruebas_conjuntas/`.

### 4. Variantes de la fusión con 18 IED

| Variante | Macro-F1 | Falsas alarmas en Normal |
|---|---|---|
| Representación absoluta, ventana de 60 s con paso de 30 s (elegida) | 0,756 ± 0,045 | 26,5 % |
| Representación diferencial (stNum y sqNum como cambio) | 0,639 ± 0,034 | 46,0 % |
| Representación invariante (diferencial y corrientes suavizadas 10 s) | 0,702 ± 0,039 | 38,0 % |
| Ventana de 30 s con paso de 15 s | 0,722 ± 0,057 | 46,6 % |
| Ventana de 120 s con paso de 60 s | 0,757 ± 0,057 | 57,8 % |

Las representaciones alternativas se probaron para ver si las falsas alarmas venían de que la red reconoce la posición de la ventana en la captura. No mejoran, así que se mantuvo la absoluta.

## Contenido

| Carpeta o archivo | Contenido |
|---|---|
| `resultados/mapa_evidencia.*`, `evidencia_eventos.json` | Mapa de evidencia e intervalos en que aparece cada evento |
| `resultados/sensibilidad/` | Mapa recalculado con 40 variantes de umbrales y referencia |
| `resultados/ranking_ied.*` | Resumen de los 18 clasificadores de un solo IED |
| `resultados/experimentos/<id>_s0-1-2-3-4/` | Resultados unidos de las 5 semillas de cada configuración |
| `resultados/experimentos/<id>_sK/` | Cada semilla por separado (`resumen.json` y `predicciones.csv`) |

Los nombres de los experimentos dicen el modo (`fusion` o `traza`), el conjunto de IED, el etiquetado, la ventana y el paso (`w60p30` es ventana de 60 s con paso de 30 s), y la representación si no es la absoluta (`dif` o `inv`).
