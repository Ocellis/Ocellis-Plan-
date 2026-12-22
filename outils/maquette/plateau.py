# -*- coding: utf-8 -*-
"""Plateau R6 Ocellis : transcription du plan d'implantation (indice 8, 16-10-2026).

Coordonnées relevées sur le PDF rastérisé à 110 dpi (1/125 : 34,7 px = 1 m),
notées « gx, gy ». Origine : angle intérieur nord-ouest (gx 612, gy 68).
X vers l'est, Y vers le sud, en mètres.
"""
import math, random
from eng import *
from meubles import *
import meubles

K = 34.7
def X(g): return (g - 612) / K
def Y(g): return (g - 68) / K
def m(v): return v / K
def Pt(gx, gy): return (X(gx), Y(gy))

H_BACK = 2.9      # façades : pleine hauteur quand elles sont au fond
H_PART = 2.35     # cloisons conservées pour le relief
H_CUT = H_PART    # plus de cloisons coupées : toutes les salles gardent leurs murs à pleine hauteur
H_PORTE = 2.1     # cabines SPIX : tous les panneaux à la hauteur des portes
H_FRONT = 0.42    # façades coupées bas au premier plan

def W(a, b, c, d, h=H_PART, kind='int', **kw):
    return wall(X(a), Y(b), X(c), Y(d), h, kind, **kw)

def Gl(a, b, c, d, h=2.45, post=1.2):
    return glass(X(a), Y(b), X(c), Y(d), h, post)

# Portes vitrées dessinées fermées (on voit déjà à travers), portes-fenêtres de la terrasse comprises.
# Hauteur par défaut : celle de la paroi qui les reçoit (cloison pleine 2,35 m, cloison vitrée 2,45 m).
# h=2.1 seulement quand une imposte (W(..., z0=2.1)) ou une paroi de 2,10 m les surmonte.
H_VITRE = 2.45
def D(hgx, hgy, wgx, ang, kind='wood', h=None):
    h = h if h is not None else (H_VITRE if kind == 'glass' else H_PART)
    return door(X(hgx), Y(hgy), m(wgx), ang, h, kind)

def T(a, b, c, d):
    threshold(X(a), Y(b), X(c), Y(d))

def Box(a, b, c, d, z0, z1, col, sw=FINE, top=None):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    return add((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z0, z1), BOX(x0, y0, x1, y1, z0, z1, col, sw, top))

rng = random.Random(11)
MARCHEURS = []   # personnages animés (voir « PERSONNES EN MOUVEMENT »)
REPERES = []     # étiquettes fixes de la vue Maquette (voir « ENTRÉE DU PLATEAU »)
# Animation des personnages (vue Maquette) : désactivée pour la rapidité et l'autonomie sur
# téléphone. À False, les deux personnes sont posées à leur point d'arrivée (assise à son poste,
# au café) ; à True, elles marchent jusque-là (src/maquette/marcheur.ts).
ANIMATIONS = False
def ST(**kw):
    s = meubles.style(rng)
    s.update(kw)
    return s

# ====================================================================== SOL
FLOORC = '#f4eee8'; OFFICE = '#efe8e1'; WOODF = '#ecdccf'; TILE = '#e5eaea'; CORE = '#e2ddd7'; DECK = '#e2d1c1'

INTERIEUR = [Pt(604, 60), Pt(1304, 60), Pt(1304, 943), Pt(634, 943), Pt(634, 722), Pt(604, 722)]
TERRASSE = [Pt(1304, 505), Pt(1442, 505), Pt(1462, 525), Pt(1462, 943), Pt(1304, 943)]

def slab(poly2, top):
    FLOOR.extend(PR(poly2, -0.34, 0.0, '#d6cbc0', 1.3, top=top))
slab(INTERIEUR, FLOORC)
slab(TERRASSE, DECK)

def zone(a, b, c, d, col, lines=None, step=0.18, lop=0.35):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    floor_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col)
    Ls = []
    if lines in ('x', 'grid'):
        y = y0 + step
        while y < y1:
            Ls.append(((x0, y), (x1, y))); y += step
    if lines in ('y', 'grid'):
        x = x0 + step
        while x < x1:
            Ls.append(((x, y0), (x, y1))); x += step
    if lines == 'hatch':
        c_ = x0 - y1
        while c_ < x1 - y0:
            ya, yb = max(y0, x0 - c_), min(y1, x1 - c_)
            if yb > ya:
                Ls.append(((ya + c_, ya), (yb + c_, yb)))
            c_ += step
    if Ls:
        col_l = GREYM if lines == 'grid' else ('#2b2724' if lines == 'hatch' else '#b39a87')
        floor_lines(Ls, col_l, 0.25 if lines == 'grid' else 0.3, sop=lop, det=1)

# Sols d'après les rendus des futurs espaces : moquettes chinées dans les salles et l'espace de
# travail, béton ciré clair au Bistro, bande de parquet en chevrons le long des box.
def rect(a, b, c, d): return [Pt(a, b), Pt(c, b), Pt(c, d), Pt(a, d)]
moquette(rect(612, 162, 805, 716), '#d8d8d6', ['#c5c5c3', '#e7e7e5', '#b6b6b4'], 5)            # îlots : moquette grise chinée
moquette(rect(1167, 68, 1298, 203), '#ebe4da', ['#ded5c9', '#f3eee7'], 6)                     # Orée : moquette lin
moquette(rect(612, 68, 798, 160), '#dddcd2', ['#cfcfc3', '#e8e7df', '#c8c9bb'], 7)            # Nova : gris vert
moquette(rect(803, 68, 908, 160), '#d8c9b8', ['#c4b29e', '#e6dacd', '#b9a48e'], 8, 40)        # Écho : chiné brun
moquette(rect(1078, 68, 1162, 162), '#dfdcd5', ['#cbc7bf', '#eceae5', '#b9b5ad'], 9, 40)      # Halo : chiné gris
moquette(rect(1162, 207, 1298, 392), '#cdbcab', ['#b29e8a', '#ddd0c3', '#9d8774'], 10, 44)    # Ocelle : moquette à motif brun
# bande de parquet en chevrons (chêne miel) devant la colonne des box et des casiers
PARQUET_MIEL, PARQUET_JOINT = '#e2c193', '#b98f5f'
_hx0, _hx1, _hy0, _hy1 = X(784), X(805), Y(207), Y(690)
floor_poly([(_hx0, _hy0), (_hx1, _hy0), (_hx1, _hy1), (_hx0, _hy1)], PARQUET_MIEL, INK, 0.4, z=0.002)
_ch, _xm, _Ls = 0.16, (_hx0 + _hx1) / 2, []
_yy = _hy0
while _yy < _hy1 - 0.01:
    _y2 = min(_hy1, _yy + _ch)
    _Ls += [((_hx0, _yy + _ch), (_xm, _yy)), ((_xm, _yy), (_hx1, _yy + _ch))] if _yy + _ch <= _hy1 else []
    _yy += _ch / 2
floor_lines(_Ls, PARQUET_JOINT, 0.32, z=0.003, sop=0.6, det=1)
floor_lines([((_xm, _hy0), (_xm, _hy1))], PARQUET_JOINT, 0.4, z=0.003, sop=0.6)
zone(640, 819, 823, 937, WOODF, 'x', 0.16)
zone(647, 719, 772, 815, WOODF, 'x', 0.16)
zone(617, 455, 744, 524, WOODF, 'x', 0.16)
# Bistro et Lobby : béton ciré clair, finement moucheté (rendus du café)
moquette(rect(1097, 395, 1298, 937), '#e6dfd5', ['#d0c5b8', '#f3efe9', '#bfb2a3'], 12, 20)
zone(1078, 555, 1126, 665, WOODF, 'x', 0.16)
zone(847, 774, 1092, 937, TILE, 'grid', 0.3, 0.35)
zone(863, 208, 1072, 686, CORE)
zone(916, 68, 1072, 157, CORE)
# terrasse : lames de bois
x0_, x1_ = X(1304), X(1462)
Ls = []
yy = Y(505) + 0.14
while yy < Y(943):
    xe = x1_ if yy > Y(525) else X(1442) + (yy - Y(505))
    Ls.append(((x0_, yy), (min(x1_, xe), yy))); yy += 0.14
floor_lines(Ls, '#a88b7b', 0.32, sop=0.55, det=1)
floor_lines([((X(1335), Y(505)), (X(1335), Y(943))), ((X(1405), Y(505)), (X(1405), Y(943)))], '#a88b7b', 0.5, sop=0.5)

def rug_rect(a, b, c, d, col, border=PETROLE_L):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    floor_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, INK, 0.45)
    i = 0.12
    floor_poly([(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)], 'none', border, 0.6)
    Ls = []
    t = x0 + 0.25
    while t < x1 - 0.2:
        Ls.append(((t, y0 + 0.2), (t, y1 - 0.2))); t += 0.09
    floor_lines(Ls, INK, 0.22, sop=0.35, det=1)

def rug_round(cx, cy, rad, col):
    floor_poly(circle_pts(cx, cy, rad, 40), col, INK, 0.45)
    for rr in (rad - 0.12, rad - 0.3, rad - 0.5):
        if rr > 0.1:
            floor_poly(circle_pts(cx, cy, rr, 40), 'none', ROSE_D, 0.35)

rug_rect(652, 96, 772, 156, SAGE_L)
# tapis rond à anneaux rose, pêche et jaune (rendus du café)
tapis_rond(X(1237), Y(447), [(1.0, '#e7a3a0', 0, 0), (0.78, '#eeb79e', 0.07, 0.06), (0.55, '#efc489', 0.13, 0.11), (0.3, '#eab45e', 0.18, 0.15)])

def stair(a, b, c, d, axis='y', step=0.28, arrow=None):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    floor_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], '#e3ded5', INK, 0.5)
    Ls = []
    if axis == 'y':
        t = y0 + step
        while t < y1 - 0.02:
            Ls.append(((x0, t), (x1, t))); t += step
    else:
        t = x0 + step
        while t < x1 - 0.02:
            Ls.append(((t, y0), (t, y1))); t += step
    floor_lines(Ls, INK, 0.45)
    if arrow:
        a_, b_ = arrow
        floor_lines([(Pt(*a_), Pt(*b_))], INK, 0.6)

stair(922, 70, 1015, 112, 'x')
stair(985, 112, 1015, 152, 'y')
stair(865, 565, 893, 684, 'y', arrow=((879, 680), (879, 575)))
stair(893, 640, 1015, 684, 'x')
stair(1015, 565, 1070, 684, 'y', arrow=((1042, 575), (1042, 680)))
zone(863, 213, 960, 330, '#dcd7d1', 'hatch', 0.18, 0.4)
zone(1035, 210, 1072, 340, '#dcd7d1', 'hatch', 0.18, 0.4)

# ====================================================================== ENVELOPPE
W(604, 58, 1304, 68, H_BACK, 'ext', out=[0, -1])                         # nord (mitoyen)
W(604, 68, 612, 716, H_BACK, 'ext', out=[-1, 0], glazed=True)            # ouest (rue), vitré
W(604, 716, 640, 722, H_BACK, 'ext', out=[0, -1])
W(634, 722, 640, 937, H_BACK, 'ext', out=[-1, 0], glazed=True)
W(634, 937, 1304, 943, H_BACK, 'ext', out=[0, 1])                         # sud (OSMOSE, sanitaires, Bistro) : mur plein
W(1298, 68, 1304, 545, H_BACK, 'ext', out=[1, 0], glazed=True)           # est
W(1298, 577, 1304, 732, H_BACK, 'ext', out=[1, 0], glazed=True)
W(1298, 763, 1304, 937, H_BACK, 'ext', out=[1, 0], glazed=True)
# accès terrasse : deux portes-fenêtres, dessinées fermées (on voit déjà à travers)
T(1296, 545, 1306, 577); T(1296, 732, 1306, 763)
D(1300, 545, 32, 90, 'glass', 2.1)
D(1300, 732, 31, 90, 'glass', 2.1)
# (le poteau des benchs, côté rue près de l'Îlot 1, a été retiré)
column(*Pt(1276, 485), 0.42, 2.0)
column(*Pt(1278, 718), 0.42, 2.0)

# ====================================================================== BANDEAU NORD
# --- NOVA (Salle Lounge)
W(612, 159, 740, 162)   # façade de NOVA : mur plein jusqu'au vitrage près de la porte
# grand écran TV côté salle, au-dessus de la console (posé une fois wall_screen défini, plus bas)
Gl(740, 159, 767, 162)
T(767, 158, 798, 163); D(798, 161, 31, -90)
W(798, 68, 803, 161, H_CUT)
# Rendus « Nova » : canapé modulaire gris taupe, coussins moutarde et olive, tables en C en bois,
# fauteuil olive, fresque aquarelle (dunes et mer) au mur, rideaux de lin.
COUSSINS_NOVA = [MOUTARDE, OLIVE, '#b9b48f', MOUTARDE]
sofa(*Pt(617, 68), *Pt(798, 92), back='n', col=TAUPE, arms=False, pillows=5, pcol=COUSSINS_NOVA, persons=[(0.55, 'sit_talk')])
sofa(*Pt(617, 92), *Pt(641, 120), back='w', col=TAUPE, arms=False, modules=1, pillows=1, pcol=[MOUTARDE])
sofa(*Pt(774, 92), *Pt(798, 120), back='e', col=TAUPE, arms=False, modules=1, pillows=1, pcol=[OLIVE])
table_c(*Pt(682, 98), 90, 0.5, 0.42, 0.62)
table_c(*Pt(738, 97), 90, 0.5, 0.42, 0.62)
desk(*Pt(703, 127), *Pt(745, 148), h=0.38, top=WOOD, leg=WOOD2,
     items=[lambda z: mug(X(712), Y(134), z), lambda z: notebook(X(730), Y(138), 10, z, PETROLE_M), lambda z: plant_small(X(740), Y(132), z)])
armchair(*Pt(638, 141), -28, col=OLIVE, person='sit_relax', w=0.8, d=0.8)
table_c(*Pt(655, 153), -28, 0.4, 0.34, 0.6)
plant(*Pt(784, 140), 'leafy', 0.17, 0.4, 0.9)
def floor_lamp(x, y, h=1.6):
    s = C((x, y, 0), 5, 2.4, CHAR, INK, 0.4) + L([(x, y, 0), (x, y, h)], INK, 0.8)
    s += PR(circle_pts(x, y, 0.2, 18), h - 0.05, h + 0.22, '#f1e3c3', 0.5, smooth=True)
    return add((x - 0.2, y - 0.2, x + 0.2, y + 0.2, 0, h + 0.22), s)
floor_lamp(*Pt(627, 130))
def frame(gx0, gx1, z0, z1, col):
    x0, x1, y = X(gx0), X(gx1), Y(68) + 0.01
    i = 0.05
    s = P([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], '#f7f3ec', INK, 0.6, n=[0, 1])
    s += P([(x0 + i, y, z0 + i), (x1 - i, y, z0 + i), (x1 - i, y, z1 - i), (x0 + i, y, z1 - i)], col, INK, 0.35, n=[0, 1])
    return add((x0, Y(68), x1, Y(68) + 0.02, z0, z1), s)
# (les cadres du mur nord de Nova laissent la place à la fresque, voir « DÉCORS DES SALLES »)

# --- ÉCHO (Quatro fermée)
Gl(803, 159, 877, 162)
T(877, 158, 908, 163); D(877, 161, 31, 0, 'glass')
W(908, 58, 916, 162, H_CUT)
# Rendu « Écho » : table en chêne clair, fauteuils coquille en bouclette grise sur piètement noir,
# pouf orange à petit dossier, trois suspensions globe, miroir rond.
desk(*Pt(803, 96), *Pt(872, 132), h=0.74, top=WOOD, leg=CUIVRE, frame='trestle',
     items=[lambda z: laptop(X(830), Y(104), 90, z), lambda z: laptop(X(858), Y(124), -90, z),
            lambda z: mug(X(845), Y(110), z), lambda z: notebook(X(838), Y(122), 0, z),
            lambda z: PR(circle_pts(X(814), Y(102), 0.045, 12), z, z + 0.24, GLASS, 0.4, smooth=True)])
GRIS_BOUCLE = '#c4bdb3'
shell_chair(*Pt(835, 88), 90, GRIS_BOUCLE, 'sit_type', ST(), legs=CHAR)
shell_chair(*Pt(860, 88), 90, GRIS_BOUCLE, 'sit_talk', ST(), legs=CHAR)
shell_chair(*Pt(835, 141), -90, GRIS_BOUCLE, legs=CHAR)
shell_chair(*Pt(860, 141), -90, GRIS_BOUCLE, legs=CHAR)
pouf(X(901), Y(86), 0.23, 0.42, ORANGE, dossier=True, ang=-135)   # ÉCHO : pouf orange (à la place du petit fauteuil)
for (gx_, gy_, zb) in ((826, 110, 1.55), (845, 116, 1.42), (862, 109, 1.62)):
    suspension(X(gx_), Y(gy_), 2.32, zb, 'globe')
