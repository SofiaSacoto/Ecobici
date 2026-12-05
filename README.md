# ECOBICI — Redistribución de bicicletas bajo incertidumbre

Modelo de colas M/M/1/K, cadena de Markov en tiempo continuo, optimización (φ, ψ) y MILP rodante (E6), y **simulación de eventos discretos** Monte Carlo para diez estaciones de ECOBICI (CDMX). Se calibra con mayo de 2026 y se valida fuera de muestra con enero de 2026. El reporte completo está en `REPORTE_FINAL_ECOBICI.pdf`.

## Estructura

| Archivo | Contenido |
|---|---|
| `00_configuracion.ipynb` | Modo (`final`/`dev`), cachés, carpetas de salida, cronómetro |
| `01_fase1_datos_exploracion.ipynb` | Fase 1: carga, limpieza, filtros, corredores, franjas y estaciones críticas |
| `02_fase2_modelo_matematico.ipynb` | Fase 2: M/M/1/K, validación Poisson, CTMC transitoria, diagnóstico sin política |
| `03_fase3_servicio_optimizacion.ipynb` | Fase 3: (φ, ψ), inventario objetivo, red, E0–E5, E6 (MILP), pruebas y grafos |
| `04_fase4_simulacion_comparacion.ipynb` | Fase 4: simulador de eventos discretos, auditoría de la caché, mayo, α, enero, anatomía de E6 |
| `05_fase5_impacto_conclusiones.ipynb` | Fase 5: costos ilustrativos, c_p, sensibilidad, CO₂, conclusiones |
| `06_anexo_rendimiento.ipynb` | Tiempos por fase, uso de caché y MILP resueltos |
| `ecobici_runner.py` | Encadena los notebooks (cada uno prepara en silencio las fases anteriores) |
| `ejecutar_todo.py` | Ejecuta todo el proyecto con un solo comando |
| `archivos_de_estudio/` | `2026-01.csv`, `2026-05.csv` (viajes de ECOBICI) y `coordenadas_estaciones.csv` |
| `e6_precalculado_V8/` | Caché verificada (md5) de las 1,266 simulaciones de E6; opcional |
| `requirements.txt`, `.gitignore`, `.gitattributes` | Dependencias, exclusiones y Git LFS para los CSV |

Cada notebook de fase empieza con

```python
from ecobici_runner import preparar
preparar('04_fase4_simulacion_comparacion.ipynb', globals())
```

que ejecuta **en silencio** la configuración y las fases anteriores (sin mostrar ni guardar sus figuras) y apoyándose en las cachés. Por eso cualquier notebook se puede abrir y ejecutar solo, con *Run All*, sin correr antes los demás.

## Qué subir a GitHub

```
ecobici/
├── README.md
├── requirements.txt
├── .gitignore
├── .gitattributes
├── ecobici_runner.py
├── ejecutar_todo.py
├── 00_configuracion.ipynb … 06_anexo_rendimiento.ipynb   (los 7 notebooks)
├── REPORTE_FINAL_ECOBICI.pdf                             (opcional)
├── archivos_de_estudio/
│   ├── coordenadas_estaciones.csv
│   ├── 2026-01.csv        (93 MB, con Git LFS)
│   └── 2026-05.csv        (99 MB, con Git LFS)
└── e6_precalculado_V8/    (5.3 MB; recomendado)
```

**No se suben** (los excluye `.gitignore` y se regeneran solos): `cache_ecobici_*/`, `cache_analisis_*/`, `cache_datos/`, `salidas_final_*/`.

Los CSV pesan menos que el límite de 100 MB por archivo de GitHub, pero quedan muy cerca. Por eso se recomienda subirlos con Git LFS:

```bash
git lfs install
git add .gitattributes archivos_de_estudio/*.csv
```

Otra opción es no subirlos y descargarlos de los datos abiertos de ECOBICI (enero y mayo de 2026) en `archivos_de_estudio/`.

Si no se sube `e6_precalculado_V8/`, hay que ejecutar con `--sin-cache`: los resultados son idénticos, pero tarda más.

## Cómo ejecutar el proyecto completo

```bash
git clone <url-del-repositorio> ecobici && cd ecobici
pip install -r requirements.txt
python ejecutar_todo.py
```

`ejecutar_todo.py` ejecuta los siete notebooks en orden con Jupyter (`nbconvert`) y guarda cada uno con sus salidas. Las figuras y tablas quedan en `salidas_final_final/`.

| Comando | Qué hace |
|---|---|
| `python ejecutar_todo.py` | Modo final, E6 leída de la caché verificada |
| `python ejecutar_todo.py --sin-cache` | Recalcula E6 resolviendo todos los MILP (≈1 h en 2 núcleos; resultados idénticos) |
| `python ejecutar_todo.py --dev` | Modo desarrollo: pocas réplicas, solo para revisar el código (no para inferir) |
| `python ejecutar_todo.py 04 05` | Solo los notebooks indicados (las fases previas se preparan solas) |
| `python ejecutar_todo.py --sin-jupyter` | Todo en un solo proceso de Python, sin Jupyter: resultados en la terminal, figuras y tablas en `salidas_final_<modo>/`. Los `.ipynb` no se modifican |

**Desde Jupyter o VS Code**, abra cualquier notebook y use *Run All*. Para el recorrido completo, ejecútelos en orden (00 → 06). Como las cachés se comparten, a partir del segundo notebook la preparación tarda segundos.

**Variables de entorno opcionales** (antes de ejecutar):

- `ECOBICI_MODO=final|dev`
- `ECOBICI_E6_MODO=congelado|recalcular`
- `ECOBICI_INCLUIR_E6=True|False`
- `ECOBICI_E6_EN_ENERO=True|False`
- `ECOBICI_GENERAR_TRAZA_E6=True` (re-simula E6 registrando cada movimiento)

## Tiempos medidos (equipo de 2 núcleos, datos reales)

| Ejecución | Tiempo |
|---|---|
| Primera vez, entorno limpio, notebooks por separado (`python ejecutar_todo.py`) | **822 s (13.7 min)**: 00 → 0 s, 01 → 25 s, 02 → 32 s, 03 → 203 s, 04 → 515 s, 05 → 24 s, 06 → 23 s |
| Con las cachés ya creadas, cada notebook por separado | 12–24 s cada uno |
| Con las cachés ya creadas, todo en un proceso (`--sin-jupyter`) | 55 s |
| Sin ninguna caché (`--sin-cache`, resolviendo todos los MILP) | ≈58 min (3,473 s medidos con el notebook único) |

Los 7 notebooks se ejecutaron sin errores y reproducen exactamente los resultados del reporte. Por ejemplo, en viajes perdidos por día en mayo: E0 = 200.1, E6 α=240 = 61.8, E6 α=240 + brigadas = 56.8.

## Simulación de eventos discretos

La función `simular_dia_C` (notebook 04, celda 4.1) simula un día de 05:00 a 24:00 con una lista de eventos (`heapq`) ordenada por (tiempo, prioridad, secuencia). Los eventos son:

- operaciones de camioneta (prioridad 0);
- retiros, devoluciones desde la red y llegadas de viajes internos (prioridad 1);
- decisiones cada 15 min (prioridad 2);
- inicio y fin de brigadas (prioridad 3).

En cada decisión y al final del día se audita la conservación de bicicletas. `generar_dia` usa la semilla (2026, día), así que todas las estrategias ven los mismos viajes (números aleatorios comunes). Es el mismo simulador del notebook V9 con validación de enero (módulo C.1); solo se agregó un registro opcional de movimientos, desactivado por omisión.
