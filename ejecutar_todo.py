"""Ejecuta todo el proyecto ECOBICI, notebook por notebook, y guarda cada uno con sus salidas.

Uso (desde la carpeta del repositorio):
    python ejecutar_todo.py                 # MODO final, E6 desde la caché verificada (≈13 min la 1.ª vez; segundos después)
    python ejecutar_todo.py --dev           # modo desarrollo (pocas réplicas, solo para revisar código)
    python ejecutar_todo.py --sin-cache     # recalcula E6 resolviendo todos los MILP (≈1 h en 2 núcleos; resultados idénticos)
    python ejecutar_todo.py 04 05           # solo los notebooks indicados (las fases previas se preparan solas desde caché)
    python ejecutar_todo.py --sin-jupyter   # todo en un solo proceso de Python, sin Jupyter: resultados en la terminal,
                                            # figuras y tablas en salidas_final_<modo>/ (los .ipynb no se modifican)
Las opciones se combinan, p. ej.: python ejecutar_todo.py --sin-jupyter --dev
"""
import os, subprocess, sys, time
from ecobici_runner import ORDEN, ejecutar_sin_jupyter

args = sys.argv[1:]
env = dict(os.environ)
env.setdefault('ECOBICI_MODO', 'dev' if '--dev' in args else 'final')
if '--sin-cache' in args:
    env['ECOBICI_E6_MODO'] = 'recalcular'
sel = [a for a in args if not a.startswith('--')]
notebooks = [n for n in ORDEN if not sel or any(n.startswith(s) for s in sel)]
t_total = time.time()
if '--sin-jupyter' in args:
    os.environ.update(env)
    ejecutar_sin_jupyter(notebooks)
    print(f'Proyecto completo en {time.time() - t_total:.0f} s. Figuras y tablas en salidas_final_{env["ECOBICI_MODO"]}/.')
    sys.exit(0)
for nb in notebooks:
    t0 = time.time(); print(f'▶ {nb} …', flush=True)
    r = subprocess.run([sys.executable, '-m', 'jupyter', 'nbconvert', '--to', 'notebook', '--execute', '--inplace',
                        '--ExecutePreprocessor.timeout=-1', nb], env=env)
    if r.returncode != 0:
        sys.exit(f'✗ {nb} falló (código {r.returncode}). Revise el error dentro del notebook.')
    print(f'  ✓ {time.time() - t0:.0f} s', flush=True)
print(f'Proyecto completo en {time.time() - t_total:.0f} s. Figuras y tablas en salidas_final_{env["ECOBICI_MODO"]}/.')
