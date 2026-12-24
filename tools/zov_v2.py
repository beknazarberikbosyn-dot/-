# zov_v2.py — вторая редакция моделей «Зова из тумана» (Blender / bpy). Берёт примитивы и экспорт из zov_lib.py и заменяет сборщики одноимённых моделей.
#   python3 tools/zov_v2.py [имена…]   → JSON в OUT → python3 tools/addmodel.py <json>
# Соглашение то же: Z вверх, «лицо» модели смотрит в −Y. Имена материалов значимы: по ним движок выбирает материал (MATRX в src/1-engine.js).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zov_lib import *
import zov_lib as Z

V2 = {}                                   # группы: имя файла -> список моделей
def grp(g, *names): V2.setdefault(g, []).extend(names)
def crisp(*names):                        # эти модели собраны с нужной густотой сразу и не сглаживаются повторно
    for n in names: Z.SUBD.discard(n); Z.SUBD2.discard(n)
def rnd_dir(rr, up_=0.0):
    v = V((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)+up_)); return v.normalized()

# ================================================================ ПРИРОДА
crisp('pine_a', 'pine_b', 'pine_c', 'pine_lo', 'pine_w', 'pine_dead', 'oak_dead', 'birch', 'grass_a', 'grass_b', 'grass_c', 'grass_d', 'reeds', 'fern', 'bush_a', 'bush_b', 'bush_c', 'flower', 'heather', 'mushroom', 'rock_a', 'rock_b', 'rock_c', 'rock_d', 'stump', 'logfall', 'litter', 'ivy')
grp('v2_nature.json', 'pine_a', 'pine_b', 'pine_c', 'pine_lo', 'pine_w', 'pine_dead', 'oak_dead', 'birch', 'grass_a', 'grass_b', 'grass_c', 'grass_d', 'reeds', 'fern', 'bush_a', 'bush_b', 'bush_c', 'flower', 'heather', 'mushroom', 'rock_a', 'rock_b', 'rock_c', 'rock_d', 'stump', 'logfall', 'litter', 'ivy')
PINEC = ['#1d3a2c', '#234232', '#2a4a37', '#18322a']

def trunk(a, pts, radii, mat, seed=0, seg=9, flare=.5, rough=.12):
    """ствол с расширением у корней и продольной бороздчатостью"""
    n = len(pts); bm = tube(pts, radii, seg, True, True); rr = random.Random(seed); ph = [rr.uniform(.8, 1.2) for _ in range(seg)]
    for i, v in enumerate(bm.verts):
        j, k = divmod(i, seg)
        if j >= n: continue
        c = V(pts[j]); d = v.co-c; t = j/(n-1); root = max(0, 1-t*6)*flare
        v.co = c+d*(1+rough*nz(v.co, 2.2, seed)*2+root*(ph[k]*1.2 if k % 2 else .25))
    a.add(bm, mat); return pts
def bough(a, p0, ang, L, drop, w, mats, rr, sprays=6, thick=.05):
    """еловая лапа: хребет провисает и загибается вверх на конце, по бокам рваные кисти; объём — тонкая линза, видна с обеих сторон"""
    d = V((cos(ang), sin(ang), 0)); s = V((-sin(ang), cos(ang), 0)); mt, mu, tip = mats
    n = sprays; sp = []
    for i in range(n+1):
        t = i/n; sp.append(V(p0)+d*(L*t)+V((0, 0, -drop*L*(t**1.25)+.16*L*max(0, t-.6)**1.2*2)))
    top = bmesh.new(); bot = bmesh.new(); tp = bmesh.new()
    for i in range(n):
        t = i/n; W = w*L*(1-t*.78)*(.55+.45*min(1, t*4+.35)); p, q = sp[i], sp[i+1]; up_ = V((0, 0, thick*(1-t*.6)))
        for sg in (-1, 1):
            fw = d*(L/n)*rr.uniform(.7, 1.35); e = p+s*sg*W*rr.uniform(.72, 1.18)+fw+V((0, 0, -W*rr.uniform(.28, .5)))
            g = q+s*sg*W*.32+V((0, 0, -W*.12))
            for bm, o in ((top, up_), (bot, -up_*.35)):
                a_, b_, c_, f_ = bm.verts.new(p+o), bm.verts.new(q+o), bm.verts.new(e), bm.verts.new(g)
                fs = [(a_, c_, f_), (a_, f_, b_)]
                for x in fs: bm.faces.new(x if (sg < 0) == (bm is top) else x[::-1])
            if rr.random() < .7:      # висячая кисть
                e2 = e+V((0, 0, -W*rr.uniform(.25, .5)))+d*rr.uniform(-.03, .06)*L; k = [tp.verts.new(x) for x in (p.lerp(e, .55), e, e2)]; tp.faces.new(k); k = [tp.verts.new(x+s*sg*.012) for x in (e2, e, p.lerp(e, .55))]; tp.faces.new(k)
    a.add(top, mt); a.add(bot, mu); a.add(tp, mu)
