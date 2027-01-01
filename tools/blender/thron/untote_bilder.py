"""python3 untote_bilder.py <ziel> name[,name] [probe]   Bilder: <name>_<v|h><geh 0-7|hau 8-11>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from untote import *
Z, NA, PROBE = sys.argv[1], sys.argv[2].split(','), len(sys.argv) > 3
os.makedirs(Z, exist_ok=True)
for n in NA:
    neu(); licht(3.5, 4.2, .9); bau, pose, sk, px, zm = LISTE[n]; G = bau(); sc = bpy.context.scene; sc.cycles.samples = 16 if PROBE else 28
    for r, az in (('v', 38), ('h', 142)):
        # Licht dreht mit der Kamera mit, damit es im Bild immer von links oben kommt
        for l, z0 in (('key', -38), ('fill', 60), ('rimL', 32), ('rimR', -40)): bpy.data.objects[l].rotation_euler.z = R(z0 + az)
        for i in ([2, 9] if PROBE else range(12)):
            pose(G, i / 8 if i < 8 else [.3, .52, .64, .85][i - 8], 'geh' if i < 8 else 'hau')
            kamera(30, sk, (0, 0, zm), px, px, az); render(f'{Z}/{n}_{r}{i}.png')
