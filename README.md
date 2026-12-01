# Proyecto de grado de Ingeniería Electrónica

**Identificación de eventos de operación, fallas eléctricas y ciberataques en subestaciones digitales a partir de mensajes GOOSE de múltiples IED con redes LSTM**

Jaime Alfonso Rueda Pérez · Universidad de los Andes · Departamento de Ingeniería Eléctrica y Electrónica
Asesor: Felipe Forero Rodríguez

El trabajo parte del clasificador LSTM de eventos GOOSE de Pacheco *et al.* (I&CPS 2025), lo replica y lo extiende para usar los 18 IED de la subestación del dataset de Biswas *et al.* en una rejilla temporal común.

## Organización del repositorio

| Carpeta | Contenido |
|---|---|
| `codigo/` | Código del proyecto. Decodificación de GOOSE, réplica de la línea base y modelos y resultados de la réplica |
| `codigo/multi_ied/` | Modelo extendido con varios IED. Mapa de evidencia, experimentos, ranking de IED y resultados (`resultados/`) |
| `dataset/IEC61850SecurityDataset/` | Copia del dataset público usado ([smartgridadsc/IEC61850SecurityDataset](https://github.com/smartgridadsc/IEC61850SecurityDataset)) |
| `documento/` | Documento final en LaTeX (versión original y versión corregida del 1 de diciembre), borrador en PDF, versión en Markdown y guía de estilo |
| `documento/overleaf/` | Proyecto de Overleaf del documento final (.zip) |
| `documento/informe_avance/` | Informe de avance (.zip de Overleaf) |
| `poster/` | Póster para la DEMO IELE |
| `videos/` | Videos de apoyo sobre el código y los experimentos |
| `notas/` | Documento único de notas del proyecto (`PROYECTO_COMPLETO.md`) y notas anteriores del código |

## Cómo correr el código

Ver `codigo/README.md` y `codigo/requirements.txt`. El flujo del modelo extendido se ejecuta con

```
python codigo/multi_ied/correr_todo.py --dataset-root "dataset/IEC61850SecurityDataset"
```

Algunos scripts tienen rutas de ejemplo con la ubicación original en Windows (`C:\Users\jaime\Desktop\TESIS_IELE\...`). Se pueden cambiar por la ruta local del repositorio.

## Proyecto relacionado

El proyecto de grado de Ingeniería Eléctrica (Sampled Values, banco *hardware-in-the-loop* y clasificación en vivo hacia el RTAC) está en un repositorio aparte.