def spruce(a, seed, h=6.6, whorls=10, width=1.55, bare=.12, dens=1.0, lean=(0, 0), wind=0.0, sprays=5, gaps=.08, topk=1.0):
    rr = random.Random(seed*17+3); bk = a.m('bark', '#43372c'); tw = a.m('bark2', '#362c24')
    top = a.m('pine_t', PINEC[seed % 4]); top2 = a.m('pine_t2', mix(PINEC[(seed+1) % 4], '#4d6a48', .28)); un = a.m('pine_u', mix(PINEC[seed % 4], '#0c1814', .45))
    ax = lambda t: V((lean[0]*t*t*h+.05*sin(t*7+seed), lean[1]*t*t*h+.05*cos(t*5+seed), h*t))
    trunk(a, [ax(t) for t in (0, .03, .1, .25, .45, .65, .85, 1.0)], [.25, .19, .165, .145, .11, .08, .04, .008], bk, seed, 8)
    for i in range(whorls):
        t = bare+(1-bare)*(i+.35)/whorls; tt = (t-bare)/(1-bare); z = ax(t); L = width*(1-tt)**.74*rr.uniform(.82, 1.12)+.16; n = max(5, int((8.6-tt*2.8)*dens)); a0 = rr.uniform(0, 6.28)
        for k in range(n):
            if rr.random() < gaps*(1.5-tt*1.2): 
                if rr.random() < .6:      # обломанный сук
                    g = a0+k/n*2*pi; a.add(tube([z, z+V((cos(g)*L*.4, sin(g)*L*.4, -.06))], [.03, .008], 4), tw)
                continue
            g = a0+k/n*2*pi+rr.uniform(-.22, .22); wd = 1-wind*max(0, -cos(g))*.75+wind*max(0, cos(g))*.25
            Lk = L*rr.uniform(.78, 1.16)*wd; dr = (.42-tt*.5)*rr.uniform(.8, 1.2)+(.06 if tt < .3 else 0)
            bough(a, z+V((0, 0, rr.uniform(-.14, .14))), g, Lk, dr, .4+.12*tt, (top if rr.random() < .6 else top2, un, top2), rr, max(3, int(sprays*(1-tt*.35))))
    tipz = ax(.955)
    for k in range(5):
        g = k/5*6.28; bm = tri_fan([tipz+V((0, 0, h*.075*topk)), tipz+V((cos(g)*.12, sin(g)*.12, -.12)), tipz+V((cos(g+1.3)*.12, sin(g+1.3)*.12, -.1))]); a.add(bm, top2)
@asset('pine_a')
def _(a): spruce(a, 1, 6.9, 11, 1.6, .1)
@asset('pine_b')
def _(a): spruce(a, 2, 8.6, 12, 1.42, .3, .92, gaps=.2, lean=(.015, .01))
@asset('pine_c')
def _(a): spruce(a, 3, 5.2, 9, 1.75, .05, 1.12, gaps=.03)
@asset('pine_w')
def _(a): spruce(a, 6, 6.2, 9, 1.7, .22, .9, lean=(.09, .02), wind=.85, gaps=.16)
@asset('pine_lo')
def _(a):
    """дальний план: силуэт с рваным краем из 7 ярусов"""
    rr = random.Random(4); bk = a.m('bark', '#362d25'); top = a.m('pine_t', PINEC[0]); un = a.m('pine_u', '#14241e'); h = 7.2
    a.add(cyl(.2, .05, h*.8, 5), bk)
    for i in range(8):
        t = i/8; z = h*(.12+.8*t); L = 1.6*(1-t)**.85+.18; n = 9-i//2; bm = bmesh.new(); ub = bmesh.new(); c = bm.verts.new((0, 0, z+h*.13)); uc = ub.verts.new((0, 0, z)); ring = []; ur = []
        for k in range(n*2):
            g = k/(n*2)*6.283+i; r = L*(rr.uniform(.82, 1.2) if k % 2 == 0 else rr.uniform(.42, .58)); p = (cos(g)*r, sin(g)*r, z-(.42 if k % 2 == 0 else .1)*r); ring.append(bm.verts.new(p)); ur.append(ub.verts.new(p))
        for k in range(n*2):
            bm.faces.new((ring[k], ring[(k+1) % (n*2)], c)); ub.faces.new((ur[(k+1) % (n*2)], ur[k], uc))
        a.add(bm, top); a.add(ub, un)
