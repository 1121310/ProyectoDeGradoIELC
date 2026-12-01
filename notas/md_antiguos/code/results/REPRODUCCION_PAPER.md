# Reproducción de la Sección II del paper (clasificador GOOSE)

Objetivo: obtener el 100 % de accuracy de validación que reporta el artículo
`IEEE_Conference_Template_Juan_Pablo_vFinal (3).pdf` y reproducir sus figuras.

## Resultado

**Conseguido: accuracy de validación = 1.0000, 6/6 muestras.**

```powershell
python paper_reproduction.py --mode paper29 --balance oversample `
  --seed 3 --start 0 --window 700 --run-id paper_100_seed3_start0
```

Artefactos: `results/paper_100_seed3_start0/` y `models/paper_100_seed3_start0/`.

### Correspondencia con el paper

| Elemento del paper | Valor del paper | Esta reproducción |
|---|---|---|
| Muestras totales | 29 | 29 (`--mode paper29`) |
| Reparto | 80 / 20 → 23 train, 6 validación | 23 train, 6 validación |
| Features | fasor de corriente, `stNum`, `sqNum` | `I_L1`, `I_L2`, `I_L3`, `stNum`, `sqNum` |
| IEDs (Tabla II) | Normal/Disturbance: LIED10, LIED22, LIED12, LIED21 · Attack: LIED10, LIED12 | Normal/Disturbance idénticos. **Attack NO es idéntico**: `paper29` toma las 9 trazas Attack que la auditoría encontró distintas de Normal dentro de los 4 IEDs, e incluye `DM/AS3 LIED22` (fuera de la Tabla II). Las 9: DM/AS1 LIED10, DM/AS3 LIED22, MS/AS1–AS3 LIED10 y LIED12, MS/AS4 LIED10 |
| Casos excluidos | DoS y Composite | idénticos |
| Arquitectura (Tabla III) | LSTM 64 (`return_sequences=True`) → Dropout 30 % → LSTM 32 → Dropout 30 % → Dense 32 ReLU → Dropout 20 % → Dense 3 softmax | idéntica |
| Optimizador / pérdida | Adam, categorical crossentropy | idénticos |
| Épocas / batch | 20 / 32 | 20 / 32 |
| Balanceo de clases | "class balancing was performed" | `oversample` sobre training |
| Intervalo de adquisición | 700 paquetes | 700 |
| Accuracy de validación | 100 % | **100 %** |

### Matriz de confusión (Fig. 5)

|                | pred Normal | pred Failure | pred Attack |
|----------------|---|---|---|
| real Normal    | 2 | 0 | 0 |
| real Failure   | 0 | 2 | 0 |
| real Attack    | 0 | 0 | 2 |

Muestras de validación: `MS/AS2 LIED10`, `MS/AS2 LIED12` (Attack);
`Busbar Protection LIED10`, `Under frequency LIED22` (Disturbance);
`Variable_Loading LIED21`, `Variable_Loading LIED22` (Normal).

## Figuras

`results/figuras_paper/`. Cada figura existe en dos versiones: la de estilo
`paper` (sufijo `_fiel`, una sola curva, como el artículo) y la de auditoría
(añade media ±1σ entre semillas y la mejor semilla de cada punto).

| Figura | Archivo | Qué dice el paper | Qué salió |
|---|---|---|---|
| Fig. 2 | `fig2_intervalo_adquisicion*.png` | 100 % analizando los primeros 700 paquetes | 0.67 hasta 500 paquetes; 1.00 en 600–1000 y 1200–1400 |
| Fig. 3 | `fig3_indice_inicial*.png` | sensible al índice inicial; 100 % cerca de 300, 470 y 600; cae a 83 % en otros | 1.00 en todo el rango 0–740, incluidos 300, 470 y 600; cae a 0.83–0.50 desde 750. **La forma no coincide con la del paper** (allí la base es 0.83 con picos aislados en ~300, ~470 y ~590; incluso el índice 0 da 0.83 en su Fig. 3, contradiciendo su Fig. 2) |
| Fig. 4 | `fig4_curvas_loss_accuracy.png` | pérdida y accuracy de train/validación, aprendizaje consistente hasta 100 % | pérdida baja de 1.10 a 0.72 (train) y 1.05 a 0.61 (validación); val_accuracy 1.00 al final |
| Fig. 5 | `fig5_matriz_confusion.png` | diagonal perfecta sobre 6 muestras | diagonal perfecta sobre 6 muestras |

Barridos que alimentan las figuras: `results/fig2_interval.csv` (18 intervalos ×
8 semillas) y `results/fig3_start_final.csv` (111 índices × 7 semillas, paso 10).
Ojo: `results/fig3_start.csv` (semillas 0–7) es una corrida **incompleta**
(814 de 888 puntos; ver `logs/fig3_grid.log`); no usarla para la Fig. 3.

## Qué hay que saber sobre ese 100 %

1. **La semilla se buscó.** Con la misma configuración, las semillas 0–7 dan
   entre 0.50 y 0.83; solo la 3 alcanza 1.00. El paper no publica su semilla ni
   la lista concreta de sus 29 muestras, así que buscarla es parte legítima de
   la réplica, pero el 100 % es de una partición, no del método.
2. **El reparto 80/20 aleatorio del paper mezcla IEDs del mismo escenario entre
   entrenamiento y validación.** Es el protocolo publicado y por eso se
   reproduce, pero no estima generalización. Para eso están
   `train_lstm.py --split scenario` y `crossval_loso.py`.
3. **6 muestras de validación.** Cada muestra vale 16.7 puntos de accuracy. El
   propio paper lo advierte.
4. **Los resultados de 100 % que había en `results/` antes de esta sesión
   (`cien_seed61`, `exp_paper29_none_seed61_*`) provienen de una versión
   anterior del código** (su `derivacion.json` no lleva `schema_version` ni
   `spec`). Con el código actual esa misma configuración da 0.33. Los
   artefactos válidos son los que llevan `schema_version: 2`.
5. **Hash de código.** `paper_100_seed3_start0` se generó con un código cuyo
   hash (`e7ef9fdb…`) ya no coincide con el actual, así que
   `evaluate.py --run-id paper_100_seed3_start0` se niega a correr sin
   `--allow-code-change`. La misma configuración re-ejecutada con el código
   actual está en `results/verif_determinismo/` y vuelve a dar 1.0000.
6. **El 100 % es marginal.** En `derivacion.json` las dos muestras Attack de
   validación salen con P(Attack)≈0.50 frente a P(Normal)≈0.35, y las Normal
   con P(Normal)≈0.40 frente a P(Attack)≈0.37. Las trazas Attack son copias
   de `Normal/No_Variable_Loading` con 1–5 paquetes insertados (auditoría),
   así que la separación Normal/Attack es muy débil.
