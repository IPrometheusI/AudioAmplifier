#!/usr/bin/env python3
"""Dibuja las gráficas del README a partir de resultados/. Requiere numpy y matplotlib.

    python3 validar.py && python3 graficas.py
"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, '..', '..', 'docs', 'images')
RESUMEN = json.load(open(os.path.join(AQUI, 'resultados', 'resumen.json'), encoding='utf-8'))

V2, V1, OTRA = '#257de0', '#f47230', '#00b894'   # la v1 siempre va en naranja
TINTA, GRIS, REJILLA = '#191919', '#666666', '#e4e4e4'

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'DejaVu Sans'], 'font.size': 12,
    'text.color': TINTA, 'axes.labelcolor': GRIS, 'xtick.color': GRIS, 'ytick.color': GRIS,
    'axes.edgecolor': REJILLA, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False,
    'axes.grid': True, 'grid.color': REJILLA, 'grid.linewidth': .8, 'axes.axisbelow': True,
    'xtick.major.size': 0, 'ytick.major.size': 0, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round',
    'legend.frameon': False, 'legend.fontsize': 11.5,
})


def datos(ensayo):
    return np.genfromtxt(os.path.join(AQUI, 'resultados', ensayo + '.csv'), delimiter=',', skip_header=1)


def num(x, decimales=None):
    """Número con coma decimal y signo menos tipográfico."""
    t = f'{x:g}' if decimales is None else f'{x:.{decimales}f}'
    return t.replace('-', '−').replace('.', ',')


def lienzo(titulo, x, y, filas=1):
    fig, ejes = plt.subplots(filas, 1, figsize=(6, 4), sharex=True, layout='constrained')
    fig.suptitle(titulo, x=.02, ha='left', fontsize=14, fontweight='bold')
    for e in np.atleast_1d(ejes):
        e.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
        e.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
    np.atleast_1d(ejes)[-1].set_xlabel(x)
    if y:
        ejes.set_ylabel(y)
    return fig, ejes


def marcas(eje, valores, textos):
    eje.set_major_locator(FixedLocator(valores))
    eje.set_minor_locator(NullLocator())
    eje.set_major_formatter(FuncFormatter(lambda v, i: textos[i]))


def referencia(e, texto, y=None, x=None, **donde):
    (e.axhline(y, color=GRIS, lw=1.5, ls=(0, (4, 2.7)), zorder=1) if x is None else
     e.axvline(x, color=GRIS, lw=1.5, ls=(0, (4, 2.7)), zorder=3))
    e.annotate(texto, color=GRIS, fontsize=11, **donde)


def punto(e, x, y, texto, color, dx, dy, **k):
    e.plot(x, y, 'o', ms=9, color=color, mec='white', mew=1.5, zorder=5, clip_on=False)
    e.annotate(texto, (x, y), xytext=(dx, dy), textcoords='offset points', fontsize=12, fontweight='bold', zorder=6, **k)


def guarda(fig, nombre):
    fig.savefig(os.path.join(SALIDA, f'v2_{nombre}.png'), dpi=200, facecolor='white', metadata={'Software': None})
    plt.close(fig)


def distorsion():
    v2, v1 = datos('potencia')[:, [4, 5]], datos('version1')[:, [1, 2]]
    p2, p1 = RESUMEN['potencia']['tip']['P10'] * 1e3, RESUMEN['version1']['12']['P10'] * 1e3
    fig, e = lienzo('Distorsión según la potencia', 'Potencia en el parlante', 'THD')
    e.set(xscale='log', yscale='log', xlim=(1, 2000), ylim=(.08, 100))
    e.plot(*v1.T, color=V1, label='Versión 1, 12 V')
    e.plot(*v2.T, color=V2, label='Versión 2, 9 V')
    referencia(e, 'THD del 10 %', y=10, xy=(1.1, 11.5))
    punto(e, p1, 10, f'{num(p1, 0)} mW', TINTA, -8, 9, ha='right')
    punto(e, p2, 10, f'{num(p2 / 1e3, 2)} W', TINTA, -9, 9, ha='right')
    marcas(e.xaxis, [1, 10, 100, 1000], ['1 mW', '10 mW', '100 mW', '1 W'])
    marcas(e.yaxis, [.1, 1, 10, 100], ['0,1 %', '1 %', '10 %', '100 %'])
    e.legend(loc='upper left')
    guarda(fig, 'distorsion')


def ondas():
    t, limpia, recortada = datos('ondas').T
    pot = {f[0]: (f[4] / 1e3, f[5]) for f in datos('potencia')}
    fig, e = lienzo('Señal en el parlante, tono de 1 kHz', 'Tiempo (ms)', 'Tensión (V)')
    for y, a, c in ((recortada, .45, OTRA), (limpia, .28, V2)):
        e.plot(t, y, color=c, label=f'Entrada de {num(a)} V: {num(pot[a][0], 2)} W, THD {num(pot[a][1], 0)} %')
    e.set(xlim=(0, 2), ylim=(-4.2, 4.2), yticks=range(-4, 5, 2), xticks=[0, .5, 1, 1.5, 2])
    fig.legend(*e.get_legend_handles_labels(), loc='outside lower left', ncols=1)
    guarda(fig, 'ondas')


def musica():
    t, entrada, parlante = datos('musica').T
    fig, (a, b) = lienzo('Señal de prueba con seis tonos', 'Tiempo (ms)', None, 2)
    a.plot(t, entrada * 1e3, color=GRIS, lw=1.4)
    b.plot(t, parlante, color=V2, lw=1.4)
    a.set(ylabel='Entrada (mV)', ylim=(-250, 250), yticks=[-200, 0, 200])
    b.set(ylabel='Parlante (V)', ylim=(-2.5, 2.5), yticks=[-2, 0, 2], xlim=(0, 100))
    fig.align_ylabels()
    guarda(fig, 'musica')


def frecuencia():
    f, resistencia, parlante = datos('frecuencia').T
    r = RESUMEN['frecuencia']['8ohm']
    fig, e = lienzo('Respuesta en frecuencia', 'Frecuencia', 'Ganancia (dB)')
    e.set(xscale='log', xlim=(5, 1e6), ylim=(0, 24), yticks=range(0, 25, 6))
    e.plot(f, parlante, color=OTRA, label='Modelo de parlante real')
    e.plot(f, resistencia, color=V2, label='Resistencia de 8 Ω')
    y3 = r['g1k'] - 3.0103
    referencia(e, '−3 dB', y=y3, xy=(1000, y3 - 1.7), ha='center')
    punto(e, r['fl'], y3, f"{num(r['fl'], 0)} Hz", TINTA, 10, -16)
    punto(e, r['fh'], y3, f"{num(r['fh'] / 1e3, 0)} kHz", TINTA, -10, -16, ha='right')
    marcas(e.xaxis, [10, 100, 1e3, 1e4, 1e5, 1e6], ['10 Hz', '100 Hz', '1 kHz', '10 kHz', '100 kHz', '1 MHz'])
    e.legend(loc='lower center')
    guarda(fig, 'frecuencia')


def volumen():
    pos, g = datos('volumen')[:, :2].T
    g = g - g[-1]
    fig, e = lienzo('Recorrido de la perilla', 'Giro de la perilla', 'Volumen respecto al máximo (dB)')
    e.plot(pos, g, 'o-', ms=4, color=V2)
    e.set(xlim=(-4, 104), ylim=(-80, 4), yticks=range(-80, 1, 20))
    punto(e, 0, g[0], f'{num(g[0], 0)} dB', TINTA, 11, -4)
    punto(e, 50, g[10], f'{num(g[10], 0)} dB', TINTA, 0, -20, ha='center')
    marcas(e.xaxis, [0, 25, 50, 75, 100], ['0 %', '25 %', '50 %', '75 %', '100 %'])
    guarda(fig, 'volumen')


def reposo():
    nominal, placas = datos('reposo')[0, 4], datos('reposo')[1:, 4]
    fig, e = lienzo(f'Corriente en silencio de {len(placas)} placas simuladas', 'Corriente de reposo de Q3 (mA)', 'Placas')
    n, _, _ = e.hist(placas, bins=np.arange(2, 27, 2), color=V2, edgecolor='white', linewidth=2)
    assert n.sum() == len(placas), 'hay placas fuera de los límites de la gráfica'
    e.grid(axis='x', visible=False)
    e.set(xlim=(0, 28), xticks=range(0, 29, 4), ylim=(0, 80))
    referencia(e, f'Diseño nominal: {num(nominal, 1)} mA', x=nominal, xy=(nominal + .5, 74))
    guarda(fig, 'reposo')


if __name__ == '__main__':
    os.makedirs(SALIDA, exist_ok=True)
    for grafica in (distorsion, ondas, musica, frecuencia, volumen, reposo):
        grafica()
