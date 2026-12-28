# Gemeinsames Bau- und Vorschauskript für die leichten Figuren (Gegner und Bosse).
# Die Helden sind eigene Skripte mit gebackenen Texturen: kampan.py und bordun.py (Werkzeug: fein.py, ton.py). Vesper und Cantor kommen fertig von Ronan.
from stil import *
def bauen(alle,namen):
    for n in namen or alle:
        reset();f,d=alle[n][:2];F=f();fertig(F,d);export(f'{OUT}/{n}.glb',[F.arm,F.ob]);H=max((F.ob.matrix_world@Vector(c)).z for c in F.ob.bound_box);shot(f'/tmp/kz/{n}.jpg',[F.ob],views=((-24,5),(150,8)),res=(560,680),samples=10,zoom=3.5)
