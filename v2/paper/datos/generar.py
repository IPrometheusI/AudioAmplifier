#!/usr/bin/env python3
"""Prepara los datos del artículo a partir de ../../validacion/resultados y calcula las cifras que cita el texto.

Uso: python3 generar.py   (requiere numpy; no vuelve a simular)
"""
import csv, json, math, os
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(AQUI, '..', '..', 'validacion', 'resultados')
lee = lambda n: [{k: float(v) for k, v in x.items()} for x in csv.DictReader(open(f'{RES}/{n}.csv'))]
def guarda(n, cab, filas):
    with open(f'{AQUI}/{n}.dat', 'w') as f: f.write(' '.join(cab) + '\n'); f.writelines(' '.join(f'{v:.6g}' for v in x) + '\n' for x in filas)
S = json.load(open(f'{RES}/resumen.json')); R = {}
p = lee('potencia')
for c in ('min', 'tip', 'max'): guarda(f'potencia_{c}', ['P', 'THD'], [(x[f'P_mW_{c}'], x[f'THD_%_{c}']) for x in p if x[f'P_mW_{c}'] < 1000])
guarda('frecuencia', ['f', 'carga', 'parlante'], [(x['Hz'], x['dB_8ohm'], x['dB_parlante']) for x in lee('frecuencia')])
guarda('lazo', ['f', 'T', 'fase'], [(x['Hz'], x['T_dB'], x['fase']) for x in lee('lazo') if x['Hz'] <= 1e7])
guarda('volumen', ['pos', 'dB'], [(x['posicion_%'], x['dB'] - S['volumen']['maximo_dB']) for x in lee('volumen')])
guarda('ondas', ['t', 'a', 'b'], [(x['t_ms'], x['V_0p28'], x['V_0p45']) for x in lee('ondas')])
q = [float(x['reposo_mA']) for x in csv.DictReader(open(f'{RES}/reposo.csv')) if x['placa'] != 'nominal']; h, b = np.histogram(q, bins=np.arange(2, 27, 2)); guarda('reposo', ['mA', 'placas'], zip([*b[:-1], b[-1]], [*h, 0]))
# valores teóricos con las ecuaciones del artículo
VT, n = 0.02585, 1.01; r = S['reposo']; vbe, ic = r['b1'], r['ic1_mA'] / 1e3; ib = vbe / 1; ib = (r['out'] - r['b1']) / 22e3 - r['b1'] / 4700
RS = 1 / (1 / 550 + 1 / 10e3); T = 10 ** (S['estabilidad']['nominal']['T1k_dB'] / 20); ideal = 22e3 / (1500 + RS) * 10e3 / 10550
R['teoria'] = dict(Vout=vbe * (1 + 22 / 4.7) + ib * 22e3, IB_uA=ib * 1e6, hFE_Q1=ic / ib, IC1_mA=(r['vcc'] - r['drv_p']) / 300 * 1e3, separacion=r['drv_p'] - r['drv_n'], factor=1 + 1.2 / 1.5, T=T, Av_ideal=ideal, Av=ideal * T / (1 + T), Av_dB=20 * math.log10(ideal * T / (1 + T)),
                   fL=1 / (2 * math.pi * 8 * 1e-3), P_max_ideal=(8.76 / 2) ** 2 / 16)
R['reposo_estadistica'] = dict(mediana=float(np.median(q)), p5=float(np.percentile(q, 5)), p95=float(np.percentile(q, 95)))
# batería de 9 V de 500 mAh: horas en silencio y con 50 mW de salida
R['bateria'] = {k: 500 / v for k, v in dict(silencio=r['consumo_mA'], a_50mW=S['potencia']['consumo_50mW_mA']).items()}
json.dump(R, open(f'{AQUI}/resumen.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(R, ensure_ascii=False, indent=1))
