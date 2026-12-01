# Resultados preliminares (una semilla, 20 épocas)

Validación dejando un escenario fuera, 14 escenarios (incluidos DoS y ataque
compuesto). Figuras en `resultados/`.

## 1. Qué IED registran cada evento (`mapa_evidencia.png`)

- Los ataques dejan rastro en muy pocos IED. MS en LIED10 y LIED12, DM/AS1 en
  LIED10, DoS en LIED10 y LIED12, y DM/AS2, DM/AS3 y el ataque compuesto en
  **LIED11**, que no está en la Tabla II de Pacheco et al.
- Con los IED de la Tabla II, tres ataques (DM/AS2, DM/AS3 y compuesto) no
  quedan registrados en ningún IED usado para la clase Attack.
- Las perturbaciones se ven en casi toda la subestación. Protección de barra y
  falla de interruptor cambian stNum en BIED100, LIED10, LIED11, LIED12, LIED30
  y TIED13. Baja frecuencia cambia stNum solo en LIED32, LIED33, LIED42 y
  LIED43, y UFIED, ninguno de la Tabla II.

## 2. Comparación de conjuntos de IED (`comparacion.png`)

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

## 3. Cada IED por separado (`ranking_ied.png`)

- LIED10 (9/12), LIED12 (7/12) y LIED11 (5/12) son los únicos que detectan
  ataques. LIED11 es el tercero más útil y no está en la Tabla II.
- LIED31, LIED33, LIED42, LIED43 y UFIED solos no detectan ningún evento. Ven
  la baja frecuencia, pero ese evento solo existe en un escenario y al dejarlo
  fuera el modelo nunca lo vio en entrenamiento. Su valor aparece en fusión.

## Pendiente

- Repetir con 5 semillas (`--semillas 0 1 2 3 4`).
- Bajar las falsas alarmas en Normal, que siguen altas en todos los
  experimentos.
- Revisar la sensibilidad a los umbrales del mapa de evidencia y al tamaño de
  ventana.