def limbs(a, p, d, L, r, depth, mats, rr, up_=.25, bend=.5, seg=5, kids=(2, 3)):
    """рекурсивная крона без листьев: изогнутые сучья, каждый следующий тоньше"""
    n = 4 if depth > 1 else 3; pts = [V(p)]; dv = V(d).normalized(); rad = [r]
    for i in range(n):
        dv = (dv+rnd_dir(rr)*bend*.45+V((0, 0, up_*.35))).normalized(); pts.append(pts[-1]+dv*L/n); rad.append(r*(1-(i+1)/n*.62) if depth else r*(1-(i+1)/n*.96))
    a.add(tube(pts, rad, max(3, seg), False, True), mats[0] if depth > 1 else mats[1])
    if not depth: return
    for k in range(rr.randint(*kids)):
        j = rr.randint(max(1, n-2), n) if k else n; q = pts[j]; nd = (dv+rnd_dir(rr)*rr.uniform(.7, 1.15)).normalized(); limbs(a, q, nd, L*rr.uniform(.55, .78), rad[j]*rr.uniform(.6, .85), depth-1, mats, rr, up_, bend, seg-1, kids)
@asset('pine_dead')
def _(a):
    bk = a.m('bark', '#5b5248'); dk = a.m('bark2', '#443c34'); rr = random.Random(9); pts = [V((.05*sin(i*1.3), .06*cos(i*1.7), z)) for i, z in enumerate((0, .2, .7, 1.7, 3.0, 4.3, 5.4, 6.0))]
    trunk(a, pts, [.3, .22, .19, .17, .135, .1, .065, .03], bk, 9, 9, .6, .16)
    for i in range(3): a.add(tube([pts[-1], pts[-1]+V((rr.uniform(-.06, .06), rr.uniform(-.06, .06), rr.uniform(.12, .34)))], [.03, .004], 4), dk)   # расщеплённая верхушка
    for i in range(26):
        z = rr.uniform(1.1, 5.7); g = rr.uniform(0, 6.28); L = (1.5-z*.16)*rr.uniform(.35, 1.1); j = max(k for k in range(8) if pts[k].z <= z); p = pts[j].lerp(pts[min(j+1, 7)], .5); p.z = z; d = V((cos(g), sin(g), -.18))
        limbs(a, p, d, L, .035*(1.4-z*.13), 1 if L > .75 else 0, (dk, dk), rr, -.05, .28, 4, (1, 3))
@asset('oak_dead')
def _(a):
    bk = a.m('bark', '#4a4138'); dk = a.m('bark2', '#393129'); rr = random.Random(21); pts = [V((0, 0, 0)), V((.03, 0, .25)), V((.12, .04, .9)), V((.02, .16, 1.7)), V((.16, .1, 2.3))]
    trunk(a, pts, [.52, .36, .31, .29, .27], bk, 21, 11, .55, .2)
    for k in range(5):
        g = k*1.32+rr.uniform(-.3, .3); limbs(a, pts[-1]-V((0, 0, .15*k)), V((cos(g), sin(g), .75)), rr.uniform(1.3, 1.9), .15-.012*k, 3, (bk, dk), rr, .3, .62, 6, (2, 3))
