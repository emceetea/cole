# Cole · tipografías escolares libres

Familia tipográfica escolar diseñada por **Santiago Expósito Jiménez**, maestro de Educación Primaria (Pedagogía Terapéutica), para materiales de aula: letra ligada, letra de imprenta, letra de texto, variantes didácticas (pautadas, punteadas, con punto de inicio, con flechas…) y fuentes para títulos y portadas.

*Cole is a free school type family by Santiago Expósito Jiménez: Spanish school cursive (letra ligada), school print, a text face, teaching variants (ruled, dotted, start-point, arrows…) and display fonts.*

## Cole Ligada
Letra escolar ligada: todas las minúsculas se unen en el mismo punto.

![Cole Ligada](documentation/ligada.png)

- `ColeLigada-Bold.ttf`
- `ColeLigada-Regular.ttf`

## Cole Imprenta
Letra escolar de imprenta, con «a» y «g» de un solo ojo.

![Cole Imprenta](documentation/imprenta.png)

- `ColeImprenta-Bold.ttf`
- `ColeImprenta-Regular.ttf`

## Cole Texto
Letra de texto amplia y legible para lecturas y dictados.

![Cole Texto](documentation/texto.png)

- `ColeTexto-Bold.ttf`
- `ColeTexto-Regular.ttf`

## Variantes didácticas (carpeta `fonts/escolar`)
Pautadas (cuatro líneas, dos líneas, línea base, azul), punteadas, con punto de inicio, con flechas de dirección, media letra, gris para repasar y hueca, de Cole Ligada y Cole Imprenta.

![Variantes](documentation/escolar.png)

Las variantes con punto de inicio, flechas, media letra y hueca cambian de forma según la letra vecina: en Word hay que activar *Fuente > Avanzado > Alternativas contextuales*. Las versiones Azul y Gris son fuentes de color (Word 365/2021, Chrome, Edge, LibreOffice 7.5+).

## Títulos y portadas (carpeta `fonts/display`)
Serif, Titular, Pincel, Pincel Ligada, Plantilla, Geométrica, Fina, Rotulador, Cómic, Arañazos, Pompas, Píxel y Deportiva.

![Títulos y portadas](documentation/display.png)

## Instalación
Descarga el proyecto con el botón verde **Code > Download ZIP**, descomprímelo y, en la carpeta `fonts`, haz clic derecho sobre las fuentes y elige **Instalar para todos los usuarios** (Windows) o ábrelas con **Catálogo tipográfico** (Mac).

## Licencia
Todas las fuentes se publican con la **SIL Open Font License 1.1**: puedes usarlas, compartirlas y modificarlas libremente, también en materiales comerciales; lo único que no se permite es vender las fuentes por sí solas.
El texto completo de la licencia está en [OFL.txt](OFL.txt) y vale para todas las fuentes de la familia.

## Autoría
Diseño: **Santiago Expósito Jiménez**.

## Cómo se generan
La carpeta `sources/` contiene los programas en Python que dibujan cada letra a partir de sus trazos y generan los archivos TTF.
