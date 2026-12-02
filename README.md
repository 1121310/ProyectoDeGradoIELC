# Proyecto de grado de Ingeniería Electrónica

**Identificación de eventos de operación, fallas eléctricas y ciberataques en subestaciones digitales a partir de mensajes GOOSE de múltiples IED con redes LSTM**

Jaime Alfonso Rueda Pérez · Universidad de los Andes · Departamento de Ingeniería Eléctrica y Electrónica\
Asesor: Felipe Forero Rodríguez

El proyecto parte del clasificador LSTM de eventos GOOSE de Pacheco *et al.* (I&CPS 2025), que usa 4 de los 18 IED de la subestación. Primero lo replica y luego lo extiende para que la red vea los 18 IED a la vez en una rejilla temporal común.

## Organización

| Carpeta | Contenido |
|---|---|
| [`pruebas_pacheco/`](pruebas_pacheco/) | **Pruebas de Pacheco *et al.*** Réplica del artículo con su protocolo. Reproduce el 100 % de exactitud y sus figuras |
| [`pruebas_propias/`](pruebas_propias/) | **Pruebas propias.** Mapa de evidencia, aporte de cada IED y modelo extendido con los 18 IED |
| [`pruebas_conjuntas/`](pruebas_conjuntas/) | **Pruebas conjuntas.** Línea base y modelo extendido evaluados con el mismo protocolo, y sus comparaciones |
| [`codigo/`](codigo/) | Código de todas las pruebas y cómo correrlo |
| `dataset/` | Copia del dataset público de Biswas *et al.* ([smartgridadsc/IEC61850SecurityDataset](https://github.com/smartgridadsc/IEC61850SecurityDataset)) |
| `documento/` | Documento final en LaTeX (`main.tex` y `figuras/`) y compilado (`documento_final.pdf`), informe de avance (`informe_avance/`) y póster de la DEMO IELE (`poster/`) |
| `referencias/` | Artículo de Pacheco *et al.* |
| `videos/` | Videos de apoyo sobre el código y la fusión de los 18 IED |

Cada carpeta de pruebas tiene un README con qué se probó, cómo se evaluó y qué salió.

## Resultado principal

Evaluado con validación cruzada dejando un escenario fuera y 5 semillas, frente al mismo modelo restringido a los 4 IED de Pacheco *et al.*

| | 4 IED de la Tabla II | 18 IED (modelo extendido) |
|---|---|---|
| Macro-F1 | 0,63 | **0,76** |
| Eventos detectados (de 12) | 8,0 | **11,6** |
| Falsas alarmas en operación normal | 48 % | **27 %** |

LIED11, que no está en la selección de Pacheco *et al.*, es el único IED que registra DM/AS2 y el ataque compuesto, y con él se detectan los nueve ataques. La mejora aparece solo cuando la red ve los IED juntos y alineados en el tiempo.

## Proyecto relacionado

El proyecto de grado de Ingeniería Eléctrica (Sampled Values, banco *hardware-in-the-loop* y clasificación en vivo hacia el RTAC) está en [ProyectoDeGradoIELE](https://github.com/1121310/ProyectoDeGradoIELE).