@asset('birch')
def _(a):
    bk = a.m('bark', '#a9a99c'); dk = a.m('bark2', '#4b443c'); lf = a.m('leaf', '#6c6a34'); lf2 = a.m('leaf2', '#7d6a2e'); rr = random.Random(33); pts = [V((.1*sin(t*4), .08*cos(t*3), t*5.4)) for t in (0, .04, .2, .4, .6, .8, 1)]
    trunk(a, pts, [.17, .125, .11, .095, .07, .045, .01], bk, 33, 8, .3, .06)
    for i in range(16):      # тёмные чечевички
        z = rr.uniform(.3, 3.8); g = rr.uniform(0, 6.28); r = .118-z*.014; w = rr.uniform(.25, .6); c = pts[0].lerp(pts[-1], 0); t = z/5.4; c = V((.1*sin(t*4), .08*cos(t*3), z))
        bm = quadstrip([c+V((cos(g+x)*r*1.05, sin(g+x)*r*1.05, -.02)) for x in (-w, 0, w)], [c+V((cos(g+x)*r*1.05, sin(g+x)*r*1.05, .02)) for x in (-w, 0, w)]); a.add(bm, dk)
    for i in range(17):
        t = rr.uniform(.36, .98); g = rr.uniform(0, 6.28); p = V((.1*sin(t*4), .08*cos(t*3), t*5.4)); L = 1.25*(1.15-t)*rr.uniform(.7, 1.2)+.25; q = [p, p+V((cos(g)*L*.45, sin(g)*L*.45, L*.42)), p+V((cos(g)*L*.85, sin(g)*L*.85, L*.36)), p+V((cos(g)*L*1.02, sin(g)*L*1.02, -L*.12))]
        a.add(tube(q, [.022, .014, .008, .002], 3), dk)
        for k in range(15):
            u = rr.uniform(.3, 1); j = min(2, int(u*3)); c = q[j].lerp(q[j+1], u*3-j if u < 1 else 1)+rnd_dir(rr)*rr.uniform(.02, .16)-V((0, 0, .06)); leaf(a, c, rnd_dir(rr), rr.uniform(.055, .09), lf if rr.random() < .6 else lf2, rr, True)
def leaf(a, c, n, s, mat, rr, both=False):
    n = V(n).normalized(); t = n.cross(rnd_dir(rr)).normalized(); b = n.cross(t); bm = bmesh.new(); p = [c-t*s, c+b*s*.52+n*s*.16, c+t*s*1.05-n*s*.1, c-b*s*.52+n*s*.16]
    v = [bm.verts.new(x) for x in p]; bm.faces.new((v[0], v[2], v[1])); bm.faces.new((v[0], v[3], v[2]))
    if both: v = [bm.verts.new(x-n*.004) for x in p]; bm.faces.new((v[0], v[1], v[2])); bm.faces.new((v[0], v[2], v[3]))
    a.add(bm, mat)

def tuft(a, seed, n, h, cols, spread=.13, lean=(.2, .75), w=.013, dry=.2):
    """пучок травы: длинные гнутые листья с заломом и продольным сгибом, часть сухих"""
    rr = random.Random(seed); ms = [a.m('grass%d' % i, c) for i, c in enumerate(cols)]; dm = a.m('grass_dry', '#7c7450')
    for i in range(n):
        g = rr.uniform(0, 6.28); r = spread*sqrt(rr.random()); b = V((cos(g)*r, sin(g)*r, -.01)); dv = g+rr.uniform(-.9, .9); H_ = h*rr.uniform(.5, 1.15); ln = H_*rr.uniform(*lean); d = V((cos(dv), sin(dv), 0)); s = V((-sin(dv), cos(dv), 0)); ww = w*rr.uniform(.7, 1.4)
        k1 = b+d*ln*.16+V((0, 0, H_*.45)); k2 = b+d*ln*.55+V((0, 0, H_*.83)); tp = b+d*ln*1.05+V((0, 0, H_*(.98-.35*(ln/H_)**2)))
        bm = bmesh.new(); v = [bm.verts.new(x) for x in (b-s*ww, b+s*ww, k1-s*ww*1.15+d*.004, k1+s*ww*1.15+d*.004, k2-s*ww*.7, k2+s*ww*.7, tp)]
        for f in ((0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 6)): bm.faces.new([v[x] for x in f])
        a.add(bm, dm if rr.random() < dry else ms[rr.randint(0, len(ms)-1)])
@asset('grass_a', ao=.5)
def _(a): tuft(a, 1, 11, .46, ['#435c38', '#51693f', '#3a5033'])
@asset('grass_b', ao=.5)
def _(a): tuft(a, 2, 12, .29, ['#4c6038', '#5b6a3e'], .2, (.4, 1.0), .015, .28)
@asset('grass_c', ao=.5)
def _(a):
    tuft(a, 3, 8, .52, ['#5a6340', '#6a6a46'], .1, (.15, .5), .011, .45); rr = random.Random(5); st = a.m('grass_dry', '#7c7450'); sd = a.m('grass_seed', '#8d7f58')
    for i in range(4):      # метёлки
        g = rr.uniform(0, 6.28); d = V((cos(g), sin(g), 0)); h = rr.uniform(.6, .82); p = [V((0, 0, 0)), d*.05+V((0, 0, h*.6)), d*.15+V((0, 0, h))]; a.add(tube(p, [.004, .003, .002], 3), st)
        for k in range(5): c = p[1].lerp(p[2], .55+k*.11); leaf(a, c+V((rr.uniform(-.015, .015), rr.uniform(-.015, .015), 0)), V((d.y, -d.x, .3)), .022, sd, rr)
