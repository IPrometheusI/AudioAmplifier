# Validación SPICE · amplificador v2 (revisión 2.0)

Ensayos en ngspice 47 del circuito completo del
[esquemático](../PCB/amplificador.kicad_sch): jack, volumen, las dos etapas, salida y alimentación.

**Resultado.** Cumplen **984 de 984** comprobaciones. De ellas, 125 confirman que el circuito
simulado y el esquemático de KiCad tienen las mismas piezas, valores y conexiones. Todo es
simulación; falta comprobarlo con la placa armada.

## Resultados

| Ensayo | Resultado (9 V, 8 Ω, 1 kHz) |
| --- | --- |
| Reposo | OUT = 4,51 V; Q1 = 12,0 mA; Q3 = 9,7 mA; consumo de 23 mA |
| 300 placas al azar (tolerancias, hFE, VBE, 10 a 45 °C, 8,4 a 9,6 V) | OUT de 4,1 a 4,8 V; reposo de 3,3 a 24 mA |
| Potencia, transistores típicos | 0,62 W con THD del 1 %; 0,94 W con 10 % |
| Potencia, hFE mínima de la hoja de datos | 0,10 W con 1 %; 0,56 W con 10 % |
| Distorsión | 0,33 % a 50 mW; 0,37 % a 250 mW; 0,51 % a 10 kHz |
| Q3 y Q4 muy desiguales (hFE de 250 y 40) | hasta 6,6 % a volumen alto |
| Ganancia y banda | 18,3 dB; 20 Hz a 128 kHz |
| Con un modelo de parlante real | la respuesta sube hasta 2 dB en la resonancia y en los agudos |
| Volumen | −12 dB a media vuelta, −72 dB al mínimo |
| Estabilidad (15 combinaciones de carga y hFE) | margen de fase ≥ 88°, sin oscilación |
| Encendido | golpe de 3,6 V y 19 mJ en el parlante; estable en 63 ms |
| Alimentación de 6 V | 0,2 W con 10 % de THD |
| Polaridad invertida, hasta −12 V | 32 µA |
| Rizado de 100 Hz en la fuente de 9 V | llega al parlante atenuado 38 dB |
| Temperatura de unión, sin disipador | 50 °C a 25 °C de ambiente; 67 °C en el peor caso |
| Relación señal a ruido | 105 dB respecto a 0,5 W |

## Comparación con la v1

Con el mismo programa se simulan los dos circuitos de la [v1](../../v1/README.md). A 9 V, el diseño
del informe entrega 21 mW con THD del 10 % y el dibujo de EasyEDA 4 mW. La v2 entrega 0,94 W en las
mismas condiciones.

## Alcance de los modelos

- El BC547C usa el modelo de NXP y el 1N5817 el de onsemi, ambos de las bibliotecas de LTspice.
- **Los modelos del BD139 y el BD140 son propios.** Se ajustaron a la hoja de datos de ST y el ensayo
  `modelos` lo comprueba: hFE mínima, típica y máxima, VBE a 0,5 A y VCE(sat). La distorsión real
  depende de la pareja que se instale.
- El cálculo térmico usa 100 °C/W por transistor y se repite con Q2 sin acople y con la mitad del
  acople. El acople real de la placa no se ha medido.
- El parlante se modela con 6,5 Ω, 0,4 mH y una resonancia a 71 Hz. Cada modelo real es distinto.

## Reproducir

```sh
python3 validar.py             # todos los ensayos (alrededor de 1 min); termina con error si algo no cumple
python3 validar.py potencia    # solo los indicados
```

Requiere ngspice, numpy y KiCad 10. Ensayos: `modelos`, `reposo`, `potencia`, `frecuencia`, `volumen`,
`estabilidad`, `encendido`, `alimentacion`, `termico`, `ruido`, `musica`, `version1` y `kicad`.

| Archivo | Contenido |
| --- | --- |
| [`amplificador.inc`](amplificador.inc) | Circuito, con las referencias del esquemático |
| [`modelos.lib`](modelos.lib) | Modelos de transistores, diodos, jack, perilla e interruptor |
| [`validar.py`](validar.py) | Ensayos y límites |
| [`resultados/`](resultados/) | Un CSV por ensayo y `resumen.json` |
