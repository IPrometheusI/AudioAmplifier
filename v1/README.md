# Versión 1 · diseño inicial del curso

Material original del proyecto, ordenado por carpetas y sin modificar. Contiene dos circuitos
distintos: el dibujo de EasyEDA y el diseño en clase AB que describe el informe.

| Carpeta | Contenido |
| --- | --- |
| [`esquematico/`](esquematico/) | `esquematico.json`, dibujo de EasyEDA con dos 2N3904 |
| [`simulacion/`](simulacion/) | Circuitos de SPICE y sus resultados en CSV |
| [`informe/`](informe/) | Informe en LaTeX del diseño en clase AB, con sus gráficas |
| `audio/` | Canción usada como señal de prueba. No se incluye en el repositorio por derechos de autor |
| `Datasheets/` | Hojas de datos del [2N3904](https://www.onsemi.com/pdf/datasheet/2n3903-d.pdf) y el [2N3906](https://www.onsemi.com/pdf/datasheet/2n3906-d.pdf). No se incluyen en el repositorio |

## Los dos circuitos

**Dibujo de EasyEDA.** Una etapa de emisor común (Q1) y un seguidor de emisor (Q2), con la perilla
de 10 kΩ en serie con el parlante. [`esquematico_easyeda.cir`](simulacion/esquematico_easyeda.cir)
es una transcripción hecha para la versión 2 con las mismas conexiones; el resto de los archivos es
de la época del curso.

**Diseño del informe.** Un emisor común, un multiplicador de VBE y un par complementario
2N3904/2N3906, alimentados con 12 V. Es el circuito de
[`amplificador.spice`](simulacion/amplificador.spice).

## Resultados simulados con 8 Ω y 1 kHz

| | EasyEDA, 9 V | Informe, 12 V | Informe, 9 V |
| --- | --- | --- | --- |
| Potencia con 200 mVpp de entrada | 0,5 mW | 60 mW | 39 mW |
| Distorsión (THD) en ese punto | 0,3 % | 11,4 % | 18,6 % |
| Potencia con THD del 10 % | 4 mW | 51 mW | 21 mW |

- En el dibujo de EasyEDA, C3 (10 µF) contra 8 Ω corta los graves por debajo de unos 2 kHz, y la
  perilla en serie desperdicia casi toda la señal en cuanto se aleja del máximo.
- En el diseño del informe, RC (3,9 kΩ) no entrega suficiente corriente de base al transistor
  superior. El semiciclo positivo se recorta aunque el volumen sea moderado.

La [versión 2](../v2/README.md) resuelve ambos puntos.
