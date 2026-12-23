# Versión 2 · amplificador en una sola placa

Amplificador de audio de dos etapas con cuatro transistores. Recibe la señal por un jack de
3,5 mm, se alimenta con 9 V, tiene una perilla de volumen y entrega **0,62 W a un parlante de
8 Ω** con una distorsión del 1 %.

| Carpeta | Contenido |
| --- | --- |
| [`validacion/`](validacion/README.md) | Simulación en ngspice, 984 comprobaciones |
| [`PCB/`](PCB/README.md) | Esquemático, placa de 63,5 × 44 mm, BOM de LCSC y gerbers |
| [`3D/`](3D/README.md) | Carcasa para imprimir, de 69 × 50 × 28 mm |
| [`paper/`](paper/Amplificador_v2.pdf) | Artículo en formato IEEE |

## Cómo funciona

1. **Entrada.** R1 y R2 suman los dos canales del jack en mono y RV1 regula el volumen.
2. **Etapa 1 (tensión).** Q1 amplifica la señal. Su carga, R6 y R7, se eleva junto con la salida
   por medio de C3 (*bootstrap*), lo que permite aprovechar casi todos los 9 V.
3. **Etapa 2 (corriente).** Q3 y Q4 entregan la corriente del parlante, uno en cada semiciclo. Q2
   mantiene una pequeña corriente de reposo para que no haya zona muerta entre los dos.
4. **Realimentación.** R4 compara la salida con la entrada: fija la ganancia, centra la salida en
   4,5 V y reduce la distorsión.
5. **Salida.** C4 bloquea la tensión continua. R12 y C5 mantienen estable el circuito.

No hay ningún ajuste interno.

## Especificaciones (simuladas, 9 V y 8 Ω)

| | |
| --- | --- |
| Potencia | 0,62 W con THD del 1 %; 0,94 W con 10 % |
| Distorsión | 0,33 % a 50 mW |
| Entrada para la potencia nominal | 0,27 V eficaces por canal |
| Ganancia máxima | 18,3 dB |
| Banda (−3 dB) | 20 Hz a 128 kHz |
| Consumo | 23 mA en silencio, 141 mA a 0,62 W |
| Alimentación | 8 a 9,6 V, positivo al centro, protegida contra polaridad invertida |
| Temperatura de los transistores | 50 °C a 25 °C de ambiente, sin disipador |

Todo es simulación. Falta fabricar la placa, medirla e imprimir la carcasa.
