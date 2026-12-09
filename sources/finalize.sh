set -e
cd /home/claude/dict/cole
B=../tmpb; I=../tmpi; O=../fuentes; rm -rf $O/*.ttf; mkdir -p $O
python3 mkazul.py $B/paut.ttf $B/azul.ttf $B/base.ttf >/dev/null
python3 mkazul.py $B/pautpunt.ttf $B/azulpunt.ttf $B/punt.ttf >/dev/null
python3 mkgris.py $B/base.ttf $B/gris.ttf $B/base.ttf >/dev/null
python3 mkgris.py $B/paut.ttf $B/pautgris.ttf $B/base.ttf pauta >/dev/null
python3 mkazul.py $I/paut.ttf $I/azul.ttf $I/base.ttf >/dev/null
python3 mkazul.py $I/pautpunt.ttf $I/azulpunt.ttf $I/punt.ttf >/dev/null
python3 mkgris.py $I/base.ttf $I/gris.ttf $I/base.ttf >/dev/null
python3 mkgris.py $I/paut.ttf $I/pautgris.ttf $I/base.ttf pauta >/dev/null
fx(){ python3 fixwin.py "$1" "$O/$2${3:+ $3}.ttf" "$2" ${3:-Regular} 2>/dev/null; }
for P in "Ligada:$B" "Imprenta:$I"; do
  N=${P%%:*}; D=${P#*:}
  fx $D/base.ttf "Cole $N"; fx $D/bold.ttf "Cole $N" Bold
  fx $D/paut.ttf "Cole $N Pautada"; fx $D/pautbold.ttf "Cole $N Pautada" Bold
  fx $D/azul.ttf "Cole $N Pautada Azul"; fx $D/punt.ttf "Cole $N Punteada"
  fx $D/pautpunt.ttf "Cole $N Pautada Punteada"; fx $D/azulpunt.ttf "Cole $N Azul Punteada"
  fx $D/hueca.ttf "Cole $N Hueca"; fx $D/gris.ttf "Cole $N Gris"; fx $D/pautgris.ttf "Cole $N Pautada Gris"
  fx $D/inicio.ttf "Cole $N Inicio"; fx $D/flechas.ttf "Cole $N Flechas"; fx $D/media.ttf "Cole $N Media"
  fx $D/doble.ttf "Cole $N Doble Línea"; fx $D/lbase.ttf "Cole $N Línea Base"
done
T=../tmpn; fx $T/texto.ttf "Cole Texto"; fx $T/textob.ttf "Cole Texto" Bold; fx $T/serif.ttf "Cole Serif"; fx $T/serifb.ttf "Cole Serif" Bold
fx $T/titular.ttf "Cole Titular"; fx $T/pincel.ttf "Cole Pincel"; fx $T/plantilla.ttf "Cole Plantilla"; fx $T/fina.ttf "Cole Fina"
fx $T/rotulador.ttf "Cole Rotulador"; fx $T/comic.ttf "Cole Cómic"
T=../tmpd; fx $T/albers.ttf "Cole Geométrica"; fx $T/pinlig.ttf "Cole Pincel Ligada"; fx $T/scar.ttf "Cole Arañazos"
fx $T/bubble.ttf "Cole Pompas"; fx $T/pixel.ttf "Cole Píxel"; fx $T/nba.ttf "Cole Deportiva"
ls $O/*.ttf | wc -l
