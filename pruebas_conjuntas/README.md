# Pruebas conjuntas (línea base frente a modelo extendido)

Aquí se comparan los dos enfoques **con el mismo protocolo**. Los IED de la Tabla II de Pacheco *et al.* se evalúan igual que el modelo extendido, con validación cruzada dejando un escenario fuera (14 pliegues), 5 semillas (0 a 4), la misma arquitectura y ventanas de 60 s con paso de 30 s.

Esta carpeta guarda los experimentos que usan los IED de la Tabla II y las tablas y figuras que comparan todo. Los experimentos con IED fuera de la Tabla II están en `pruebas_propias/`.

## Qué se probó

| Experimento | Qué representa |
|---|---|
| `traza_tabla_ii_clase_escenario` | El planteamiento de Pacheco *et al.* trasladado a ventanas, con sus mismos IED por clase, cada traza como muestra independiente y la etiqueta del escenario |
| `traza_tabla_ii_evento` | Los 4 IED de la Tabla II como muestras independientes, con etiquetado por evento |
| `fusion_tabla_ii_evento` | El modelo extendido restringido a los 4 IED de la Tabla II. Es la comparación más limpia con los 18 IED, porque solo cambia el conjunto de IED |
| `fusion_tabla_ii_evento_*_dif` y `*_inv` | Lo mismo con las representaciones diferencial e invariante |

## Qué salió

Archivos `resultados/comparacion.csv` y `comparacion.png`.

| Configuración | Macro-F1 | Eventos detectados (de 12) | Falsas alarmas en Normal |
|---|---|---|---|
| **Fusión, 18 IED** (modelo extendido) | **0,756 ± 0,045** | **11,6 ± 0,5** | **26,5 %** |
| Fusión, Tabla II (4 IED) | 0,628 ± 0,016 | 8,0 ± 0,7 | 48,3 % |
| Traza, Tabla II por clase, etiquetado por escenario (Pacheco) | 0,575 ± 0,041 | 11,2 ± 0,4 | 88,4 % |
| Traza, Tabla II (4 IED) | 0,556 ± 0,018 | 8,6 ± 0,5 | 51,7 % |

- **Pasar de 4 a 18 IED mejora todas las medidas.** El peor resultado con 18 IED (0,68) supera al mejor con los 4 IED de la Tabla II (0,65).
- **El protocolo de Pacheco aplicado por escenarios** detecta casi todos los eventos porque clasifica casi todas las ventanas como evento. Su recall de la clase Normal es de 11,6 %.
- **El 100 % de la réplica y este 0,575 no se contradicen.** El primero se mide sobre 6 trazas de escenarios ya vistos desde otros IED. El segundo, sobre escenarios completos que la red no vio.

### Detección por escenario

Archivo `resultados/deteccion_por_escenario.csv`, con la fracción de las 5 semillas que detectan cada evento.

| Escenario | Fusión, 18 IED | Fusión, Tabla II | Fusión, Tabla II más LIED11 |
|---|---|---|---|
| Ataque compuesto | 1,0 | **0,0** | 1,0 |
| DM/AS2 | 1,0 | **0,0** | 1,0 |
| DM/AS3 | 1,0 | 0,2 | 1,0 |
| MS/AS4 | 1,0 | 0,8 | 1,0 |
| Baja frecuencia | 0,6 | **0,0** | **0,0** |
| Los demás eventos | 1,0 | 1,0 | 1,0 |

Con los IED de la Tabla II, el ataque compuesto y DM/AS2 no se detectan nunca, porque esos IED no tienen rastro de ellos. Añadir solo LIED11 los recupera.

### Falsas alarmas según la posición en la captura

Archivos `resultados/falsas_alarmas_posicion.csv` y `falsas_alarmas_posicion.png`. Fracción de ventanas normales clasificadas como evento.

| Configuración | Sin carga variable, 0 a 70 s | Sin carga variable, después de 70 s | Con carga variable, 0 a 70 s | Con carga variable, después de 70 s |
|---|---|---|---|---|
| Fusión, 18 IED | 0,93 | 0,06 | 0,93 | 0,24 |
| Fusión, Tabla II más LIED11 | 0,93 | 0,02 | 0,73 | 0,89 |
| Fusión, Tabla II | 0,53 | 0,01 | 0,73 | 0,90 |
| Traza, Tabla II | 0,85 | 0,02 | 0,80 | 0,90 |
| Traza, Tabla II por clase (Pacheco) | 0,40 | 0,98 | 0,60 | 0,93 |

Las falsas alarmas se concentran en los primeros 70 s de las capturas normales con cualquier conjunto de IED. Todos los eventos del dataset ocurren al inicio y las 14 capturas comparten la misma secuencia de corrientes, así que la ventana inicial normal es casi igual a la ventana que contiene un ataque. Es un límite del dataset y no del uso de varios IED.

## Contenido

| Carpeta o archivo | Contenido |
|---|---|
| `resultados/comparacion.*` | Todas las configuraciones principales, de ambas carpetas de pruebas |
| `resultados/deteccion_por_escenario.csv` | Fracción de semillas que detectan cada evento, por configuración |
| `resultados/falsas_alarmas_posicion.*` | Falsas alarmas dentro y fuera de los primeros 70 s |
| `resultados/experimentos/` | Experimentos con los IED de la Tabla II, por semilla y unidos |
