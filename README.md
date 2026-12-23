<div align="center">

# Amplificador de audio de dos etapas

Lleva la señal de un jack de 3,5 mm a un parlante de 8 Ω con cuatro transistores y 9 V.
El repositorio reúne dos versiones del proyecto.

![KiCad](https://img.shields.io/badge/KiCad-PCB%20rev.%202.0-314CB0?logo=kicad&logoColor=white)
![ngspice](https://img.shields.io/badge/ngspice-984%20comprobaciones-e16737)
![Autodesk Fusion](https://img.shields.io/badge/Fusion-carcasa%203D-0696D7?logo=autodesk&logoColor=white)
![Clase](https://img.shields.io/badge/salida-clase%20AB-1f6feb)
![Estado](https://img.shields.io/badge/estado-v2%20simulada-yellow)
![Licencia](https://img.shields.io/badge/licencia-CC%20BY%204.0-lightgrey)

<table>
  <tr>
    <th align="center" width="50%">Versión 1</th>
    <th align="center" width="50%">Versión 2 (actual)</th>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="v1/PCB/render_3d.png" alt="Modelo 3D de la placa de la versión 1" width="420"><br>
      <sub>Placa del curso, diseñada en EasyEDA con dos 2N3904</sub>
    </td>
    <td align="center" width="50%">
      <img src="v2/3D/docs/vistas.png" alt="Modelo 3D de la carcasa de la versión 2" width="420"><br>
      <sub>Una sola placa, con carcasa para imprimir en 3D</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="#versión-1-diseño-del-curso"><b>Ver versión 1</b></a> ·
      <a href="v1/README.md#placa-de-easyeda">PCB</a> ·
      <a href="v1/README.md">Archivos originales</a>
    </td>
    <td align="center" width="50%">
      <a href="#versión-2-amplificador-en-una-placa"><b>Ver versión 2</b></a> ·
      <a href="#resultados">Resultados</a> ·
      <a href="v2/paper/Amplificador_v2.pdf">Paper</a> ·
      <a href="v2/PCB/README.md">PCB</a> ·
      <a href="v2/3D/README.md">Diseño 3D</a> ·
      <a href="v2/validacion/README.md">Simulación</a>
    </td>
  </tr>
</table>

</div>

## Principio de funcionamiento

1. Una perilla regula cuánta señal del jack entra al amplificador.
2. La **primera etapa** aumenta la tensión de la señal.
3. La **segunda etapa** aporta la corriente que necesita el parlante. Un transistor empuja en el
   semiciclo positivo y el otro en el negativo.
4. Un condensador a la salida deja pasar el audio y bloquea la tensión continua.

## Diferencias entre las versiones

| | Versión 1 (informe) | Versión 2 |
| --- | --- | --- |
| Alimentación | 12 V | **9 V** |
| Transistores de salida | 2N3904 y 2N3906 (200 mA) | BD139 y BD140 (1,5 A) |
| Potencia con THD del 10 % | 51 mW | **0,94 W** |
| Potencia con THD del 1 % | 3 mW | **0,62 W** |
| Realimentación desde la salida | No | Sí |
| Corriente para el semiciclo positivo | Limitada por una resistencia de 3,9 kΩ | Sostenida por un condensador de *bootstrap* |
| Construcción | Simulación | Placa de dos capas con BOM y gerbers, y carcasa impresa en 3D |

Todas las cifras son de simulación, con 8 Ω y 1 kHz.

## Versión 1: diseño del curso

Se hizo en 2023 para el curso Circuitos Discretos (EL-3212) y tiene dos circuitos.

**Primer circuito, con placa.** Dos 2N3904: el primero amplifica la tensión y el segundo entrega la
corriente al parlante. La [placa](v1/README.md#placa-de-easyeda) se diseñó en EasyEDA y no se
fabricó.

| Esquemático | Pistas |
| :---: | :---: |
| ![Esquemático de la versión 1](v1/PCB/esquematico.png) | ![Pistas de la placa de la versión 1](v1/PCB/pistas.png) |

**Segundo circuito, en el informe.** Un diseño en clase AB con 2N3904 y 2N3906, que se quedó en
simulación:

<p align="center">
  <img src="v1/informe/img/transitorio.png" alt="Simulación transitoria del circuito del informe" width="520"><br>
  <sub>Tensión en el parlante, en la perilla y en la entrada</sub>
</p>

Los archivos originales y lo que limitaba a cada circuito están en [`v1/`](v1/README.md).

## Versión 2: amplificador en una placa

![Esquemático](docs/images/esquematico.png)

- Entrada estéreo por jack de 3,5 mm, sumada a mono.
- Perilla de volumen, interruptor y LED de encendido.
- Conector de 9 V con protección contra polaridad invertida.
- Bornera de tornillo de 3,5 mm para el parlante.
- Sin ajustes internos ni disipador.
- [Carcasa](v2/3D/README.md) de 69 × 50 × 28 mm, que se cierra con cuatro tornillos M3.

| Placa | Carcasa |
| :---: | :---: |
| ![Placa](v2/PCB/docs/render_3d.png) | ![Carcasa](v2/3D/docs/explosion.png) |

El funcionamiento y las especificaciones están en [`v2/`](v2/README.md).

### Resultados

Simulados en ngspice con 9 V y 8 Ω. Los datos de cada gráfica están en
[`v2/validacion/resultados/`](v2/validacion/resultados/).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/v2_distorsion.png" alt="Distorsión según la potencia en las dos versiones" width="420"><br>
      <sub>Con la misma distorsión del 10 %, la v2 entrega 18 veces la potencia de la v1.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/v2_ondas.png" alt="Forma de onda en el parlante con 0,28 V y 0,45 V de entrada" width="420"><br>
      <sub>A 0,66 W la onda sale limpia. Con demasiada entrada, se recorta por igual arriba y abajo.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/v2_musica.png" alt="Señal de prueba con seis tonos a la entrada y en el parlante" width="420"><br>
      <sub>Con varios tonos a la vez, el error es del 0,3 %. La salida está invertida, algo que no se oye.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/v2_frecuencia.png" alt="Respuesta en frecuencia con una resistencia y con un modelo de parlante" width="420"><br>
      <sub>Cubre todo el rango audible. Con un parlante real sube hasta 2 dB en graves y agudos.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/v2_volumen.png" alt="Volumen según el giro de la perilla" width="420"><br>
      <sub>El volumen crece de forma gradual desde el 5 % del giro. A media vuelta queda en −12 dB.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/v2_reposo.png" alt="Histograma de la corriente de reposo de 300 placas" width="420"><br>
      <sub>Con tolerancias al azar, de 10 a 45 °C y de 8,4 a 9,6 V, ninguna placa necesita ajustes.</sub>
    </td>
  </tr>
</table>

## Validación

El circuito se simuló en ngspice con [984 comprobaciones](v2/validacion/README.md): potencia,
distorsión, respuesta en frecuencia, estabilidad, temperatura, 300 placas con tolerancias al azar y
variaciones de la alimentación. El programa también compara el circuito simulado con el esquemático
de KiCad, para asegurar que son el mismo.

**Falta armar la placa y medirla, e imprimir la carcasa.** Hasta entonces, las cifras son una predicción.

## Construirlo

1. Pedir la placa con los [gerbers](v2/PCB/fabricacion/README.md).
2. Comprar las piezas con el [BOM de LCSC](v2/PCB/BOM/BOM_LCSC.csv): 3,38 USD por placa.
3. Seguir el [orden de armado y las medidas del primer encendido](v2/PCB/README.md#armado).
4. Imprimir la [carcasa](v2/3D/README.md): cuatro piezas, sin soportes.

## Paper

[Amplificador de Audio de Dos Etapas con Transistores para un Parlante de 8 Ω](v2/paper/Amplificador_v2.pdf),
en formato IEEE. Se compila con [`compilar.sh`](v2/paper/compilar.sh).

## Estructura

```
v1/   esquemático, simulación e informe originales
v2/   validacion/  PCB/  3D/  paper/
docs/ imágenes de este README
```

## Autores

- Maickol A. Fernández Obando
- Jordi Pérez Barquero
- Gabriel Arguedas Guzmán

Escuela de Ingeniería Electrónica, Tecnológico de Costa Rica.

## Licencia

[CC BY 4.0](LICENSE). Las hojas de datos y la canción de prueba pertenecen a sus autores y no se
incluyen.
