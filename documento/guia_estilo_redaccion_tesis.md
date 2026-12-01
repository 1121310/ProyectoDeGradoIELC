# Guía de estilo para corregir mis textos de tesis

Esta guía resume cómo quiero que se escriban y corrijan los textos de mis proyectos de grado (Uniandes, plantilla LaTeX del departamento). Sirve para cualquier capítulo y para cualquiera de los dos proyectos.

## 1. Puntuación

- **No usar dos puntos (`:`)** dentro de los párrafos ni en los títulos de sección. Reescribir la frase. Ejemplo: «se tomaron como decisiones propias: entropía…» → «Se usó entropía…».
- **No usar punto y coma (`;`)**. Partir en dos oraciones o unir con «y».
- **No encadenar listas largas con comas y punto y coma.** Si hay muchos elementos, usar oraciones cortas.
- Evitar paréntesis innecesarios. Usarlos solo para referencias a figuras o tablas, unidades o una aclaración muy corta.
- Los títulos tampoco llevan dos puntos. Ejemplo: «Grandes cargas: centros de datos de IA» → «Centros de datos de inteligencia artificial como grandes cargas».

## 2. Extensión y nivel de detalle

- **Conciso. Solo lo importante.** Quitar todo lo que no sea estrictamente necesario para entender qué se hizo y qué se obtuvo.
- Quitar detalles de implementación que no aportan a la lectura: protocolos de redundancia, campos internos de tramas, EtherType, número de muestras exactas, nombres de librerías de bajo nivel, etc., salvo que sean clave para el resultado.
- Si una figura o tabla ya muestra un dato, no repetirlo en el texto.
- Preferir 2 o 3 párrafos cortos a 4 párrafos largos.
- Mantener todas las citas `\cite{}` que se conservan. Si una referencia deja de citarse en todo el documento, quitarla también de la bibliografía.

## 3. Qué NO mencionar

- **Nombres de archivos, scripts o carpetas de código** (`pipeline_hil.py`, `code_SV`, `main.py`…). Decir «un programa que hace X» o «una aplicación que hace Y».
- **Nombres propios de la aplicación** desarrollada (por ejemplo «SV-Lab»). Decir «se desarrolló una aplicación que…».
- **Nombres de corridas o experimentos internos** (`base_fs600`, `aug_ventana_e100`…). Describirlos por lo que cambian (normalización, entrenamiento…).
- **Fechas** de pruebas o capturas («el 18 de noviembre de 2026»). Solo va la fecha de sustentación en la portada.
- **Información administrativa irrelevante** (por ejemplo, que el trabajo se separó en dos proyectos por el doble programa).
- **Tecnologías que no se usaron en ese proyecto.** Ejemplo: en el proyecto de Eléctrica no se menciona GOOSE. El enlace fue por Modbus TCP y ya.
- No atribuir a una referencia algo que no dice, ni afirmar que una referencia «no indica» algo sin haberlo verificado.

## 4. Claridad

- Escribir para que se entienda sin conocer el código. Cada número importante debe ir acompañado de lo que significa (por ejemplo, «el 97,9 % fue un reparto favorable»).
- Explicar el **para qué** de cada decisión en una frase («para evitar falsas alarmas…», «para que la red mire la forma y no el nivel…»).
- Las ecuaciones van con una explicación en palabras de cada término, sin dos puntos antes de la ecuación.
- Separar claramente los experimentos (qué se probó, cómo se evaluó y qué salió) para que no parezca que todo es una sola prueba.
- Porcentajes en un formato coherente dentro del texto (por ejemplo, 91,7 %). En tablas se pueden dejar decimales (0,917).

## 5. Formato LaTeX

- Decimales con coma: `0{,}4`, `97,9\,\%`.
- Evitar `\textit{}` y `\texttt{}` salvo cuando sean realmente necesarios (términos en otro idioma muy específicos).
- No poner títulos en cursiva al inicio de un párrafo («\textit{Banco de capacitores.} …»). Integrar el tema en la oración.
- Figuras y diagramas limpios, en escala de grises, preferiblemente hechos en TikZ dentro de Overleaf.
- Conservar todas las etiquetas `\label{}` que se referencian en otras partes.
- Respetar el límite de páginas del documento (Eléctrica: máximo 35 páginas). Agradecimientos vacíos hasta nuevo aviso.

## 6. Cómo quiero recibir las correcciones

- Darme el **texto completo listo para pegar** en un bloque de código LaTeX.
- Decir en pocas líneas qué se cambió.
- **No cambiar nada que no sea necesario** ni partes que no pedí.
- Si algo del texto depende de un dato que no está verificado, avisarme en una línea en vez de inventarlo.
