# Carcasa del amplificador · v2

Caja de **69,3 × 49,8 × 28 mm** (38,5 mm con la perilla) para la
[placa rev 2.0](../PCB/README.md). Son cuatro piezas impresas, sin soportes, y cuatro tornillos.

![Vistas de la carcasa](docs/vistas.png)

**Aún no se ha impreso.** El encaje se comprobó en Fusion con el modelo STEP de la placa.

| Archivo | Uso |
| --- | --- |
| [`amplificador_v2.f3d`](amplificador_v2.f3d) | Diseño editable de Fusion, con parámetros |
| [`amplificador_v2.step`](amplificador_v2.step) | Conjunto para otros programas CAD |
| [`stl/`](stl) | Las piezas, ya orientadas para imprimir |

## Distribución

| Lado | Qué hay |
| --- | --- |
| Arriba | Perilla de volumen, LED, ventilación y acceso a los tornillos de la bornera |
| Izquierda | Jack de audio |
| Atrás | Entrada de 9 V e interruptor |
| Derecha | Cables del parlante |
| Frente | Ventilación |

![Corte por el eje de la perilla](docs/corte.png)

La unión entre base y tapa pasa por el centro del jack. Así la placa baja recta en la base aunque el
jack y la palanca del interruptor sobresalgan de su borde.

## Impresión

PETG, capa de 0,2 mm y boquilla de 0,4 mm, sin soportes. Son unos 39 g si se imprime todo macizo.

| Pieza | Volumen | Indicaciones |
| --- | ---: | --- |
| `base` | 13,4 cm³ | |
| `tapa` | 14,4 cm³ | La cara con los rótulos va en la cama |
| `perilla` | 2,8 cm³ | La cara con el indicador va en la cama |
| `separador_led` | 0,3 cm³ | Con borde de adherencia (*brim*): apoya muy poco |

Imprima primero `perilla` y `separador_led`, y pruébelas en el potenciómetro y el LED. Si aprietan o
quedan flojas, cambie el parámetro en Fusion antes de imprimir el resto.

## Armado

![Vista explosionada](docs/explosion.png)

| Cantidad | Fijación | Dónde va |
| ---: | --- | --- |
| 4 | Tornillo de botón M3 × 12 (ISO 7380), kit Fgruh 2300 M3 | Desde abajo; unen base, placa y tapa |

Es la única fijación de la carcasa. Sale del catálogo de fijaciones de Astra3D y está modelada en el
ensamble. Se aprieta con una llave Allen de 2 mm. Rosca directo en el plástico, así que apriétela con
suavidad. No use M3 × 16: llega al fondo del agujero antes de apretar.

1. Suelde D2 sobre `separador_led`, que lo sostiene a la altura de la tapa. Sus patas deben medir al
   menos 19 mm antes de cortarlas.
2. Corte todas las patas a **3 mm o menos** por debajo de la placa. El espacio libre es de 4 mm.
3. Baje la placa en la base y coloque la tapa.
4. Ponga los tornillos desde abajo. Los cuatro sujetan a la vez la base, la placa y la tapa.
5. Presione la perilla en el eje. Entra en una sola posición y su línea queda hacia arriba con el
   volumen a la mitad.
6. Pase los cables del parlante por la derecha y apriételos desde arriba con un destornillador de
   3 mm.

## Ajustes en Fusion

En *Modificar → Cambiar parámetros*:

| Parámetro | Valor | Cuándo cambiarlo |
| --- | --- | --- |
| `d_eje` | 6,1 mm | La perilla entra muy justa o floja |
| `plano_eje` | 1,55 mm | La perilla gira sin mover el eje |
| `j_tapa` | 0,2 mm | La tapa no entra en la base |
| `d_rosca` | 2,7 mm | Los tornillos entran muy duros o flojos |
| `z_techo` | 20 mm | Los condensadores C4 y C6 miden más de 18 mm |

## Comprobaciones

- Sin choques entre la carcasa, la placa, la perilla y los tornillos. El único solape es la rosca de
  los tornillos en el plástico.
- C4 y C6 se modelaron con su altura real de 16 mm. Quedan 2,4 mm hasta la tapa.
- Los tornillos roscan 6,8 mm en los postes.
- La orientación de la perilla sale de la hoja de datos del RK09K: 280° de giro, con la cara plana
  hacia los terminales a media vuelta.
- Las cuatro mallas STL están cerradas.

## Pendiente de comprobar en físico

- El ajuste de la perilla, de la tapa y de las roscas en su impresora.
- Que el enchufe de 9 V entre completo. El agujero mide 11,5 mm y algunos enchufes son más gruesos.
- La temperatura con la caja cerrada. La simulación térmica es al aire libre; un cálculo a mano da
  unos 12 °C más dentro de la caja, lejos del límite de los transistores.
