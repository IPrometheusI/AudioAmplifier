* Amplificador de dos etapas. Mismas referencias y conexiones que el esquematico de KiCad.
* entrada de 9 V: diodo contra polaridad invertida, filtro e interruptor
D1 vin vbat D1N5817
C6 vbat 0 1000u
XSW1 vbat vcc nc_sw SPDT on={on}
C7 vcc 0 100n
R13 vcc led 4.7k
D2 led 0 LEDV
* entrada estereo sumada a mono y perilla de volumen
XJ2 0 in_l in_r 0 0 JACK con={con}
R1 in_l mix 1k
R2 in_r mix 1k
XRV1 0 vol mix POT r={rpot} pos={pos}
* etapa 1: emisor comun con realimentacion desde la salida y carga con bootstrap
C1 fb_in vol 10u
R3 fb_in b1 1.5k
R4 out b1 22k
R5 b1 0 4.7k
C2 drv_n b1 47p
Q1 drv_n b1 0 BC547C temp={tq1}
R6 vcc boot 150
R7 boot drv_p 150
C3 boot out 220u
* multiplicador de VBE: fija la corriente de reposo de la etapa 2
Q2 drv_p bias drv_n BC547C temp={tq2}
R8 drv_p bias 1.2k
R9 bias drv_n 1.5k
* etapa 2: seguidor complementario en clase AB
Q3 vcc drv_p e3 BD139 temp={tq3}
Q4 0 drv_n e4 BD140 temp={tq4}
R10 e3 out 0.68
R11 out e4 0.68
C4 out spk 1000u
R12 spk zob 10
C5 zob 0 100n
