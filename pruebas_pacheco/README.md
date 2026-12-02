# Pruebas de Pacheco *et al.* (réplica de la línea base)

Réplica del primer clasificador de Pacheco *et al.* (I&CPS 2025, artículo en `referencias/`) con **su** selección de datos, **su** arquitectura y **su** protocolo de evaluación. Aquí no hay nada propio. El objetivo es comprobar que el resultado publicado se puede obtener y entender de qué depende.

## Qué se probó

| Elemento | Artículo | Réplica |
|---|---|---|
| Muestras | 29 (23 de entrenamiento y 6 de validación) | 29 (`--mode paper29`), con el mismo reparto |
| Variables | Fasor de corriente, stNum y sqNum | `I_L1`, `I_L2`, `I_L3`, `stNum` y `sqNum` |
| IED (Tabla II) | Normal y Perturbación con LIED10, LIED22, LIED12 y LIED21. Ataque con LIED10 y LIED12 | Igual |
| Casos excluidos | DoS y ataque compuesto | Igual |
| Arquitectura (Tabla III) | LSTM 64, Dropout 30 %, LSTM 32, Dropout 30 %, Densa 32 ReLU, Dropout 20 %, Densa 3 softmax | Igual |
| Entrenamiento | Adam, entropía cruzada, 20 épocas, lotes de 32, balanceo de clases | Igual, con sobremuestreo del entrenamiento |
| Ventana | Primeros 700 paquetes | Igual |
| Evaluación | Partición aleatoria 80/20 | Igual |

El artículo no publica la lista de sus 29 muestras ni la semilla. El conjunto se reconstruyó con la auditoría de las trazas (`codigo/logs/auditoria_muestras.json`). Tiene 8 trazas normales, 12 de perturbación y las 9 trazas de ataque de los cuatro IED que difieren de la captura normal. Incluye una traza de LIED22 en la clase Ataque (DM/AS3), que la Tabla II no lista. Es una hipótesis sobre el conjunto original.

## Qué salió

**Exactitud de validación de 100 %, 6 de 6 muestras**, igual que la Fig. 5 del artículo. La corrida se reproduce de forma exacta con el código y los datos de este repositorio.

```
python paper_reproduction.py --mode paper29 --balance oversample --seed 3 --start 0 --window 700 --run-id paper_100_seed3_start0
```

| Figura del artículo | Archivo | Resultado de la réplica |
|---|---|---|
| Fig. 2, exactitud según el número de paquetes | `resultados/figuras_paper/fig2_intervalo_adquisicion*.png` | 67 % hasta 500 paquetes y 100 % entre 600 y 1000 y entre 1200 y 1400 |
| Fig. 3, exactitud según el índice inicial | `resultados/figuras_paper/fig3_indice_inicial*.png` | 100 % entre 0 y 740 y entre 50 % y 83 % desde 750. No reproduce la forma publicada |
| Fig. 4, curvas de entrenamiento | `resultados/figuras_paper/fig4_curvas_loss_accuracy.png` | Exactitud de validación de 100 % al final |
| Fig. 5, matriz de confusión | `resultados/figuras_paper/fig5_matriz_confusion.png` | Diagonal perfecta sobre 6 muestras |

Cada figura de las Fig. 2 y 3 tiene dos versiones. La que termina en `_fiel` tiene una sola curva, como el artículo. La otra añade la media y la desviación estándar entre semillas.

## Qué hay que saber de ese 100 %

1. **Depende de la partición.** Con la misma configuración, las otras siete semillas entre 0 y 7 dan entre 50 % y 83 %. Solo la semilla 3 llega a 100 %.
2. **La partición aleatoria mezcla IED del mismo escenario** entre entrenamiento y validación. La validación mide qué tan bien se reconoce un escenario ya visto desde otro IED, no un evento nuevo. Por eso la comparación con el modelo extendido se hace con otro protocolo (ver `pruebas_conjuntas/`).
3. **Resolución baja.** Con 6 muestras de validación cada acierto vale 16,7 puntos porcentuales.
4. **Margen estrecho.** Las muestras de ataque se clasifican con probabilidad de ataque cercana a 0,50 frente a 0,35 para Normal. De las 28 trazas de ataque de los cuatro IED, solo 9 difieren de la captura normal, y lo hacen en 1 a 5 paquetes de 1800.

## Contenido

| Carpeta o archivo | Contenido |
|---|---|
| `resultados/paper_100_seed3_start0/` | Corrida que reproduce el 100 % (matriz de confusión, historia, predicciones y `derivacion.json` con las probabilidades) |
| `resultados/verif_determinismo/` | La misma configuración repetida. Da el mismo resultado, lo que confirma que es reproducible |
| `resultados/fig2_interval.csv` | Barrido del intervalo de adquisición, 18 intervalos por 8 semillas (0 a 7) |
| `resultados/fig3_start_final.csv` | Barrido del índice inicial, 111 índices por 7 semillas (0 a 6), paso de 10 |
| `resultados/figuras_paper/` | Figuras 2 a 5 equivalentes a las del artículo |
| `modelos/` | Pesos, normalización y partición de las dos corridas |

## Cómo se regenera

Desde `codigo/` (ver `codigo/README.md`).

```
python paper_grid.py --modos paper29 --balances oversample --seeds 0-7 --starts 0 --windows 100 200 300 400 500 600 700 800 900 1000 1100 1200 1300 1400 1500 1600 1700 1800 --out fig2_interval.csv
python paper_grid.py --modos paper29 --balances oversample --seeds 0-6 --starts 0-1100:10 --windows 700 --out fig3_start_final.csv
python paper_figures.py --fig2-csv ../pruebas_pacheco/resultados/fig2_interval.csv --fig3-csv ../pruebas_pacheco/resultados/fig3_start_final.csv --run ../pruebas_pacheco/resultados/paper_100_seed3_start0
python paper_figures.py --estilo paper --fig2-csv ../pruebas_pacheco/resultados/fig2_interval.csv --fig3-csv ../pruebas_pacheco/resultados/fig3_start_final.csv
```

La última línea genera las versiones `_fiel`.

Cada corrida guarda un resumen del código que la produjo. Para volver a evaluarla con el código actual se usa `evaluate.py --run-id <corrida> --allow-code-change`.