@asset('grass_d', ao=.5)
def _(a):
    """низкая подстилка: клевер, мох и редкие былинки"""
    rr = random.Random(12); m1 = a.m('leaf', '#41562f'); m2 = a.m('leaf2', '#556438'); tuft(a, 13, 5, .2, ['#4a5c38'], .26, (.4, 1.1), .01, .35)
    for i in range(12):
        g = rr.uniform(0, 6.28); r = .3*sqrt(rr.random()); c = V((cos(g)*r, sin(g)*r, rr.uniform(.03, .08)))
        for k in range(3): t = k*2.09+g; bm = tri_fan([c, c+V((cos(t-.5)*.04, sin(t-.5)*.04, .012)), c+V((cos(t)*.052, sin(t)*.052, .004)), c+V((cos(t+.5)*.04, sin(t+.5)*.04, .012))]); a.add(bm, m1 if i % 3 else m2)
@asset('reeds', ao=.5)
def _(a):
    rr = random.Random(4); tuft(a, 41, 12, 1.05, ['#6d6b45', '#7d7750', '#5d6642'], .2, (.12, .42), .015, .3); st = a.m('reed', '#6f6a48'); hd = a.m('cattail', '#4a3426')
    for i in range(4):
        x, y = rr.uniform(-.14, .14), rr.uniform(-.14, .14); h = rr.uniform(1.05, 1.55); t = rr.uniform(-.09, .09)
        a.add(tube([(x, y, 0), (x+t*.4, y, h*.6), (x+t, y+t*.5, h)], [.008, .007, .003], 4), st); c = V((x+t*.8, y+t*.4, h-.25)); a.add(lathe([(.004, 0), (.024, .02), (.028, .1), (.022, .17), (.004, .19)], 6, T=Tr(*c)), hd)
@asset('fern', ao=.7)
def _(a):
    rr = random.Random(5); g = a.m('fern', '#35523a'); g2 = a.m('fern2', '#446243'); st = a.m('stem', '#4d4a30')
    for i in range(8):
        ang = i/8*2*pi+rr.uniform(-.25, .25); L = rr.uniform(.5, .86); d = V((cos(ang), sin(ang), 0)); s = V((-sin(ang), cos(ang), 0)); rise = rr.uniform(.36, .62); mt = g if i % 3 else g2
        P = lambda t: d*L*t+V((0, 0, sin(min(t*2.5, 2.7))*rise*L)); a.add(tube([P(t) for t in (0, .33, .66, 1)], [.009, .007, .004, .001], 3), st); bm = bmesh.new()
        for k in range(8):
            t = .14+k/8*.84; p = P(t); w = .19*L*1.6*sin(min(pi, (1-t)*2.3+.35))*(1-t*.25); q = P(min(1, t+.05))
            for sg in (-1, 1):
                e = p+s*sg*w+d*w*.4-V((0, 0, w*.3)); m = p.lerp(e, .5); v = [bm.verts.new(x) for x in (p, m-d*.026+V((0, 0, .006)), e, m+d*.030+V((0, 0, .006)))]; bm.faces.new(v if sg > 0 else v[::-1])
        a.add(bm, mt)
def bush(a, seed, blobs, leaves, size, cols, twigs=7, core='#141d15', bare=0.0):
    """куст: ветви из одного корня, на концах облака листьев, внутри тёмная гуща"""
    rr = random.Random(seed); tw = a.m('bark2', '#3c3128'); lm = [a.m('leaf%s' % (i or ''), c) for i, c in enumerate(cols)]; cr = a.m('leaf_core', core)
    for (x, y, z, r) in blobs:
        c = V((x, y, z)); p = [V((x*.12, y*.12, 0)), V((x*.5, y*.5, z*.55)), c]; a.add(tube(p, [.028, .018, .008], 4), tw)
        for k in range(3): d = rnd_dir(rr, .5); a.add(tube([c-d*r*.2, c+d*r*rr.uniform(.8, 1.25)], [.01, .002], 3), tw)
        if r > .2 and not bare: bm = ico(r*.6, 1, c); displace(bm, .16*r, 4/r*.4, seed, 2); a.add(bm, cr)
        n = int(leaves*r*r*9)
        for k in range(n):
            d = rnd_dir(rr, .25); q = c+V((d.x, d.y, d.z*.85))*r*(rr.uniform(.72, 1.12) if rr.random() < .8 else rr.uniform(.4, .8))
            if q.z < .02: q.z = rr.uniform(.02, .1)
            m = lm[0] if d.z < .1 else lm[min(len(lm)-1, 1+int(rr.random()*1.6))]; leaf(a, q, d+rnd_dir(rr)*.65, size*rr.uniform(.7, 1.25), m, rr)