def wall_screen(x, y, ang, z0=1.0, w=1.1, hgt=0.65, tag=None):
    f = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    Pp = rect_pts(x, y, 0.04, w, ang)
    s = PR(Pp, z0, z0 + hgt, '#c9c5bf', 0.5, face=[r(f[0]), r(f[1]), ECRAN_NOIR])
    s += logo_ecran(x + f[0] * 0.02, y + f[1] * 0.02, z0 + hgt / 2, f[0], f[1], w * 0.55)   # écran noir, logo blanc
    s += PR(rect_pts(x + f[0] * 0.02, y + f[1] * 0.02, 0.07, w * 0.62, ang), z0 - 0.13, z0 - 0.05, '#2f2e2d', 0.4)   # barre de son (visio)
    return add(bb2(Pp, z0 - 0.13, z0 + hgt), s, tag=tag)
wall_screen(X(805), Y(114), 0)
wall_screen(X(704), Y(159.75) - 0.025, -90, 1.05, 1.5, 0.84, tag='ecran')   # NOVA : écran TV sur le mur de façade

# --- Escalier nord + sas
# Fermé comme le noyau : portes fermées, imposte au-dessus et plafond posé sur les murs
# (l'intérieur apparaît quand on sélectionne l'escalier).
W(916, 157, 965, 162)
T(965, 156, 1015, 163); D(965, 160, 25, 0, h=2.1); D(1015, 160, 25, 180, h=2.1)
W(965, 157, 1015, 162, H_PART, z0=2.1)
W(1015, 157, 1035, 162)
T(1035, 156, 1068, 163); D(1068, 160, 33, 180, h=2.1)
W(1035, 157, 1068, 162, H_PART, z0=2.1)
W(1068, 157, 1072, 162)
W(1015, 68, 1019, 157)
W(1072, 58, 1078, 164)
def _faces(a, b):
    # faces d'un mur fin telles que rendu.ts les dessine (moitié de l'épaisseur, autour de l'axe)
    c, e = (a + b) / 2, max(0.05, (b - a) * 0.5) / 2
    return c - e, c + e
def plafond(x0, y0, x1, y1, h=H_PART):
    # Plafond hachuré posé sur les murs : dessiné après tout ce qui est dessous (son épaisseur
    # commence au sommet des murs) ; un clic dessus vise l'espace en dessous (PlanMaquette.tsx).
    add((x0, y0, x1, y1, h - 0.002, h), P([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], 'hatch', INK, 0.8),
        tag='plafond')
# de la cloison d'ÉCHO au mur de HALO, et de la façade nord au mur des portes
plafond(_faces(X(908), X(916))[0], _faces(Y(58), Y(68))[1], _faces(X(1072), X(1078))[1], _faces(Y(157), Y(162))[1])

# --- HALO (Visio) — mur végétal « Salle Canopée » (piste d'ambiance)
W(1078, 160, 1087, 164)
T(1087, 159, 1117, 165); D(1087, 162, 30, 0, 'glass')
Gl(1117, 160, 1162, 164)
W(1162, 58, 1167, 164, H_CUT)
# Rendu « Halo » : canapé en bouclette crème, coussins rose et chinés, tables d'appoint corail,
# murs vert sauge, liseré rose, cercle lumineux, rideau vert profond, caisson vert sur roulettes.
sofa(*Pt(1132, 76), *Pt(1160, 156), back='e', col=BOUCLE, arms=True, pillows=2, pcol=['#d9a196', '#cfc5b5'],
     persons=[(0.28, 'sit_talk'), (0.62, 'sit_relax')])
table_round(*Pt(1121, 96), m(8), h=0.55, top=CORAIL, base=CORAIL, items=[lambda z: mug(X(1121), Y(96), z)])
table_round(*Pt(1121, 130), m(9), h=0.55, top=CORAIL, base=CORAIL, items=[lambda z: notebook(X(1121), Y(130), 30, z)])
def tv_stand(x, y, ang):
    fa = math.radians(ang)
    s = []
    for dl in (-0.35, 0.35):
        bx, by = x - math.sin(fa) * dl, y + math.cos(fa) * dl
        s += L([(bx, by, 0), (bx, by, 1.0)], INK, 1.4)
        s += L([(bx - math.cos(fa) * 0.2, by - math.sin(fa) * 0.2, 0), (bx + math.cos(fa) * 0.2, by + math.sin(fa) * 0.2, 0)], INK, 1.2)
    Pp = rect_pts(x, y, 0.06, 1.25, ang)
    s += PR(Pp, 0.95, 1.68, '#c9c5bf', 0.5, face=[r(math.cos(fa)), r(math.sin(fa)), ECRAN_NOIR])
    s += logo_ecran(x + math.cos(fa) * 0.03, y + math.sin(fa) * 0.03, (0.95 + 1.68) / 2, math.cos(fa), math.sin(fa), 1.25 * 0.55)
    s += C((x, y, 1.72), 1.2, 1.2, INK, 'none', 0)
    return add((x - 0.22, y - 0.66, x + 0.22, y + 0.66, 0, 1.75), s)
# écran mural (le pied mobile laisse la place à l'écran fixé au mur, comme sur le rendu)
wall_screen(X(1078) + 0.03, Y(112), 0, 1.0, 1.15, 0.66, tag='ecran')
def green_wall(x, y0, y1, z0, z1, seed=4):
    rr = random.Random(seed)
    n = [1, 0]
    s = P([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], SAGE_D, INK, 0.6, n=n)
    for k in range(520):
        yy = y0 + 0.05 + rr.random() * (y1 - y0 - 0.1); zz = z0 + 0.08 + rr.random() * (z1 - z0 - 0.16)
        a = rr.uniform(0, 6.28); ll = rr.uniform(3.0, 5.5)
        s += LEAF((x + 0.01, yy, zz), (0, 0), (ll * math.cos(a), ll * math.sin(a)), 1.3,
                  rr.choice([SAGE, SAGE_D, '#9da38a', VERT_GRIS, SAGE_L, SAGE_D]), 0.25, n=n, det=1)
    s += L([(x + 0.012, y0 + 0.02, z0), (x + 0.012, y0 + 0.02, z1 - 0.02), (x + 0.012, y1 - 0.02, z1 - 0.02), (x + 0.012, y1 - 0.02, z0)], WOOD2, 1.6, n=n)
    return add((x, y0, x + 0.02, y1, z0, z1), s)

# --- OREE (Touchdown)
# Rendu « Orée » : plans de travail en pierre claire sur chêne, séparateurs en feutre gris,
# lampes champignon noires, fauteuils maille blanche ; au mur, panneaux de feutre en arches sur
# bardage chêne et soubassement en terrazzo (voir « DÉCORS DES SALLES »).
PIERRE = '#efeae3'; FEUTRE_GRIS = '#d6d3ce'
def lampe_champi(x, y, z, h=0.38):
    s = C((x, y, z + 0.005), 2.0, 1.1, '#2f2d2c', INK, 0.35) + L([(x, y, z), (x, y, z + h)], '#2f2d2c', 0.9)
    s += PR(circle_pts(x, y, 0.13, 14), z + h - 0.02, z + h + 0.03, '#2f2d2c', 0.4, smooth=True)
    return s
def separateur(x, y, z, ang, w=0.55, h=0.32):
    return PR(rrect_pts(x, y, 0.025, w, 0.012, ang), z, z + h, FEUTRE_GRIS, 0.4)
def gourde(x, y, z, col='#5d6b4f'):
    return PR(circle_pts(x, y, 0.035, 10), z, z + 0.24, col, 0.4, smooth=True)
desk(*Pt(1167, 68), *Pt(1189, 163), h=1.05, top=PIERRE, leg=WOOD2, frame='trestle_y',
     items=[lambda z: laptop(X(1180), Y(130), 180, z), lambda z: mug(X(1182), Y(150), z),
            lambda z: lampe_champi(X(1172), Y(112), z), lambda z: gourde(X(1178), Y(118), z),
            lambda z: separateur(X(1170), Y(140), z, 90, 0.45), lambda z: lampe_champi(X(1172), Y(158), z),
            lambda z: plant_small(X(1176), Y(76), z)])
stool(*Pt(1197, 90), 0.75, '#d9d3ca', legs=CHAR)
stool(*Pt(1197, 133), 0.75, '#d9d3ca', 'sit_type', 180, ST(casque=True), legs=CHAR)   # casque audio (salle silence)
desk(*Pt(1268, 70), *Pt(1292, 205), h=0.74, top=PIERRE, leg=WOOD2, frame='trestle_y',
     items=[lambda z: laptop(X(1278), Y(86), 0, z), lambda z: laptop(X(1278), Y(131), 0, z),
            lambda z: separateur(X(1286), Y(108), z, 0), lambda z: separateur(X(1286), Y(154), z, 0),
            lambda z: lampe_champi(X(1288), Y(196), z), lambda z: notebook(X(1280), Y(176), 0, z, BEIGE_D)])
CH_BLANCHE = '#e8e4de'
def bouquet(x, y, z, rr=None):
    """Vase blanc et bouquet d'hortensias blancs (table d'Ocelle)."""
    rr = rr or random.Random(int(x * 97 + y * 31))
    s = PR(circle_pts(x, y, 0.08, 14), z, z + 0.18, '#f4f1ec', 0.4, smooth=True)
    top = (x, y, z + 0.18)
    s += leaf_fan(top, rr, 7, 0.1, 0.16, 1.0, [SAGE_D, SAGE], up=0.05, sw=0.3)
    for k in range(9):
        a = rr.uniform(0, 6.28); d = rr.uniform(0, 4.5)
        s += [['C', r(top[0]), r(top[1]), r(top[2]), 2.6, 2.4, rr.choice(['#f3f1e6', '#e6ead6', '#fbfaf3']), INK, 0.3,
               {'dx': r(d * math.cos(a)), 'dy': r(-5 + d * 0.6 * math.sin(a))}]]
    return s
task_chair(*Pt(1260, 86), 0, CH_BLANCHE, seat='#bdb2a6', base='#e8e4de')
task_chair(*Pt(1260, 131), 0, CH_BLANCHE, 'sit_type', ST(casque=True), seat='#bdb2a6', base='#e8e4de')   # casque audio
task_chair(*Pt(1260, 176), 0, CH_BLANCHE, seat='#bdb2a6', base='#e8e4de')

# --- Matériauthèque + OCELLE (salle de réunion)
ECHANTILLONS = ['#d9cfc2', '#b9a58f', '#e8e2d8', '#9d8f80', '#c9b49a', '#7f8a72', '#d6c2a8', '#efece6', '#a88f75', '#c4c0b8']
# Rendu « Matériauthèque » : volume habillé de chêne, couloir de rayonnages en chêne à niches
# blanches éclairées,
# comptoir blanc à bout arrondi et plateau en marbre, vitrine courbe à tablettes éclairées sur
# soubassement blanc, moquette grise chinée qui déborde en courbe sur le béton du Lobby.
BLANC_NICHE, RUBAN = '#f4f1ec', '#ffedc4'
def echantillons(F, n, ta, tb, z, hmax, Lf, rr):
    """Échantillons posés dans une niche (face F) : plaques debout et piles de plaques."""
    s = []
    t = ta + 0.03 / Lf
    while t < tb - 0.08 / Lf:
        if rr.random() < 0.55:   # plaque debout
            w = rr.uniform(0.1, 0.2) / Lf; hh = min(hmax, rr.uniform(0.14, 0.3))
            s += P([F(t, z), F(t + w, z), F(t + w, z + hh), F(t, z + hh)], rr.choice(ECHANTILLONS), INK, 0.25, n=n, det=1)
            t += w + 0.015 / Lf
        else:                    # pile de plaques à plat
            w = rr.uniform(0.18, 0.28) / Lf; zz = z
            for _ in range(rr.randint(2, 4)):
                e = rr.uniform(0.02, 0.035)
                s += P([F(t, zz), F(t + w, zz), F(t + w, zz + e), F(t, zz + e)], rr.choice(ECHANTILLONS), INK, 0.2, n=n, det=1)
                zz += e
            t += w + 0.03 / Lf
        if rr.random() < 0.25: t += rr.uniform(0.05, 0.15) / Lf
    return s
def etagere_materio(a, b, c, d, h, face, niveaux=5, pas=0.62, seed=3):
    """Rayonnage en chêne à niches blanches éclairées, garni d'échantillons, côté face."""
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    rr = random.Random(seed)
    s = BOX(x0, y0, x1, y1, 0, h, CHENE, FINE)
    n = list(FACES[face]); F = meubles._face_geom(face, x0, y0, x1, y1)
    Lf = (x1 - x0) if face in 'sn' else (y1 - y0)
    nc = max(1, round(Lf / pas))
    zs = [0.1 + (h - 0.16) * k / niveaux for k in range(niveaux + 1)]
    for c_ in range(nc):
        ta, tb = c_ / nc + 0.03 / Lf, (c_ + 1) / nc - 0.03 / Lf
        for k in range(niveaux):
            za, zb = zs[k] + 0.025, zs[k + 1] - 0.01
            s += P([F(ta, za), F(tb, za), F(tb, zb), F(ta, zb)], BLANC_NICHE, INK, 0.3, n=n)
            s += L([F(ta + 0.01 / Lf, zb - 0.012), F(tb - 0.01 / Lf, zb - 0.012)], RUBAN, 1.5, n=n)
            if k > 0:
                s += echantillons(F, n, ta, tb, za, zb - za - 0.05, Lf, rr)
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], op=0.08, grow=0.02)
    return add((x0, y0, x1, y1, 0, h), s, tag='meuble')
moquette([Pt(1078, 207), Pt(1147, 207), Pt(1147, 364), Pt(1141, 383), Pt(1129, 397), Pt(1113, 409), Pt(1101, 425), Pt(1097, 447), Pt(1078, 447)],
         '#cfcecb', ['#b9b8b4', '#e4e3e0', '#a9a7a3'], 13, 32)
etagere_materio(1147, 192, 1220, 203, 1.25, 's', 3, 0.62, 21)
etagere_materio(1147, 203, 1160, 326, 2.0, 'w', 5, 0.62, 22)
# comptoir blanc à bout arrondi, plateau en marbre, échantillons posés dessus
_cx0, _cx1, _cy0, _cy1 = X(1098), X(1112), Y(300), Y(442)
_rc = (_cx1 - _cx0) / 2
_cp = [(_cx0, _cy0), (_cx1, _cy0)] + [(_cx0 + _rc + _rc * math.cos(math.radians(a)), _cy1 - _rc + _rc * math.sin(math.radians(a))) for a in range(0, 181, 15)]
_cs = PR(_cp, 0, 0.07, CHENE, FINE, smooth=True) + PR(_cp, 0.07, 0.87, '#f3f1ed', FINE, smooth=True)
_cs += PR(_cp, 0.87, 0.91, MARBRE, FINE, smooth=True)
_cs += SEGS([((_cx0 + 0.08, _cy0 + 0.5 + 1.1 * k_, 0.911), (_cx0 + 0.3, _cy0 + 0.8 + 1.1 * k_, 0.911)) for k_ in range(3)], '#cfcac3', 0.4)
for k_, (yy, col, e) in enumerate(((0.35, '#c9b49a', 0.03), (1.0, '#e8e2d8', 0.05), (1.6, '#9d8f80', 0.025), (2.3, '#d6c2a8', 0.04), (3.1, '#7f8a72', 0.03))):
    _cs += BOX(_cx0 + 0.08, _cy0 + yy, _cx1 - 0.08, _cy0 + yy + 0.3, 0.91, 0.91 + e, col, 0.35)
shadow(_cp, op=0.08, grow=0.02)
add(bb2(_cp, 0, 0.96), _cs, tag='meuble')
# vitrine courbe : soubassement blanc, tablettes cintrées éclairées, joues et bandeau en chêne
def vitrine_courbe(cx, cy, r0, r1, a0, a1, h, n=6, seed=5):
    rr = random.Random(seed)
    def seg(t0, t1, ra, rb):
        return [(cx + ra * math.cos(t0), cy + ra * math.sin(t0)), (cx + rb * math.cos(t0), cy + rb * math.sin(t0)),
                (cx + rb * math.cos(t1), cy + rb * math.sin(t1)), (cx + ra * math.cos(t1), cy + ra * math.sin(t1))]
    for k in range(n):
        t0 = math.radians(a0 + (a1 - a0) * k / n); t1 = math.radians(a0 + (a1 - a0) * (k + 1) / n)
        Pp = seg(t0, t1, r0, r1); Pb = seg(t0, t1, r0, r1 - 0.12)
        s = PR(Pp, 0, 0.06, CHENE, FINE) + PR(Pb, 0.06, 0.84, '#f3f1ed', FINE) + PR(Pp, 0.84, 0.88, CHENE, FINE)
        for z in (1.3, 1.72):
            s += PR(Pp, z, z + 0.035, CHENE, FINE)
        for z in (0.88, 1.335, 1.755):
            tm = (t0 + t1) / 2; ro = (r0 + r1) / 2
            for j in range(rr.randint(1, 2)):
                ta = tm + (j - 0.5) * (t1 - t0) * 0.45; d_ = 0.11
                p0 = (cx + ro * math.cos(ta), cy + ro * math.sin(ta)); u_ = (-math.sin(ta), math.cos(ta))
                col = rr.choice(ECHANTILLONS); hh = rr.uniform(0.14, 0.26)
                s += P([(p0[0] - u_[0] * d_, p0[1] - u_[1] * d_, z), (p0[0] + u_[0] * d_, p0[1] + u_[1] * d_, z),
                        (p0[0] + u_[0] * d_, p0[1] + u_[1] * d_, z + hh), (p0[0] - u_[0] * d_, p0[1] - u_[1] * d_, z + hh)], col, INK, 0.25)
        arc_e = [(cx + r1 * math.cos(t0), cy + r1 * math.sin(t0)), (cx + r1 * math.cos(t1), cy + r1 * math.sin(t1))]
        for z in (1.295, 1.715, 2.075):
            tm_ = (t0 + t1) / 2   # rubans lumineux visibles du côté de la face avant seulement
            s += L([(arc_e[0][0], arc_e[0][1], z), (arc_e[1][0], arc_e[1][1], z)], RUBAN, 1.3, n=[r(math.cos(tm_)), r(math.sin(tm_))])
        s += PR(Pp, 2.08, 2.32, CHENE, FINE)
        for (tt, fin) in ((t0, k == 0), (t1, k == n - 1)):
            if fin:   # joues pleine hauteur aux deux bouts
                Pj = seg(tt - 0.02, tt + 0.02, r0, r1) if k == 0 else seg(tt - 0.02, tt, r0, r1)
                s += PR(Pj, 0, 2.32, CHENE, FINE)
        add(bb2(Pp, 0, 2.32), s, tag='meuble')
