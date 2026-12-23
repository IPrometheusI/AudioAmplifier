#!/usr/bin/env python3
"""Valida la v2 del amplificador en ngspice y compara el circuito simulado con el esquemático de KiCad.

Uso:  python3 validar.py            todos los ensayos (termina con error si algo no cumple)
      python3 validar.py potencia   solo los ensayos indicados
"""
import csv, fcntl, json, math, os, random, re, subprocess, sys, tempfile, time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(AQUI, 'resultados')
SCH = os.path.join(AQUI, '..', 'PCB', 'amplificador.kicad_sch')
V1 = os.path.join(AQUI, '..', '..', 'v1', 'simulacion', 'amplificador.spice')
CLI = os.environ.get('KICAD_CLI', '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
HILOS = int(os.environ.get('HILOS', max(2, min(8, (os.cpu_count() or 4) - 2))))
RL, RE = 8.0, 0.68
# hFE a 150 mA: 40 (mínimo de ST), 113 (típico del modelo) y 250 (máximo). BC547C: 420 a 800.
HFE = {'min': dict(bf1=420, bfn=50, bfp=50), 'tip': {}, 'max': dict(bf1=800, bfn=315, bfp=315)}
PARLANTE = 'Re spk w 6.5\nLe w m 0.4m\nRm m 0 30\nLm m 0 20m\nCm m 0 250u\n'
db = lambda x: 20 * math.log10(max(abs(x), 1e-30))
R, FALLOS, N = {}, [], [0]


def cumple(cond, texto):
    N[0] += 1
    if not cond: FALLOS.append(texto); print('   NO CUMPLE:', texto)
    return bool(cond)

def guarda(nombre, cab, filas):
    with open(f'{RES}/{nombre}.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(cab)
        w.writerows([[f'{v:.6g}' if isinstance(v, float) else v for v in x] for x in filas])

def corre(texto, t=300):
    with tempfile.TemporaryDirectory() as d:
        open(f'{d}/c.cir', 'w').write(texto)
        p = subprocess.run(['ngspice', '-b', 'c.cir'], cwd=d, capture_output=True, text=True, timeout=t)
        if not os.path.exists(f'{d}/s.txt'): raise RuntimeError((p.stdout + p.stderr)[-2500:])
        return np.array([[float(v) for v in l.split()] for l in open(f'{d}/s.txt') if l.strip()])

def ng(cuerpo, control, params=None, ajustes=None, opciones='reltol=1e-4', lazo=False):
    """Simula la placa. params = parámetros de modelos.lib; ajustes = {referencia: valor nuevo}. Devuelve s.txt."""
    lib = open(f'{AQUI}/modelos.lib').read(); s = open(f'{AQUI}/amplificador.inc').read()
    for k, v in (params or {}).items(): lib, n = re.subn(rf'(?m)^(\.param .*\b{k}=)\S+', rf'\g<1>{v}', lib); assert n == 1, k
    for ref, val in (ajustes or {}).items(): s, n = re.subn(rf'(?m)^({ref} \S+ \S+) \S+$', rf'\g<1> {val}', s); assert n == 1, ref
    if lazo: s = s.replace('R4 out b1 22k', 'Lz out rx 1g\nCz vt rx 1g\nVt vt 0 dc 0 ac 1\nR4 rx b1 22k'); assert 'Lz' in s  # abre la realimentación solo en alterna
    return corre(f'* amplificador v2\n{lib}{s}{cuerpo}\n.options {opciones}\n.control\nset wr_singlescale\n{control}\nquit\n.endc\n.end\n')

def par(f, casos):
    with ThreadPoolExecutor(HILOS) as ex: return list(ex.map(f, casos))

CARGA = f'RL spk 0 {RL:g}\n'
def fuente(v=9, r=0.1): return f'Vb vb 0 {v}\nRb vb vin {r}\n'
def senal(vrms=0, f=1e3, ac=0, lados='lr'):
    """Fuente estéreo con 100 ohm de salida. vrms es la tensión eficaz en cada canal."""
    return ''.join(f'Vs{l} s{l} 0 dc 0 ac {ac if l in lados else 0} sin(0 {vrms * 2**.5 if l in lados else 0:.6g} {f:g})\nRs{l} s{l} in_{l} 100\n' for l in 'lr')
def tran(v, ciclos=10, f=1e3, asienta=60e-3, n=500):
    """Régimen permanente: descarta el asentamiento y guarda ciclos completos con n muestras cada uno."""
    h = 1 / f / n; return f'tran {h:g} {asienta + ciclos / f:g} {asienta:g} {h:g}\nlinearize {v}\nwrdata s.txt {v}'
def armonicos(y, ciclos, k=20):
    y = np.asarray(y[:-1]); q = 2 * np.abs(np.fft.rfft(y)) / len(y); return np.array([abs(y.mean())] + [q[ciclos * i] for i in range(1, k + 1)])
def thd(h): return 100 * math.sqrt(sum(h[2:] ** 2)) / h[1]
OP = 'v(vcc) v(out) v(drv_p) v(drv_n) @q1[ic] @q2[ic] @q3[ic] @q4[ic] i(vb) v(b1) v(vbat)'
def reposo_en(params=None, ajustes=None, v=9, **k):
    d = ng(fuente(v, **k) + senal() + CARGA, f'op\nwrdata s.txt {OP}', params, ajustes)[0][-11:]
    return dict(zip(('vcc', 'out', 'drv_p', 'drv_n', 'ic1', 'ic2', 'iq', 'iq4', 'ib', 'b1', 'vbat'), d))
def en_senal(vrms, params=None, v=9, f=1e3, ajustes=None, carga=CARGA, r=0.1, lados='lr'):
    """Mide la salida con un tono: amplitud, potencia, distorsión, calor de Q3 y Q4 y corriente de la fuente."""
    d = ng(fuente(v, r) + senal(vrms, f, lados=lados) + carga, tran('v(spk) v(out) v(vcc) v(e3) v(e4) i(vb)', f=f), params, ajustes)
    h = armonicos(d[:, 1], 10); m = lambda x: float(np.mean(x[:-1])); i3, i4 = (d[:, 4] - d[:, 2]) / RE, (d[:, 2] - d[:, 5]) / RE
    return dict(vrms=vrms, vp=h[1], p=m(d[:, 1] ** 2) / RL, thd=thd(h), p3=m((d[:, 3] - d[:, 4]) * i3), p4=m(d[:, 5] * i4),
                ifuente=-m(d[:, 6]), max=float(d[:, 2].max()), min=float(d[:, 2].min()), ipico=float(abs(d[:, 1]).max() / RL), onda=d)
def potencia_al(x, lim):
    """Potencia a la que la distorsión llega a lim, por interpolación."""
    for a, b in zip(x, x[1:]):
        if a['thd'] < lim <= b['thd']: return a['p'] + (b['p'] - a['p']) * (lim - a['thd']) / (b['thd'] - a['thd'])


# ---------------------------------------------------------------- ensayos
def modelos():
    """BD139 y BD140 frente a la hoja de datos de ST: hFE, VBE y VCE(sat)."""
    filas = []
    def punto(c):
        q, caso, ic = c; s, k = (1, 'bfn') if q == 'BD139' else (-1, 'bfp'); bf = HFE[caso].get(k, 140)
        lib = re.sub(rf'\b{k}=\S+', f'{k}={bf}', open(f'{AQUI}/modelos.lib').read())
        # la base se ajusta con una fuente que impone la corriente de colector
        d = corre(f'* q\n{lib}Vc c 0 {2*s}\nBb 0 b I={1e-3*s}*({ic}-abs(i(Vc)))*1e3\nRb b 0 1e9\nQ1 c b 0 {q}\n.nodeset v(b)={0.7*s}\n.control\nset wr_singlescale\nop\nwrdata s.txt i(vc) v(b) @q1[ib]\nquit\n.endc\n.end\n')[0][-3:]
        return q, caso, ic, abs(d[0]) / abs(d[2]), abs(d[1])
    for q, caso, ic, h, vbe in par(punto, [(q, c, i) for q in ('BD139', 'BD140') for c in HFE for i in (.005, .15, .5)]):
        filas.append([q, caso, ic, h, vbe]); lo, hi = {.005: (25, 1e9), .15: (40, 255), .5: (25, 1e9)}[ic]
        cumple(lo <= h * 1.005 and h <= hi, f'{q} {caso}: hFE = {h:.0f} con {ic*1e3:.0f} mA')
        if ic == .5: cumple(vbe < 1, f'{q}: VBE = {vbe:.2f} V con 0,5 A')
    lib = open(f'{AQUI}/modelos.lib').read(); sat = {}
    for q, s in (('BD139', 1), ('BD140', -1)):
        d = corre(f'* q\n{lib}Ic 0 c {.5*s}\nIb 0 b {.05*s}\nQ1 c b 0 {q}\n.control\nset wr_singlescale\nop\nwrdata s.txt v(c)\nquit\n.endc\n.end\n')[0]
        sat[q] = abs(d[-1]); cumple(sat[q] < .5, f'{q}: VCE(sat) = {sat[q]:.2f} V')
    guarda('modelos', ['pieza', 'caso', 'Ic_A', 'hFE', 'VBE_V'], filas); R['modelos'] = dict(vcesat=sat, hfe={f'{q}_{c}_{int(i*1e3)}mA': h for q, c, i, h, _ in filas})

RES1 = dict(R1=1e3, R2=1e3, R3=1.5e3, R4=22e3, R5=4.7e3, R6=150, R7=150, R8=1.2e3, R9=1.5e3, R10=.68, R11=.68, R12=10, R13=4.7e3)
def azar(s):
    g = random.Random(s); u = g.uniform; t = u(10, 45)
    p = dict(bf1=u(420, 800), bfn=u(50, 315), bfp=u(50, 315), dv3=u(-.03, .03), dv4=u(-.03, .03), tq1=t, tq2=t, tq3=t, tq4=t, rpot=u(8e3, 12e3))
    return p, {r: v * u(.99, 1.01) for r, v in RES1.items()}, u(8.4, 9.6)
def reposo():
    """Punto de operación nominal y 300 placas al azar: tolerancias, hFE, VBE de +-30 mV, 10 a 45 °C y 8,4 a 9,6 V."""
    n = reposo_en(); filas = [['nominal', n['vcc'], n['out'], n['ic1'] * 1e3, n['iq'] * 1e3, -n['ib'] * 1e3]]
    y = par(lambda s: (lambda a: reposo_en(a[0], a[1], a[2]))(azar(s)), range(300))
    filas += [[i, d['vcc'], d['out'], d['ic1'] * 1e3, d['iq'] * 1e3, -d['ib'] * 1e3] for i, d in enumerate(y)]
    for i, d in enumerate(y):
        cumple(3.4 < d['out'] < 5.6, f"placa {i}: salida en reposo de {d['out']:.2f} V"); cumple(1.5e-3 < d['iq'] < 45e-3, f"placa {i}: reposo de {d['iq']*1e3:.1f} mA")
    q = lambda k, e=1: [min(d[k] for d in y) * e, max(d[k] for d in y) * e]; iq = sorted(d['iq'] * 1e3 for d in y)
    R['reposo'] = dict(vcc=n['vcc'], out=n['out'], b1=n['b1'], drv_p=n['drv_p'], drv_n=n['drv_n'], ic1_mA=n['ic1'] * 1e3, ic2_mA=n['ic2'] * 1e3, iq_mA=n['iq'] * 1e3, consumo_mA=-n['ib'] * 1e3,
                       out_rango=q('out'), iq_rango=q('iq', 1e3), iq_p5_p95=[iq[15], iq[284]], ic1_rango=q('ic1', 1e3))
    guarda('reposo', ['placa', 'VCC_V', 'salida_V', 'Ic_Q1_mA', 'reposo_mA', 'consumo_mA'], filas)

BARRIDO = [.01, .02, .035, .05, .075, .1, .125, .15, .175, .2, .225, .25, .265, .28, .3, .32, .34, .36, .4, .45, .5]
def potencia():
    """Barrido de la entrada a 1 kHz: potencia, distorsión y consumo con hFE mínima, típica y máxima, y con batería."""
    casos = [(c, a) for c in HFE for a in BARRIDO]; y = par(lambda c: en_senal(c[1], HFE[c[0]]), casos)
    X = {c: [d for (k, _), d in zip(casos, y) if k == c] for c in HFE}; r = {}
    for c, x in X.items():
        r[c] = dict(P1=potencia_al(x, 1), P10=potencia_al(x, 10), thd_50mW=float(np.interp(.05, [d['p'] for d in x], [d['thd'] for d in x])), thd_250mW=float(np.interp(.25, [d['p'] for d in x], [d['thd'] for d in x])),
                    ipico=max(d['ipico'] for d in x), vrms_P1=float(np.interp(potencia_al(x, 1), [d['p'] for d in x], [d['vrms'] for d in x])))
    cumple(r['tip']['P1'] > .5, f"potencia de {r['tip']['P1']*1e3:.0f} mW al 1 %"); cumple(r['min']['P10'] > .4, f"con hFE mínima, {r['min']['P10']*1e3:.0f} mW al 10 %")
    cumple(r['tip']['thd_50mW'] < .5, f"THD de {r['tip']['thd_50mW']:.2f} % a 50 mW"); cumple(all(v['ipico'] < 1.0 for v in r.values()), 'corriente de pico mayor que 1 A')
    # una frecuencia por década y pareja de salida desigual
    fr = par(lambda f: en_senal(.2, f=f), (100, 1e3, 5e3, 10e3)); r['thd_frec'] = {f: d['thd'] for f, d in zip((100, 1000, 5000, 10000), fr)}
    cumple(max(r['thd_frec'].values()) < 1.5, f"THD con la frecuencia: {r['thd_frec']}")
    des = par(lambda b: en_senal(.2, dict(bfn=b[0], bfp=b[1])), ((315, 50), (50, 315))); r['thd_desigual'] = max(d['thd'] for d in des); cumple(r['thd_desigual'] < 8, f"pareja desigual: THD de {r['thd_desigual']:.1f} %")
    b = X['tip'][[d['vrms'] for d in X['tip']].index(.28)]; r['mono_vp'] = en_senal(.2, lados='l')['vp'] / en_senal(.2)['vp']
    i1 = min(range(len(X['tip'])), key=lambda i: abs(X['tip'][i]['p'] - r['tip']['P1'])); e = X['tip'][i1]; r['rendimiento'] = e['p'] / (9 * e['ifuente']); r['consumo_P1_mA'] = e['ifuente'] * 1e3
    r['consumo_50mW_mA'] = float(np.interp(.05, [d['p'] for d in X['tip']], [d['ifuente'] for d in X['tip']])) * 1e3
    bat = par(lambda a: en_senal(a, r=2), BARRIDO[8:]); r['bateria_2ohm_P1'] = potencia_al(bat, 1)
    R['potencia'] = r
    guarda('potencia', ['entrada_Vrms'] + [f'{k}_{c}' for c in HFE for k in ('P_mW', 'THD_%', 'Vp')] + ['I_fuente_mA_tip'], [[a] + [v for c in HFE for v in (X[c][i]['p'] * 1e3, X[c][i]['thd'], X[c][i]['vp'])] + [X['tip'][i]['ifuente'] * 1e3] for i, a in enumerate(BARRIDO)])
    o = en_senal(.28)['onda']; o2 = en_senal(.45)['onda']; guarda('ondas', ['t_ms', 'V_0p28', 'V_0p45'], [[(p[0] - o[0][0]) * 1e3, p[1], q[1]] for p, q in list(zip(o, o2))[:1001:4]])

def frecuencia():
    """Respuesta de la entrada al parlante con 8 ohm y con un modelo de parlante, y con hFE mínima y máxima."""
    casos = [('8ohm', CARGA, {}), ('parlante', PARLANTE, {}), ('min', CARGA, HFE['min']), ('max', CARGA, HFE['max'])]
    y = {c[0]: ng(fuente() + senal(ac=1) + c[1], 'ac dec 40 1 10meg\nwrdata s.txt vdb(spk)', c[2]) for c in casos}; r = {}
    for k, d in y.items():
        f, g = d[:, 0], d[:, 1]; g1 = float(np.interp(1e3, f, g)); i = np.where(g > g1 - 3.0103)[0]
        cr = lambda a, b: float(f[a] * (f[b] / f[a]) ** ((g1 - 3.0103 - g[a]) / (g[b] - g[a])))
        r[k] = dict(g1k=g1, fl=cr(i[0] - 1, i[0]), fh=cr(i[-1] + 1, i[-1]), pico=float(g.max() - g1), g20k=float(np.interp(20e3, f, g) - g1), g50=float(np.interp(50, f, g) - g1))
        if k != 'parlante': cumple(r[k]['fl'] < 25 and r[k]['fh'] > 60e3, f"{k}: banda de {r[k]['fl']:.0f} Hz a {r[k]['fh']/1e3:.0f} kHz")
        cumple(r[k]['pico'] < 3, f"{k}: pico de {r[k]['pico']:.2f} dB")
    cumple(16 < r['8ohm']['g1k'] < 20, f"ganancia de {r['8ohm']['g1k']:.1f} dB"); R['frecuencia'] = r
    guarda('frecuencia', ['Hz', 'dB_8ohm', 'dB_parlante'], [[a[0], a[1], b[1]] for a, b in zip(y['8ohm'], y['parlante'])])

def volumen():
    """Recorrido de la perilla: atenuación en 21 posiciones, con el potenciómetro nominal y con +-20 %."""
    pos = [i / 20 for i in range(21)]; g = lambda c: float(ng(fuente() + senal(ac=1) + CARGA, 'ac lin 1 1k 1k\nwrdata s.txt vdb(spk)', dict(pos=c[0], rpot=c[1]))[0][-1])
    y = {r: par(g, [(p, r) for p in pos]) for r in (10e3, 8e3, 12e3)}; n = y[10e3]
    for r, v in y.items():
        for a, b in zip(v, v[1:]): cumple(b > a, f'volumen: la ganancia no crece con {r/1e3:.0f} k')
    mitad = n[10] - n[20]; cumple(-22 < mitad < -8, f'a mitad de recorrido, {mitad:.1f} dB'); cumple(n[0] - n[20] < -55, f'al mínimo, {n[0]-n[20]:.0f} dB')
    R['volumen'] = dict(maximo_dB=n[20], mitad_dB=mitad, minimo_dB=n[0] - n[20], cuarto_dB=n[5] - n[20], tres_cuartos_dB=n[15] - n[20])
    guarda('volumen', ['posicion_%', 'dB', 'dB_8k', 'dB_12k'], [[p * 100, a, b, c] for p, a, b, c in zip(pos, n, y[8e3], y[12e3])])

def estabilidad():
    """Escalón con varias cargas, incluida la capacidad de un cable largo, y las tres ganancias: sin oscilar."""
    cargas = {'8ohm': CARGA, 'parlante': PARLANTE, 'parlante+10nF': PARLANTE + 'Cx spk 0 10n\n', '8ohm+100nF': CARGA + 'Cx spk 0 100n\n', 'sin carga': 'RL spk 0 1meg\n'}; casos = [(c, h) for c in cargas for h in HFE]
    def uno(c):
        s = 'Vsl sl 0 pulse(0 0.1 60.1m 1u 1u 0.25m 0.5m)\nVsr sr 0 pulse(0 0.1 60.1m 1u 1u 0.25m 0.5m)\nRsl sl in_l 100\nRsr sr in_r 100\n'
        d = ng(fuente() + s + cargas[c[0]], 'tran 0.1u 60.6m 60m 0.1u\nlinearize v(out)\nwrdata s.txt v(out)', HFE[c[1]]); t, v = d[:, 0], d[:, 1]
        a, b = v[t < 60.09e-3].mean(), v[(t > 60.2e-3) & (t < 60.34e-3)].mean(); esc = v[(t > 60.1e-3) & (t < 60.34e-3)]; cola = v[(t > 60.30e-3) & (t < 60.34e-3)]
        ajuste = np.polyval(np.polyfit(np.arange(len(cola)), cola, 1), np.arange(len(cola)))
        return c, 100 * max(0, float((abs(esc - a).max() / abs(b - a) - 1))), float(abs(cola - ajuste).max())
    y = par(uno, casos)
    for c, sob, osc in y: cumple(osc < 2e-3, f'{c}: oscila {osc*1e3:.1f} mV'); cumple(sob < 40, f'{c}: sobreimpulso de {sob:.0f} %')
    R['estabilidad'] = dict(sobreimpulso_max=max(v[1] for v in y), oscilacion_mV=max(v[2] for v in y) * 1e3, casos=len(y))
    # ganancia de lazo: se abre la realimentación en R4 y se mide lo que vuelve a la salida
    def lazo(c):
        d = ng(fuente() + senal() + cargas[c[0]], 'ac dec 40 1 100meg\nlet a=real(-v(out)/v(rx))\nlet b=imag(-v(out)/v(rx))\nwrdata s.txt a b', HFE[c[1]], lazo=True)
        f, T = d[:, 0], d[:, 1] + 1j * d[:, 2]; m = 20 * np.log10(abs(T)); k = int(np.argmin(abs(f - 1e3))); fase = np.degrees(np.unwrap(np.angle(T))); fase -= 360 * round(fase[k] / 360)
        i = np.where((m[k:-1] > 0) & (m[k + 1:] <= 0))[0][-1] + k; g = np.where((fase[k:-1] > -180) & (fase[k + 1:] <= -180))[0]
        return c, dict(T1k_dB=float(m[k]), fc=float(f[i]), MF=float(180 + fase[i]), MG=float(-m[g[0] + k]) if len(g) else None), (f, m, fase)
    z = par(lazo, casos)
    for c, v, _ in z: cumple(v['MF'] > 45, f"{c}: margen de fase de {v['MF']:.0f} grados"); cumple(v['MG'] is None or v['MG'] > 6, f"{c}: margen de ganancia de {v['MG']} dB")
    R['estabilidad'].update(MF_min=min(v['MF'] for _, v, _ in z), MG_min=min((v['MG'] for _, v, _ in z if v['MG'] is not None), default=None), nominal=next(v for c, v, _ in z if c == ('8ohm', 'tip')), peor=str(min(z, key=lambda q: q[1]['MF'])[0]))
    f, m, p = next(q for c, _, q in z if c == ('8ohm', 'tip')); guarda('lazo', ['Hz', 'T_dB', 'fase'], zip(f.tolist(), m.tolist(), p.tolist()))
    guarda('estabilidad', ['carga', 'hFE', 'sobreimpulso_%', 'residuo_mV'], [[c[0], c[1], a, b * 1e3] for c, a, b in y])

def encendido():
    """Cierre del interruptor con C6 ya cargado: golpe en el parlante y tiempo hasta oír la señal."""
    def uno(c):
        p, carga = c; s = open(f'{AQUI}/amplificador.inc').read(); L = open(f'{AQUI}/modelos.lib').read()
        for k, v in HFE[p].items(): L = re.sub(rf'\b{k}=\S+', f'{k}={v}', L)
        s = s.replace('XSW1 vbat vcc nc_sw SPDT on={on}', '.model llave sw(vt=0.5 vh=0.1 ron=0.05 roff=1e9)\nSsw vbat vcc cs 0 llave\nVsw cs 0 pwl(0 0 1m 0 1.01m 1)')
        s = re.sub(r'(?m)^(C[1347] .*|C5 .*)$', r'\1 ic=0', s); s = s.replace('1000u ic=0', '1000u ic=0').replace('C6 vbat 0 1000u', 'C6 vbat 0 1000u ic=8.8')
        return corre(f'* on\n{L}{s}{fuente()}{senal()}{carga}.options reltol=1e-4\n.control\nset wr_singlescale\ntran 20u 400m 0 20u uic\nlinearize v(spk) v(out) v(vcc)\nwrdata s.txt v(spk) v(out) v(vcc)\nquit\n.endc\n.end\n')
    casos = [(h, CARGA) for h in HFE]; y = par(uno, casos); d = y[1]; fin = d[-1, 2]
    listo = float(d[np.where(abs(d[:, 2] - fin) > .1 * fin)[0][-1], 0] - 1e-3); pico = max(float(abs(v[:, 1]).max()) for v in y); e = max(float((v[:, 1] ** 2).sum() * 20e-6 / RL) for v in y)
    cumple(listo < .5, f'tarda {listo:.2f} s en estabilizarse'); cumple(e < .05, f'golpe de encendido de {e*1e3:.0f} mJ'); cumple(all(abs(v[-1, 1]) < .02 for v in y), 'queda continua en el parlante')
    R['encendido'] = dict(pico_V=pico, energia_mJ=e * 1e3, listo_ms=listo * 1e3); guarda('encendido', ['t_ms', 'parlante_V', 'salida_V'], [[p[0] * 1e3, p[1], p[2]] for p in d[:10000:20]])

def alimentacion():
    """De 6 a 9,6 V: reposo y potencia; polaridad invertida, rechazo del rizado y consumo."""
    amps = [.02, .05] + BARRIDO[5:] + [.6]; vs = (6, 6.5, 7, 7.5, 8, 8.4, 9, 9.6); filas = []
    y = par(lambda c: en_senal(c[1], v=c[0]), [(v, a) for v in vs for a in amps])
    for i, v in enumerate(vs):
        x = y[i * len(amps):(i + 1) * len(amps)]; o = reposo_en(v=v); p10 = potencia_al(x, 10); p1 = potencia_al(x[1:], 1) if x[1]['thd'] < 1 else None
        filas.append([v, o['out'], o['iq'] * 1e3, -o['ib'] * 1e3, (p1 or 0) * 1e3, (p10 or 0) * 1e3, x[1]['thd']])
        cumple(p10 and p10 > (.3 if v >= 7 else .1), f'con {v} V, {(p10 or 0)*1e3:.0f} mW al 10 %')
    inv = {v: ng(fuente(v) + senal() + CARGA, 'op\nwrdata s.txt v(vcc) i(vb)')[0] for v in (-9, -12)}
    for v, d in inv.items(): cumple(abs(d[-2]) < 1 and abs(d[-1]) < 1e-3, f'invertida {v} V: VCC = {d[-2]:.2f} V, {d[-1]*1e3:.2f} mA')
    rz = {f: float(ng('Vb vb 0 dc 9 ac 1\nRb vb vin 1\n' + senal() + CARGA, f'ac lin 1 {f} {f}\nwrdata s.txt vdb(spk)')[0][-1]) for f in (100, 120, 1000)}; rv = {f: float(ng('Vb vb 0 dc 9\nRb vb vin 1\nIr 0 vbat ac 1\n' + senal() + CARGA, f'ac lin 1 {f} {f}\nlet x=db(v(spk)/v(vbat))\nwrdata s.txt x')[0][-1]) for f in (100, 120, 1000)}
    cumple(rv[100] < -20, f'rechazo de {rv[100]:.0f} dB a 100 Hz')
    R['alimentacion'] = dict(tabla=filas, invertida_uA=max(abs(d[-1]) for d in inv.values()) * 1e6, rizado_desde_J1_dB=rz, rizado_desde_VCC_dB=rv)
    guarda('alimentacion', ['V_entrada', 'salida_V', 'reposo_mA', 'consumo_mA', 'P1_mW', 'P10_mW', 'THD_a_20mW_%'], filas)

RTH = 100  # °C/W, unión a ambiente sin disipador (ST)
def termico():
    """Equilibrio térmico de Q3 y Q4 sin disipador, con Q2 siguiendo una parte de su temperatura."""
    def uno(c):
        ta, amp, ac, dv = c; t = [ta] * 2
        for _ in range(14):
            p = dict(tq1=ta, tq2=ta + ac * (sum(t) / 2 - ta), tq3=t[0], tq4=t[1], dv3=dv, dv4=dv); d = en_senal(amp, p); n = [ta + RTH * d['p3'], ta + RTH * d['p4']]
            if max(abs(a - b) for a, b in zip(n, t)) < .3: t = n; break
            if max(n) > 250: return c, n, d, float('inf')
            t = n
        return c, t, d, reposo_en(p)['iq'] * 1e3
    casos = [(ta, a, ac, dv) for ta in (25, 40) for a in (0, .1, .2, .28, .34) for ac in (0, .5) for dv in (0, -.03)]; y = par(uno, casos)
    for c, t, d, iq in y: cumple(max(t) < 125, f'{c}: unión a {max(t):.0f} °C'); cumple(iq < 120, f'{c}: reposo en caliente de {iq:.0f} mA')
    s = lambda f: max((v for v in y if f(v[0])), key=lambda v: max(v[1])); a = s(lambda c: c[0] == 25 and c[2] == .5 and c[3] == 0); b = s(lambda c: True)
    R['termico'] = dict(tipico=dict(Tj=max(a[1]), P=max(a[2]['p3'], a[2]['p4']), entrada=a[0][1]), peor=dict(Tj=max(b[1]), P=max(b[2]['p3'], b[2]['p4']), caso=b[0], reposo_mA=b[3]))
    guarda('termico', ['Tamb', 'entrada_Vrms', 'acople_Q2', 'dVBE_mV', 'Tj_Q3', 'Tj_Q4', 'P_Q3_mW', 'P_Q4_mW', 'reposo_caliente_mA'], [[c[0], c[1], c[2], c[3] * 1e3, t[0], t[1], d['p3'] * 1e3, d['p4'] * 1e3, iq] for c, t, d, iq in y])

def ruido():
    """Ruido de 20 Hz a 20 kHz en el parlante, con la perilla al máximo, a la mitad y al mínimo."""
    def uno(p):
        d = ng(fuente() + senal(ac=1) + CARGA, 'noise v(spk) Vsl dec 40 20 20k\nsetplot noise1\nlet s=onoise_spectrum\nwrdata s.txt s', dict(pos=p)); return math.sqrt(float(np.trapezoid(d[:, 1] ** 2, d[:, 0])))
    n = [uno(p) for p in (1, .5, 0)]; ref = math.sqrt(.5 * RL); R['ruido'] = dict(uV=[v * 1e6 for v in n], SNR_dB=[db(ref / v) for v in n]); cumple(db(ref / n[0]) > 80, f'SNR de {db(ref/n[0]):.0f} dB')

def musica():
    """Señal estéreo de seis tonos con envolvente: error de la salida respecto a la entrada amplificada."""
    f = ((110, .3), (220, .25), (440, .2)), ((330, .25), (880, .15), (2640, .08))
    s = ''.join(f"Bs{l} s{l} 0 V={{0.5*(0.35+0.65*sin(2*pi*5*time)^2)}}*({'+'.join(f'{a}*sin(2*pi*{q}*time)' for q, a in t)})\nRs{l} s{l} in_{l} 100\n" for l, t in zip('lr', f))
    d = ng(fuente() + s + CARGA, 'tran 10u 300m 100m 10u\nlinearize v(spk) v(sl) v(sr)\nwrdata s.txt v(spk) v(sl) v(sr)'); x, m = d[:, 1] - d[:, 1].mean(), d[:, 2] + d[:, 3]
    X, Y = np.fft.rfft(m * np.hanning(len(m))), np.fft.rfft(x * np.hanning(len(x))); q = np.fft.rfftfreq(len(m), 1e-5); fuerte = abs(X) > abs(X).max() * 1e-2
    H = np.interp(q, q[fuerte], np.unwrap(np.angle(Y[fuerte] / X[fuerte]))); G = np.interp(q, q[fuerte], abs(Y[fuerte] / X[fuerte])); e = np.fft.irfft(Y - X * G * np.exp(1j * H), len(m)); err = 100 * float(np.sqrt((e ** 2).mean() / (np.fft.irfft(Y, len(m)) ** 2).mean()))
    cumple(err < 2, f'error de {err:.1f} % con música'); R['musica'] = dict(error=err, pico_V=float(abs(x).max())); guarda('musica', ['t_ms', 'entrada_V', 'parlante_V'], [[(p[0] - .1) * 1e3, (p[2] + p[3]) / 2, p[1]] for p in d[:20001:20]])

def version1():
    """Mismo barrido con el circuito de la v1 a 12 V, su tensión de diseño, y a 9 V."""
    base = open(V1).read(); base = base[:base.index('.control')]
    def uno(c):
        s = base.replace('DC 12V', f'DC {c[0]}').replace('SIN(0 100m 1k)', f'SIN(0 {c[1]*2**.5:.6g} 1k)')
        d = corre(s + '.options reltol=1e-4\n.control\nset wr_singlescale\n' + tran('v(spk) i(vcc)', asienta=.5) + '\nquit\n.endc\n.end\n'); h = armonicos(d[:, 1], 10); return float(np.mean(d[:-1, 1] ** 2)) / RL, thd(h), h[1]
    amps = BARRIDO; y = {v: par(uno, [(v, a) for a in amps]) for v in (12, 9)}
    x = {v: [dict(p=p, thd=t) for p, t, _ in y[v]] for v in y}; i = amps.index(.075)
    R['version1'] = {str(v): dict(P1=potencia_al(x[v], 1), P10=potencia_al(x[v], 10), thd_min=min(t for _, t, _ in y[v]), P_200mVpp=float(np.interp(.0707, amps, [p for p, _, _ in y[v]])), thd_200mVpp=float(np.interp(.0707, amps, [t for _, t, _ in y[v]]))) for v in y}
    # circuito del dibujo de EasyEDA a 9 V, con la perilla al máximo
    o = open(os.path.join(os.path.dirname(V1), 'esquematico_easyeda.cir')).read(); o = o[:o.index('.control')]
    def dibujo(a):
        d = corre(re.sub(r'amp=\S+', f'amp={a*2**.5:.6g}', o) + '.options reltol=1e-4\n.control\nset wr_singlescale\n' + tran('v(spk)') + '\nquit\n.endc\n.end\n'); h = armonicos(d[:, 1], 10); return dict(p=float(np.mean(d[:-1, 1] ** 2)) / RL, thd=thd(h))
    e = par(dibujo, BARRIDO); R['version1']['easyeda_9'] = dict(P1=potencia_al(e, 1), P10=potencia_al(e, 10), Pmax=max(d['p'] for d in e), thd_200mVpp=float(np.interp(.0707, BARRIDO, [d['thd'] for d in e])), P_200mVpp=float(np.interp(.0707, BARRIDO, [d['p'] for d in e])))
    cumple(abs(2 * float(np.interp(.0707, amps, [a for _, _, a in y[12]])) - 1.82) < .2, 'la v1 no reproduce la salida de su informe')
    guarda('version1', ['entrada_Vrms', 'P_mW_12V', 'THD_12V', 'P_mW_9V', 'THD_9V'], [[a, y[12][k][0] * 1e3, y[12][k][1], y[9][k][0] * 1e3, y[9][k][1]] for k, a in enumerate(amps)])


# ---------------------------------------------------------------- comparación con KiCad
PINES = {'Q1': '123', 'Q2': '123', 'Q3': '231', 'Q4': '231', 'D1': '21', 'D2': '21', 'SW1': '213', 'RV1': '123', 'J2': '12345'}  # orden de los nodos en SPICE -> pines de KiCad
def kicad():
    """El circuito simulado y el esquemático deben tener las mismas piezas, valores y conexiones."""
    if not os.path.exists(SCH): print('   (todavía no hay esquemático)'); return
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', f'{d}/n.xml', SCH], check=True, capture_output=True); x = ET.parse(f'{d}/n.xml').getroot()
    val = {c.get('ref'): c.findtext('value') for c in x.iter('comp')}; K = {}; red = {'GND': '0'}
    for n in x.iter('net'):
        nom = n.get('name').lstrip('/'); nom = red.get(nom, nom.lower())
        for p in n.findall('node'): K.setdefault(p.get('ref'), {})[p.get('pin')] = 'nc' if nom.startswith('unconnected') else nom
    S = {}
    for l in open(f'{AQUI}/amplificador.inc'):
        f = [y for y in l.split() if '=' not in y]
        if f and l[0] not in '*.+': S[f[0][1:] if f[0][0] == 'X' else f[0]] = (f[1:-1], f[-1])
    num = lambda s: (lambda m: float(m[1]) * {'': 1, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'k': 1e3}[m[2]] if m else None)(re.match(r'([\d.]+)\s*([pnuk]?)', s))
    for ref, (nod, v) in S.items():
        if not cumple(ref in K, f'{ref} no está en el esquemático'): continue
        for p, n in zip(PINES.get(ref, '12'), nod): cumple(K[ref].get(p, 'nc') == ('nc' if n.startswith('nc_') else n), f'{ref}, pin {p}: {n} en SPICE y {K[ref].get(p)} en KiCad')
        if ref[0] in 'RC' and ref != 'RV1': cumple(abs(num(val[ref]) / num(v) - 1) < 1e-6, f'{ref}: {v} en SPICE y {val[ref]} en KiCad')
        elif ref[0] == 'Q': cumple(val[ref] == v, f'{ref}: {v} en SPICE y {val[ref]} en KiCad')
    for r, e in {'J1': {'1': 'vin', '2': '0'}, 'J3': {'1': 'spk', '2': '0'}}.items():
        for p, n in e.items(): cumple(K.get(r, {}).get(p) == n, f'{r}, pin {p}: {K.get(r)}')
    extra = sorted(r for r in K if r not in S); R['kicad'] = dict(comparados=len(S), solo_kicad=extra); cumple(set(extra) <= {'J1', 'J3'}, f'piezas sin simular: {extra}')


ENSAYOS = [modelos, reposo, potencia, frecuencia, volumen, estabilidad, encendido, alimentacion, termico, ruido, musica, version1, kicad]
if __name__ == '__main__':
    os.makedirs(RES, exist_ok=True); pedidos = sys.argv[1:]
    for e in ENSAYOS:
        if pedidos and e.__name__ not in pedidos: continue
        t0, n0, f0 = time.time(), N[0], len(FALLOS); print(f'{e.__name__}...', flush=True); e()
        print(f'   {N[0]-n0-(len(FALLOS)-f0)} de {N[0]-n0} comprobaciones, {time.time()-t0:.1f} s', flush=True)
    with open(f'{RES}/resumen.json', 'a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); t = f.read(); todo = json.loads(t) if t and pedidos else {}
        todo.update(json.loads(json.dumps(R, default=str))); f.seek(0); f.truncate(); json.dump(todo, f, indent=1, ensure_ascii=False)
    print(f'\nTotal: {N[0]-len(FALLOS)} de {N[0]} comprobaciones cumplen.')
    sys.exit(bool(FALLOS))