@asset('bush_a', ao=1.0)
def _(a): bush(a, 6, [(0, 0, .55, .42), (.42, .12, .4, .33), (-.4, .2, .45, .34), (.05, -.42, .36, .31), (-.2, .45, .34, .28), (.3, -.2, .72, .26)], 42, .102, ['#24382a', '#31492f', '#405634'])
@asset('bush_b', ao=1.0)
def _(a):
    B = [(0, 0, .42, .34), (.34, .1, .3, .26), (-.3, .16, .34, .27), (.05, -.32, .28, .25)]; bush(a, 7, B, 50, .080, ['#2c3a26', '#465230', '#5d5a30']); rr = random.Random(77); b = a.m('berry', '#6e1f22')
    for i in range(15):
        x, y, z, r = B[i % 4]; d = rnd_dir(rr, .4); c = V((x, y, z))+d*r*1.05
        for k in range(2): a.add(sph(.019, at=c+rnd_dir(rr)*.024, seg=5, rings=3), b)
@asset('bush_c', ao=1.0)
def _(a):
    """полуоблетевший терновник"""
    rr = random.Random(71); bk = a.m('bark', '#4a3f35'); tw = a.m('bark2', '#3a3029'); lf = a.m('leaf', '#5b4c2a'); l2 = a.m('leaf2', '#6b3f26')
    for k in range(8):
        g = k*.785+rr.uniform(-.3, .3); limbs(a, V((cos(g)*.05, sin(g)*.05, 0)), V((cos(g)*.8, sin(g)*.8, 1.1)), rr.uniform(.5, .8), .022, 2, (bk, tw), rr, .25, .7, 3, (2, 2))
    for i in range(70):
        g = rr.uniform(0, 6.28); r = .75*sqrt(rr.random()); leaf(a, V((cos(g)*r, sin(g)*r, rr.uniform(.35, 1.1)*(1.15-r*.6))), rnd_dir(rr), rr.uniform(.04, .065), lf if i % 3 else l2, rr, True)
@asset('flower', ao=.4)
def _(a):
    rr = random.Random(8); tuft(a, 81, 8, .24, ['#4a6038'], .13, (.3, .9), .012, .1); st = a.m('stem', '#4c5a36'); pet = a.m('petal', '#aeb0a4'); p2 = a.m('petal2', '#8d92a8'); c = a.m('center', '#8a7330')
    for i in range(5):
        x, y = rr.uniform(-.14, .14), rr.uniform(-.14, .14); h = rr.uniform(.2, .42); t = V((x+rr.uniform(-.05, .05), y+rr.uniform(-.05, .05), h)); a.add(tube([(x, y, 0), (x, y, h*.55), t], [.005, .004, .003], 3), st); T = Tr(*t) @ Rx(rr.uniform(-.6, .6)) @ Ry(rr.uniform(-.6, .6))
        for k in range(6): g = k/6*2*pi; a.add(tri_fan([V((cos(g)*.008, sin(g)*.008, 0)), V((cos(g-.2)*.036, sin(g-.2)*.036, .008)), V((cos(g)*.044, sin(g)*.044, .003)), V((cos(g+.2)*.036, sin(g+.2)*.036, .008))], T), pet if i % 2 else p2)
        a.add(sph(.011, .011, .007, at=(0, 0, .004), seg=6, rings=3, T=T), c)
@asset('heather', ao=.5)
def _(a):
    rr = random.Random(18); tw = a.m('bark2', '#40362c'); g = a.m('leaf', '#3a452c'); f = a.m('petal', '#5e3f56'); f2 = a.m('petal2', '#74506a')
    for i in range(15):
        t = rr.uniform(0, 6.28); r = rr.uniform(.05, .34); h = rr.uniform(.16, .34); p = V((cos(t)*r*.4, sin(t)*r*.4, 0)); q = V((cos(t)*r, sin(t)*r, h)); a.add(tube([p, p.lerp(q, .6)+V((0, 0, .02)), q], [.005, .004, .002], 3), tw)
        for k in range(6): u = .35+k*.115; leaf(a, p.lerp(q, u)+rnd_dir(rr)*.012, rnd_dir(rr), .022, (f if i % 2 else f2) if k > 3 else g, rr)