vitrine_courbe(X(1193), Y(362), m(33), m(46), 90, 180, 2.32)
W(1160, 203, 1298, 207, H_CUT)
Gl(1160, 207, 1164, 328)
T(1158, 328, 1166, 360); D(1162, 330, 30, 90, 'glass')
cx_, cy_, rr_ = X(1193), Y(360), m(31)
arc_ = [(cx_ + rr_ * math.cos(math.radians(a)), cy_ + rr_ * math.sin(math.radians(a))) for a in (180, 150, 120, 90)]
for i in range(3):
    glass_ab(arc_[i], arc_[i + 1])
W(1193, 390, 1298, 394, H_CUT)
desk(*Pt(1180, 207), *Pt(1252, 213), h=0.8, top=WOOD, leg=WOOD2, frame='trestle',
     items=[lambda z: plant_small(X(1190), Y(210), z), lambda z: plant_small(X(1240), Y(210), z)])
table_shape(rrect_pts(*Pt(1216, 290), m(42), m(84), 0.12), h=0.74, top=WOOD,
            ped=[(X(1216), Y(262), 0.12, 0.6), (X(1216), Y(318), 0.12, 0.6)], leg=CHAR,
            items=[lambda z: laptop(X(1206), Y(268), 180, z), lambda z: laptop(X(1226), Y(300), 0, z),
                   lambda z: mug(X(1222), Y(278), z), lambda z: notebook(X(1207), Y(312), 0, z), lambda z: mug(X(1210), Y(292), z),
                   lambda z: bouquet(X(1216), Y(287), z)])
# Rendus « Ocelle » : fauteuils vert olive sur chêne, banquette verte à boudins, boiseries vertes
# derrière l'écran, panneaux à chevrons, suspension sculpturale, bouquet d'hortensias sur la table.
VERT_OCELLE = '#7f8a66'
for (gx_, gy_, a, pose) in ((1186, 264, 0, 'sit_type'), (1246, 264, 180, None), (1186, 290, 0, 'sit_talk'),
                            (1246, 290, 180, 'sit_relax'), (1186, 316, 0, None), (1246, 316, 180, None)):
    shell_chair(*Pt(gx_, gy_), a, VERT_OCELLE, pose, ST() if pose else None, legs=WOOD)
# Jeu « objets cachés » : un cocker dort sur la banquette (src/jeu/objets.ts : même point)
BANQ_OCELLE = '#86a07b'
sofa(*Pt(1197, 367), *Pt(1293, 390), back='s', col=BANQ_OCELLE, arms=False, pillows=0,
     items=[lambda z: cocker_dort(X(1197) + 1.0, Y(367) + 0.24, z, 180)])
# dossier à boudins horizontaux (traits sur la face avant du dossier)
_yb = Y(390) - 0.18 - 0.003
add((X(1197), _yb - 0.01, X(1293), _yb, 0.4, 0.8),
    SEGS([((X(1199), _yb, z_), (X(1291), _yb, z_)) for z_ in (0.52, 0.62, 0.72)], shade(BANQ_OCELLE, 0.78), 1.1, n=[0, -1]), tag='siege')
wall_screen(X(1216), Y(212), 90, 1.05, 1.2, 0.7)

# ====================================================================== ESPACE DE TRAVAIL OUVERT (3 benchs x 6)
def bench(gx0, gy0, gx1, gy1, tops, rows=3):
    x0, y0, x1, y1 = X(gx0), Y(gy0), X(gx1), Y(gy1)
    w = (x1 - x0) / rows
    ym = (y0 + y1) / 2
    seats = []
    for k in range(rows):
        a, b = x0 + w * k, x0 + w * (k + 1)
        cx = (a + b) / 2
        items = [lambda z, cx=cx: monitor(cx, ym - 0.16, -90, z), lambda z, cx=cx: monitor(cx, ym + 0.16, 90, z)]
        rr = random.Random(int(cx * 100))
        if rr.random() < 0.7: items.append(lambda z, cx=cx: laptop(cx + 0.1, y0 + 0.28, 90, z))
        if rr.random() < 0.6: items.append(lambda z, cx=cx: mug(cx - 0.3, y1 - 0.2, z))
        if rr.random() < 0.5: items.append(lambda z, cx=cx: notebook(cx - 0.18, y1 - 0.3, 0, z))
        if rr.random() < 0.35: items.append(lambda z, a=a: plant_small(a + 0.12, ym - 0.3, z))
        desk(a, y0, b, y1, 0.74, tops[k % len(tops)], WOOD2, items=items, panel=('x', '#e4e1dc'), frame='trestle')
        seats.append((cx, y0 - 0.32, 90))
        seats.append((cx, y1 + 0.32, -90))
    return seats

# Rendus des îlots : plateaux blancs sur piètement chêne, fauteuils noirs à assise lin, écrans clairs
seatsA = bench(615, 207, 754, 263, [WHITE])
seatsB = bench(617, 338, 755, 394, [WHITE])
seatsC = bench(618, 587, 757, 643, [WHITE])
ASSISE_OS = '#cdbfae'
occ = {('A', 3): 'sit_type', ('A', 4): 'sit_phone', ('B', 1): 'sit_type', ('B', 4): 'sit_type',
       ('C', 0): 'sit_type', ('C', 2): 'sit_talk'}
SIEGE_MARCHEUR = {}   # poste libre où vient s'asseoir le personnage animé (bench C, rangée nord)
for tag, seats in (('A', seatsA), ('B', seatsB), ('C', seatsC)):
    for i, (sx, sy, a) in enumerate(seats):
        pose = occ.get((tag, i))
        if (tag, i) == ('C', 4):
            # Le fauteuil est dessiné par l'animation (vide, puis occupé) : il sort de la scène fixe.
            col = CHAR
            o = task_chair(sx, sy, a, col, seat=ASSISE_OS)
            eng.OBJS.remove(o)
            SIEGE_MARCHEUR.update(x=sx, y=sy, a=a, col=col, vide=o)
            continue
        task_chair(sx, sy, a, CHAR, pose, ST() if pose else None, seat=ASSISE_OS)


# Horizon (poste à 2) et salle Quatro (réunion à 4), d'après le rendu de l'open space. Horizon est
# ouverte au nord (entrée, sous un linteau), avec une claustra de lames en chêne au sud ; Quatro est une cabine en chêne plein (côtés nord
# et sud et cloison commune), vitrée avec cadres en chêne côté porte. Bureaux blancs sur piètement chêne,
# fauteuils noirs à assise lin, écrans, plante, gourde, lampe noire.
def claustra_y(a, c, gy, z0=0.0, z1=2.3, pas=0.085, larg=0.045, prof=0.08):
    """Claustra : lames verticales en chêne de gx=a à gx=c sur la ligne gy du plan, entre deux lisses."""
    x0, x1, ym = X(a), X(c), Y(gy)
    n_ = max(2, round((x1 - x0) / pas))
    s = BOX(x0, ym - prof / 2, x1, ym + prof / 2, z0, z0 + 0.08, CHENE, 0.4, top='#dcc09b')
    for k in range(n_ + 1):
        xx = x0 + larg / 2 + (x1 - x0 - larg) * k / n_
        s += BOX(xx - larg / 2, ym - prof / 2, xx + larg / 2, ym + prof / 2, z0 + 0.08, z1, CHENE, 0.35, top='#dcc09b')
    return add((x0, ym - prof / 2, x1, ym + prof / 2, z0, z1), s, tag='vitre')
def claustra_x(gx, b, d, z0=0.0, z1=2.28, pas=0.085, larg=0.045, prof=0.06, dx=0.0):
    """Claustra de lames verticales en chêne de gy=b à gy=d, le long de la ligne gx du plan (décalée de dx)."""
    xm, y0, y1 = X(gx) + dx, Y(b), Y(d)
    n_ = max(2, round((y1 - y0) / pas))
    s = BOX(xm - prof / 2, y0, xm + prof / 2, y1, z0, z0 + 0.08, CHENE, 0.4, top='#dcc09b')
    s += BOX(xm - prof / 2, y0, xm + prof / 2, y1, z1 - 0.1, z1, CHENE, 0.4, top='#dcc09b')
    for k in range(n_ + 1):
        yy = y0 + larg / 2 + (y1 - y0 - larg) * k / n_
        s += BOX(xm - prof / 2, yy - larg / 2, xm + prof / 2, yy + larg / 2, z0 + 0.08, z1 - 0.1, CHENE, 0.35, top='#dcc09b')
    return add((xm - prof / 2, y0, xm + prof / 2, y1, z0, z1), s, tag='vitre')
# Horizon : pavillon à ossature chêne (rendu) : poteaux d'angle, linteau au-dessus de l'entrée nord,
# côté sud en claustra de lames verticales sous une traverse, lames aussi devant la cloison de Quatro.
Box(617, 452, 621, 456, 0, 2.45, CHENE, 0.6, '#dcc09b')   # poteau nord-ouest
Box(617, 523, 621, 527, 0, 2.45, CHENE, 0.6, '#dcc09b')   # poteau sud-ouest
Box(621, 452, 690, 455, 2.28, 2.45, CHENE, 0.6, '#dcc09b')   # linteau au-dessus de l'entrée
Box(621, 524, 690, 527, 2.28, 2.45, CHENE, 0.6, '#dcc09b')   # traverse haute du côté sud
claustra_y(621, 690, 525.5, 0.0, 2.28)
claustra_x(690, 455, 524, dx=-0.035)   # lames côté Horizon, devant la cloison pleine de Quatro
Box(693, 452, 747, 455, 0, 2.45, CHENE, 0.6, '#dcc09b')   # Quatro : côté nord en chêne plein
Box(693, 524, 747, 527, 0, 2.45, CHENE, 0.6, '#dcc09b')   # Quatro : côté sud en chêne plein
Gl(744, 455, 747, 472); Gl(744, 503, 747, 524)
T(742, 472, 750, 503); D(747, 503, 31, -90, 'glass')
Box(690, 452, 693, 527, 0, 2.45, CHENE, 0.6, '#dcc09b')   # cloison pleine en chêne entre les deux salles
desk(*Pt(624, 458), *Pt(650, 522), h=0.74, top=WHITE, leg=WOOD2, frame='trestle_y',
     items=[lambda z: monitor(X(643), Y(472), 0, z), lambda z: monitor(X(643), Y(508), 0, z),
            lambda z: laptop(X(646), Y(490), 0, z), lambda z: plant_small(X(630), Y(466), z),
            lambda z: gourde(X(632), Y(492), z), lambda z: lampe_champi(X(630), Y(514), z, 0.3),
            lambda z: mug(X(645), Y(480), z), lambda z: notebook(X(645), Y(500), 0, z)])
task_chair(*Pt(660, 470), 180, CHAR, 'sit_type', ST(), seat=ASSISE_OS)
task_chair(*Pt(660, 510), 180, CHAR, seat=ASSISE_OS)
plant(*Pt(628, 432), 'leafy', 0.2, 0.42, 1.0)
# Quatro : table blanche sur piètement chêne, quatre fauteuils, tableau blanc sur chevalet en chêne
desk(*Pt(700, 478), *Pt(738, 502), h=0.74, top=WHITE, leg=WOOD2, frame='trestle',
     items=[lambda z: laptop(X(712), Y(484), 90, z), lambda z: notebook(X(728), Y(496), 0, z),
            lambda z: mug(X(722), Y(486), z), lambda z: gourde(X(732), Y(484), z, '#c9c4bc'),
            lambda z: plant_small(X(706), Y(495), z)])
for (gx, gy, a) in ((711, 467, 90), (727, 467, 90), (711, 513, -90), (727, 513, -90)):
    task_chair(*Pt(gx, gy), a, CHAR, seat=ASSISE_OS)
_tx, _ty0, _ty1 = X(697), Y(476), Y(504)
_tb = SEGS([((_tx, _ty0 + 0.05, 0), (_tx, _ty0 + 0.05, 1.75)), ((_tx, _ty1 - 0.05, 0), (_tx, _ty1 - 0.05, 1.75))], INK, 1.8)
_tb += SEGS([((_tx, _ty0 + 0.05, 0), (_tx, _ty0 + 0.05, 1.75)), ((_tx, _ty1 - 0.05, 0), (_tx, _ty1 - 0.05, 1.75))], CHENE, 1.0)
_tb += P([(_tx + 0.01, _ty0, 0.95), (_tx + 0.01, _ty1, 0.95), (_tx + 0.01, _ty1, 1.7), (_tx + 0.01, _ty0, 1.7)], '#fbfaf8', INK, 0.45)
_tb += L([(_tx + 0.012, _ty0 + 0.15, 1.45), (_tx + 0.012, _ty0 + 0.35, 1.5), (_tx + 0.012, _ty0 + 0.5, 1.42)], '#4d6e8a', 0.6)
_tb += L([(_tx + 0.012, _ty0 + 0.15, 1.25), (_tx + 0.012, _ty0 + 0.6, 1.25)], '#c0392b', 0.6)
add((_tx - 0.03, _ty0, _tx + 0.03, _ty1, 0, 1.75), _tb, tag='meuble')

# ====================================================================== COLONNE DE SERVICES (casiers, box, SPIX)
# Rendu de la colonne des box : façades vitrées à cadres en chêne sous une imposte blanche,
# pilastres arrondis en chêne entre les box, parquet en chevrons jusque dans les box, parois
# blanches, appliques rondes en laiton ; niche haute blanche (tablette en chêne arrondie,
# tabouret oscillant noir, carreaux de feutre, étagère sur équerres en laiton, cache-radiateur).
PAROI_BOX = '#f1eee9'
VIEUX_ROSE = '#b98c7f'
LAITON = '#c39a5b'
def chevrons(a, b, c, d, cw=0.3, ch=0.16):
    """Parquet en chevrons (lames dans le sens nord-sud) sur le rectangle (a, b)-(c, d) du plan."""
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    floor_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], PARQUET_MIEL, INK, 0.4, z=0.002)
    n_ = max(1, round((x1 - x0) / cw)); cw = (x1 - x0) / n_
    Ls_, Sp = [], []
    for c_ in range(n_):
        xa = x0 + c_ * cw; xb = xa + cw; xm = (xa + xb) / 2
        yy = y0
        while yy + ch <= y1 + 1e-6:
            Ls_ += [((xa, yy + ch), (xm, yy)), ((xm, yy), (xb, yy + ch))]
            yy += ch / 2
        Sp.append(((xm, y0), (xm, y1)))
    floor_lines(Ls_, PARQUET_JOINT, 0.32, z=0.003, sop=0.6, det=1)
    floor_lines(Sp, PARQUET_JOINT, 0.4, z=0.003, sop=0.6)
def vitrage(gx, gy0, gy1, depoli=False, h=2.1):
    """Paroi vitrée de box (cadre en chêne) ; depoli : bande dépolie à motif géométrique."""
    o = glass_ab((X(gx), Y(gy0)), (X(gx), Y(gy1)), h, 9, 0, 0.2, GLASS, CHENE)
    if depoli:
        x_, ya, yb = X(gx) - 0.006, Y(gy0) + 0.04, Y(gy1) - 0.04
        o['p'] += P([(x_, ya, 0.95), (x_, yb, 0.95), (x_, yb, 1.6), (x_, ya, 1.6)], '#f7f5f1', None, 0, op=0.55)
        n_ = max(2, round((yb - ya) / 0.22)); pas = (yb - ya) / n_
        zz = [(ya + pas * k, 0.95 if k % 2 == 0 else 1.6) for k in range(n_ + 1)]
        o['p'] += L([(x_ - 0.001, y_, z_) for y_, z_ in zz], '#d9d4cc', 0.45)
        o['p'] += L([(x_ - 0.001, y_, 1.6 + 0.95 - z_) for y_, z_ in zz], '#d9d4cc', 0.45)
    return o
