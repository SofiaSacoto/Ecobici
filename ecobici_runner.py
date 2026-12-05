"""Une los notebooks por fase del proyecto ECOBICI.

Cada notebook de fase empieza con:

    from ecobici_runner import preparar
    preparar('03_fase3_servicio_optimizacion.ipynb', globals())

`preparar` ejecuta EN SILENCIO (sin mostrar ni guardar tablas o figuras) la configuración y todas las fases anteriores,
dentro del mismo espacio de nombres, para que el notebook tenga las variables y funciones que necesita. Gracias a las
cachés del proyecto, re-ejecutar las fases previas toma segundos después de la primera vez. Si el notebook ya se ejecutó
en este mismo kernel (por ejemplo, desde un notebook anterior), no repite nada.
"""
import contextlib, io, json, os, time
from pathlib import Path

ORDEN = [
    '00_configuracion.ipynb',
    '01_fase1_datos_exploracion.ipynb',
    '02_fase2_modelo_matematico.ipynb',
    '03_fase3_servicio_optimizacion.ipynb',
    '04_fase4_simulacion_comparacion.ipynb',
    '05_fase5_impacto_conclusiones.ipynb',
    '06_anexo_rendimiento.ipynb',
]
MARCA = '# ============ PREPARACIÓN'   # encabezado de la celda de preparación de cada notebook (no se re-ejecuta)
DIR = Path(__file__).resolve().parent


def _celdas_codigo(nombre):
    nb = json.load(open(DIR / nombre, encoding='utf-8'))
    for c in nb['cells']:
        if c['cell_type'] == 'code':
            src = ''.join(c['source'])
            if src.lstrip().startswith(MARCA):
                continue
            yield src


def preparar(nombre, g):
    """Ejecuta en silencio, en el espacio de nombres `g`, los notebooks anteriores a `nombre` en ORDEN."""
    assert nombre in ORDEN, f"{nombre} no está en ORDEN"
    hechos = g.setdefault('_NOTEBOOKS_LISTOS', [])
    previos = [n for n in ORDEN[:ORDEN.index(nombre)] if n not in hechos]
    if not previos:
        print('Fases previas ya disponibles en este kernel.'); return
    os.chdir(DIR)                                   # las rutas de datos y cachés son relativas a la carpeta del proyecto
    t0 = time.perf_counter(); buf = io.StringIO()
    g.setdefault('SILENCIO', [False]); g['SILENCIO'][0] = True
    try:
        for n in previos:
            with contextlib.redirect_stdout(buf):
                for k, src in enumerate(_celdas_codigo(n)):
                    exec(compile(src, f'<{n}, celda {k + 1}>', 'exec'), g)
            hechos.append(n)
    except Exception:
        print(buf.getvalue()[-3000:]); raise
    finally:
        g['SILENCIO'][0] = False
    hechos.append(nombre)
    print(f"Preparado: {', '.join(previos)} ejecutados en silencio en {time.perf_counter() - t0:.0f} s "
          f"(MODO={g.get('MODO')}, E6_MODO={g.get('E6_MODO', os.environ.get('ECOBICI_E6_MODO'))}).")


def ejecutar_sin_jupyter(notebooks=None):
    """Ejecuta los notebooks indicados (por omisión, todos) en UN solo proceso de Python, sin Jupyter.
    Los resultados impresos salen en la terminal y las figuras y tablas se guardan en salidas_final_<MODO>/.
    Los notebooks no se modifican (para guardarlos con sus salidas use Jupyter o `python ejecutar_todo.py`)."""
    import matplotlib
    matplotlib.use('Agg')
    os.chdir(DIR)
    sel = notebooks or ORDEN
    ultimo = max(ORDEN.index(n) for n in sel)
    g = {'__name__': '__main__'}
    for n in ORDEN[:ultimo + 1]:
        if n not in sel:
            continue
        if ORDEN.index(n) > 0:
            preparar(n, g)                          # fases previas no seleccionadas: en silencio
        t0 = time.perf_counter(); print(f'\n▶ {n}', flush=True)
        for k, src in enumerate(_celdas_codigo(n)):
            exec(compile(src, f'<{n}, celda {k + 1}>', 'exec'), g)
        listos = g.setdefault('_NOTEBOOKS_LISTOS', [])
        if n not in listos:
            listos.append(n)
        print(f'  ✓ {n}: {time.perf_counter() - t0:.0f} s', flush=True)