@asset('mushroom', ao=.8)
def _(a):
    rr = random.Random(9); st = a.m('shroom_stalk', '#c4b998'); cap = a.m('shroom', '#6d4630'); cap2 = a.m('shroom2', '#8a7350'); gl = a.m('shroom_g', '#a08c68')
    for i in range(6):
        x, y = rr.uniform(-.13, .13), rr.uniform(-.13, .13); h = rr.uniform(.04, .14); r = h*rr.uniform(.45, .75); T = Tr(x, y, 0) @ Rx(rr.uniform(-.25, .25)) @ Ry(rr.uniform(-.25, .25))
        a.add(lathe([(.018, 0), (.013, h*.3), (.011, h*.95)], 7, T=T), st); a.add(lathe([(.012, h*.86), (r*.97, h*.9)], 12, T=T, cap0=False, cap1=False), gl); a.add(lathe([(r*.97, h*.9), (r, h*.97), (r*.82, h*1.13), (r*.42, h*1.26), (0, h*1.3)], 12, T=T, cap0=False), cap if i % 3 else cap2)
def crag(a, seed, r, sc, cuts=13, moss=.6, cols=('#5d6361', '#4b514f', '#6b6d66')):
    """валун: сколы секущими плоскостями, слоистость и мелкая эрозия; мох в тихих местах сверху"""
    rr = random.Random(seed); g = [a.m('rock%s' % (i or ''), c) for i, c in enumerate(cols)]; ms = a.m('moss', '#3a4a2c'); bm = ico(1, 4); displace(bm, .35, .9, seed, 2)
    for k in range(cuts):
        n = rnd_dir(rr, .15); d = rr.uniform(.62, .86)
        for v in bm.verts:
            e = v.co.dot(n)-d
            if e > 0: v.co -= n*e*.94
    displace(bm, .05, 2.6, seed+3, 3)
    for v in bm.verts: v.co.z += .022*sin(v.co.z*17+v.co.x*3+seed)
    xform(bm, Sc(r*sc[0], r*sc[1], r*sc[2]))
    for v in bm.verts:
        if v.co.z < -.1*r: v.co.z = -.1*r+(v.co.z+.1*r)*.25
    bm = modproc(bm, target=620); bm.normal_update(); tn = rnd_dir(rr)
    def mf(f):
        c = f.calc_center_median()
        if f.normal.z > .55 and nz(c, 2.4/r, seed+9) > .28-moss*.45: return ms
        q = nz(c, 1.1/r, seed+20); return g[1] if q < -.16 else (g[2] if q > .2 else g[0])
    a.add(bm, mf)
@asset('rock_a')
def _(a): crag(a, 1, .5, (1.05, .85, .72))
@asset('rock_b')
def _(a): crag(a, 2, .78, (1.1, .8, .5), 16, .85)
@asset('rock_c')
def _(a): crag(a, 3, .33, (.9, .8, .95), 10, .3); crag(a, 13, .14, (1.2, 1, .6), 8, 0)
@asset('rock_d')
def _(a):
    crag(a, 5, .95, (.8, .7, 1.35), 17, .5)
@asset('stump')
def _(a):
    bk = a.m('bark', '#4a3f34'); wd = a.m('wood', '#7a6647'); w2 = a.m('wood2', '#5c4b34'); ms = a.m('moss', '#3f5230'); rr = random.Random(51); n = 20; fl = [rr.uniform(.7, 1.35) for _ in range(n)]
    rf = lambda g, z: (1+max(0, .3-z)*2.1*(fl[int(g/6.2832*n) % n]-.55)); bm = lathe([(.36, -.02), (.31, .08), (.27, .2), (.255, .36), (.25, .46)], n, rf, cap1=False); displace(bm, .035, 5, 51); a.add(bm, lambda f: ms if f.normal.z > .35 and f.calc_center_median().x < .1 else bk)
    prof = [(.245, .455), (.17, .462), (.16, .456), (.09, .463), (.08, .457), (0, .462)]; bm = lathe(prof, n, cap0=False); a.add(bm, lambda f: w2 if int(Vector_len(f.calc_center_median())*30) % 2 else wd)
    for k in range(5): g = rr.uniform(0, 6.28); a.add(tube([V((cos(g)*.24, sin(g)*.24, .44)), V((cos(g)*.25, sin(g)*.25, .52+rr.random()*.1))], [.03, .004], 4), wd)