def pilastre(gx, gy, larg=0.2, prof=0.09, h=2.33):
    """Pilastre en chêne au nez d'une cloison, face arrondie côté couloir (ouest)."""
    x1, yc = X(gx) - 0.004, Y(gy)
    pts = [(x1 - prof * math.cos(math.radians(a)), yc + larg / 2 * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
    s = PR(pts, 0, h, CHENE, FINE, smooth=True)
    s += SEGS([((x1 - prof * 0.75, yc + larg * t_, 0.04), (x1 - prof * 0.75, yc + larg * t_, h - 0.04)) for t_ in (-0.24, 0.0, 0.24)], '#b89169', 0.35)
    return add(bb2(pts, 0, h), s, tag='meuble')
def tabouret_oscillant(x, y, h=0.66, col='#2b2a29'):
    s = G((x, y, 0.02), PR(circle_pts(x, y, 0.17, 18), 0, 0.05, col, FINE, smooth=True))
    s += G((x, y, h / 2), L([(x, y, 0.05), (x, y, h - 0.06)], INK, 3.4) + L([(x, y, 0.05), (x, y, h - 0.06)], col, 2.4))
    s += G((x, y, h), PR(circle_pts(x, y, 0.16, 18), h - 0.07, h, col, FINE, smooth=True)
           + L([(x + 0.12, y + 0.11, h - 0.06), (x + 0.13, y + 0.12, h - 0.2)], '#c0392b', 0.9))
    shadow(circle_pts(x, y, 0.18, 14), op=0.07, grow=0.0)
    return add((x - 0.18, y - 0.18, x + 0.18, y + 0.18, 0, h), s, tag='siege')
def tablette_fond(gy0, gy1, prof=0.42, h=0.95, items=()):
    """Tablette murale en chêne contre le mur du noyau (fond de la niche), angle avant sud arrondi
    et bandeau cintré sous l'arrondi, comme sur le rendu."""
    x1, y0, y1 = X(858) - 0.004, Y(gy0), Y(gy1) - 0.006
    x0 = x1 - prof; R_ = prof * 0.85
    arc = [(x0 + R_ + R_ * math.cos(math.radians(a)), y1 - R_ + R_ * math.sin(math.radians(a))) for a in range(90, 181, 10)]
    pts = [(x1, y0), (x1, y1)] + arc + [(x0, y0)]
    s = G(((x0 + x1) / 2, (y0 + y1) / 2, h - 0.05), PR(pts, h - 0.06, h, CHENE, FINE, smooth=True, top='#dcc09b'))
    s += G(((x0 + x1) / 2, y1 - R_ / 2, h - 0.2), PR(arc + [(x0 + R_, y1 - R_)], h - 0.24, h - 0.06, CHENE, FINE, smooth=True))
    for it in items:
        pr_ = it(h); s += G(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.1), pr_)
    return add(bb2(pts, h - 0.24, h + 0.45), s, tag='table')
def sac_a_dos(x, y, col='#7b7f6f'):
    """Sac à dos posé au sol, rabat et sangles."""
    s = PR(rrect_pts(x, y, 0.16, 0.28, 0.05, 90), 0, 0.42, col, FINE, smooth=True)
    s += PR(rrect_pts(x - 0.005, y, 0.14, 0.24, 0.05, 90), 0.42, 0.46, col, FINE, smooth=True)
    s += P([(x - 0.081, y - 0.11, 0.43), (x - 0.081, y + 0.11, 0.43), (x - 0.081, y + 0.11, 0.3), (x - 0.081, y - 0.11, 0.3)], '#6b6f60', INK, 0.4)
    s += P([(x - 0.081, y - 0.1, 0.22), (x - 0.081, y + 0.1, 0.22), (x - 0.081, y + 0.1, 0.06), (x - 0.081, y - 0.1, 0.06)], '#8a5a3c', INK, 0.4)
    shadow(rrect_pts(x, y, 0.18, 0.3, 0.05, 90), op=0.07, grow=0.0)
    return add((x - 0.09, y - 0.15, x + 0.09, y + 0.15, 0, 0.46), s, tag='meuble')
def applique_laiton(gx, gy, z=1.6):
    """Applique ronde en laiton sur la face ouest du mur du noyau (fond des box)."""
    q = sur_mur((X(858) - 0.004, Y(gy) - 0.15), (0, 1), (-1, 0))
    f = forme_mur(q, cercle_mur(0.15, z, 0.13, 24), LAITON, (-1, 0), INK, 0.4)
    f += forme_mur(q, cercle_mur(0.15, z, 0.075, 20), '#fbf3df', (-1, 0), None, 0)
    return add((X(858) - 0.024, Y(gy) - 0.15, X(858) - 0.004, Y(gy) + 0.15, z - 0.14, z + 0.14), f, tag='ecran')
def casque_velo(x, y, z, col='#f4f2ee'):
    s = PR(circle_pts(x, y, 0.13, 16), z, z + 0.06, col, FINE, smooth=True)
    s += PR(circle_pts(x, y, 0.105, 16), z + 0.06, z + 0.11, col, FINE, smooth=True)
    s += PR(circle_pts(x + 0.02, y, 0.06, 12), z + 0.11, z + 0.135, col, FINE, smooth=True)
    s += L([(x - 0.12, y - 0.05, z + 0.03), (x - 0.12, y + 0.05, z + 0.03)], '#2f2d2c', 1.6)
    return add((x - 0.13, y - 0.13, x + 0.13, y + 0.13, z, z + 0.14), s, tag='meuble')

lockers(*Pt(805, 214), *Pt(857, 232), 1.35, 4, 3, WOOD)
# Touchdown (niche haute ouverte sur le couloir)
chevrons(805, 232, 858, 289)
_col = [(X(805) - 0.004 - 0.12 * math.cos(math.radians(a)), Y(232) + 0.15 + 0.15 * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
add(bb2(_col, 0, 2.33), PR(_col, 0, 2.33, CHENE, FINE, smooth=True)
    + SEGS([((X(805) - 0.007 - 0.12 * math.cos(math.radians(a)), Y(232) + 0.15 + 0.15 * math.sin(math.radians(a)), 0.04),
             (X(805) - 0.007 - 0.12 * math.cos(math.radians(a)), Y(232) + 0.15 + 0.15 * math.sin(math.radians(a)), 2.29)) for a in (-50, -20, 10, 40)],
           '#b89169', 0.35), tag='meuble')   # colonne arrondie habillée de chêne
tablette_fond(258, 289, 0.42, 0.95,
              items=[lambda z: laptop(X(858) - 0.22, Y(277), 0, z), lambda z: lampe_champi(X(858) - 0.16, Y(262), z, 0.3),
                     lambda z: mug(X(858) - 0.3, Y(285), z, '#d8c3a5')])
tabouret_oscillant(*Pt(829, 281))
sac_a_dos(X(839), Y(285))
# Box A : façade vitrée, double porte ; table haute ronde, pouf à poignée, pouf boule, banquette
W(805, 289, 808, 420, H_CUT, z0=2.1)                                  # imposte blanche des box A et B
vitrage(806.5, 289, 313)
D(806.5, 313, 12, 90, 'glass', 2.1); D(806.5, 337, 12, -90, 'glass', 2.1); T(803, 313, 810, 337)
vitrage(806.5, 337, 348.5)
W(808, 289, 858, 292, H_CUT); W(808, 347, 858, 350, H_CUT); W(808, 417, 858, 420, H_CUT)
for gy in (290.5, 348.5, 418.5):
    pilastre(805, gy)
chevrons(808, 292, 858, 347)
sofa(*Pt(832, 294), *Pt(856, 345), back='e', col='#c6bfb5', arms=False, pillows=2, pcol=[VIEUX_ROSE], persons=[(0.5, 'sit_phone')])
table_round(X(821), Y(320), 0.22, 0.74, CHENE, items=[lambda z: mug(X(819), Y(318), z, '#d8c3a5')])
_pf = pouf(*Pt(816, 300), 0.19, 0.42, '#bdb8b1')
_pf['p'] += L([(X(816) + 0.12 * math.cos(math.radians(a)), Y(300), 0.42 + 0.11 * math.sin(math.radians(a))) for a in range(0, 181, 20)], '#8a6f55', 1.3)
_pf['b'][5] = round(0.42 + 0.12, 4)
pouf(*Pt(817, 338), 0.18, 0.4, '#c9a6a0')
applique_laiton(858, 306)
# Box B : façade vitrée à bande dépolie, porte vitrée ; banquettes vieux rose face à face
vitrage(806.5, 348.5, 372)
D(806.5, 372, 24, 90, 'glass', 2.1); T(803, 372, 810, 396)
vitrage(806.5, 396, 420, depoli=True)
chevrons(808, 350, 858, 417)
sofa(*Pt(814, 354), *Pt(852, 368), back='n', col=VIEUX_ROSE, arms=False, modules=2, persons=[(0.5, 'sit_talk')])
sofa(*Pt(814, 399), *Pt(852, 413), back='s', col=VIEUX_ROSE, arms=False, modules=2)
desk(*Pt(832, 373), *Pt(851, 394), h=0.74, top=CHENE, leg=CHAR, items=[lambda z: laptop(X(841), Y(378), 90, z)])
applique_laiton(858, 384)
lockers(*Pt(806, 420), *Pt(856, 437), 1.35, 4, 3, WOOD)
casque_velo(X(846), Y(428), 1.35)
lockers(*Pt(808, 505), *Pt(857, 522), 1.35, 4, 3, WOOD)
# Box C : cabine vitrée (cadres en chêne), parois blanches
for (a, b, c, d, h) in ((810, 523, 856, 527, H_PORTE), (810, 596, 856, 600, H_PORTE)):
    Box(a, b, c, d, 0, h, PAROI_BOX, 0.8, CHENE)
for gy in (525, 598):
    pilastre(810, gy, 0.16, 0.07, H_PORTE)
chevrons(812, 527, 856, 596)
vitrage(812, 527, 547)
T(808, 547, 816, 577)
D(812, 577, 28, -90, 'glass', H_PORTE)
vitrage(812, 577, 596, depoli=True)
sofa(*Pt(814, 527), *Pt(852, 543), back='n', col=VIEUX_ROSE, arms=False, modules=2, persons=[(0.5, 'sit_phone')])
sofa(*Pt(814, 580), *Pt(852, 596), back='s', col=VIEUX_ROSE, arms=False, modules=2)
desk(*Pt(832, 551), *Pt(851, 573), h=0.74, top=CHENE, leg=CHAR, items=[lambda z: laptop(X(841), Y(556), 90, z)])
applique_laiton(858, 562)
# Touchdown : poste une place ouvert, sans porte : un simple retour d'angle (paroi nord et
# amorce côté couloir), parois blanches et chêne comme les box
for (a, b, c, d, h) in ((810, 601, 856, 605, H_PORTE), (810, 605, 814, 627, H_PORTE)):
    Box(a, b, c, d, 0, h, PAROI_BOX, 0.8, CHENE)
pilastre(810, 603, 0.16, 0.07, H_PORTE)
chevrons(814, 605, 856, 655)
desk(*Pt(816, 605), *Pt(850, 618), h=0.74, top=CHENE, leg=CHAR,
     items=[lambda z: laptop(X(833), Y(610), 90, z), lambda z: lampe_champi(X(846), Y(610), z, 0.3)])
sofa(*Pt(820, 634), *Pt(846, 650), back='s', col=VIEUX_ROSE, arms=False, modules=1, persons=[(0.5, 'sit_type')])
lockers(*Pt(811, 657), *Pt(857, 674), 1.35, 3, 3, WOOD)

# ====================================================================== NOYAU (simplifié)
# Noyau fermé (escalier central, ascenseurs et palier d'entrée, serveur) : imposte au-dessus des
# portes doubles et plafond posé sur les murs. La porte d'entrée (côté Lobby) est ouverte, vers
# le palier comme sur le plan ; la porte ouest est fermée. L'intérieur reste décrit : il apparaît
# quand on sélectionne un espace du noyau (le sol de l'espace est redessiné par-dessus).
HC = H_PART
W(858, 203, 863, 452, HC); W(858, 492, 863, 690, HC)
T(856, 452, 865, 492); D(860.5, 452, 20, 90, h=2.1); D(860.5, 492, 20, -90, h=2.1)
W(858, 452, 863, 492, HC, z0=2.1)
W(858, 203, 1078, 208, HC)
W(1072, 208, 1078, 450, HC); T(1070, 450, 1080, 490); D(1075, 450, 20, 180, h=2.1); D(1075, 490, 20, 180, h=2.1)   # entrée, ouverte
W(1072, 450, 1078, 490, HC, z0=2.1)
W(1072, 490, 1078, 690, HC)
W(858, 686, 1078, 692, HC)
_px0, _px1 = _faces(X(858), X(863))[0], _faces(X(1072), X(1078))[1]
_py0, _py1 = _faces(Y(203), Y(208))[0], _faces(Y(686), Y(692))[1]
plafond(_px0, _py0, _px1, _py1, HC)
Box(863, 213, 960, 330, 0, HC, '#e3ded8', 0.8, 'hatch')
Box(1035, 210, 1072, 340, 0, HC, '#e3ded8', 0.8, 'hatch')
W(965, 262, 1032, 266, HC); W(965, 266, 969, 335, HC); W(1028, 266, 1032, 335, HC); W(965, 331, 1028, 335, H_CUT)
Box(985, 285, 1005, 305, 0, 1.35, CHAR, 0.6, '#3c3936')
W(893, 345, 1040, 350, HC); W(893, 350, 898, 445, HC); W(1035, 350, 1040, 445, HC); W(955, 350, 982, 445, HC)
W(898, 440, 906, 445, HC); W(950, 440, 955, 445, HC); W(982, 440, 986, 445, HC); W(1028, 440, 1035, 445, HC)
for (a, b) in ((906, 950), (986, 1028)):
    mid = (a + b) / 2
    add((X(a), Y(441), X(b), Y(444), 0, HC), BOX(X(a), Y(441), X(b), Y(444), 0, HC, '#cfccc6', 0.6) +
        L([(X(mid), Y(444) + 0.001, 0), (X(mid), Y(444) + 0.001, HC)], INK, 0.5, n=[0, 1]) +
        L([(X(mid), Y(441) - 0.001, 0), (X(mid), Y(441) - 0.001, HC)], INK, 0.5, n=[0, -1]))
zone(898, 350, 955, 440, '#d4d3cf')
zone(982, 350, 1035, 440, '#d4d3cf')
Box(893, 466, 952, 561, 0, HC, '#e3ded8', 0.8, 'hatch')
W(935, 550, 1000, 554, HC); W(935, 554, 939, 610, HC); W(996, 554, 1000, 610, HC); W(939, 606, 996, 610, H_CUT)
zone(939, 554, 996, 606, '#d4d3cf')

# ====================================================================== EST : CONSULTATION, CAFÉTÉRIA
etagere_materio(1078, 210, 1097, 447, 2.2, 'e', 6, 0.62, 23)   # Matériauthèque : rayonnage le long du noyau
cxb, cyb, rb = X(1150), Y(513), m(23.5)
bar_pts = [(cxb + rb * math.cos(math.radians(a)), cyb + rb * math.sin(math.radians(a))) for a in range(180, 361, 15)]
bar_pts += [(X(1173), Y(553)), (X(1126), Y(553))]
# Rendus du Bistro : comptoir courbe en chêne cannelé, plateau en terrazzo blanc, tabourets noirs
_bar = PR(bar_pts, 0, 1.05, '#d4b38d', FINE, smooth=True, top=MARBRE)
for a in range(183, 358, 6):   # cannelures, visibles seulement du côté de la caméra
    ca_, sa_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    _bar += L([(cxb + rb * ca_ * 1.002, cyb + rb * sa_ * 1.002, 0.06), (cxb + rb * ca_ * 1.002, cyb + rb * sa_ * 1.002, 0.98)], '#a8865f', 0.45, n=[r(ca_), r(sa_)])
add(bb2(bar_pts, 0, 1.05), _bar)
NOIR_MAT = '#2f2d2c'
stool(*Pt(1143, 489), 0.75, NOIR_MAT, legs=NOIR_MAT)
stool(*Pt(1167, 495), 0.75, NOIR_MAT, 'sit_cup', 135, ST(), legs=NOIR_MAT)
stool(*Pt(1181, 516), 0.75, NOIR_MAT, legs=NOIR_MAT)
stool(*Pt(1181, 540), 0.75, NOIR_MAT, legs=NOIR_MAT)
def kitchen_run(a, b, c, d, h=0.92):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    s = BOX(x0, y0, x1, y1, 0.08, h - 0.04, WHITE, FINE)
    s += BOX(x0 - 0.02, y0, x1 + 0.02, y1, h - 0.04, h, BEIGE_D, FINE)
    n = 6
    s += SEGS([((x1, y0 + (y1 - y0) * k / n, 0.1), (x1, y0 + (y1 - y0) * k / n, h - 0.06)) for k in range(1, n)], INK, 0.35, n=[1, 0])
    ya, yb = y0 + (y1 - y0) * 2 / n, y0 + (y1 - y0) * 3 / n
    s += P([(x1 + 0.001, ya + 0.04, 0.14), (x1 + 0.001, yb - 0.04, 0.14), (x1 + 0.001, yb - 0.04, h - 0.1), (x1 + 0.001, ya + 0.04, h - 0.1)], CHAR, INK, 0.4, n=[1, 0])
    s += G((x0 + 0.1, y0 + 0.4, h + 0.2), BOX(x0 + 0.12, y0 + 0.25, x1 - 0.08, y0 + 0.6, h, h + 0.42, CHAR, 0.45), 0.5)
    s += G((x0 + 0.1, y0 + 1.1, h + 0.2), BOX(x0 + 0.12, y0 + 0.95, x1 - 0.12, y0 + 1.2, h, h + 0.35, '#e9e6e0', 0.45), 0.5)
    s += G((x1 - 0.15, y0 + 0.75, h), mug(x1 - 0.15, y0 + 0.72, h) + mug(x1 - 0.18, y0 + 0.82, h, PETROLE_L), 0.5)
    fr = PR(circle_pts(x1 - 0.25, y0 + 1.75, 0.13, 16), h, h + 0.08, WOOD2, 0.45, smooth=True)
    for k in range(4):
        fr += C((x1 - 0.25 + 0.06 * math.cos(k * 1.6), y0 + 1.75 + 0.06 * math.sin(k * 1.6), h + 0.11), 1.5, 1.5,
                [TERRA_D, TERRA, SAGE_D, BEIGE_D][k], INK, 0.35)
    s += G((x1 - 0.25, y0 + 1.75, h), fr, 0.5)
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.08)
    return add((x0, y0, x1, y1, 0, h + 0.45), s, tag='meuble')
kitchen_run(1150, 553, 1173, 692)
cabinet(*Pt(1126, 556), *Pt(1150, 665), 1.5, WOOD, 3)
W(1078, 551, 1080, 556); T(1080, 550, 1110, 557); D(1080, 553, 30, 90); W(1110, 551, 1126, 556)
W(1078, 665, 1126, 669, H_CUT)
desk(*Pt(1084, 600), *Pt(1098, 655), h=0.45, top=WOOD, leg=WOOD2, frame='trestle_y')
def suitcase(x, y, col):
    s = BOX(x - 0.22, y - 0.12, x + 0.22, y + 0.12, 0.04, 0.62, col, 0.5) + L([(x, y, 0.62), (x, y, 0.74)], INK, 0.8)
    return add((x - 0.22, y - 0.12, x + 0.22, y + 0.12, 0, 0.75), s)
suitcase(X(1112), Y(580), PETROLE_M); suitcase(X(1112), Y(605), BLUEG)
desk(*Pt(1079, 669), *Pt(1103, 690), h=0.9, top=BEIGE_D, leg=WHITE, frame='trestle',
     items=[lambda z: BOX(X(1082), Y(672), X(1100), Y(686), z, z + 0.3, '#e9e6e0', 0.45)])
cabinet(*Pt(1103, 669), *Pt(1126, 690), 1.8, '#eceae5', 1)
cabinet(*Pt(1126, 669), *Pt(1150, 690), 1.8, '#eceae5', 1)
# Personne du café (animée, rejouée par src/maquette/marcheur.ts) : elle arrive du palier des
# ascenseurs par la porte d'entrée, traverse le Lobby en contournant l'îlot et ses tabourets,
# puis s'arrête au linéaire café, une tasse à la main, avant de s'effacer.
_st_cafe = ST()
if not ANIMATIONS:
    person(X(1186), Y(600), 180, 'cup', _st_cafe)
else:
    MARCHEURS.append({
        'st': [_st_cafe['skin'], _st_cafe['hair'], _st_cafe['top'], _st_cafe['pants'], _st_cafe['hs'], 1 if _st_cafe['skirt'] else 0, _st_cafe['shoes']],
        'chemin': [[r(X(1052)), r(Y(470))], [r(X(1200)), r(Y(468))], [r(X(1200)), r(Y(600))], [r(X(1186)), r(Y(600))]],
        'pauses': [0.6, 0.5, 0.3, 8.0],
        'regard': 180,
        'poseFin': 'cup',
    })

# convivialité nord-est
cabinet(*Pt(1192, 394), *Pt(1223, 415), 1.8, WOOD, 2)   # armoire « 1er secours »
# Banquette courbe : elle commence au bord est de l'armoire, comme au plan (aucun module devant l'armoire)
curved_bench(X(1218), Y(477), m(56), m(78), -80, 0, BORDEAUX, n=8, pillows=[(-62, MOUTARDE), (-40, '#e9b8a8'), (-18, MOUTARDE), (-6, '#e9b8a8')])
plant(*Pt(1284, 410), 'grass', 0.2, 0.5, 1.1, '#efe9df')
table_round(*Pt(1203, 437), 0.21, h=0.45, top=CERISE, base=CERISE)   # tabouret laqué cerise
table_round(*Pt(1237, 447), 0.45, h=0.72, top=WOOD, base=WOOD2, items=[lambda z: mug(X(1232), Y(445), z), lambda z: notebook(X(1242), Y(452), 20, z, SAGE_D), lambda z: laptop(X(1240), Y(440), 200, z)])
suspension(X(1237), Y(447), 2.32, 1.8, 'dome', CERISE, 1.05)   # grande suspension laquée rouge
armchair(*Pt(1226, 483), -74, '#6f7b59', 'sit_cup', ST(), 0.78, 0.74)

# coins repas le long de la façade (rendu du Bistro) : banquette en tissu beige texturé, tables à
# plateau laqué aubergine sur pied tourné en chêne (perles et bague noire), chaises coque blanches
# à pieds noirs, rampes de trois dômes gris, rideaux ocre aux fenêtres.
LIN_BANQ = '#dccbb3'; CH_CAFE = '#ebe8e3'; AUBERGINE = '#5e1f2e'; CHENE_TOURNE = '#d9b483'
def table_bobine(a, b, c, d, h=0.74, top=AUBERGINE, items=()):
    """Table de bistrot : plateau laqué, pied central tourné en chêne (perles, bague noire), socle noir."""
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    def tour(r_, z0, z1, col): return PR(circle_pts(x, y, r_, 16), z0, z1, col, FINE, smooth=True)
    pied = tour(0.2, 0, 0.03, NOIR_MAT) + tour(0.06, 0.03, 0.1, CHENE_TOURNE) + tour(0.095, 0.1, 0.27, CHENE_TOURNE)
    pied += tour(0.085, 0.27, 0.33, NOIR_MAT) + tour(0.1, 0.33, 0.5, CHENE_TOURNE) + tour(0.055, 0.5, 0.6, CHENE_TOURNE)
    pied += tour(0.08, 0.6, h - 0.03, CHENE_TOURNE)
    parts = G((x, y, 0.3), pied, -0.5)
    parts += G((x, y, h), BOX(x0, y0, x1, y1, h - 0.03, h, top, FINE, top='#6e2a3a'))
    for it in items:
        pr_ = it(h); c_ = meubles._centre(pr_)
        parts += G((c_[0], c_[1], h + 0.1), pr_, 0.5)
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], op=0.06, grow=0.02)
    return add((x0, y0, x1, y1, 0, h + 0.5), parts, tag='table')
