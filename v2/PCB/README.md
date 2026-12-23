# PCB del amplificador · revisión 2.0

Placa de dos capas, 63,5 × 44 mm, con las 31 piezas de inserción. KiCad 10.

![Placa](docs/render_3d.png)

| Archivo | Contenido |
| --- | --- |
| [`amplificador.kicad_sch`](amplificador.kicad_sch) · [PDF](docs/esquematico.pdf) | Esquemático |
| [`amplificador.kicad_pcb`](amplificador.kicad_pcb) · [STEP](docs/amplificador.step) | Placa |
| [`BOM/BOM_LCSC.csv`](BOM/BOM_LCSC.csv) | Lista de compra con códigos, existencias y precios de LCSC |
| [`fabricacion/`](fabricacion/README.md) | Gerbers para JLCPCB |

## Verificación

- Revisión eléctrica (ERC), reglas de fabricación de JLCPCB (DRC) y paridad entre esquemático y
  placa: 0 errores y 0 advertencias.
- Las conexiones coinciden con las del circuito simulado ([ensayo `kicad`](../validacion/README.md)).
- Pistas de 1 mm en la alimentación y la salida, 0,6 mm en los nodos de excitación y 0,4 mm en la
  señal. Plano de tierra en las dos caras.

## Conexiones

| Conector | Uso |
| --- | --- |
| J1 | 9 V, conector de 5,5 × 2,1 mm, **positivo al centro** |
| J2 | Entrada, jack estéreo de 3,5 mm. Los dos canales se suman en mono |
| J3 | Parlante de 8 Ω, bornera de 3,5 mm. El borne `−` está unido a tierra |
| SW1 | Encendido |
| RV1 | Volumen. Sube al girar a la derecha |

## Lista de compra

23 referencias de LCSC, todas con existencias el 23 de diciembre de 2026. Las piezas de una placa
suman **3,38 USD**; con las cantidades mínimas de LCSC el pedido es de 17,83 USD, sin envío. Para
actualizar precios y existencias:

```sh
python3 BOM/bom_lcsc.py --live
```

El adaptador de 9 V y el parlante van aparte. La perilla se imprime con la [carcasa](../3D/README.md).

## Armado

1. Soldar de menor a mayor altura: resistencias, D1, condensadores cerámicos, transistores,
   conectores y electrolíticos. Las referencias de las resistencias están impresas debajo de ellas:
   conviene guiarse con la lista de valores de abajo.
2. Si se usa la [carcasa](../3D/README.md#armado), montar D2 sobre su separador impreso y cortar las
   patas a 3 mm o menos por debajo de la placa.
3. Respetar la polaridad de D1 (banda en `K`), D2 (cátodo en el pad cuadrado) y los electrolíticos
   (`+` marcado).
4. Comprobar la orientación de los transistores con el dibujo de la placa. Q2 va entre Q3 y Q4:
   acercar los tres cuerpos y, si se puede, poner pasta térmica entre ellos.
5. **La cara metálica de Q3 y Q4 está unida a su colector.** Q3 queda a 9 V y Q4 a tierra: no deben
   tocarse entre sí ni con otra pieza metálica.
6. Si hay varios BD139 y BD140, medir su ganancia con un multímetro y elegir los dos más parecidos.

| Valor | Referencias | | Valor | Referencias |
| --- | --- | --- | --- | --- |
| 1 kΩ | R1, R2 | | 1,2 kΩ | R8 |
| 1,5 kΩ | R3, R9 | | 0,68 Ω | R10, R11 |
| 22 kΩ | R4 | | 10 Ω | R12 |
| 4,7 kΩ | R5, R13 | | 47 pF | C2 |
| 150 Ω | R6, R7 | | 100 nF | C5, C7 |

## Primer encendido

Sin parlante ni señal, con el volumen al mínimo:

| Medida | Valor esperado |
| --- | --- |
| Entre VCC (R6, lado de Q3) y tierra | 8,8 V |
| Entre OUT (`+` de C4) y tierra | 4,1 a 4,8 V |
| En los extremos de R10 | 2 a 16 mV (3 a 24 mA) |
| Corriente total | cerca de 23 mA |

Si R10 supera los 30 mV, apagar y revisar Q2, R8 y R9. Con las medidas correctas, conectar el
parlante y subir el volumen poco a poco.
