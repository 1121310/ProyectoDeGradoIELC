# Resultados finales del estudio multi-IED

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

## 1. Qué IED registran cada evento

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

## 2. Comparación de conjuntos de IED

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

## 3. Cada IED por separado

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

## 4. Falsas alarmas en operación normal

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

## 5. Tamaño de ventana

| Fusión, 18 IED | Macro-F1 | Eventos | Falsas alarmas |
|---|---|---|---|
| 30 s, paso 15 s | 0,72 ± 0,06 | 11,6 | 0,47 ± 0,09 |
| **60 s, paso 30 s** | **0,76 ± 0,04** | **11,6** | **0,27 ± 0,07** |
| 120 s, paso 60 s | 0,76 ± 0,06 | 11,6 | 0,58 ± 0,03 |

La detección no depende de la ventana, pero las falsas alarmas sí. Con 30 s
hay más ventanas iniciales ambiguas, y con 120 s una ventana cubre casi toda
la zona de eventos. 60 s es el mejor compromiso.

## 6. Conclusiones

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

## Limitaciones

- Un solo escenario por tipo de evento y dos capturas Normal. En cada pliegue
  el modelo debe reconocer un evento que nunca vio.
- La detección de baja frecuencia (3 de 5 semillas) es la más inestable.
- Resultados en un único dataset público (Biswas et al.). La generalización a
  otra subestación queda por verificar.