def rampe_domes(x, ya, yb, z=1.95, col='#d6d4cf', n=3):
    """Rampe suspendue : barre horizontale portant n dômes gris (au-dessus d'une rangée de tables)."""
    s = L([(x, ya, z + 0.06), (x, yb, z + 0.06)], INK, 1.6) + L([(x, ya, z + 0.06), (x, yb, z + 0.06)], '#b9b6b0', 0.7)
    for y_ in (ya + 0.1, yb - 0.1):
        s += L([(x, y_, 2.32), (x, y_, z + 0.06)], INK, 0.5)
    for k in range(n):
        y_ = ya + (yb - ya) * (k + 0.5) / n
        s += L([(x, y_, z + 0.06), (x, y_, z)], INK, 0.6)
        s += PR(circle_pts(x, y_, 0.06, 12), z - 0.04, z, col, 0.4, smooth=True)
        s += PR(circle_pts(x, y_, 0.17, 18), z - 0.16, z - 0.04, col, 0.45, smooth=True)
        s += C((x, y_, z - 0.17), 2.4, 1.0, '#fff6df', None, 0)
    return add((x - 0.18, min(ya, yb), x + 0.18, max(ya, yb), z - 0.18, 2.32), s, tag='luminaire')
for (a, b) in ((580, 632), (632, 683)):
    sofa(*Pt(1270, a), *Pt(1293, b), back='e', col=LIN_BANQ, arms=False)
for gy_ in (594, 618, 645, 668):
    its = []
    if gy_ in (618, 645): its = [lambda z, g=gy_: mug(X(1262), Y(g), z)]
    if gy_ == 594: its = [lambda z: plant_small(X(1266), Y(594), z, random.Random(61), pot='#d9a3a0')]
    if gy_ == 668: its = [lambda z: laptop(X(1265), Y(668), 0, z)]
    table_bobine(1255, gy_ - 9, 1275, gy_ + 9, items=its)
shell_chair(*Pt(1246, 594), 0, CH_CAFE, legs=CHAR)
shell_chair(*Pt(1246, 618), 0, CH_CAFE, legs=CHAR)
shell_chair(*Pt(1246, 645), 0, CH_CAFE, legs=CHAR)
shell_chair(*Pt(1246, 668), 0, CH_CAFE, 'sit_type', ST(), legs=CHAR)
for gy_ in (606, 656):   # rampes de trois dômes gris au-dessus des tables
    rampe_domes(X(1263), Y(gy_ - 22), Y(gy_ + 22))
for (a, b) in ((579, 589), (726, 732), (764, 774)):   # rideaux ocre aux fenêtres de la façade
    o_ = rideau((X(1298) - 0.05, Y(a)), (X(1298) - 0.05, Y(b)), 0.02, 2.3, '#c99a45', 4)
    o_['t'] = 'ecran'

# grande table ovale (8) : chaises bordeaux sur un tapis à motifs (rendu du café, au fond)
def tapis_raye(a, b, c, d):
    """Tapis à bandes (rendu) : fond gris-bleu, bandes bleu canard, corail et crème, bordure corail."""
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    floor_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], '#aebfc0', INK, 0.45)
    cols = ['#5d8f8d', '#e9e2d6', '#d0705a', '#e9e2d6', '#8fa9ac']
    yy, k = y0 + 0.14, 0
    while yy < y1 - 0.2:
        hb = 0.07 if k % 2 else 0.1
        floor_poly([(x0 + 0.14, yy), (x1 - 0.14, yy), (x1 - 0.14, yy + hb), (x0 + 0.14, yy + hb)], cols[k % len(cols)], None, 0, z=0.001)
        yy += hb + 0.09; k += 1
    floor_poly([(x0 + 0.08, y0 + 0.08), (x1 - 0.08, y0 + 0.08), (x1 - 0.08, y1 - 0.08), (x0 + 0.08, y1 - 0.08)], 'none', '#c25b4d', 0.9)
tapis_raye(1140, 752, 1256, 850)
table_shape(stadium_pts(X(1197), Y(801), m(85), m(42), 0, 12), h=0.74, top=WOOD,
            ped=[(X(1178), Y(801), 0.16, 0.5), (X(1216), Y(801), 0.16, 0.5)], leg=CHENE_TOURNE,
            items=[lambda z: plant_small(X(1197), Y(801), z), lambda z: mug(X(1183), Y(790), z), lambda z: laptop(X(1212), Y(812), -90, z),
                   lambda z: mug(X(1220), Y(793), z, PETROLE_L)])
for (gx_, gy_, a, pose) in ((1183, 769, 90, None), (1211, 769, 90, 'sit_talk'), (1183, 834, -90, 'sit_cup'), (1211, 834, -90, None),
                            (1159, 781, 40, None), (1235, 781, 140, None), (1159, 821, -40, None), (1235, 821, -140, None)):
    shell_chair(*Pt(gx_, gy_), a, '#8a2a40', pose, ST() if pose else None, legs=NOIR_MAT)
_lu = []   # lustre en anneau de verre au-dessus de la table ovale
_cx, _cy = X(1197), Y(801)
for k in range(28):
    a_ = 2 * math.pi * k / 28
    px_, py_ = _cx + 0.62 * math.cos(a_), _cy + 0.3 * math.sin(a_)
    _lu += L([(px_, py_, 1.9), (px_, py_, 2.04)], '#a9c2c6', 1.1)
_lu += L([(_cx + 0.62 * math.cos(2 * math.pi * k / 28), _cy + 0.3 * math.sin(2 * math.pi * k / 28), 2.04) for k in range(29)], INK, 0.5)
_lu += L([(_cx + 0.62 * math.cos(2 * math.pi * k / 28), _cy + 0.3 * math.sin(2 * math.pi * k / 28), 1.9) for k in range(29)], '#8fa7ab', 0.5)
for a_ in (0.5, 2.6, 4.7):
    _lu += L([(_cx + 0.62 * math.cos(a_), _cy + 0.3 * math.sin(a_), 2.32), (_cx + 0.62 * math.cos(a_), _cy + 0.3 * math.sin(a_), 2.04)], INK, 0.4)
add((_cx - 0.63, _cy - 0.31, _cx + 0.63, _cy + 0.31, 1.88, 2.32), _lu, tag='luminaire')

for (a, b) in ((1118, 1170), (1170, 1243), (1243, 1295)):
    sofa(*Pt(a, 912), *Pt(b, 930), back='s', col=LIN_BANQ, arms=False)
for gx_ in (1132, 1154, 1195, 1217, 1257, 1279):
    its = [lambda z, g=gx_: mug(X(g), Y(902), z)] if gx_ in (1154, 1257) else []
    if gx_ == 1217: its = [lambda z: plant_small(X(1217), Y(902), z, random.Random(62), pot='#d9a3a0')]
    table_bobine(gx_ - 9.5, 893, gx_ + 9.5, 911, items=its)
    shell_chair(*Pt(gx_, 883), 90, CH_CAFE, legs=CHAR)
cabinet(*Pt(1095, 774), *Pt(1110, 860), 2.0, WOOD, 3)
cabinet(*Pt(1094, 862), *Pt(1112, 930), 0.9, WOOD, 2)
plant(*Pt(1122, 760), 'leafy', 0.24, 0.5, 1.2)

# ====================================================================== SUD-OUEST : O'1, O'2, OSMOSE
# O'1 et O'2 : façades vitrées côté couloir en verre teinté, dégradé du rose à l'orangé (rendu)
def verre_degrade(a, b, c, d):
    o = glass(X(a), Y(b), X(c), Y(d), 2.45, 1.2, 0, 0, 0.32, '#c9558e')
    ym = Y((b + d) / 2)
    o['p'] += P([(X(a), ym, 1.25), (X(c), ym, 1.25), (X(c), ym, 2.45), (X(a), ym, 2.45)], '#e8a05e', None, 0, op=0.25)
    return o
def porte_degradee(hgx, hgy, wgx, ang):
    """Porte vitrée teintée du même dégradé que les façades de O'1 et O'2."""
    o = D(hgx, hgy, wgx, ang, 'glass')
    fa = math.radians(ang); hx, hy = X(hgx), Y(hgy)
    bx, by = hx + m(wgx) * math.cos(fa), hy + m(wgx) * math.sin(fa); h = H_VITRE
    o['p'] += P([(hx, hy, 0.01), (bx, by, 0.01), (bx, by, h), (hx, hy, h)], '#c9558e', None, 0, op=0.32)
    o['p'] += P([(hx, hy, 1.25), (bx, by, 1.25), (bx, by, h), (hx, hy, h)], '#e8a05e', None, 0, op=0.25)
    return o
verre_degrade(640, 716, 668, 719)
T(668, 715, 700, 721); porte_degradee(700, 718, 32, 180)
Gl(700, 719, 705, 780); W(703, 780, 707, 815, H_CUT)
verre_degrade(705, 716, 740, 719)
T(740, 715, 772, 721); porte_degradee(772, 718, 32, 180)
Gl(772, 719, 775, 787)
W(640, 815, 775, 819, H_CUT)
desk(*Pt(647, 788), *Pt(701, 813), h=0.74, top=WOOD, leg=PETROLE_L, frame='trestle',
     items=[lambda z: monitor(X(674), Y(805), -90, z), lambda z: laptop(X(668), Y(796), -90, z), lambda z: mug(X(690), Y(795), z)])
task_chair(*Pt(676, 777), 90, None, 'sit_type', ST())
desk(*Pt(707, 788), *Pt(771, 813), h=0.74, top=WOOD, leg=PETROLE_L, frame='trestle',
     items=[lambda z: monitor(X(722), Y(805), -90, z), lambda z: monitor(X(755), Y(805), -90, z), lambda z: notebook(X(740), Y(796), 0, z)])