def Vector_len(p): return hypot(p.x, p.y)
@asset('logfall')
def _(a):
    bk = a.m('bark', '#463b30'); wd = a.m('wood', '#75603f'); ms = a.m('moss', '#3f5230'); sh = a.m('shroom2', '#9a8258'); rr = random.Random(52); pts = [V((x, .06*sin(x*2), .2+.03*x*(x > 0))) for x in (-1.55, -1.2, -.6, 0, .6, 1.2, 1.5)]
    bm = tube(pts, [.24, .22, .215, .2, .19, .17, .165], 12, False, False); displace(bm, .045, 4, 52); bm.normal_update(); a.add(bm, lambda f: ms if f.normal.z > .6 and nz(f.calc_center_median(), 1.6, 5) > -.12 else bk)
    for p, r, d in ((pts[0], .235, -1), (pts[-1], .16, 1)): a.add(lathe([(r, 0), (r*.62, .012), (r*.58, .004), (0, .014)], 12, T=Tr(*p) @ Ry(d*pi/2), cap0=False), wd)
    for k in range(4): x = rr.uniform(-1.1, 1.1); g = rr.uniform(-1, 1); limbs(a, V((x, sin(g)*.15, .3)), V((rr.uniform(-.4, .8), sin(g), 1)), rr.uniform(.25, .6), .035, 1, (bk, bk), rr, 0, .3, 5, (1, 2))
    for k in range(7): x = -.9+k*.16; a.add(lathe([(0, 0), (.07, .012), (.06, .03), (0, .035)], 8, T=Tr(x, -.2+rr.uniform(-.01, .02), .2+rr.uniform(-.05, .1)) @ Sc(1, .8, 1)), sh)
@asset('litter', ao=.3)
def _(a):
    """опавшие листья, сучки и шишки"""
    rr = random.Random(53); ls = [a.m('leaf_l%d' % i, c) for i, c in enumerate(('#5a4426', '#6b4c26', '#493a24', '#6d5a34'))]; tw = a.m('bark2', '#3f352b')
    for i in range(34):
        g = rr.uniform(0, 6.28); r = .6*sqrt(rr.random()); n = V((rr.uniform(-.35, .35), rr.uniform(-.35, .35), 1)); leaf(a, V((cos(g)*r, sin(g)*r, rr.uniform(.012, .04))), n, rr.uniform(.035, .065), ls[i % 4], rr)
    for i in range(6): g = rr.uniform(0, 6.28); p = V((rr.uniform(-.4, .4), rr.uniform(-.4, .4), .015)); a.add(tube([p, p+V((cos(g)*.12, sin(g)*.12, .012)), p+V((cos(g+.3)*.27, sin(g+.3)*.27, .004))], [.008, .006, .002], 4), tw)
@asset('ivy', ground=False, ao=.4)
def _(a):
    """плющ на стену: растёт из земли вверх, плоскость стены y=0, лицо −Y; 2.2 × 2.6 м"""
    rr = random.Random(54); st = a.m('bark2', '#3d3328'); ls = [a.m('leaf%s' % (i or ''), c) for i, c in enumerate(('#2a3d2a', '#374c2f', '#4a4e2c', '#5a3626'))]
    for i in range(9):
        x = rr.uniform(-.5, .5); p = [V((x, -.02, 0))]; dx = rr.uniform(-.5, .5)
        for k in range(rr.randint(5, 9)): dx = dx*.7+rr.uniform(-.35, .35); p.append(p[-1]+V((dx*.3, 0, rr.uniform(.2, .34))))
        a.add(tube(p, [.012*(1-k/len(p)*.8) for k in range(len(p))], 3), st)
        for k in range(len(p)*13): t = rr.random()**.8*(len(p)-1.001); j = int(t); c = p[j].lerp(p[j+1], t-j)+V((rr.gauss(0, .09), -rr.uniform(.01, .07), rr.gauss(0, .07))); c.z = max(.03, c.z); leaf(a, c, V((rr.uniform(-.6, .6), -1, rr.uniform(-.1, .8))), rr.uniform(.035, .06), ls[min(3, int(rr.random()**1.6*4))], rr, False)

for _g in ('v2_build', 'v2_out', 'v2_props', 'v2_people', 'v2_beasts', 'v2_more', 'v2_motel'):      # следующие части — в соседних файлах
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zov_'+_g+'.py')): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zov_'+_g+'.py')).read())
if __name__ == '__main__':
    want = [x for x in sys.argv[1:] if not x.startswith('-')]
    for fn, names in V2.items():
        ns = [n for n in names if not want or n in want or fn.split('.')[0] in want]
        if ns: r = build(ns, fn if len(ns) == len(names) else 'v2_part.json'); print(fn, r['sec'], 's', r['bytes']//1024, 'KB', r['tris'])