task_chair(*Pt(722, 777), 90, None, 'sit_type', ST())
task_chair(*Pt(755, 777), 90)
T(775, 784, 808, 790); D(775, 787, 33, 0, 'glass')
Gl(808, 785, 823, 789)
# OSMOSE : mur plein côté sanitaires, avec un grand écran TV face à la table
W(823, 785, 843, 937)
wall_screen(X(823) - 0.03, Y(879), 180, 0.95, 1.75, 0.98, tag='ecran')
table_shape(stadium_pts(X(733), Y(879), m(119), m(42), 0, 12), h=0.74, top=WHITE,
            ped=[(X(700), Y(879), 0.1, 0.7), (X(770), Y(879), 0.1, 0.7)], leg=CHAR,
            items=[lambda z: PR(stadium_pts(X(722), Y(879), m(24), m(7), 0, 6), z, z + 0.01, CHAR, 0.3, smooth=True),
                   lambda z: laptop(X(702), Y(868), 90, z), lambda z: laptop(X(768), Y(890), -90, z),
                   lambda z: mug(X(745), Y(870), z), lambda z: notebook(X(735), Y(890), -10, z), lambda z: mug(X(712), Y(892), z, PETROLE_L)])
for (gx_, gy_, a, pose) in ((702, 852, 90, 'sit_type'), (735, 852, 90, None), (768, 852, 90, None),
                            (702, 907, -90, None), (735, 907, -90, 'sit_talk'), (768, 907, -90, 'sit_type'),
                            (674, 860, 25, None), (672, 899, -25, None)):
    shell_chair(*Pt(gx_, gy_), a, PETROLE_L, pose, ST() if pose else None)
plant(*Pt(655, 832), 'olive', 0.22, 0.45, 0.85)

# ====================================================================== SANITAIRES, REPROGRAPHIE
PICTO = '#3b1631'   # pastille de la signalétique Ocellis (aubergine), pictogramme blanc

def picto(porte, gx0, gx1, gy, kind):
    """Pastille de signalétique sur la face couloir (nord) d'une porte fermée, dans le plan y = gy."""
    xc, yf, zc, R, k = X((gx0 + gx1) / 2), Y(gy) - 0.026, 1.5, 0.19, 1.25
    n = [0, -1]
    # repère local : u vers la droite de qui regarde la porte depuis le couloir (−x), v vers le haut
    q = lambda u, v: (xc - u * k, yf, zc + v * k)
    cercle = lambda cu, cv, rr, k=18: [q(cu + rr * math.cos(2 * math.pi * i / k), cv + rr * math.sin(2 * math.pi * i / k)) for i in range(k + 1)]
    s = P(cercle(0, 0, R / k, 28)[:-1], PICTO, INK, 0.35, n=n)
    trait = lambda pts: L(pts, '#ffffff', 0.7, n=n)
    if kind in ('H', 'F'):
        u0 = -0.05
        s += trait(cercle(u0, 0.075, 0.018, 12))
        if kind == 'H':
            s += trait([q(u0 - 0.022, 0.045), q(u0 - 0.022, -0.09), q(u0 + 0.022, -0.09), q(u0 + 0.022, 0.045), q(u0 - 0.022, 0.045)])
        else:
            s += trait([q(u0 - 0.014, 0.045), q(u0 - 0.032, -0.04), q(u0 + 0.032, -0.04), q(u0 + 0.014, 0.045), q(u0 - 0.014, 0.045)])
            s += trait([q(u0 - 0.01, -0.04), q(u0 - 0.01, -0.09)]) + trait([q(u0 + 0.01, -0.04), q(u0 + 0.01, -0.09)])
        u1 = 0.05
        s += trait(cercle(u1, 0.07, 0.016, 12))
        s += trait([q(u1 - 0.012, 0.035), q(u1 - 0.012, -0.02), q(u1 + 0.03, -0.02), q(u1 + 0.045, -0.07), q(u1 + 0.06, -0.07)])
        s += trait(cercle(u1, -0.05, 0.042, 20))
    else:   # local ménage : manche en crosse, balai, seau
        s += trait([q(-0.035, -0.08), q(-0.035, 0.06)] + [q(-0.005 + 0.03 * math.cos(math.pi * (1 - i / 10)), 0.06 + 0.03 * math.sin(math.pi * (1 - i / 10))) for i in range(11)] + [q(0.025, 0.0)])
        s += trait([q(-0.035, -0.06), q(-0.075, -0.095)]) + trait([q(-0.035, -0.06), q(-0.05, -0.1)]) + trait([q(-0.035, -0.06), q(-0.02, -0.1)])
        s += trait([q(-0.005, -0.065), q(0.0, -0.1), q(0.045, -0.1), q(0.05, -0.065), q(-0.005, -0.065)])
        s += trait([q(0.022, 0.0), q(0.022, 0.02)]) + trait([q(0.028, 0.0), q(0.028, 0.02)])
    porte['p'] += s

# Portes des sanitaires et du local ménage : fermées, avec leur pictogramme côté couloir
W(843, 770, 858, 774); T(858, 769, 890, 775); picto(D(858, 772, 31, 0), 858, 889, 772, 'H'); W(890, 770, 905, 774)
W(843, 774, 847, 937)
W(902, 774, 905, 850, H_CUT); W(902, 877, 905, 890, H_CUT); W(902, 920, 905, 937, H_CUT)
T(900, 850, 907, 877); T(900, 890, 907, 920)
W(905, 770, 908, 774); T(908, 769, 938, 775); picto(D(938, 772, 30, 180), 908, 938, 772, 'menage'); W(938, 770, 958, 774)
# Copie : ouverte sur le couloir (pas de mur), séparée du local ménage par une cloison
W(955, 774, 958, 843, H_CUT)
W(905, 843, 1035, 847, H_CUT)
W(1032, 774, 1037, 843, H_CUT)
W(1035, 847, 1040, 850, H_CUT); W(1035, 877, 1040, 890, H_CUT); W(1035, 920, 1040, 937, H_CUT)
T(1033, 850, 1042, 877); T(1033, 890, 1042, 920)
W(1037, 770, 1047, 774); T(1047, 769, 1078, 775); picto(D(1078, 772, 31, 180), 1047, 1078, 772, 'F'); W(1078, 770, 1095, 774)
W(1092, 774, 1095, 937)
W(905, 878, 957, 882, H_CUT); W(983, 878, 1035, 882, H_CUT)
W(957, 847, 983, 937)
def wc(x, y, ang):
    fa = math.radians(ang); f = (math.cos(fa), math.sin(fa))
    cx, cy = x - f[0] * 0.27, y - f[1] * 0.27
    s = G((cx, cy, 0.4), PR(rect_pts(cx, cy, 0.16, 0.4, ang), 0, 0.82, '#fbfaf7', 0.5))
    s += G((x, y, 0.2), PR(stadium_pts(x + f[0] * 0.02, y + f[1] * 0.02, 0.52, 0.38, ang, 8), 0.0, 0.42, '#fbfaf7', 0.5, smooth=True))
    return add((x - 0.36, y - 0.36, x + 0.36, y + 0.36, 0, 0.82), s)
wc(*Pt(946, 862), 180); wc(*Pt(946, 898), 180)
wc(*Pt(994, 862), 0); wc(*Pt(994, 898), 0)
def vanity(a, b, c, d, n=2):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    s = BOX(x0, y0, x1, y1, 0.1, 0.86, WOOD, FINE) + BOX(x0, y0, x1, y1, 0.86, 0.9, '#f4f2ee', FINE)
    for k in range(n):
        yy = y0 + (y1 - y0) * (k + 0.5) / n; xx = (x0 + x1) / 2
        s += P([(xx + 0.16 * math.cos(math.radians(t)), yy + 0.2 * math.sin(math.radians(t)), 0.905) for t in range(0, 360, 30)], '#e1e6e6', INK, 0.4)
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.06)
    return add((x0, y0, x1, y1, 0, 0.9), s, tag='meuble')
vanity(847, 800, 862, 860)
vanity(1077, 800, 1092, 860)
vanity(936, 776, 954, 798, 1)
def bins(a, b):
    x, y = X(a), Y(b)
    s = BOX(x - 0.28, y - 0.4, x + 0.28, y + 0.42, 0.06, 0.1, CHAR, 0.4)
    s += G((x, y - 0.2, 0.4), BOX(x - 0.25, y - 0.38, x + 0.25, y, 0.1, 0.72, TERRA_D, 0.45))
    s += G((x, y + 0.2, 0.4), BOX(x - 0.25, y + 0.02, x + 0.25, y + 0.4, 0.1, 0.72, PETROLE, 0.45))
    return add((x - 0.28, y - 0.4, x + 0.28, y + 0.42, 0, 0.72), s)
bins(943, 821)
def printer(a, b, c, d, h):
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    s = BOX(x0, y0, x1, y1, 0.05, h, '#e9e7e3', FINE)
    s += BOX(x0 + 0.05, y0 + 0.08, x1 - 0.05, y1 - 0.08, h, h + 0.12, '#cfccc7', FINE)
    s += P([(x0 + 0.1, y1 - 0.1, h + 0.125), (x1 - 0.1, y1 - 0.1, h + 0.125), (x1 - 0.1, y1 - 0.25, h + 0.125), (x0 + 0.1, y1 - 0.25, h + 0.125)], '#5a6068', INK, 0.35)
    s += SEGS([((x0, y1 + 0.001, 0.15 + k * (h - 0.2) / 3), (x1, y1 + 0.001, 0.15 + k * (h - 0.2) / 3)) for k in range(3)], INK, 0.35, n=[0, 1])
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.07)
    return add((x0, y0, x1, y1, 0, h + 0.13), s, tag='meuble')
printer(1003, 778, 1028, 802, 1.0)
printer(1006, 818, 1027, 840, 0.85)
cabinet(*Pt(958, 787), *Pt(983, 842), 1.8, '#eceae5', 2)
Box(958, 774, 972, 786, 0, 0.55, BEIGE)

# ====================================================================== TERRASSE
def railing(path, h=1.05, post=1.1):
    for i in range(len(path) - 1):
        A, B = path[i], path[i + 1]
        Lr = math.hypot(B[0] - A[0], B[1] - A[1])
        n = max(1, round(Lr / post))
        s = P([(A[0], A[1], 0.06), (B[0], B[1], 0.06), (B[0], B[1], h), (A[0], A[1], h)], GLASS, None, 0, op=0.16)
        s += SEGS([((A[0] + (B[0] - A[0]) * k / n, A[1] + (B[1] - A[1]) * k / n, 0), (A[0] + (B[0] - A[0]) * k / n, A[1] + (B[1] - A[1]) * k / n, h)) for k in range(n + 1)], INK, 0.7)
        s += L([(A[0], A[1], h), (B[0], B[1], h)], INK, 1.3) + L([(A[0], A[1], 0.06), (B[0], B[1], 0.06)], INK, 0.6)
        xs = (A[0], B[0]); ys = (A[1], B[1])
        add((min(xs) - 0.03, min(ys) - 0.03, max(xs) + 0.03, max(ys) + 0.03, 0, h), s, tag='vitre')
corner = [(X(1442) + m(20) * math.cos(math.radians(a)), Y(525) + m(20) * math.sin(math.radians(a))) for a in (-90, -60, -30, 0)]
railing([Pt(1304, 507)] + corner[:1])
railing(corner, post=0.5)
railing([corner[-1], Pt(1460, 943)])
railing([Pt(1460, 941), Pt(1304, 941)], post=1.2)
FLOOR.extend(L([(X(1304), Y(505), 0.005), (X(1442), Y(505), 0.005)] + [(c[0], c[1], 0.005) for c in corner] +
               [(X(1462), Y(943), 0.005), (X(1304), Y(943), 0.005)], INK, 0.6))
desk(*Pt(1305, 584), *Pt(1318, 688), h=0.9, top=WOOD, leg=CHAR, frame='trestle_y')
for (gy0_, gy1_) in ((586, 605), (608, 628), (643, 663), (667, 687)):
    desk(*Pt(1319, gy0_), *Pt(1339, gy1_), h=0.72, top=BEIGE, leg=CHAR,
         items=[lambda z, g=(gy0_ + gy1_) / 2: mug(X(1328), Y(g), z)] if gy0_ in (608, 667) else [])
shell_chair(*Pt(1351, 596), 180, GREYM)
shell_chair(*Pt(1351, 618), 180, GREYM, 'sit_cup', ST())
shell_chair(*Pt(1351, 653), 180, GREYM, 'sit_talk', ST())
shell_chair(*Pt(1351, 677), 180, GREYM)
SOL_PLANTE = '#8f957b'

# --- végétation de la terrasse : bacs plantés le long du garde-corps, massifs dans la
# jardinière, oliviers en pot dans les angles (pour qu'on la lise d'un coup d'œil comme une terrasse)
FLEURS = [ROSE, TERRA, '#f1ede6', ROSE, '#e2c9a6']
def touffe(top, rr, kind, size=1.0):
    """Touffe plantée (graminée, feuillage ou graminée fleurie), groupée pour le tri."""
    if kind == 'feuillage':
        return G(top, leaf_fan(top, rr, 14, 0.3, 0.55, size, [SAGE, SAGE_D, SAGE_L, '#9da38a']))
    lv = []
    for k in range(16):
        t = math.radians(rr.uniform(-172, -8))
        Lf = rr.uniform(0.3, 0.75) * S * size
        tip = (Lf * 0.8 * math.cos(t), Lf * math.sin(t) * 0.9 - 0.1 * S)
        mid = (Lf * 0.3 * math.cos(t), -Lf * 0.55)
        col = rr.choice([SAGE_D, SAGE, SAGE_D, '#9da38a'])
        lv.append((tip[1], tip, BQ(top, mid, tip, col, 0.9) + BQ(top, mid, tip, INK, 0.3)))
    lv.sort(key=lambda t: -t[0])
    out = []
    for t in lv: out += t[2]
    if kind == 'fleurs':
        col = rr.choice(FLEURS)
        for t in lv[-7:]:
            out += [['C', r(top[0]), r(top[1]), r(top[2]), 1.8, 1.8, col, INK, 0.3, {'dx': r(t[1][0]), 'dy': r(t[1][1])}]]
    return G(top, out)

def bac(a, b, c, d, seed, h=0.5):
    """Bac planté le long du garde-corps : couvre-sol, graminées, feuillages et fleurs."""
    x0, y0, x1, y1 = X(a), Y(b), X(c), Y(d)
    rr = random.Random(seed)
    s = BOX(x0, y0, x1, y1, 0, h, '#e9e4da', FINE)
    s += P([(x0 + 0.04, y0 + 0.04, h + 0.002), (x1 - 0.04, y0 + 0.04, h + 0.002),
            (x1 - 0.04, y1 - 0.04, h + 0.002), (x0 + 0.04, y1 - 0.04, h + 0.002)], SOL_PLANTE, INK, 0.4)
    for k in range(int((x1 - x0) * (y1 - y0) * 200)):
        x_ = rr.uniform(x0 + 0.05, x1 - 0.05); y_ = rr.uniform(y0 + 0.05, y1 - 0.05)
        a_ = rr.uniform(3.4, 6.0); ll = rr.uniform(3.5, 6.5)
        s += LEAF((x_, y_, h + 0.01), (0, 0), (ll * math.cos(a_), ll * math.sin(a_)), 1.4,
                  rr.choice([SAGE, SAGE_D, SAGE_L, '#c3c6b4']), 0.28, det=1)
    long_x = (x1 - x0) >= (y1 - y0)
    n = max(2, round(max(x1 - x0, y1 - y0) / 0.36))
    for i in range(n):
        t = (i + 0.5) / n
        px = (x0 + (x1 - x0) * t if long_x else (x0 + x1) / 2) + rr.uniform(-0.04, 0.04)
        py = ((y0 + y1) / 2 if long_x else y0 + (y1 - y0) * t) + rr.uniform(-0.04, 0.04)
        s += touffe((px, py, h), rr, rr.choice(['herbe', 'feuillage', 'fleurs', 'herbe']), rr.uniform(0.8, 1.05))
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.08)
    return add((x0, y0, x1, y1, 0, h + 0.9), s, margin=int(0.75 * S), tag='plante')

# bacs : garde-corps nord, puis est jusqu'à la jardinière
bac(1345, 511, 1387, 529, 21); bac(1389, 511, 1429, 529, 22)
for i, (b0, b1) in enumerate(((544, 586), (588, 630), (632, 674), (676, 718), (720, 760))):
    bac(1437, b0, 1457, b1, 30 + i)
# mini potager à la place de la jardinière et de l'arbre : quatre carrés en bois autour d'une
# allée de gravier (salades, tomates sur tuteurs, carottes, fraisiers et aromates), un arrosoir
TERREAU = '#8a6a50'; GRAVIER = '#e6ddd0'
VERTS_POTAGER = ['#9fb26f', '#b6c486', '#86a061', '#c7d19a']
def carre_potager(x0, y0, x1, y1, h=0.42):
    s = BOX(x0, y0, x1, y1, 0, h, WOOD2, FINE, top=WOOD)
    s += P([(x0 + 0.05, y0 + 0.05, h + 0.002), (x1 - 0.05, y0 + 0.05, h + 0.002),
            (x1 - 0.05, y1 - 0.05, h + 0.002), (x0 + 0.05, y1 - 0.05, h + 0.002)], TERREAU, INK, 0.4)
    rr = random.Random(int(x0 * 7 + y0 * 13))
    for k in range(int((x1 - x0) * (y1 - y0) * 60)):   # mottes de terre
        x_ = rr.uniform(x0 + 0.08, x1 - 0.08); y_ = rr.uniform(y0 + 0.08, y1 - 0.08)
        s += C((x_, y_, h + 0.004), 1.0, 0.6, shade(TERREAU, 0.85), None, 0)
    shadow([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.08)
    add((x0, y0, x1, y1, 0, h), s, tag='meuble')
    return h

def legume(x, y, z, kind, rr):
    top = (x, y, z)
    if kind == 'salade':
        s = leaf_fan(top, rr, 11, 0.09, 0.16, 1.0, VERTS_POTAGER, spread=(-178, -2), up=0.04, sw=0.35)
        s += [['C', r(x), r(y), r(z), 2.6, 1.8, '#d3dca6', INK, 0.3, {'dy': -2.2}]]
        add((x - 0.12, y - 0.12, x + 0.12, y + 0.12, z, z + 0.18), G(top, s), margin=int(0.3 * S), tag='plante')
    elif kind == 'tomate':
        h = 1.05
        s = L([top, (x, y, z + h)], INK, 2.0) + L([top, (x, y, z + h)], OAK_DARK, 1.1)
        for k, zz in enumerate((0.35, 0.6, 0.85)):
            a = (x, y, z + zz)
            s += leaf_fan(a, rr, 7, 0.12, 0.22, 1.0, ['#6f8a55', '#86a061', '#5f7a4c'], spread=(-200, 20), up=0.02, sw=0.35)
            for _ in range(2):
                s += [['C', r(x), r(y), r(z + zz), 1.9, 1.9, rr.choice(['#c8553d', '#d9673f', '#b8452f']), INK, 0.3,
                       {'dx': r(rr.uniform(-6, 6)), 'dy': r(rr.uniform(-3, 4))}]]
        add((x - 0.15, y - 0.15, x + 0.15, y + 0.15, z, z + h), G((x, y, z + 0.5), s), margin=int(0.4 * S), tag='plante')
    elif kind == 'carotte':
        s = touffe(top, rr, 'herbe', 0.32)
        s += [['C', r(x), r(y), r(z), 1.5, 1.0, '#e08a3c', INK, 0.3]]
        add((x - 0.06, y - 0.06, x + 0.06, y + 0.06, z, z + 0.25), s, margin=int(0.2 * S), tag='plante')
    elif kind == 'fraisier':
        s = leaf_fan(top, rr, 8, 0.08, 0.13, 1.0, ['#6f8a55', '#86a061'], spread=(-178, -2), up=0.05, sw=0.35)
        for _ in range(3):
            s += [['C', r(x), r(y), r(z), 1.4, 1.6, '#c8453d', INK, 0.3, {'dx': r(rr.uniform(-5, 5)), 'dy': r(rr.uniform(-2, 1))}]]
        add((x - 0.1, y - 0.1, x + 0.1, y + 0.1, z, z + 0.15), G(top, s), margin=int(0.3 * S), tag='plante')
    else:   # aromatiques
        add((x - 0.12, y - 0.12, x + 0.12, y + 0.12, z, z + 0.4), touffe(top, rr, 'feuillage', 0.6), margin=int(0.4 * S), tag='plante')

PX0, PY0, PX1, PY1 = X(1326), Y(758), X(1420), Y(925)
floor_poly([(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], GRAVIER, INK, 0.4, z=0.004)
rrp = random.Random(17)
for k in range(260):   # gravillons
    FLOOR.extend(C((rrp.uniform(PX0 + 0.05, PX1 - 0.05), rrp.uniform(PY0 + 0.05, PY1 - 0.05), 0.006), 0.7, 0.45, '#cbbfae', None, 0))
xa, xb = (PX0 + 0.08, PX0 + 1.2), (PX1 - 1.2, PX1 - 0.08)
ya, yb = (PY0 + 0.08, PY0 + 2.15), (PY0 + 2.6, PY1 - 0.08)
for (bx, by, kinds) in ((xa, ya, ['salade']), (xb, ya, ['tomate']), (xa, yb, ['carotte']), (xb, yb, ['fraisier', 'aromate'])):
    hz = carre_potager(bx[0], by[0], bx[1], by[1])
    rr = random.Random(int(bx[0] * 11 + by[0] * 3))
    if kinds == ['tomate']:
        pts = [(bx[0] + (bx[1] - bx[0]) * (i + 0.5) / 2, by[0] + (by[1] - by[0]) * (j + 0.5) / 3) for i in range(2) for j in range(3)]
    elif kinds == ['carotte']:
        pts = [(bx[0] + (bx[1] - bx[0]) * (i + 0.5) / 4, by[0] + 0.12 + (by[1] - by[0] - 0.24) * j / 11) for i in range(4) for j in range(12)]
    else:
        pts = [(bx[0] + (bx[1] - bx[0]) * (i + 0.5) / 3, by[0] + (by[1] - by[0]) * (j + 0.5) / 6) for i in range(3) for j in range(6)]
    for n_, (px, py) in enumerate(pts):
        kind = kinds[0] if len(kinds) == 1 else ('aromate' if n_ % 6 in (0, 5) else 'fraisier')
        legume(px + rr.uniform(-0.03, 0.03), py + rr.uniform(-0.03, 0.03), hz, kind, rr)
# arrosoir posé dans l'allée
ax_, ay_ = PX0 + 1.38, PY0 + 2.38
s = PR(circle_pts(ax_, ay_, 0.11, 16), 0, 0.24, PETROLE_M, FINE, smooth=True)
s += L([(ax_ + 0.09, ay_ - 0.03, 0.08), (ax_ + 0.3, ay_ - 0.1, 0.3)], INK, 1.6) + L([(ax_ + 0.09, ay_ - 0.03, 0.08), (ax_ + 0.3, ay_ - 0.1, 0.3)], PETROLE_M, 0.8)
s += L([(ax_ - 0.1, ay_, 0.2), (ax_ - 0.06, ay_, 0.34), (ax_ + 0.06, ay_, 0.34), (ax_ + 0.1, ay_, 0.2)], INK, 1.0)
shadow(circle_pts(ax_, ay_, 0.12, 12), 0.08)
add((ax_ - 0.12, ay_ - 0.12, ax_ + 0.32, ay_ + 0.12, 0, 0.34), s, tag='meuble')

# pots
plant(*Pt(1325, 530), 'olive', 0.26, 0.5, 0.95)
plant(*Pt(1441, 530), 'olive', 0.27, 0.55, 1.0)
plant(*Pt(1441, 805), 'leafy', 0.25, 0.5, 1.15)
plant(*Pt(1441, 905), 'grass', 0.24, 0.48, 1.0)
plant(*Pt(1440, 857), 'leafy', 0.22, 0.45, 0.95)
plant(*Pt(1325, 735), 'grass', 0.2, 0.45, 0.85)


# ====================================================================== DÉCORS DES SALLES (rendus des futurs espaces)
# Revêtements muraux, fresque et luminaires d'après les visuels 3D des salles.
# Les décors muraux sont rattachés à leur mur comme les écrans (tag 'ecran', src/maquette/rendu.ts) :
# dessinés juste après lui, du côté de la caméra seulement, et masqués avec lui. Leur emprise touche
# ce mur et lui seul (le rendu rattache l'objet au premier mur qui touche sa boîte, à 8 cm près).
# Pas de plafond ni d'élément suspendu en nappe dans les salles, sauf demande explicite (seuls
# restent le plafond du noyau et celui de l'escalier nord, demandés). Les décors longs sont
# découpés en morceaux courts : un long volume fin crée des cycles dans le tri des volumes.
def onde(t0, t1, z, amp, per, ph=0.0, k=36):
    return [(t0 + (t1 - t0) * i / k, z + amp * math.sin(2 * math.pi * (t0 + (t1 - t0) * i / k) / per + ph)) for i in range(k + 1)]

def mural(bb, prims, fond=False):
    """Décor rattaché à son mur. fond : revêtement (peinture, boiserie, fresque) dessiné avant les
    autres objets du même mur (écran, miroir, étagère), qui suivent l'ordre de la scène."""
    o = add(bb, prims, tag='ecran')
    if fond:
        eng.OBJS.remove(o)
        eng.OBJS.insert(0, o)
    return o

def morceaux(a, b, pas=0.8):
    n = max(1, math.ceil((b - a) / pas))
    return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]

_yN = Y(68) + 0.004      # face intérieure de la façade nord (mitoyen), juste au-delà de son emprise
nN = (0, 1)

# --- NOVA : fresque aquarelle (dunes, mer, collines, ciel pêche) sur le mur nord
_t0, _t1 = X(616), X(794)
qN = sur_mur((_t0, _yN), (1, 0), (0, 1)); Wf = _t1 - _t0
zb, zh = 0.82, 2.55
def _dune1(t): return 1.12 + 0.32 * math.exp(-t / 1.6) + 0.04 * math.sin(t * 3.1)
def _dune2(t): return 0.95 + 0.16 * math.exp(-((t - 1.2) ** 2) / 1.5) + 0.03 * math.sin(t * 4.0)
def _colline(t): return 1.42 + 0.2 * math.sin(t * 1.1 + 0.8) * math.exp(-((t - 3.4) ** 2) / 4) + 0.08 * math.sin(t * 2.7)
BANDES = [   # (couleur, bas(t), haut(t), opacité), de l'arrière-plan au premier plan
    ('#f1e6d6', lambda t: zb, lambda t: zh, 1.0),
    ('#ecd0b4', lambda t: 2.12 + 0.07 * math.sin(2 * math.pi * t / 2.3 + 0.4), lambda t: 2.36 + 0.06 * math.sin(2 * math.pi * t / 1.7 + 1.2), 0.85),
    ('#e8d9c9', lambda t: 1.86 + 0.05 * math.sin(2 * math.pi * t / 2.9 + 2.0), lambda t: 1.98 + 0.05 * math.sin(2 * math.pi * t / 2.1 + 0.3), 0.8),
    ('#b6c3c5', lambda t: 1.3, _colline, 0.9),
    ('#cdd6d3', lambda t: 1.16, lambda t: 1.34, 1.0),
    ('#dcc08f', lambda t: zb, _dune1, 1.0),
    ('#cfa970', lambda t: zb, _dune2, 0.9),
]
for (a_, b_) in morceaux(0, Wf, 0.9):
    ts = [a_ + (b_ - a_) * i / 8 for i in range(9)]
    f = []
    for (col, bas, haut, op) in BANDES:
        pts = [(t, bas(t)) for t in ts] + [(t, haut(t)) for t in reversed(ts)]
        f += forme_mur(qN, pts, col, nN, None, 0, op=op) if op < 1 else forme_mur(qN, pts, col, nN, None, 0)
    f += L([qN(a_, zb), qN(b_, zb)], INK, 0.5, n=list(nN)) + L([qN(a_, zh), qN(b_, zh)], INK, 0.5, n=list(nN))
    if a_ == 0: f += L([qN(0, zb), qN(0, zh)], INK, 0.5, n=list(nN))
    if b_ == Wf: f += L([qN(Wf, zb), qN(Wf, zh)], INK, 0.5, n=list(nN))
    mural((_t0 + a_, _yN, _t0 + b_, _yN + 0.02, zb, zh), f, fond=True)
# rideaux de lin de part et d'autre de l'écran, tablette en chêne et plante
_yS = Y(159) - 0.045
for (a, b) in ((X(704) - 1.18, X(704) - 0.84), (X(704) + 0.84, X(704) + 1.18)):
    o_ = rideau((a, _yS), (b, _yS), 0.02, 2.3, '#d8cdbf', 4)
    o_['t'] = 'ecran'
_ts = BOX(X(690), _yS - 0.2, X(722), _yS + 0.03, 0.7, 0.73, WOOD, FINE)
_ts += G((X(716), _yS - 0.1, 0.8), plant_small(X(716), _yS - 0.1, 0.73)) + G((X(696), _yS - 0.1, 0.74), BOX(X(694), _yS - 0.12, X(699), _yS - 0.08, 0.73, 0.75, CHAR, 0.35))
mural((X(690), _yS - 0.2, X(722), _yS + 0.03, 0.7, 0.95), _ts)

# --- ÉCHO : miroir rond, applique bois, panneau de feutre
qE = sur_mur((X(803), _yN), (1, 0), (0, 1))
f = forme_mur(qE, cercle_mur(m(860 - 803), 1.5, 0.52, 40), '#e8edee', nN, CUIVRE, 1.4)
f += forme_mur(qE, cercle_mur(m(860 - 803) + 0.12, 1.6, 0.3, 30), '#f6f8f8', nN, None, 0, op=0.6)
mural((X(840), _yN, X(880), _yN + 0.02, 0.95, 2.05), f)
f = forme_mur(qE, arche(m(880 - 803), m(905 - 803), 0.05, 2.3, 'hg', 0.55), FEUTRE_PECHE, nN, INK, 0.35)
mural((X(880), _yN, X(905), _yN + 0.02, 0, 2.3), f, fond=True)
def applique(q, t, z, n):
    s = forme_mur(q, cercle_mur(t, z, 0.17, 24), '#b48a62', n, INK, 0.4)
    s += forme_mur(q, cercle_mur(t, z, 0.13, 24), '#efe6da', n, None, 0)
    p = q(t, z)
    s += [['C', r(p[0] + n[0] * 0.06), r(p[1] + n[1] * 0.06), r(p[2]), 3.0, 3.0, '#fffaf0', INK, 0.35, {'n': list(n)}]]
    return s
_xE = X(908) - 0.004
qEe = sur_mur((_xE, Y(68)), (0, 1), (-1, 0))
mural((_xE - 0.1, Y(95), _xE, Y(105), 1.3, 1.7), applique(qEe, m(100 - 68), 1.5, (-1, 0)))

# --- HALO : murs vert sauge, cercle lumineux, liseré rose, cache-radiateur à côtes, caisson vert
qH = sur_mur((X(1081), _yN), (1, 0), (0, 1)); WH = X(1159) - X(1081)
f = forme_mur(qH, [(0, 0.02), (WH, 0.02), (WH, 2.38), (0, 2.38)], SAUGE_MUR, nN, INK, 0.4)
_rH = 0.5   # bandeau clair aux extrémités arrondies, derrière le cercle lumineux
f += forme_mur(qH, [(0.2 + _rH - _rH * math.sin(math.pi * i / 12), 1.45 + _rH * math.cos(math.pi * i / 12)) for i in range(13)]
               + [(WH - 0.2 - _rH + _rH * math.sin(math.pi * i / 12), 1.45 - _rH * math.cos(math.pi * i / 12)) for i in range(13)], '#d3d7c0', nN, None, 0)
f += forme_mur(qH, cercle_mur(WH / 2 - 0.25, 1.45, 0.5, 40), '#e9e8d8', nN, '#fff1c8', 2.6)
f += forme_mur(qH, cercle_mur(WH / 2 - 0.25, 1.45, 0.5, 40), 'none', nN, INK, 0.35)
mural((X(1081), _yN, X(1159), _yN + 0.02, 0, 2.38), f, fond=True)
_xH = X(1078) + 0.004
qHw = sur_mur((_xH, Y(72)), (0, 1), (1, 0)); WHw = Y(157) - Y(72)
f = forme_mur(qHw, [(0, 0.02), (WHw, 0.02), (WHw, 2.33), (0, 2.33)], SAUGE_MUR, (1, 0), INK, 0.4)
f += forme_mur(qHw, [(0, 2.16), (WHw, 2.16), (WHw, 2.33), (0, 2.33)], '#d9a196', (1, 0), None, 0)      # liseré rose
f += forme_mur(qHw, [(WHw - 0.16, 0.02), (WHw, 0.02), (WHw, 2.16), (WHw - 0.16, 2.16)], '#d9a196', (1, 0), None, 0)
# (un décor rattaché à un mur ne dépasse pas sa hauteur, sinon le rendu le masque)
mural((_xH, Y(72), _xH + 0.02, Y(157), 0, 2.33), f, fond=True)
_cr = []
for k in range(8):   # cache-radiateur à côtes arrondies sous l'écran
    y_ = Y(100) + k * 0.11
    _cr += G((_xH + 0.05, y_ + 0.045, 0.4), PR(stadium_pts(_xH + 0.05, y_ + 0.045, 0.09, 0.1, 90, 4), 0.04, 0.74, '#b5bf9b', 0.4, smooth=True))
mural((_xH, Y(100), _xH + 0.1, Y(100) + 0.9, 0, 0.75), _cr)
add(*(lambda x_, y_: ((x_ - 0.22, y_ - 0.27, x_ + 0.22, y_ + 0.27, 0, 0.62), BOX(x_ - 0.22, y_ - 0.27, x_ + 0.22, y_ + 0.27, 0.06, 0.62, '#a9b48e', FINE)
       + SEGS([((x_ + 0.221, y_ - 0.25, z_), (x_ + 0.221, y_ + 0.25, z_)) for z_ in (0.25, 0.43)], INK, 0.35, n=[1, 0])))(X(1100), Y(82)), tag='meuble')
rideau((X(1148), Y(160) - 0.05), (X(1158), Y(160) - 0.05), 0.02, 2.3, VERT_PROFOND, 5)
suspension(X(1101), Y(140), 2.32, 1.72, 'globe')

# --- ORÉE : bardage chêne, arches de feutre, soubassement terrazzo
qO = sur_mur((X(1190), _yN), (1, 0), (0, 1)); WO = X(1266) - X(1190)
f = forme_mur(qO, [(0, 0.0), (WO, 0.0), (WO, 2.42), (0, 2.42)], '#dcc4a6', nN, INK, 0.4)
rrt = random.Random(9)
t_ = 0.08
while t_ < WO - 0.3:   # soubassement : panneaux de terrazzo rose pâle dans un cadre chêne
    w_ = min(0.52, WO - 0.08 - t_)
    f += forme_mur(qO, [(t_, 0.1), (t_ + w_, 0.1), (t_ + w_, 1.0), (t_, 1.0)], '#e4d4cb', nN, INK, 0.3)
    for _ in range(14):
        p = qO(t_ + rrt.uniform(0.03, w_ - 0.03), rrt.uniform(0.14, 0.96))
        f += [['C', r(p[0]), r(p[1] + 0.002), r(p[2]), 0.7, 0.5, rrt.choice(['#b38f84', '#9b7a70', '#d0b2a6', '#8d7a6e']), None, 0, {'n': [0, 1]}]]
    t_ += w_ + 0.05
f += forme_mur(qO, [(0, 1.0), (WO, 1.0), (WO, 1.05), (0, 1.05)], WOOD, nN, INK, 0.3)
for (a, b, zt, coin) in ((0.1, 0.5, 2.2, 'hd'), (0.56, 0.98, 2.32, 'hg'), (1.04, 1.5, 2.32, 'hd'), (1.56, 2.0, 1.7, 'hg'),
                         (2.06, 2.48, 2.32, 'hd'), (2.54, WO - 0.08, 2.2, 'hg')):
    if b <= a + 0.1: continue
    f += forme_mur(qO, arche(a, b, 1.2, zt, coin, min(0.42, b - a)), '#e5dfd2', nN, INK, 0.35)
mural((X(1190), _yN, X(1266), _yN + 0.02, 0, 2.42), f, fond=True)
_xO = X(1167) + 0.004
qOw = sur_mur((_xO, Y(72)), (0, 1), (1, 0)); WOw = Y(162) - Y(72)
mural((_xO, Y(72), _xO + 0.02, Y(162), 1.08, 2.33), forme_mur(qOw, [(0, 1.08), (WOw, 1.08), (WOw, 2.33), (0, 2.33)], '#ebe4da', (1, 0), INK, 0.35), fond=True)

# --- OCELLE : boiserie vert olive derrière l'écran, panneaux à chevrons, étagère, suspension sculpturale, rideaux
_yO = Y(207) + 0.004
qOc = sur_mur((X(1164), _yO), (1, 0), (0, 1)); WOc = X(1295) - X(1164)
f = forme_mur(qOc, [(0, 0.0), (WOc, 0.0), (WOc, 2.32), (0, 2.32)], '#868c63', nN, INK, 0.4)
t_ = 0.1
while t_ < WOc - 0.2:   # moulures des panneaux
    w_ = min(0.62, WOc - 0.1 - t_)
    for (z0_, z1_) in ((0.12, 0.86), (0.98, 2.2)):
        f += L([qOc(a, b) for a, b in [(t_, z0_), (t_ + w_, z0_), (t_ + w_, z1_), (t_, z1_), (t_, z0_)]], '#a2a77d', 0.9, n=[0, 1])
    t_ += w_ + 0.08
mural((X(1164), _yO, X(1295), _yO + 0.02, 0, 2.32), f, fond=True)
_yOs = Y(390) - 0.004
qOs = sur_mur((X(1295), _yOs), (-1, 0), (0, -1)); WOs = X(1295) - X(1195)
f = forme_mur(qOs, [(0, 0.45), (WOs, 0.45), (WOs, 2.3), (0, 2.3)], '#e8e0d4', (0, -1), INK, 0.4)
segs = []
t_ = 0.0
while t_ < WOs - 0.05:
    z_ = 0.5
    while z_ < 2.2:
        segs += [(qOs(t_, z_), qOs(t_ + 0.15, z_ + 0.12)), (qOs(t_ + 0.15, z_ + 0.12), qOs(min(WOs, t_ + 0.3), z_))]
        z_ += 0.2
    t_ += 0.3
f += SEGS(segs, '#c9bdad', 0.4, n=[0, -1])
f += SEGS([(qOs(0.3 * k, 0.45), qOs(0.3 * k, 2.3)) for k in range(1, int(WOs / 0.3) + 1)], '#d2c7b8', 0.35, n=[0, -1])
mural((X(1195), _yOs - 0.02, X(1295), _yOs, 0.45, 2.3), f, fond=True)
_et = BOX(X(1218), _yOs - 0.22, X(1260), _yOs, 1.86, 1.9, WOOD, FINE)
_et += G((X(1225), _yOs - 0.1, 2.0), BOX(X(1222), _yOs - 0.18, X(1230), _yOs - 0.03, 1.9, 1.98, BEIGE_D, 0.35) + BOX(X(1222), _yOs - 0.18, X(1229), _yOs - 0.03, 1.98, 2.02, '#f1ece2', 0.35))
add((X(1218), _yOs - 0.24, X(1260), _yOs, 1.4, 2.1), _et, margin=int(0.5 * S), tag='ecran')
_sp = stadium_pts(X(1216), Y(290), 1.35, 0.16, 90, 8)
_s = L([(X(1216), Y(270), 2.32), (X(1216), Y(270), 2.02)], INK, 0.45) + L([(X(1216), Y(310), 2.32), (X(1216), Y(310), 2.02)], INK, 0.45)
_s += PR(_sp, 1.9, 2.02, '#dad8d3', 0.5, smooth=True)
_s += SEGS([((X(1216) - 0.08, Y(290) + d_, 1.9), (X(1216) + 0.08, Y(290) + d_ + 0.05, 2.02)) for d_ in (-0.5, -0.3, -0.1, 0.1, 0.3, 0.5)], '#a9a69f', 0.5)
add(bb2(_sp, 1.9, 2.32), _s, tag='luminaire')
_xOe = X(1298) - 0.05
for (a, b) in ((Y(212), Y(222)), (Y(350), Y(362))):
    o_ = rideau((_xOe, a), (_xOe, b), 0.02, 2.3, '#8d7666', 4)
    o_['t'] = 'ecran'   # rattaché à la façade : masqué quand elle est abaissée au premier plan

# --- niche haute (Touchdown), d'après le rendu : carreaux de feutre crème sur la paroi de droite ;
# au fond, étagère en chêne sur équerres en laiton avec plante en pot noir, cache-radiateur blanc
# perforé sous la tablette
_yT = Y(289) - 0.004
qT = sur_mur((X(811), _yT), (1, 0), (0, -1)); WT = X(855) - X(811)
f = forme_mur(qT, [(0, 0.96), (WT, 0.96), (WT, 2.3), (0, 2.3)], '#ede8e0', (0, -1), INK, 0.35)
_tc = [0.16 * k for k in range(1, int(WT / 0.16) + 1) if 0.16 * k < WT - 0.02]
f += SEGS([(qT(t_, 0.96), qT(t_, 2.3)) for t_ in _tc] + [(qT(0, z_), qT(WT, z_)) for z_ in (1.29, 1.62, 1.96)], '#d3cbbf', 0.45, n=[0, -1])
f += SEGS([(qT(t_ + 0.012, 0.97), qT(t_ + 0.012, 2.29)) for t_ in _tc], '#f8f5f0', 0.35, n=[0, -1])
mural((X(811), _yT - 0.02, X(855), _yT, 0.96, 2.3), f, fond=True)
_xF = X(858) - 0.004   # mur du fond de la niche (face ouest du noyau)
qF = sur_mur((_xF, Y(232)), (0, 1), (-1, 0))
f = forme_mur(qF, [(0.22, 0.12), (0.86, 0.12), (0.86, 0.74), (0.22, 0.74)], '#f6f4f0', (-1, 0), INK, 0.4)
for i_ in range(13):
    for j_ in range(6):
        p_ = qF(0.27 + i_ * 0.046, 0.2 + j_ * 0.09)
        f += [['C', r(p_[0]), r(p_[1]), r(p_[2]), 0.5, 0.5, '#c9c4bc', 'none', 0, {'n': [-1, 0]}]]
mural((_xF - 0.02, Y(232) + 0.22, _xF, Y(232) + 0.86, 0.12, 0.74), f)
_sy0, _sy1 = Y(236), Y(262)
f = BOX(_xF - 0.2, _sy0, _xF, _sy1, 1.58, 1.61, CHENE, FINE)
for yb_ in (_sy0 + 0.12, _sy1 - 0.12):
    f += L([(_xF - 0.003, yb_, 1.46), (_xF - 0.003, yb_, 1.58), (_xF - 0.15, yb_, 1.58)], LAITON, 1.1)
f += G((_xF - 0.1, Y(247), 1.72), PR(circle_pts(_xF - 0.1, Y(247), 0.085, 14), 1.61, 1.76, '#2f2d2c', 0.4, smooth=True)
       + plant_small(_xF - 0.1, Y(247), 1.68, pot='#2f2d2c'))
mural((_xF - 0.22, _sy0, _xF, _sy1, 1.46, 2.0), f)

# --- BISTRO : mur du fond (sud) d'après le rendu : revêtement gris à motif géométrique, grand cercle
# lumineux doré autour de l'écran, rayonnages en chêne garnis de plantes de part et d'autre
_yB = Y(937) - 0.004
qB = sur_mur((X(1100), _yB), (1, 0), (0, -1)); WB = X(1296) - X(1100)
f = forme_mur(qB, [(0, 0.85), (WB, 0.85), (WB, 2.34), (0, 2.34)], '#a8a49e', (0, -1), INK, 0.35)
_seg = []
_tw, _th = 0.34, 0.3
for j_ in range(int((2.34 - 0.85) / _th) + 1):
    z_ = 0.85 + j_ * _th
    dec = _tw / 2 if j_ % 2 else 0.0
    t_ = -dec
    while t_ < WB:
        a_, b_, c_ = max(0, t_), min(WB, t_ + _tw / 2), min(WB, t_ + _tw)
        za, zb = z_, min(2.34, z_ + _th)
        if b_ > a_ and zb > za:
            _seg += [(qB(a_, za), qB(b_, min(2.34, za + _th * 0.5))), (qB(b_, min(2.34, za + _th * 0.5)), qB(c_, za))]
            _seg += [(qB(b_, min(2.34, za + _th * 0.5)), qB(b_, zb))]
        t_ += _tw
f += SEGS(_seg, '#c2beb8', 0.45, n=[0, -1])
_tc, _zc, _rc = X(1197) - X(1100), 1.5, 0.98
_arc = [(_tc + _rc * math.cos(math.radians(a)), _zc + _rc * math.sin(math.radians(a))) for a in range(-200, 21, 5)]
_arc = [(t_, z_) for t_, z_ in _arc if z_ <= 2.33]
f += L([qB(t_, z_) for t_, z_ in _arc], '#fbe3a6', 3.4, n=[0, -1], op=0.55)
f += L([qB(t_, z_) for t_, z_ in _arc], '#e8b24f', 1.6, n=[0, -1])
mural((X(1100), _yB - 0.02, X(1296), _yB, 0.85, 2.34), f, fond=True)
_xc = X(1197)   # écran mural, logo Ocellis
_tv = BOX(_xc - 0.75, _yB - 0.06, _xc + 0.75, _yB, 1.2, 1.86, '#2b2b2b', 0.5)
_tv += logo_ecran(_xc, _yB - 0.061, 1.53, 0, -1, 0.7)
mural((_xc - 0.75, _yB - 0.06, _xc + 0.75, _yB, 1.2, 1.86), _tv)
def rayonnage_plantes(ga, gb, seed):
    """Rayonnage ouvert en chêne contre le mur du fond, pots de plantes sur les tablettes."""
    x0, x1, yw, pf = X(ga), X(gb), _yB, 0.24
    rr = random.Random(seed)
    s = []
    nb = 2
    for k in range(nb + 1):
        xx = x0 + (x1 - x0) * k / nb
        s += BOX(xx - 0.02, yw - pf, xx + 0.02, yw, 0.9, 2.32, CHENE, FINE, top='#dcc09b')
    for z_ in (0.9, 1.25, 1.6, 1.95, 2.28):
        s += BOX(x0, yw - pf, x1, yw, z_, z_ + 0.03, CHENE, FINE, top='#dcc09b')
    for z_ in (0.93, 1.28, 1.63, 1.98):
        for k in range(nb):
            if rr.random() < 0.8:
                xx = x0 + (x1 - x0) * (k + rr.uniform(0.3, 0.7)) / nb
                s += G((xx, yw - 0.12, z_ + 0.15), plant_small(xx, yw - 0.12, z_ + 0.03, rr, pot=rr.choice(['#efe9df', '#c98f6b', '#d9a3a0'])))
    return mural((x0 - 0.02, yw - pf, x1 + 0.02, yw, 0.9, 2.32), s)
rayonnage_plantes(1118, 1148, 51)
rayonnage_plantes(1246, 1276, 52)

# ====================================================================== PERSONNES EN MOUVEMENT
person(X(905), Y(184), 180, 'walk', ST(top=PETROLE_M))
# Personnage animé de la vue Maquette (rejoué par src/maquette/marcheur.ts) : il remplace la
# silhouette fixe qui marchait dans le couloir ouest. Il arrive du couloir nord, descend le couloir
# ouest entre les bureaux et la colonne de services, tourne dans l'allée du bench C et va s'asseoir
# au poste libre (SIEGE_MARCHEUR). Parcours au sol en mètres ; pauses[i] : arrêt (s) au point i ;
# regard : orientation (°) au dernier arrêt, face au bureau.
_st = ST()
_sg = SIEGE_MARCHEUR
_occupe = task_chair(_sg['x'], _sg['y'], _sg['a'], _sg['col'], 'sit_type', _st, seat=ASSISE_OS)
eng.SHADOW[-1:] = []   # ombre déjà donnée par le fauteuil vide
if ANIMATIONS:
    eng.OBJS.remove(_occupe)
    MARCHEURS.append({
        'st': [_st['skin'], _st['hair'], _st['top'], _st['pants'], _st['hs'], 1 if _st['skirt'] else 0, _st['shoes']],
        'chemin': [[r(X(772)), r(Y(186))], [r(X(772)), r(Y(556))], [r(_sg['x']), r(Y(556))]],
        'pauses': [1.2, 1.0, 0.8],
        'regard': _sg['a'],
        'siege': {'x': r(_sg['x']), 'y': r(_sg['y']), 'b': _occupe['b'], 'vide': _sg['vide']['p'], 'occupe': _occupe['p']},
    })
person(X(1000), Y(733), 0, 'tablet', ST())
person(X(1325), Y(570), 20, 'cup', ST())

# ====================================================================== ENTRÉE DU PLATEAU
# Flèche au sol à travers la porte d'entrée (du palier des ascenseurs vers le Lobby), en pétrole comme
# les accès à la terrasse, et repère « Entrée » au-dessus de la porte (étiquette de la vue Maquette,
# montrée quand la face est de la porte est tournée vers la caméra).
_fleche = [(1060, 465), (1092, 465), (1092, 457), (1109, 470), (1092, 483), (1092, 475), (1060, 475)]
LAB.extend(P([(X(a), Y(b), 0.004) for a, b in _fleche], PETROLE, PETROLE, 0.6, op=0.6))
REPERES.append({'nom': 'Entrée', 'x': r(_px1), 'y': r(Y(470)), 'z': r(HC), 'n': [1, 0]})

# ====================================================================== ACCÈS TERRASSE (au sol)
for gyc in (561, 747.5):
    floor_lines([(Pt(1228, gyc), Pt(1338, gyc))], PETROLE, 0.9, layer=LAB, dash=[4, 3], sop=0.75)
    LAB.extend(L([(X(1326), Y(gyc - 6), 0.003), (X(1338), Y(gyc), 0.003), (X(1326), Y(gyc + 6), 0.003)], PETROLE, 1.0, sop=0.85))
THRESH.extend(P([(X(1295), Y(545), 0.004), (X(1307), Y(545), 0.004), (X(1307), Y(577), 0.004), (X(1295), Y(577), 0.004)], PETROLE_L, INK, 0.5))
THRESH.extend(P([(X(1295), Y(732), 0.004), (X(1307), Y(732), 0.004), (X(1307), Y(763), 0.004), (X(1295), Y(763), 0.004)], PETROLE_L, INK, 0.5))
