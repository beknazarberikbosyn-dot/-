# zov_v2_props.py — мебель и реквизит. Исполняется из zov_v2.py. Размеры опорных площадей — как у прежних моделей и коробок, столкновения не меняются.
import zov_lib as Z
def wd(a, base=WOOD, k=''): return a.m('wood'+k, base), a.m('woodd'+k, mix(base, '#000000', .38)), a.m('woodl'+k, mix(base, '#c8a878', .28))
def rbox(sx, sy, sz, at=(0, 0, 0), r=.012, T=None, seg=1):
    """брусок со снятой фаской"""
    bm = box(sx, sy, sz); r = min(r, sx*.45, sy*.45, sz*.45); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, affect='EDGES', profile=.6); [setattr(v, 'co', v.co+V(at)) for v in bm.verts]; return _xf(bm, T) if T is not None else bm
def turned(prof, at, seg=9, T=None): return lathe(prof, seg, T=(T or M.Identity(4)) @ Tr(*at))
def leg_prof(h, r): return [(r*.7, 0), (r*.95, h*.04), (r*.6, h*.1), (r*.85, h*.3), (r*1.05, h*.5), (r*.75, h*.56), (r*1.1, h*.6), (r*.7, h*.64), (r*1.0, h*.7), (r*1.0, h)]
def soft(sx, sy, sz, at, seed=0, puff=.35, T=None, cuts=3, sagc=0.0):
    """подушка или тюфяк: раздутые грани, провал в середине, мятые складки"""
    bm = box(sx, sy, sz); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        u, w, h = v.co.x/sx*2, v.co.y/sy*2, v.co.z/sz*2; k = (1-abs(u)**4)*(1-abs(w)**4); e = max(abs(u), abs(w))
        v.co.z = v.co.z*(1-puff+puff*k*1.6)+.02*nz(v.co, 5, seed)*sz*4-(sagc*k if h > .5 else 0); v.co.x *= 1-.05*(abs(h))*(abs(w) > .9); v.co += V((nz(v.co, 7, seed+1), nz(v.co, 7, seed+2), 0))*.012
    [setattr(v, 'co', v.co+V(at)) for v in bm.verts]; return _xf(bm, T) if T is not None else bm
def knob(a, m, at, r=.018, T=None): a.add(lathe([(r*.5, 0), (r*.45, r*.7), (r, r*1.1), (r*.85, r*1.8), (0, r*2.1)], 8, T=(T or M.Identity(4)) @ Tr(*at) @ Rx(pi/2)), m)
def panel(a, w, h, at, T, m1, m2, fr=.07, t=.03):
    """рамочная филёнка на лицевой (−Y) стороне"""
    T = T @ Tr(*at)
    for s in (-1, 1): a.add(rbox(fr, t, h, (s*(w/2-fr/2), 0, 0), .006, T), m1); a.add(rbox(w-fr*2, t, fr, (0, 0, s*(h/2-fr/2)), .006, T), m1)
    bm = box(w-fr*2, t*.7, h-fr*2)
    for v in bm.verts:
        if v.co.y < 0: v.co.x *= .82; v.co.z *= 1-.18*min(1, (w-fr*2)/max(.01, (h-fr*2)))
    a.add(bm, m2, T @ Tr(0, .008, 0))
def sheet(a, m, x, y, z, w, d, ry, rr, T=None, curl=.012):
    bm = bmesh.new(); n = 3; g = [[bm.verts.new((-w/2+w*i/n, -d/2+d*j/n, curl*((abs(i/n-.5)*2)**3*rr.uniform(0, 1.6)+(j == n)*rr.uniform(0, 1)))) for i in range(n+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(n): bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]))
    a.add(bm, m, (T or M.Identity(4)) @ Tr(x, y, z) @ Rz(ry))
def lines(a, m, x, y, z, w, d, ry, rr, n=7, T=None):
    for k in range(n):
        l = w*rr.uniform(.5, .84); a.add(tri_fan([V((-w*.42, d*.36-k*d*.72/n, 0)), V((-w*.42+l, d*.36-k*d*.72/n, 0)), V((-w*.42+l, d*.36-k*d*.72/n+.005, 0)), V((-w*.42, d*.36-k*d*.72/n+.005, 0))]), m, (T or M.Identity(4)) @ Tr(x, y, z+.0045) @ Rz(ry))
BOOKC = ['#5a2a24', '#2a3a4a', '#3a4a2a', '#6a5a3a', '#2c2a2a', '#4a3a5a', '#6e4a2c', '#7a6a50']
def book_row(a, x0, x1, y, z, rr, hmax, T=None, depth=.17):
    """ряд книг: разные корешки с бинтами, наклон, просветы, стопка лёжа"""
    T = T or M.Identity(4); x = x0; pg = a.m('page', '#c9bd9a'); gd = a.m('fd_gold', '#a8873c'); ms = [a.m('cover%d' % i, c) for i, c in enumerate(BOOKC)]
    while x < x1-.03:
        r = rr.random(); w = rr.uniform(.022, .055)
        if r < .07: x += rr.uniform(.04, .13); continue
        if r < .11 and x1-x > .26:
            zz = z
            for k in range(rr.randint(2, 4)): t = rr.uniform(.025, .05); a.add(rbox(.2+rr.uniform(-.02, .02), .15, t, (x+.115, y, zz+t/2), .004, T), ms[rr.randint(0, 7)]); zz += t
            x += .25; continue
        h = hmax*rr.uniform(.62, .95); d = depth*rr.uniform(.8, 1); tl = 0 if rr.random() > .1 else rr.uniform(.08, .2); B = T @ Tr(x+w/2+(h*sin(tl)*.5 if tl else 0), y, z) @ Ry(tl); m = ms[rr.randint(0, 7)]
        a.add(rbox(w, d, h, (0, 0, h/2), .004, B), m); a.add(slab(w*.76, d*.94, .004, (0, .002, h+.0005), B, ('-z', '+x', '-x', '+y', '-y')), pg)
        if rr.random() < .6:
            for q in (.14, .8): a.add(slab(w*1.0, .003, .008, (0, -d/2-.0015, h*q), B, ('+y',)), gd)
        x += w+.003+(h*sin(tl) if tl else 0)
def bottle(a, x, y, z, rr, cols, T=None, s=1.0):
    """бутылка: плечи, горло, пробка, этикетка"""
    T = (T or M.Identity(4)) @ Tr(x, y, z) @ Rz(rr.uniform(-.5, .5)); k = rr.randint(0, 3); m = cols[rr.randint(0, len(cols)-1)]; lb = a.m('label', '#b7a67c'); ck = a.m('cork', '#8a6b42'); r = s*(.036, .046, .04, .05)[k]; h = s*(.3, .22, .27, .16)[k]
    pr = [(r*.9, 0), (r, .008), (r, h*(.52, .5, .62, .58)[k]), (r*.72, h*.7), (r*.34, h*.78), (r*.3, h*.95), (r*.4, h*.96), (r*.38, h)]; a.add(lathe(pr, 10, T=T), m); a.add(cyl(r*.26, r*.3, h*.07, 6, at=(0, 0, h)), ck, T)
    if rr.random() < .75: a.add(quadstrip([V((cos(t)*r*1.02, sin(t)*r*1.02, h*.12)) for t in [-pi*.9+i*pi*.8/5 for i in range(6)]], [V((cos(t)*r*1.02, sin(t)*r*1.02, h*.42)) for t in [-pi*.9+i*pi*.8/5 for i in range(6)]]), lb, T)
grp('v2_props.json', 'chair', 'stool', 'table_round', 'desk', 'table_low', 'bookcase', 'bookcase_low', 'barshelf', 'jarshelf', 'hearth', 'bed', 'cot', 'nightstand', 'wardrobe', 'armchair', 'counter', 'keyboard', 'table_lamp', 'candle', 'candles', 'candelabra', 'rug', 'runner', 'clock_tall', 'pic_ship', 'pic_man', 'pic_coast', 'mirror', 'coatrack', 'stove', 'sacks', 'bucket', 'broom', 'mug', 'plates', 'papers', 'inkset', 'bookpile', 'book', 'ledger', 'filecab', 'optable', 'tray', 'tank', 'pew', 'church_altar', 'curtain_win', 'wallmap', 'helm', 'dartboard', 'trophy', 'sconce', 'shelf_sm', 'hanglamp', 'pipes_run')

@asset('chair', ao=.8)
def _(a):
    w, wd_, wl = wd(a); bm = box(.44, .42, .04); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=4, use_grid_fill=True)
    for v in bm.verts:      # седло: ложбина под сидящего
        if v.co.z > .01: v.co.z -= .016*max(0, 1-(v.co.x/.17)**2)*max(0, 1-((v.co.y-.03)/.17)**2)
        if abs(v.co.x) > .2 and v.co.y > .15: v.co.x *= .9
    a.add(bm, w, Tr(0, 0, .45))
    for sx in (-1, 1):
        for sy in (-1, 1): a.add(lathe(leg_prof(.44, .022), 8, T=Tr(sx*.19, sy*.17, 0) @ M.Shear('XY', 4, (-sx*.05, -sy*.06))), wd_)
        a.add(cyl(.011, .011, .36, 6, T=Tr(sx*.185, -.17, .19) @ Rx(-pi/2)), wd_)
    a.add(cyl(.011, .011, .37, 6, T=Tr(-.185, 0, .19) @ Ry(pi/2)), wd_); B = Tr(0, .185, .46) @ Rx(-.16)
    for s in (-1, 1): a.add(lathe([(.017, 0), (.02, .1), (.013, .16), (.017, .3), (.014, .46), (.02, .49), (0, .515)], 8, T=B @ Tr(s*.185, 0, 0)), wd_)
    for k in range(5): a.add(tube([(-.12+k*.06, 0, 0), (-.128+k*.064, .012, .2), (-.132+k*.066, 0, .4)], [.008, .011, .008], 6, T=B), w)
    pts = [(-.21, 0, .4), (-.1, .022, .425), (0, .028, .43), (.1, .022, .425), (.21, 0, .4)]
    for q, hh in ((0, .085),): bm = loft([[V((x, y-.01, z-.02)), V((x, y+.012, z-.02)), V((x, y+.012, z+hh*(1-abs(x)*1.6))), V((x, y-.01, z+hh*(1-abs(x)*1.6)))] for (x, y, z) in pts]); a.add(bm, w, B)
@asset('stool', ao=.8)
def _(a):
    w, wd_, wl = wd(a); lt = a.m('leather', '#4a2320'); br = a.m('brass', BRASS); a.add(lathe([(.17, .7), (.19, .715), (.195, .74), (.17, .765), (.08, .775), (0, .77)], 18), lt); a.add(lathe([(.15, .68), (.185, .685), (.19, .71), (.0, .71)], 18), wd_)
    for k in range(14): t = k/14*6.283; a.add(sph(.006, at=(cos(t)*.194, sin(t)*.194, .727), seg=5, rings=3), br)
    for k in range(4): t = k*pi/2+pi/4; a.add(lathe(leg_prof(.7, .019), 8, T=Tr(cos(t)*.17, sin(t)*.17, 0) @ M.Shear('XY', 4, (-cos(t)*.09, -sin(t)*.09))), wd_)
    a.add(tube([V((cos(t)*.155, sin(t)*.155, .24)) for t in [k/16*6.283 for k in range(17)]], .009, 6, False, False), br)
@asset('table_round', ao=.9)
def _(a):
    w, wd_, wl = wd(a); rr = random.Random(3); n = 6
    for k in range(n):      # столешница из досок, обрезанных по кругу
        y0, y1 = -.6+1.2*k/n+.002, -.6+1.2*(k+1)/n-.002; f = lambda y: sqrt(max(0, .36-y*y)); ys = [y0+(y1-y0)*i/4 for i in range(5)]; pts = [V((f(y), y, 0)) for y in ys]+[V((-f(y), y, 0)) for y in reversed(ys)]; pts = [p for i, p in enumerate(pts) if i == 0 or (p-pts[i-1]).length > 1e-4]
        bm = bmesh.new(); t = [bm.verts.new(p+V((0, 0, .78))) for p in pts]; b = [bm.verts.new(p*.985+V((0, 0, .738))) for p in pts]; bm.faces.new(t); bm.faces.new(b[::-1]); m = len(pts)
        for i in range(m): bm.faces.new((b[i], b[(i+1) % m], t[(i+1) % m], t[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); a.add(bm, w if k % 2 else wl)
    a.add(lathe([(.07, .1), (.09, .14), (.05, .2), (.075, .34), (.085, .42), (.045, .5), (.06, .56), (.055, .66), (.16, .735)], 14), wd_); a.add(tube([V((cos(t)*.575, sin(t)*.575, .735)) for t in [k/28*6.283 for k in range(29)]], .012, 5, False, False), wd_)
    for k in range(4): t = k*pi/2+.4; d = V((cos(t), sin(t), 0)); a.add(tube([d*.05+V((0, 0, .2)), d*.17+V((0, 0, .15)), d*.3+V((0, 0, .06)), d*.38+V((0, 0, .025)), d*.42+V((0, 0, .03))], [.03, .032, .028, .026, .012], 7), wd_)
    st = a.m('stain', mix(WOOD, '#000000', .35))
    for (x, y) in ((.2, .15), (-.25, -.1), (.05, -.32)): a.add(quadstrip([V((x+cos(t)*.045, y+sin(t)*.045, .7806)) for t in [k/14*6.283 for k in range(15)]], [V((x+cos(t)*.04, y+sin(t)*.04, .7806)) for t in [k/14*6.283 for k in range(15)]]), st)      # следы кружек
@asset('desk', ao=.9)
def _(a):
    """письменный стол 2.0 × 1.0, верх .81: сукно, тумбы с ящиками; сидят со стороны −Y"""
    w, wd_, wl = wd(a, '#5a3f2a'); br = a.m('brass', BRASS); ft = a.m('cloth', '#2c3c30'); a.add(rbox(2.04, 1.02, .045, (0, 0, .787), .014), w); a.add(rbox(1.96, .94, .03, (0, 0, .75), .01), wd_); a.add(slab(1.5, .62, .004, (0, -.04, .811), None, ('-z',)), ft)
    for s in (-1, 1):
        a.add(box(.5, .84, .66, (s*.68, 0, .405)), wd_); a.add(rbox(.55, .89, .07, (s*.68, 0, .04), .01), w)
        for k, hh in enumerate((.24, .18, .15)):
            z = (.2, .43, .615)[k]; a.add(rbox(.43, .03, hh, (s*.68, -.43, z), .008), w); a.add(rbox(.35, .02, hh-.07, (s*.68, -.445, z), .006), wl)
            for q in (-.08, .08): a.add(tube([V((s*.68+q-.03, -.455, z)), V((s*.68+q-.02, -.48, z-.012)), V((s*.68+q+.02, -.48, z-.012)), V((s*.68+q+.03, -.455, z))], .005, 5), br) if k < 2 and q > 0 or k == 2 and q < 0 else None
        panel(a, .74, .56, (0, 0, 0), Tr(s*.935, 0, .42) @ Rz(s*pi/2), w, wl)
    a.add(rbox(.84, .03, .11, (0, -.42, .68), .008), w); knob(a, br, (0, -.44, .68)); a.add(box(.86, .03, .5, (0, .38, .5)), wd_)
    for k in range(3): panel(a, .62, .56, ((k-1)*.64, 0, 0), Tr(0, .425, .42) @ Rz(pi), w, wl)
@asset('table_low', ao=.9)
def _(a):
    w, wd_, wl = wd(a)
    for k in range(5): a.add(rbox(1.4, .152, .035, (0, -.32+k*.16, .7325), .008), w if k % 2 else wl)
    for sx in (-1, 1):
        for sy in (-1, 1): a.add(rbox(.07, .07, .71, (sx*.6, sy*.31, .357), .01), wd_)
        a.add(rbox(.04, .56, .09, (sx*.6, 0, .66), .006), wd_)
    for s in (-1, 1): a.add(rbox(1.14, .035, .09, (0, s*.31, .66), .006), wd_)
    a.add(rbox(1.14, .05, .04, (0, 0, .16), .006), wd_)
def bookcase(a, W, H_, D, rows, seed, corn=True):
    w, wd_, wl = wd(a, '#4a3424'); rr = random.Random(seed)
    for s in (-1, 1): a.add(rbox(.045, D, H_, (s*(W/2-.022), 0, H_/2), .008), w)
    n = max(0, round(W/1.15)-1)
    for k in range(n): a.add(rbox(.035, D-.03, H_-.1, (-W/2+W*(k+1)/(n+1), 0, H_/2), .006), w)
    a.add(slab(W, .02, H_, (0, D/2-.01, H_/2)), wd_); a.add(rbox(W+.02, D+.02, .1, (0, 0, .05), .01), w)
    if corn: a.add(rbox(W+.08, D+.05, .05, (0, -.01, H_+.02), .015), w); a.add(rbox(W+.04, D+.02, .06, (0, -.005, H_-.03), .01), wl)
    st = (H_-.2)/rows; bw = W/(n+1)
    for j in range(rows):
        z = .1+j*st; a.add(rbox(W-.06, D-.03, .026, (0, 0, z+.013), .005), w)
        for k in range(n+1):
            x0 = -W/2+bw*k+.04; x1 = x0+bw-.08; r = rr.random()
            if r < .12:      # вещи вместо книг: череп, шкатулка, ваза
                x = (x0+x1)/2; a.add(lathe([(.04, 0), (.075, .06), (.08, .13), (.035, .2), (.045, .24), (.038, .24)], 12, T=Tr(x, 0, z+.026)), a.m('clay', '#7d6a52')); book_row(a, x0, x-.12, -.02, z+.026, rr, st-.06); book_row(a, x+.12, x1, -.02, z+.026, rr, st-.06)
            else: book_row(a, x0, x1 if r < .75 else x0+(x1-x0)*rr.uniform(.5, .85), -.02, z+.026, rr, st-.06)
@asset('bookcase', ao=.8)
def _(a): bookcase(a, 2.3, 2.5, .36, 5, 11)
@asset('bookcase_low', ao=.8)
def _(a): bookcase(a, 2.0, 2.15, .34, 4, 12)
BCOL = lambda a: [a.m('glass_g', '#25523a', .06), a.m('glass_b', '#6a3f18', .08), a.m('glass_c', '#7f9690', .06), a.m('glass_r', '#4a1a16', .05)]
@asset('barshelf', ground=False, ao=.8)
def _(a):
    """стойка с бутылками за баром: 4.6 м, z 1.05…2.5, спина в +Y"""
    w, wd_, wl = wd(a, '#4a3424'); rr = random.Random(21); cs = BCOL(a); mi = a.m('glass', '#3c4a4c', .05); br = a.m('brass', BRASS); a.add(slab(4.6, .03, 1.5, (0, .15, 1.78)), wd_)
    for k in range(4): x = -2.3+4.6*k/3; a.add(rbox(.07, .34, 1.52, (min(2.27, max(-2.27, x)), 0, 1.78), .01), w); a.add(lathe([(.0, 0), (.035, .02), (.045, .05), (.02, .09), (.03, .12), (0, .15)], 8, T=Tr(min(2.27, max(-2.27, x)), 0, 2.6)), wl)
    a.add(slab(1.36, .012, .78, (0, .128, 1.95)), mi); a.add(rbox(4.7, .38, .06, (0, 0, 2.57), .015), w)
    for z in (1.1, 1.55, 2.0):
        a.add(rbox(4.5, .32, .035, (0, 0, z), .006), w); a.add(tube([(-2.25, -.15, z+.07), (2.25, -.15, z+.07)], .005, 5), br); x = -2.15
        while x < 2.15:
            if min(abs(x+2.3-4.6*k/3) for k in range(4)) > .08 and rr.random() > .1: bottle(a, x, rr.uniform(-.06, .07), z+.018, rr, cs, None, rr.uniform(.95, 1.15))
            x += rr.uniform(.115, .19)
@asset('jarshelf', ground=False, ao=.8)
def _(a):
    """полки 2.6 м с банками: мутная жидкость и то, что в ней; спина в +Y, полки на .55 и 1.15 от низа модели (z 1.0, 1.6)"""
    w, wd_, wl = wd(a, '#4a3a2a'); rr = random.Random(22); gl = a.m('glass_j', '#5f7f68', .12); lid = a.m('iron', '#3a3c3a'); sp = a.m('flesh', '#b0a888'); lb = a.m('label', '#b7a67c'); ir = a.m('iron', '#3a3c3a')
    for z in (1.02, 1.62):
        a.add(rbox(2.6, .4, .04, (0, 0, z), .006), w)
        for s in (-1, 0, 1): a.add(tube([(s*1.15, .19, z-.25), (s*1.15, .1, z-.08), (s*1.15, -.16, z-.02)], .012, 5), ir)
        x = -1.15
        while x < 1.15:
            r = rr.uniform(.07, .125); h = rr.uniform(.2, .36); T = Tr(x+r, rr.uniform(-.04, .04), z+.02); k = rr.random()
            for kk in range(rr.randint(2, 5)): q = V((rr.uniform(-.4, .4)*r, -r*.55, h*rr.uniform(.2, .6))); a.add(tube([q, q+V((rr.uniform(-.5, .5)*r, -r*.15, h*.12)), q+V((rr.uniform(-.7, .7)*r, 0, h*.26))], [r*.24, r*.16, r*.03], 6, T=T), sp)
            ta = [-.15+k/9*(pi+.3) for k in range(10)][::-1]; [a.add(quadstrip([V((cos(t)*r0*r, sin(t)*r0*r, z0*h)) for t in ta], [V((cos(t)*r1*r, sin(t)*r1*r, z1*h)) for t in ta], T=T), gl) for r0, z0, r1, z1 in ((1, 0, 1, .78), (1, .78, .8, .93))]; a.add(cyl(r*.98, r*.98, .008, 12, T=T), gl); a.add(slab(.005, .003, h*.6, (-r*.5, -r*.87, h*.42), T), a.m('glint', '#8fb0a0', .25)); a.add(slab(.012, .003, h*.5, (r*.62, -r*.78, h*.4), T), a.m('glint', '#8fb0a0', .25)); a.add(lathe([(r*.86, h*.92), (r*.88, h), (r*.2, h*1.02), (r*.16, h*1.07), (0, h*1.08)], 12, T=T), lid)
            if k < .7: a.add(quadstrip([V((cos(t)*r*1.02, sin(t)*r*1.02, h*.2)) for t in (-2.0, -1.75, -1.5, -1.2)], [V((cos(t)*r*1.02, sin(t)*r*1.02, h*.42)) for t in (-2.0, -1.75, -1.5, -1.2)]), lb, T)
            x += r*2+rr.uniform(.03, .16)
@asset('hearth', ao=1.0)
def _(a):
    """камин паба: кладка из бутового камня, арка топки, дубовая полка, дрова на таганах, зола; спина в +Y"""
    rr = random.Random(31); st = [a.m('stone%s' % (i or ''), c) for i, c in enumerate(('#5d625f', '#4e5350', '#6c6d64', '#575149'))]; bk = a.m('soot', '#0c0908'); w, wd_, wl = wd(a, '#46301f'); ir = a.m('iron', '#1e1f1f'); mo = a.m('mortar', '#3a3d3a')
    a.add(box(2.44, .7, 1.66, (0, .1, .83)), mo) if False else None
    for s in (-1, 1): a.add(box(.46, .7, 1.62, (s*1.0, .08, .81)), mo)
    a.add(box(2.44, .7, .42, (0, .08, 1.45)), mo); a.add(box(1.6, .06, 1.3, (0, .4, .65)), bk); a.add(box(1.74, .56, .93, (0, .16, 2.24)), mo)
    def wallst(x0, x1, z0, z1, y, d, skip=None):
        z = z0
        while z < z1-.05:
            hh = min(rr.uniform(.14, .23), z1-z); x = x0
            while x < x1-.04:
                l = min(rr.uniform(.18, .42), x1-x)
                if not (skip and skip(x+l/2, z+hh/2)): b = rbox(l-.018, d, hh-.016, (x+l/2, y-rr.uniform(0, .03), z+hh/2), .022); jitter(b, .008, int(x*97+z*31)); a.add(b, st[rr.randint(0, 3)])
                x += l
            z += hh
    wallst(-1.26, 1.26, 0, 1.68, -.31, .16, lambda x, z: abs(x) < .78 and z < 1.12+.0*x)
    for s in (-1, 1):
        z = 0
        while z < 1.66: hh = min(.21, 1.68-z); a.add(rbox(.12, .68, hh-.016, (s*1.24, .06, z+hh/2), .02), st[rr.randint(0, 3)]); a.add(rbox(.1, .6, hh-.016, (s*.8, .06, z+hh/2), .018), st[1]) if z < 1.0 else None; z += hh
    for k in range(9):      # клинчатая перемычка
        t = -.62+k*1.24/8; b = rbox(.17, .2, .3, (0, 0, 0), .02); xform(b, Tr(sin(t)*1.28, -.33, .02+cos(t)*1.22-.06) @ Ry(t)); a.add(b, st[k % 4])
    wallst(-.9, .9, 1.86, 2.72, -.12, .14); a.add(rbox(3.0, .92, .13, (0, -.08, 1.765), .03, None, 2), w)
    for s in (-1, 1): a.add(rbox(.16, .34, .2, (s*1.08, -.36, 1.6), .03), wd_)
    for k in range(5): b = rbox(.56, .5, .07, (-1.1+k*.55, -.66, .035), .02); jitter(b, .012, k); a.add(b, st[k % 4])
    ash = a.m('ash', '#6a655e'); em = a.m('ember', '#ff5a16', .9); bm = sph(.52, .2, .07, at=(0, -.02, .04), seg=14, rings=6); displace(bm, .05, 6, 4); a.add(bm, ash)
    for s in (-1, 1): a.add(tube([(s*.42, -.3, .36), (s*.42, -.28, .02), (s*.42, -.1, .16), (s*.42, .25, .14), (s*.42, .25, .02)], .014, 6), ir); a.add(sph(.03, at=(s*.42, -.3, .38), seg=8, rings=6), ir)
    bkm = a.m('bark', '#1c1512'); cw = a.m('wood_ch', '#2a1a12')
    for k, (y, z, rz, l, r) in enumerate(((-.12, .23, .06, 1.05, .075), (.09, .22, -.08, 1.1, .085), (-.02, .36, .22, .9, .065), (.05, .34, -.35, .7, .05))): bm = tube([(-l/2, 0, 0), (-l*.1, .02, .01), (l/2, 0, 0)], [r, r*1.05, r*.9], 9, T=Tr(0, y, z) @ Rz(rz) @ Ry(rr.uniform(-.06, .06))); displace(bm, .02, 7, k); bm.normal_update(); a.add(bm, lambda f: cw if abs(f.normal.x) > .7 else (em if f.normal.z < -.55 else bkm))
    for k in range(16): a.add(ico(rr.uniform(.014, .035), 0, (rr.uniform(-.4, .4), rr.uniform(-.15, .12), .1)), em)
def bedding(a, w, l, h, bl, seed, turn=.5):
    """простыня, одеяло со складками, свисающее по бокам, отогнутый край и подушка"""
    sh = a.m('cloth', '#b7b09c'); b = a.m('blanket', bl); b2 = a.m('blanket2', mix(bl, '#000000', .25)); a.add(soft(w-.06, l-.08, .17, (0, 0, h-.03), seed, .03, None, 5), sh); nx, ny = 14, 12; bm = bmesh.new(); g = []
    for j in range(ny+1):
        t = j/ny; y = -l/2-.03+(l*(1-turn*.55))*t; row = []
        for i in range(nx+1):
            u = i/nx*2-1; x = u*(w/2+.17); over = max(0, abs(x)-w/2+.03); z = h+.13-over*1.75+.03*nz(V((x*2.2, y*1.6, seed)), 1.4, 2)+(.012*sin(x*16+y*3) if over > 0 else .01*sin(y*9+x*4)); xx = x if not over else (1 if x > 0 else -1)*(w/2-.03+over*.32+.014*sin(y*13))
            row.append(bm.verts.new((xx, y+(.02*sin(x*5) if t > .95 else 0), z)))
        g.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]))
    a.add(bm, b); y1 = -l/2-.03+l*(1-turn*.55); a.add(soft(w+.04, .26, .05, (0, y1-.08, h+.14), seed+3, .1, None, 3), b2)
@asset('bed', ao=1.0)
def _(a):
    w, wd_, wl = wd(a, '#5a4029'); W, L = 1.86, 3.2
    for sx in (-1, 1):
        a.add(lathe([(.05, 0), (.062, .06), (.045, .14), (.055, .3), (.06, .55), (.04, .66), (.055, .8), (.035, 1.08), (.055, 1.14), (.06, 1.2), (.03, 1.27), (0, 1.29)], 12, T=Tr(sx*W/2, L/2, 0)), wd_); a.add(lathe([(.05, 0), (.062, .06), (.045, .14), (.055, .3), (.06, .5), (.04, .58), (.055, .68), (.03, .74), (0, .77)], 12, T=Tr(sx*W/2, -L/2, 0)), wd_)
        a.add(rbox(.05, L-.08, .2, (sx*W/2, 0, .32), .012), w)
    for k in range(3): panel(a, .56, .52, ((k-1)*.58, 0, 0), Tr(0, L/2, .72), w, wl)
    a.add(rbox(W-.06, .05, .1, (0, L/2, 1.02), .015), wd_); a.add(rbox(W-.06, .05, .28, (0, -L/2, .4), .015), w); a.add(rbox(W-.06, .06, .05, (0, -L/2, .55), .015), wd_)
    bedding(a, W-.08, L-.14, .44, '#4e5a58', 4, .52); pl = a.m('cloth', '#b7b09c')
    for s in (-1, 1): a.add(soft(.74, .46, .19, (s*.42, L/2-.36, .62), 7+s, .62, Tr(0, 0, 0), 5, .03), pl)
@asset('cot', ao=1.0)
def _(a):
    """железная койка 1.4 × 2.4: прутья, провисшая сетка, серое одеяло"""
    ir = a.m('iron', '#2c2e2e')
    for s in (-1, 1):
        h = .95 if s > 0 else .7; p = [V((-.6, s*1.12, 0)), V((-.6, s*1.12, h-.15)), V((-.5, s*1.12, h-.02)), V((0, s*1.12, h+.02)), V((.5, s*1.12, h-.02)), V((.6, s*1.12, h-.15)), V((.6, s*1.12, 0))]; a.add(tube(p, .018, 7), ir); a.add(tube([(-.6, s*1.12, .36), (.6, s*1.12, .36)], .012, 6), ir)
        for k in range(5): a.add(tube([(-.4+k*.2, s*1.12, .36), (-.4+k*.2, s*1.12, h-.02-abs(k-2)*.012)], .008, 5), ir)
        a.add(tube([(s*.6, -1.12, .36), (s*.6, 1.12, .36)], .016, 6), ir)
    bedding(a, 1.16, 2.2, .42, '#5c5d57', 14, .5); a.add(soft(.62, .4, .14, (0, .86, .57), 9, .6, None, 4, .03), a.m('cloth', '#b7b09c'))
@asset('nightstand', ao=.9)
def _(a):
    w, wd_, wl = wd(a, '#5a4029'); br = a.m('brass', BRASS); a.add(rbox(.54, .5, .035, (0, 0, .6), .012), w); a.add(box(.46, .42, .4, (0, 0, .385)), wd_)
    for sx in (-1, 1):
        for sy in (-1, 1): a.add(lathe([(.014, 0), (.022, .05), (.016, .12), (.024, .19)], 7, T=Tr(sx*.2, sy*.18, 0)), wd_)
    for z, h in ((.5, .13), (.31, .2)): a.add(rbox(.42, .025, h, (0, -.215, z), .008), w); a.add(rbox(.34, .015, h-.06, (0, -.228, z), .005), wl); knob(a, br, (0, -.235, z), .015)
@asset('wardrobe', ao=.9)
def _(a):
    w, wd_, wl = wd(a, '#4c3422'); br = a.m('brass', BRASS); a.add(box(1.3, .52, 1.98, (0, .02, 1.1)), wd_); a.add(rbox(1.4, .6, .1, (0, 0, .12), .015), w); a.add(rbox(1.42, .62, .05, (0, 0, 2.12), .012), w); a.add(rbox(1.48, .66, .05, (0, 0, 2.17), .018), wl)
    a.add(poly_extrude([(-.6, 0), (.6, 0), (.42, .07), (.16, .1), (0, .17), (-.16, .1), (-.42, .07)], .04, Tr(0, -.28, 2.19)), w)
    for sx in (-1, 1):
        for sy in (-1, 1): a.add(lathe([(.03, 0), (.045, .03), (.03, .07)], 8, T=Tr(sx*.6, sy*.22, 0)), wd_)
        T = Tr(sx*.325, -.255, 1.12); panel(a, .62, 1.02, (0, 0, .4), T, w, wl, .085, .035); panel(a, .62, .74, (0, 0, -.53), T, w, wl, .085, .035); a.add(tube([V((sx*.045, -.28, 1.2)), V((sx*.045, -.31, 1.17)), V((sx*.045, -.31, 1.05)), V((sx*.045, -.28, 1.02))], .006, 6), br); panel(a, .46, 1.7, (0, 0, 0), Tr(sx*.655, .02, 1.1) @ Rz(sx*pi/2), w, wl, .08, .02)
@asset('armchair', ao=1.0)
def _(a):
    """вольтеровское кресло: уши, валики подлокотников, пуговицы на спинке, продавленная подушка"""
    c = a.m('cloth', '#3d4a3a'); c2 = a.m('cloth2', '#33402f'); w, wd_, wl = wd(a); bt = a.m('brass', BRASS); a.add(soft(.66, .62, .2, (0, -.03, .3), 1, .1, None, 3), c2); a.add(soft(.56, .56, .15, (0, -.08, .45), 2, .55, None, 4, .035), c)
    B = Tr(0, .27, .42) @ Rx(-.17); bm = box(.62, .16, .78, (0, 0, .39)); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=4, use_grid_fill=True)
    for v in bm.verts:
        t = v.co.z/.78; v.co.x *= 1-.1*t**3; v.co.z += .07*(1-(v.co.x/.31)**2)*max(0, t-.6)*2
        if v.co.y < 0: v.co.y -= .035*(1-(v.co.x/.31)**2)*sin(pi*min(1, t+.1))
    a.add(bm, c, B)
    for i in range(3):
        for j in range(3): a.add(sph(.012, .008, .012, at=(-.16+i*.16+(.08 if j % 2 else 0)*(1 if i < 2 else 0), -.113, .3+j*.16), seg=7, rings=5, T=B), bt)
    for s in (-1, 1):
        a.add(tube([V((s*.36, -.34, .52)), V((s*.365, -.1, .56)), V((s*.355, .2, .6))], [.075, .072, .06], 10), c); a.add(soft(.1, .6, .34, (s*.355, -.05, .4), 3, .06, None, 2), c2); a.add(sph(.075, .02, .075, at=(s*.36, -.345, .52), seg=12, rings=6), c2)
        bm = loft([[V((s*.3, .3, z)), V((s*(.36+.02*k), .1-.05*k, z)), V((s*(.39+.02*k), .12-.05*k, z)), V((s*.34, .34, z))] for k, z in ((0, .62), (1, .8), (1, 1.0), (0, 1.16))]); a.add(bm, c)
        for sy in (-1, 1): a.add(lathe([(.016, 0), (.028, .05), (.02, .1), (.034, .2)], 8, T=Tr(s*.29, sy*.27, 0)), wd_)
@asset('counter', ao=.9)
def _(a):
    """стойка 5.2 × 1.0: филёнчатый фасад с полуколоннами, латунная подножка, вощёная столешница; к посетителю −Y"""
    w, wd_, wl = wd(a, '#4f3825'); br = a.m('brass', BRASS); a.add(box(5.0, .8, .98, (0, .03, .53)), wd_); a.add(rbox(5.24, 1.08, .07, (0, 0, 1.095), .025, None, 2), w); a.add(rbox(5.12, .95, .05, (0, 0, 1.035), .015), wl); a.add(rbox(5.06, .88, .14, (0, 0, .07), .015), w)
    for k in range(6): panel(a, .72, .74, (-2.08+k*.832, 0, 0), Tr(0, -.385, .57), w, wl, .075, .035)
    for k in range(7): a.add(lathe([(.03, .15), (.042, .19), (.03, .23), (.038, .5), (.034, .85), (.045, .9), (.03, .95), (.045, 1.0)], 10, T=Tr(-2.5+k*.833, -.4, 0)), wd_)
    a.add(tube([(-2.5, -.58, .2), (2.5, -.58, .2)], .022, 9), br)
    for k in range(5): a.add(tube([(-2.4+k*1.2, -.41, .24), (-2.4+k*1.2, -.52, .24), (-2.4+k*1.2, -.58, .2)], .013, 6), br)
    for s in (-1, 1): panel(a, .7, .74, (0, 0, 0), Tr(s*2.505, .03, .57) @ Rz(s*pi/2), w, wl, .075, .03)
@asset('keyboard', ao=.8)
def _(a):
    """ключная доска над комодом с ячейками для почты"""
    w, wd_, wl = wd(a, '#4f3825'); br = a.m('brass', BRASS); pp = a.m('paper', '#c3b896'); ink = a.m('ink', '#2a2016'); rr = random.Random(41); tg = a.m('tag', '#7a2f24'); a.add(box(1.5, .5, .84, (0, .05, .46)), wd_); a.add(rbox(1.6, .6, .05, (0, .02, .9), .015), w); a.add(rbox(1.56, .56, .08, (0, .03, .04), .012), w)
    for sx in (-1, 1):
        for z in (.68, .36): a.add(rbox(.68, .03, .27, (sx*.36, -.21, z), .01), w); a.add(rbox(.58, .02, .17, (sx*.36, -.225, z), .006), wl); [knob(a, br, (sx*.36+q, -.235, z), .015) for q in (-.17, .17)]
    a.add(rbox(1.5, .05, 1.35, (0, .24, 1.62), .01), w); a.add(rbox(1.62, .16, .08, (0, .2, 2.32), .02), wd_)
    for i in range(6):
        for j in range(3):
            x, z = -.6+i*.24, 1.12+j*.4; a.add(rbox(.21, .1, .018, (x, .17, z), .004), wd_); a.add(rbox(.018, .1, .24, (x-.11, .17, z+.11), .004), wd_)
            if rr.random() < .45: a.add(slab(.12, .012, .15, (x, .17, z+.09), Tr(0, 0, 0)), pp)
            a.add(sph(.009, .02, .009, at=(x, .2, z+.31), seg=6, rings=4), br); 
            if rr.random() < .72:
                a.add(tube([V((x+.016*cos(t), .185, z+.285+.016*sin(t))) for t in [k/8*6.283 for k in range(9)]], .003, 4), br); a.add(box(.007, .005, .06, (x, .185, z+.24)), br); a.add(box(.02, .005, .012, (x+.008, .185, z+.215)), br); a.add(rbox(.032, .008, .05, (x-.012, .178, z+.225), .004, None), tg)
    a.add(rbox(1.5, .1, .018, (0, .17, 2.28), .004), wd_)
@asset('table_lamp', ao=.4)
def _(a):
    br = a.m('brass', BRASS); sh = a.m('lampshade', '#f0c680', .92); s2 = a.m('fd_gold', '#a8873c'); a.add(lathe([(.075, 0), (.08, .012), (.05, .025), (.02, .045), (.016, .07), (.034, .1), (.04, .13), (.02, .165), (.011, .19), (.011, .27)], 14), br)
    n = 20; bm = lathe([(.15, .25), (.142, .29), (.108, .39), (.082, .43)], n, lambda t, z: 1+.025*(1 if int(t/6.2832*n+.5) % 2 else -1), cap0=False, cap1=False); a.add(bm, sh); a.add(tube([V((cos(t)*.151, sin(t)*.151, .25)) for t in [k/20*6.283 for k in range(21)]], .005, 5, False, False), s2)
    for k in range(24): t = k/24*6.283; a.add(box(.005, .005, .022, (cos(t)*.151, sin(t)*.151, .237)), s2)
def candle1(a, x, y, z, h, r, seed, lit=True, T=None):
    T = (T or M.Identity(4)) @ Tr(x, y, z); wx = a.m('wax', '#cfc3a0', .22 if lit else 0); rr = random.Random(seed); ph = rr.uniform(0, 6); a.add(lathe([(r*1.25, 0), (r*1.05, h*.06), (r, h*.3), (r*.98, h*.9), (r*.8, h), (r*.35, h*.955)], 11, lambda t, q: 1+.12*sin(t*3+ph)*max(0, 1-abs(q/h-.75)*2), T=T), wx)
    for k in range(4): t = rr.uniform(0, 6.28); l = h*rr.uniform(.2, .7); a.add(tube([V((cos(t)*r*.95, sin(t)*r*.95, h*.97)), V((cos(t)*r*1.08, sin(t)*r*1.08, h-l*.5)), V((cos(t)*r*1.08, sin(t)*r*1.08, h-l))], [r*.12, r*.16, r*.22], 5, T=T), wx)
    a.add(tube([(0, 0, h*.95), (.002, 0, h+.016)], .0022, 4, T=T), a.m('soot', '#120d0a'))
    if lit: a.add(lathe([(.001, 0), (.0085, .012), (.0095, .02), (.005, .042), (0, .062)], 8, T=T @ Tr(.002, 0, h+.006)), a.m('flamec', '#ffcf6a', 1.0))
@asset('candle', ao=.4)
def _(a):
    ir = a.m('brass', '#6e5a30'); a.add(lathe([(.062, 0), (.068, .008), (.06, .012), (.03, .012), (.024, .03), (.03, .04), (.026, .042)], 14), ir); a.add(tube([(.06, 0, .01), (.09, 0, .02), (.092, 0, .042), (.062, 0, .04)], .005, 5), ir); candle1(a, 0, 0, .03, .13, .021, 4)
@asset('candles', ao=.5)
def _(a):
    """оплывшие свечи прямо на камне"""
    rr = random.Random(8)
    for k in range(7): t = k*2.4; q = .05+.045*k**.62; candle1(a, cos(t)*q, sin(t)*q, 0, rr.uniform(.05, .2), rr.uniform(.018, .03), 20+k, k not in (2, 5))
    bm = sph(.2, .17, .014, seg=16, rings=5); displace(bm, .03, 9, 3); a.add(bm, a.m('wax', '#cfc3a0', .22))
@asset('candelabra', ao=.5)
def _(a):
    """напольный канделябр 1.45 м на пять свечей"""
    br = a.m('brass', '#8a6f36'); a.add(lathe([(.16, 0), (.17, .02), (.1, .05), (.035, .1), (.03, .2), (.05, .25), (.022, .3), (.02, .7), (.045, .76), (.02, .82), (.018, 1.1), (.04, 1.16), (.015, 1.22), (.015, 1.36)], 12), br)
    for k in range(4): t = k*pi/2; d = V((cos(t), sin(t), 0)); a.add(tube([V((0, 0, 1.12)), d*.12+V((0, 0, 1.08)), d*.22+V((0, 0, 1.16)), d*.23+V((0, 0, 1.28))], .011, 6), br); a.add(lathe([(.015, 0), (.04, .02), (.044, .03), (.0, .03)], 10, T=Tr(*(d*.23+V((0, 0, 1.27))))), br); candle1(a, d.x*.23, d.y*.23, 1.3, .13, .016, 40+k)
    a.add(lathe([(.015, 0), (.045, .02), (.05, .03), (.0, .03)], 10, T=Tr(0, 0, 1.35)), br); candle1(a, 0, 0, 1.38, .16, .018, 50)
def carpet(a, w, l, cols, seed, fringe=True, medal=True):
    """ковёр: каймы, медальон, волна по полю и бахрома"""
    ms = [a.m('rug%s' % (i or ''), c) for i, c in enumerate(cols)]; nx, ny = max(6, int(w/.12)), max(8, int(l/.12)); bm = bmesh.new(); g = [[bm.verts.new((-w/2+w*i/nx, -l/2+l*j/ny, .012+.006*nz(V((i*.35, j*.35, seed)), 1, 1)+(.012*max(0, nz(V((i*.2, j*.12, seed+4)), 1.7, 2)-.25)*3))) for i in range(nx+1)] for j in range(ny+1)]
    fc = {}
    for j in range(ny):
        for i in range(nx): fc[bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]))] = (i, j)
    bm.faces.index_update(); idx = {f.index: v for f, v in fc.items()}
    def mf(f):
        c = f.calc_center_median(); e = min(w/2-abs(c.x), l/2-abs(c.y)); 
        if e < .1: return ms[2]
        if e < .22: return ms[1] if (int((c.x+c.y+20)/.12)) % 3 else ms[3]
        if e < .28: return ms[2]
        if medal:
            r = abs(c.x)/(w*.27)+abs(c.y)/(l*.3)
            if r < .28: return ms[1]
            if r < .42: return ms[3]
            if .78 < r < .92: return ms[1]
            if (int((c.x+30)/.36)+int((c.y+30)/.36)) % 4 == 0 and r > 1.15: return ms[3]
        return ms[0]
    a.add(bm, mf)
    if fringe:
        fr = a.m('rope', '#a59772'); rr = random.Random(seed)
        for s in (-1, 1):
            x = -w/2+.01
            while x < w/2: a.add(slab(.014, .07, .006, (0, 0, 0), Tr(x, s*(l/2+.03), .008) @ Rz(rr.uniform(-.25, .25)), ('-z',)), fr); x += .034
@asset('rug', ao=.4)
def _(a): carpet(a, 2.6, 1.8, ['#5a2622', '#8f7440', '#33201e', '#2f3e46'], 5)
@asset('runner', ao=.4)
def _(a): carpet(a, 1.6, 6.4, ['#5a2022', '#8a6c38', '#3a1718', '#6e3a2c'], 6, False, False)
@asset('clock_tall', ao=.8)
def _(a):
    """напольные часы: маятник за стеклом, стрелки на без четверти три"""
    w, wd_, wl = wd(a, '#4a2f1d'); br = a.m('brass', BRASS); fc_ = a.m('paper', '#cdbf98'); ink = a.m('ink', '#1c1610'); gl = a.m('unlit', '#141a1b'); a.add(box(.5, .3, .5, (0, 0, .33)), wd_); a.add(rbox(.58, .36, .1, (0, 0, .05), .015), w); panel(a, .42, .4, (0, 0, .34), Tr(0, -.155, 0), w, wl); a.add(rbox(.54, .33, .05, (0, 0, .6), .015), w)
    a.add(box(.36, .24, .95, (0, .02, 1.08)), wd_); a.add(slab(.24, .02, .8, (0, -.1, 1.08), None, ('+y',)), gl); a.add(cyl(.004, .004, .62, 4, at=(.03, -.112, .82)), br); a.add(cyl(.06, .06, .012, 14, T=Tr(.03, -.112, .82) @ Rx(pi/2)), br)
    for s in (-1, 1): a.add(rbox(.05, .03, .9, (s*.145, -.105, 1.08), .008), w); a.add(rbox(.24, .03, .05, (0, -.105, 1.08+s*.425), .008), w); a.add(lathe([(.02, 0), (.028, .03), (.018, .07), (.02, .44), (.03, .48)], 8, T=Tr(s*.23, -.15, 1.62)), wl); a.add(cyl(.018, .018, .2, 8, at=(s*.07, -.11, 1.18)), br)
    a.add(rbox(.54, .33, .05, (0, 0, 1.59), .015), w); a.add(box(.46, .28, .5, (0, 0, 1.86)), wd_); a.add(cyl(.185, .185, .02, 26, T=Tr(0, -.14, 1.86) @ Rx(pi/2)), br); a.add(cyl(.17, .17, .02, 26, T=Tr(0, -.146, 1.86) @ Rx(pi/2)), fc_)
    for k in range(12): a.add(box(.007, .004, .03, T=Tr(0, -.168, 1.86) @ Ry(k*pi/6) @ Tr(0, 0, .145)), ink)
    a.add(box(.01, .004, .09, T=Tr(0, -.17, 1.86) @ Ry(1.45) @ Tr(0, 0, .045)), ink); a.add(box(.006, .004, .135, T=Tr(0, -.173, 1.86) @ Ry(-pi/2) @ Tr(0, 0, .067)), ink); a.add(rbox(.58, .36, .05, (0, 0, 2.14), .015), w)
    for s in (-1, 1): a.add(tube([V((s*.27, -.15, 2.17)), V((s*.2, -.15, 2.29)), V((s*.08, -.15, 2.3)), V((s*.06, -.15, 2.24))], [.02, .024, .022, .03], 8), w)
    a.add(lathe([(.02, 0), (.035, .04), (.015, .09), (.03, .13), (0, .19)], 10, T=Tr(0, -.12, 2.17)), br)
def frame(a, w, h, bw=.055, col='#5c4020', gold=True):
    f = a.m('fd_gold' if gold else 'wood', '#8a6c34' if gold else col); f2 = a.m('woodd', '#2e2015')
    for s in (-1, 1): a.add(rbox(bw, .05, h+bw*2, (s*(w/2+bw/2), -.025, 0), .014, None, 2), f); a.add(rbox(w, .05, bw, (0, -.025, s*(h/2+bw/2)), .014, None, 2), f); a.add(slab(.012, .035, h, (s*(w/2-.006), -.02, 0)), f2); a.add(slab(w, .035, .012, (0, -.02, s*(h/2-.006))), f2)
def paint(a, pts, m, y=-.012): a.add(tri_fan([V((x, y, z)) for (x, z) in pts]), m)
@asset('pic_ship', ground=False, ao=.4)
def _(a):
    W, H_ = .9, .62; frame(a, W, H_); sk = [a.m('oil%d' % i, c) for i, c in enumerate(('#3a4a4c', '#56625c', '#77745e', '#23353a', '#1a272b', '#0f1719', '#8d8568'))]; hw, hh = W/2, H_/2
    for k, (z0, z1) in enumerate(((.12, .31), (.02, .12), (-.06, .02), (-.18, -.06), (-.31, -.18))): paint(a, [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)], sk[k], -.01)
    paint(a, [(-.16, -.05), (-.12, -.11), (.13, -.12), (.19, -.03), (.05, -.05)], sk[5], -.013)
    for x, h in ((-.06, .2), (.07, .24)): paint(a, [(x, -.05), (x+.006, -.05), (x+.006, h), (x, h)], sk[5], -.013); paint(a, [(x-.07, .0), (x-.008, .01), (x-.008, h-.02), (x-.05, h-.07)], sk[6], -.0135); paint(a, [(x+.012, .02), (x+.07, .0), (x+.05, h-.09), (x+.012, h-.03)], sk[2], -.0135)
    for k in range(9): x = -.42+k*.1; paint(a, [(x, -.13-.02*(k % 3)), (x+.05, -.105-.02*(k % 3)), (x+.1, -.13-.02*(k % 3)), (x+.05, -.12-.02*(k % 3))], sk[1], -.0137)
@asset('pic_man', ground=False, ao=.4)
def _(a):
    """портрет в чёрном сюртуке, лицо почти стёрто сажей"""
    W, H_ = .5, .66; frame(a, W, H_, .065); bg = a.m('oil3', '#231f18'); b2 = a.m('oil2', '#3a3122'); ct = a.m('oil5', '#0f0f10'); sk = a.m('oil7', '#7a6348'); sd = a.m('oil8', '#5a4632'); wh = a.m('oil9', '#8f8a78'); hr = a.m('oil10', '#1a1410'); paint(a, [(-.25, -.33), (.25, -.33), (.25, .33), (-.25, .33)], bg, -.01); paint(a, [(.2*cos(t), .06+.24*sin(t)) for t in [k/14*6.283 for k in range(14)]], b2, -.0105)
    paint(a, [(-.22, -.33), (.22, -.33), (.19, -.14), (.07, -.06), (-.07, -.06), (-.19, -.14)], ct, -.012); paint(a, [(-.035, -.07), (.035, -.07), (.0, -.2)], wh, -.0125); paint(a, [(.075*cos(t), .055+.1*sin(t)) for t in [k/16*6.283 for k in range(16)]], sk, -.013); paint(a, [(.0, .155), (.075*cos(1), .055+.1*sin(1)), (.075, .055), (.07*cos(-.8), .055+.1*sin(-.8)), (.01, -.045), (.015, .05)], sd, -.0135)
    a.add(quadstrip([V((.07*cos(t), -.0145, .06+.085*sin(t)-.012*(1-abs(cos(t))))) for t in [k/10*pi for k in range(11)]], [V((.087*cos(t), -.0145, .055+.125*sin(t))) for t in [k/10*pi for k in range(11)]]), hr)
    for s in (-1, 1): paint(a, [(s*.03-.014, .065), (s*.03, .058), (s*.03+.014, .065), (s*.03, .074)], hr, -.0145)
    paint(a, [(-.025, -.0), (.025, -.0), (.0, -.008)], hr, -.0145)
@asset('pic_coast', ground=False, ao=.4)
def _(a):
    W, H_ = .7, .46; frame(a, W, H_, .045, '#3a2a1c', False); ms = [a.m('oil%d' % i, c) for i, c in ((0, '#3a4a4c'), (1, '#56625c'), (4, '#1a272b'), (3, '#23353a'), (6, '#8d8568'), (5, '#0f1719'))]
    paint(a, [(-.35, .0), (.35, .0), (.35, .23), (-.35, .23)], ms[1], -.01); paint(a, [(-.35, -.23), (.35, -.23), (.35, .0), (-.35, .0)], ms[3], -.01); paint(a, [(-.35, -.03), (-.1, -.02), (.02, .03), (-.05, .09), (-.18, .12), (-.35, .1)], ms[2], -.012); paint(a, [(-.17, .115), (-.13, .115), (-.137, .195), (-.163, .195)], ms[4], -.013); paint(a, [(.35, -.23), (.1, -.23), (.16, -.12), (.35, -.08)], ms[5], -.012); paint(a, [(-.02, .02), (.02, .0), (.35, -.03), (.35, -.045), (.0, -.02)], ms[4], -.0125)
@asset('mirror', ground=False, ao=.4)
def _(a):
    W, H_ = .55, .8; frame(a, W, H_, .07); a.add(slab(W, .01, H_, (0, -.008, 0), None, ('+y',)), a.m('glass', '#2c3a3c', .04)); a.add(poly_extrude([(-.2, 0), (.2, 0), (.1, .09), (0, .13), (-.1, .09)], .04, Tr(0, -.025, H_/2+.06)), a.m('fd_gold', '#8a6c34'))
@asset('coatrack', ao=.6)
def _(a):
    w, wd_, wl = wd(a); c = a.m('coat', '#2a3436'); c2 = a.m('coat2', '#4a3a2a'); a.add(lathe([(.03, .1), (.04, .16), (.022, .24), (.024, .9), (.034, 1.0), (.02, 1.1), (.022, 1.7), (.035, 1.76), (0, 1.84)], 10), w)
    for k in range(4): t = k*pi/2+.4; d = V((cos(t), sin(t), 0)); a.add(tube([d*.02+V((0, 0, .16)), d*.14+V((0, 0, .12)), d*.27+V((0, 0, .015))], [.022, .02, .016], 7), wd_); a.add(tube([d*.02+V((0, 0, 1.58)), d*.1+V((0, 0, 1.55)), d*.17+V((0, 0, 1.64))], [.012, .012, .008], 6), wd_)
    for (t, m, l) in ((.4, c, .95), (.4+pi, c2, .7)):      # пальто складками висит на крюке
        d = V((cos(t), sin(t), 0)); s = V((-d.y, d.x, 0)); R_ = []
        for (z, wx, dp) in ((1.62, .03, .03), (1.55, .13, .05), (1.4, .21, .075), (1.1, .2, .08), (1.62-l, .23, .1)): R_.append([d*(.15+dp*cos(q)*(1+.25*sin(q*5)))+s*(wx*sin(q)*(1+.12*cos(q*7)))+V((0, 0, z)) for q in [k/20*6.283 for k in range(20)]])
        a.add(loft(R_), m)
@asset('stove', ao=.9)
def _(a):
    """чугунная буржуйка с трубой в потолок"""
    ir = a.m('iron', '#222425'); i2 = a.m('iron2', '#343738'); em = a.m('ember', '#ff5a16', .9); a.add(lathe([(.2, .16), (.27, .2), (.24, .26), (.29, .42), (.3, .52), (.25, .68), (.22, .74), (.29, .78), (.29, .81), (.0, .82)], 18), ir)
    for k in range(3): t = k*2.09+.5; a.add(tube([V((cos(t)*.2, sin(t)*.2, .2)), V((cos(t)*.29, sin(t)*.29, .14)), V((cos(t)*.27, sin(t)*.27, 0))], [.025, .022, .016], 7), ir)
    a.add(rbox(.24, .05, .2, (0, -.28, .47), .012), i2); [a.add(box(.026, .02, .12, (-.07+k*.047, -.308, .47)), em) for k in range(4)]; a.add(rbox(.2, .16, .025, (0, -.3, .24), .006), i2); a.add(tube([(.09, -.31, .44), (.11, -.35, .47), (.09, -.31, .5)], .007, 5), i2)
    a.add(tube([(0, .1, .8), (0, .1, 1.7), (0, .12, 1.85), (0, .12, 3.0)], .075, 12), ir); [a.add(lathe([(.076, 0), (.086, .01), (.086, .03), (.076, .04)], 12, T=Tr(0, .1, z), cap0=False, cap1=False), i2) for z in (1.1, 1.6)]
    a.add(lathe([(.08, 0), (.11, .02), (.115, .1), (.07, .16), (.05, .17), (0, .19)], 12, T=Tr(.04, -.1, .82)), a.m('iron3', '#4a3a30')); a.add(tube([V((.15, -.1, .93)), V((.2, -.1, .98)), V((.22, -.1, 1.0))], [.016, .012, .01], 6), a.m('iron3', '#4a3a30'))
@asset('sacks', ao=1.0)
def _(a):
    c = [a.m('cloth%s' % (i or ''), x) for i, x in enumerate(('#75654a', '#67593f', '#7e6f55'))]; rp = a.m('rope', '#8f7c56'); rr = random.Random(61)
    for i, (x, y, z, rx) in enumerate(((-.36, .12, 0, 0), (.3, .2, 0, .05), (.02, -.24, 0, -.08), (-.02, .16, .42, 1.2))):
        T = Tr(x, y, z) @ Rx(rx) @ Rz(i*1.9); bm = lathe([(.2, 0), (.29, .05), (.32, .2), (.29, .38), (.2, .5), (.07, .56), (.06, .59), (.12, .67), (.03, .64)], 16, lambda t, q: 1+.07*sin(t*5+i)*(q > .4)+.05*sin(t*2+i), T=None); displace(bm, .05, 4, 60+i); a.add(bm, c[i % 3], T); a.add(tube([V((cos(t)*.072, sin(t)*.072, .575)) for t in [k/10*6.283 for k in range(11)]], .012, 5, False, False, T), rp)
@asset('bucket', ao=.8)
def _(a):
    ir = a.m('iron', '#4a4e50'); a.add(lathe([(.13, 0), (.135, .01), (.175, .3), (.185, .305), (.18, .315), (.165, .3), (.125, .03), (0, .03)], 18), ir); a.add(tube([V((.18*cos(t), .02, .3+.17*sin(t))) for t in [k/10*pi for k in range(11)]], .006, 5, T=Rx(0)), ir); a.add(lathe([(0, .2), (.15, .2)], 18, cap0=False, cap1=False), a.m('water_d', '#0c1416'))
@asset('broom', ao=.5)
def _(a):
    w, wd_, wl = wd(a); st = a.m('rope', '#8a7444'); rr = random.Random(5); a.add(cyl(.013, .012, 1.25, 7, at=(0, 0, .32)), wl)
    for k in range(38): t = rr.uniform(0, 6.28); r = rr.uniform(0, 1); a.add(tube([(cos(t)*r*.03, sin(t)*r*.02, .36), (cos(t)*r*.07, sin(t)*r*.035, .2), (cos(t)*r*.12+rr.uniform(-.01, .01), sin(t)*r*.05, rr.uniform(0, .04))], [.007, .006, .002], 3), st)
    for z in (.27, .31): a.add(lathe([(.05, z), (.055, z+.012), (.047, z+.022)], 10, cap0=False, cap1=False, T=Sc(1, .6, 1)), a.m('rope2', '#5a2a22'))
@asset('mug', ao=.6)
def _(a):
    c = a.m('clay', '#8a7350'); ir = a.m('iron', IRON); a.add(lathe([(.045, 0), (.05, .01), (.047, .06), (.05, .145), (.044, .147), (.041, .13), (0, .128)], 14), lambda f: a.m('foam', '#c9b78a') if f.normal.z > .9 and f.calc_center_median().z > .1 else c); a.add(tube([(.047, 0, .12), (.085, 0, .115), (.09, 0, .06), (.05, 0, .035)], .008, 6), c); [a.add(lathe([(.05, z), (.0535, z+.003), (.0535, z+.011), (.05, z+.014)], 14, cap0=False, cap1=False), ir) for z in (.025, .105)]
@asset('plates', ao=.6)
def _(a):
    c = a.m('china', '#a8a394'); f = a.m('leather', '#6a4a30'); br = a.m('bread', '#7a5530')
    for k in range(2): a.add(lathe([(.05, 0), (.07, .004), (.115, .018), (.12, .022), (.07, .012), (0, .01)], 18, T=Tr(.004*k, .003*k, .009*k)), c)
    bm = sph(.07, .045, .035, at=(.0, 0, .045), seg=12, rings=7); displace(bm, .012, 14, 3); a.add(bm, br); a.add(rbox(.012, .13, .003, (.16, 0, .004), .001), a.m('iron', '#7a7e80')); a.add(rbox(.016, .07, .01, (.16, -.09, .006), .003), f)
@asset('papers', ao=.3)
def _(a):
    """бумаги на столе: россыпь исписанных листов, конверт, папка с тесьмой"""
    pp = a.m('paper', '#c2b793'); p2 = a.m('paper2', '#a99d78'); ink = a.m('ink', '#2a2018'); rr = random.Random(71); fl = a.m('leather', '#5a3d28'); a.add(rbox(.27, .37, .012, (.36, .02, .006), .003, Rz(0)), fl); a.add(tube([(.36, -.17, .013), (.36, .2, .013)], .003, 4), a.m('rope', '#8f7c56'))
    for k, (x, y, r) in enumerate(((-.38, .04, .2), (-.3, -.05, -.25), (-.02, .06, .08), (.06, -.05, -.12), (-.06, -.02, .45), (-.42, -.1, .9))): sheet(a, pp if k % 3 else p2, x, y, .002+k*.0022, .21, .3, r, rr); lines(a, ink, x, y, .002+k*.0022, .21, .3, r, rr, 9)
    a.add(slab(.2, .11, .003, (.2, .19, .003), Rz(.0), ('-z',)), p2)
@asset('inkset', ao=.4)
def _(a):
    gl = a.m('glass', '#1a2630'); br = a.m('brass', BRASS); w, wd_, wl = wd(a); a.add(rbox(.22, .12, .018, (0, 0, .009), .006), w); a.add(lathe([(.022, .018), (.026, .024), (.024, .05), (.012, .056), (.013, .066), (.008, .066), (.007, .05)], 10, T=Tr(-.055, 0, 0)), gl); a.add(lathe([(.02, .018), (.024, .03), (.012, .05), (.018, .056), (0, .058)], 10, T=Tr(.055, 0, 0)), br); f = a.m('feather', '#b0aa98'); p = [V((-.055, 0, .05)), V((-.03, .02, .14)), V((.01, .04, .24)), V((.06, .05, .31))]; a.add(tube(p, .0018, 4), f)
    for s in (-1, 1): a.add(dbl(quadstrip([p[1], p[1].lerp(p[2], .5), p[2], p[3]], [p[1]+V((s*.004, 0, .01)), p[1].lerp(p[2], .5)+V((s*.022, 0, -s*.012+.01)), p[2]+V((s*.024, 0, -s*.014+.008)), p[3]])), f)
@asset('bookpile', ao=.7)
def _(a):
    rr = random.Random(72); ms = [a.m('cover%d' % i, c) for i, c in enumerate(BOOKC)]; pg = a.m('page', '#c9bd9a')
    for (x, y, n) in ((-.16, .02, 5), (.18, -.05, 3)):
        z = 0
        for k in range(n): t = rr.uniform(.03, .06); w, d = rr.uniform(.2, .27), rr.uniform(.15, .19); T = Tr(x+rr.uniform(-.02, .02), y+rr.uniform(-.02, .02), z) @ Rz(rr.uniform(-.4, .4)); m = ms[rr.randint(0, 7)]; a.add(slab(w-.012, d-.016, t-.01, (.004, 0, t/2), T), pg); [a.add(rbox(w, d, .006, (0, 0, q), .002, T), m) for q in (.003, t-.003)]; a.add(rbox(.007, d, t, (-w/2+.003, 0, t/2), .003, T), m); z += t
@asset('book', ao=.6)
def _(a):
    c = a.m('cover', '#4a1f1c'); pg = a.m('page', '#c9bd9a'); g = a.m('fd_gold', '#a8873c'); a.add(slab(.27, .36, .05, (.008, 0, .035)), pg); [a.add(rbox(.3, .39, .01, (0, 0, z), .004), c) for z in (.005, .065)]; a.add(tube([(-.145, -.19, .035), (-.145, .19, .035)], .034, 10, T=M.Identity(4)), c)
    for y in (-.13, -.04, .05, .14): a.add(lathe([(.0355, 0), (.0365, .004), (.0355, .008)], 10, T=Tr(-.145, y, .035) @ Rx(-pi/2), cap0=False, cap1=False), g)
    a.add(tube([V((.02+.07*cos(t), .07*sin(t), .0712)) for t in [k/20*6.283 for k in range(21)]], .003, 4, False, False), g); [a.add(tube([V((.02+.07*cos(t), .07*sin(t), .0712)), V((.02+.07*cos(t+2.51), .07*sin(t+2.51), .0712))], .002, 4), g) for t in [k/5*6.283+pi/2 for k in range(5)]]; [a.add(rbox(.03, .02, .078, (.135, y, .035), .003), g) for y in (-.11, .11)]
@asset('ledger', ao=.4)
def _(a):
    """раскрытая книга записей: страницы дугой, строки, закладка"""
    pg = a.m('page', '#cabf9c'); c = a.m('cover', '#3a2a20'); ink = a.m('ink', '#2a2018'); rd = a.m('cloth', '#6a221e'); a.add(rbox(.56, .39, .01, (0, 0, .005), .004), c); n = 7; f = lambda t: .012+.034*sin(min(1, t*3.2)*pi/2)*(1-t*.62)
    for s in (-1, 1):
        A_ = [V((s*.265*i/n, -.18, f(i/n))) for i in range(n+1)]; B_ = [V((p.x, .18, p.z)) for p in A_]; a.add(quadstrip(A_, B_) if s > 0 else quadstrip(B_, A_), pg); a.add(quadstrip([V((p.x, -.18, .01)) for p in A_], A_) if s > 0 else quadstrip(A_, [V((p.x, -.18, .01)) for p in A_]), pg); rr = random.Random(9+s)
        for k in range(11): y = .14-k*.026; l = rr.uniform(.5, .95); ii = [.14+.76*l*i/4 for i in range(5)]; a.add(quadstrip([V((s*.265*t if s > 0 else -.265*(1.04-t), y, f(t if s > 0 else 1.04-t)+.0012)) for t in ii], [V((s*.265*t if s > 0 else -.265*(1.04-t), y+.005, f(t if s > 0 else 1.04-t)+.0012)) for t in ii]), ink)
    a.add(tube([(0, .17, .03), (.02, -.05, .05), (.03, -.2, .02), (.05, -.25, .003)], .003, 4), rd)
@asset('filecab', ao=.8)
def _(a):
    """картотечный шкаф .85 × .7 × 1.6"""
    m = a.m('metal', '#4a4e48'); m2 = a.m('metal2', '#3c403b'); br = a.m('brass', BRASS); lb = a.m('label', '#b7a67c'); a.add(rbox(.85, .7, 1.58, (0, 0, .8), .012), m2)
    for k in range(4): z = .22+k*.385; o = .06 if k == 2 else 0; a.add(rbox(.77, .04+o, .355, (0, -.35-o/2, z), .01), m); a.add(rbox(.16, .012, .06, (0, -.375-o, z+.07), .003), br); a.add(slab(.13, .004, .04, (0, -.383-o, z+.07)), lb); a.add(tube([(-.06, -.37-o, z-.03), (-.05, -.405-o, z-.04), (.05, -.405-o, z-.04), (.06, -.37-o, z-.03)], .007, 6), br)
@asset('optable', ao=.9)
def _(a):
    """операционный стол: сталь, стоки, ремни с пряжками, винтовая нога"""
    m = a.m('metal', '#6a7274'); m2 = a.m('iron', '#3a3f40'); lt = a.m('leather', '#3a261c'); br = a.m('brass', BRASS); bl = a.m('blood', '#2a0c0a'); a.add(rbox(.92, 2.1, .05, (0, 0, .85), .015), m); [a.add(tube([(s*.44, -1.03, .885), (s*.44, 1.03, .885)], .016, 7), m) for s in (-1, 1)]; [a.add(tube([(-.44, s*1.03, .885), (.44, s*1.03, .885)], .016, 7), m) for s in (-1, 1)]
    a.add(lathe([(.3, 0), (.31, .03), (.2, .08), (.1, .14), (.07, .3), (.09, .34), (.06, .4), (.06, .7), (.16, .8), (.2, .83)], 16, T=Sc(1, 1.4, 1)), m2); a.add(tube([(.06, 0, .5), (.3, 0, .5), (.32, 0, .42)], .014, 7), m2); a.add(soft(.6, .34, .1, (0, .8, .93), 4, .5, None, 3), lt)
    for y in (-.75, -.1, .42):
        pts = [V((s*x, y, z)) for s, x, z in ((-1, .47, .8), (-1, .45, .91), (-1, .2, .925), (1, .06, .93), (1, .3, .912), (1, .45, .9), (1, .47, .78))]; a.add(quadstrip([p-V((0, .035, 0)) for p in pts], [p+V((0, .035, 0)) for p in pts]), lt); a.add(rbox(.05, .085, .008, (.12, y, .935), .002), br)
    bm = sph(.24, .4, .004, at=(-.08, .12, .877), seg=18, rings=4); displace(bm, .09, 5, 3); a.add(bm, bl); a.add(tube([(.2, -.98, .87), (.24, -1.08, .84), (.24, -1.08, .3)], .015, 6), m2)
@asset('tray', ao=.6)
def _(a):
    """столик с инструментами"""
    m = a.m('metal', '#6a7274'); m2 = a.m('iron', '#3a3f40'); bl = a.m('blood', '#2a0c0a'); cl = a.m('cloth', '#9a947f'); [a.add(cyl(.011, .011, .82, 6, at=(sx*.25, sy*.17, 0)), m2) for sx in (-1, 1) for sy in (-1, 1)]; a.add(rbox(.56, .4, .015, (0, 0, .3), .004), m2); a.add(rbox(.58, .42, .02, (0, 0, .82), .006), m); a.add(soft(.44, .3, .012, (0, 0, .838), 2, .1, None, 3), cl)
    for k, x in enumerate((-.17, -.11, -.05, .01)): a.add(tube([(x, -.11, .852), (x, .02, .85)], .0045, 5), m2); a.add(poly_extrude([(0, 0), (.09, .0), (.075, .016), (.0, .01)], .002, Tr(x-.004, .02, .851) @ Rz(pi/2) @ Rx(pi/2)), m)
    for s in (-1, 1): a.add(tube([V((.1+s*.02, -.1, .852)), V((.1+s*.006, -.02, .852)), V((.1-s*.014, .1, .852))], [.004, .005, .002], 5), m); a.add(tube([V((.1+s*.03+.016*cos(t), -.115+.016*sin(t), .852)) for t in [k/8*6.283 for k in range(9)]], .003, 4), m)
    a.add(lathe([(.045, .3), (.07, .36), (.072, .37), (.0, .33)], 14, T=Tr(.1, 0, .012)), m); bm = sph(.09, .06, .003, at=(-.06, .05, .846), seg=12, rings=4); displace(bm, .03, 9, 2); a.add(bm, bl)
@asset('tank', ao=.7)
def _(a):
    """стеклянная колба с образцом 2.14 м: обручи, вентили, скрюченное тело в мутной воде"""
    ir = a.m('iron', '#2c3132'); br = a.m('brass', '#7a6232'); gl = a.m('glass_j', '#2f5a4c', .16); fl = a.m('flesh', '#46584c'); a.add(lathe([(.5, 0), (.52, .03), (.5, .1), (.46, .13), (.48, .2), (.44, .22)], 20), ir); a.add(lathe([(.44, 1.98), (.49, 2.0), (.5, 2.08), (.36, 2.16), (.12, 2.2), (.1, 2.28), (0, 2.28)], 20), ir); [a.add(sph(.02, at=(cos(k/12*6.283)*.5, sin(k/12*6.283)*.5, z), seg=6, rings=4), br) for k in range(12) for z in (.07, 2.04)]
    [a.add(rbox(.05, .02, 1.78, (0, 0, 1.1), .005, Rz(k*pi/2+pi/4) @ Tr(.45, 0, 0) @ Rz(pi/2)), ir) for k in range(4)]; P = [V((.02, -.25, .42)), V((.0, -.2, .75)), V((.03, -.22, 1.1)), V((-.02, -.28, 1.35))]; bm = tube(P, [.07, .13, .14, .06], 10); displace(bm, .05, 5, 4); a.add(bm, fl); bm = sph(.12, .12, .15, at=(-.02, -.3, 1.47), seg=12, rings=9); displace(bm, .04, 6, 5); a.add(bm, fl)
    for s in (-1, 1): a.add(tube([V((s*.12, -.24, 1.22)), V((s*.2, -.3, 1.02)), V((s*.08, -.37, .95)), V((s*.02, -.38, 1.08))], [.045, .036, .03, .015], 7), fl); a.add(tube([V((s*.06, -.22, .5)), V((s*.16, -.34, .62)), V((s*.13, -.3, .36)), V((s*.1, -.35, .27))], [.06, .05, .035, .015], 7), fl)
    [a.add(quadstrip([V((cos(t)*.435, sin(t)*.435, z0)) for t in tt], [V((cos(t)*.435, sin(t)*.435, z1)) for t in tt]), gl) for tt in [[.15*pi+pi*.0-1.0+k/18*(pi+1.06) for k in range(19)][::-1]] for (z0, z1) in ((.22, 1.98),)]; [a.add(slab(.012, .004, 1.6, (0, -.437, 1.1), Rz(q)), a.m('glint', '#6f9a8c', .25)) for q in (-.5, -.42, .62)]; [a.add(sph(.012+.006*(k % 3), at=(.2*sin(k*2.1), -.3+.1*cos(k*1.7), .4+k*.11), seg=6, rings=5), a.m('glint', '#6f9a8c', .25)) for k in range(13)]; a.add(tube([(.3, .2, 2.12), (.45, .3, 2.3), (.45, .42, 2.3), (.45, .5, 1.9)], .03, 7), ir)
@asset('pew', ao=.9)
def _(a):
    """церковная скамья 5.0 м: резные боковины, наклонная спинка, полка для молитвенников; сидят лицом к −Y… спинка в +Y"""
    w, wd_, wl = wd(a, '#4a3322'); L = 5.0; a.add(rbox(L-.1, .42, .04, (0, -.04, .44), .012), w); a.add(rbox(L-.1, .03, .5, (0, 0, 0), .008, Tr(0, .24, .74) @ Rx(-.14)), wd_); a.add(rbox(L-.06, .07, .05, (0, .29, 1.0), .018, None, 2), w); a.add(rbox(L-.1, .16, .025, (0, .36, .7), .006), w); a.add(rbox(L-.1, .03, .12, (0, -.2, .37), .006), wd_)
    for k in range(9): a.add(rbox(.06, .02, .46, (-2.2+k*.55, 0, 0), .006, Tr(0, .215, .74) @ Rx(-.14)), wl)
    for x in (-L/2, 0, L/2): a.add(poly_extrude([(-.3, 0), (.3, 0), (.29, .08), (.24, .1), (.24, .5), (.34, .95), (.36, 1.05), (.3, 1.09), (.24, 1.04), (.15, .62), (-.12, .56), (-.24, .6), (-.29, .55), (-.24, .47), (-.24, .1), (-.29, .08)], .07, Tr(x, 0, 0) @ Rz(pi/2)), w)
    rr = random.Random(5); [a.add(rbox(.14, .1, .03, (x, .37, .73), .004, None), a.m('cover%d' % (k % 3), BOOKC[k % 3])) for k, x in enumerate((-1.9, -1.2, .4, 1.6, 2.1))]
@asset('church_altar', ao=.9)
def _(a):
    st = a.m('stone', '#a49c88'); s2 = a.m('stone2', '#8f8775'); cl = a.m('cloth', '#b9b09a'); g = a.m('fd_gold', '#a8873c'); a.add(rbox(2.3, .8, .82, (0, 0, .41), .02), s2); a.add(rbox(2.5, .96, .1, (0, 0, .05), .02), st); a.add(rbox(2.5, .96, .1, (0, 0, .87), .025, None, 2), st)
    for k in range(5): x = -.92+k*.46; a.add(poly_extrude(arch_poly(.34, .58), .06, T=Tr(x, -.41, .14)), st); a.add(poly_extrude(arch_poly(.24, .48), .07, T=Tr(x, -.42, .17)), s2)
    n = 26; top = []; low = []; m = []
    for i in range(n+1): x = -.95+1.9*i/n; f = .018*sin(i*1.7)+.01*sin(i*3.1); top.append(V((x, -.49, .93))); m.append(V((x, -.5+f*.6, .78))); low.append(V((x, -.51+f*1.6, .52+.03*sin(i*.5))))
    a.add(quadstrip(m, top), cl); a.add(quadstrip(low, m), cl); a.add(slab(1.9, .97, .006, (0, 0, .925), None, ('-z',)), cl); a.add(quadstrip([p-V((0, .004, 0)) for p in low], [p+V((0, -.004, .035)) for p in low]), g); a.add(box(.05, .006, .22, (0, -.515, .72)), g); a.add(box(.15, .006, .05, (0, -.515, .76)), g)
@asset('curtain_win', ground=False, ao=.6)
def _(a):
    """окно изнутри: рама с холодным стеклом, подоконник, карниз, тяжёлые портьеры в подхватах; спина в +Y, центр окна в нуле"""
    w, wd_, wl = wd(a, '#4a3322'); gl = a.m('glass_n', '#1d3038', .16); c = a.m('curtain', '#4a2a28'); br = a.m('brass', BRASS); a.add(slab(1.1, .02, 1.3, (0, -.01, 0), None, ('+y',)), gl)
    for s in (-1, 1): a.add(rbox(.1, .08, 1.5, (s*.58, -.04, 0), .012), w); a.add(rbox(1.26, .08, .1, (0, -.04, s*.7), .012), w)
    a.add(rbox(.045, .05, 1.3, (0, -.03, 0), .008), w); [a.add(rbox(1.1, .045, .035, (0, -.03, z), .006), w) for z in (-.22, .22)]; a.add(rbox(1.4, .2, .045, (0, -.1, -.76), .014), wl); a.add(tube([(-.85, -.12, .88), (.85, -.12, .88)], .017, 8), br); [a.add(sph(.035, at=(s*.88, -.12, .88), seg=9, rings=7), br) for s in (-1, 1)]
    for s in (-1, 1):
        R_ = []; n = 16
        for (z, wd0, cx) in ((.87, .4, .62), (.5, .37, .62), (0, .26, .68), (-.28, .12, .76), (-.5, .2, .74), (-1.25, .24, .72)): R_.append([V((s*cx+(i/n-.5)*wd0, -.12-.035*(1+sin(i*pi*.95+z))*(.5+wd0), z)) for i in range(n+1)])
        for j in range(len(R_)-1): a.add(dbl(quadstrip(R_[j+1], R_[j])), c)
        a.add(tube([V((s*.7, -.2, -.26)), V((s*.82, -.16, -.24)), V((s*.9, -.02, -.16))], .014, 6), br)
@asset('wallmap', ground=False, ao=.3)
def _(a):
    pp = a.m('paper', '#b3a47c'); p2 = a.m('paper2', '#7f8a78'); ink = a.m('ink', '#3a2c1c'); rd = a.m('red', '#8a2a20'); w, wd_, wl = wd(a); a.add(slab(2.2, .01, 1.2, (0, -.01, 0), None, ('+y',)), pp); [a.add(tube([(-1.16, -.02, s*.6), (1.16, -.02, s*.6)], .022, 7), wd_) for s in (-1, 1)]; rr = random.Random(4); co = [(-1.08+2.16*i/24, -.06+.2*nz(V((i*.22, 0, 1)), 1, 1)+.07*sin(i*1.9)) for i in range(25)]
    a.add(quadstrip([V((x, -.0165, -.56)) for x, z in co], [V((x, -.0165, z)) for x, z in co]), p2); a.add(tube([V((x, -.018, z)) for x, z in co], .005, 4), ink)
    for k in range(5): a.add(tube([V((-1+k*.5, -.017, -.55)), V((-1+k*.5, -.017, .55))], .0018, 3), ink); a.add(tube([V((-1.05, -.017, -.45+k*.23)), V((1.05, -.017, -.45+k*.23))], .0018, 3), ink)
    for (x, z) in ((.3, .22), (-.4, .3), (.62, -.2)): [a.add(box(.09, .003, .012, T=Tr(x, -.02, z) @ Ry(q)), rd) for q in (.78, -.78)]
@asset('helm', ground=False, ao=.6)
def _(a):
    w, wd_, wl = wd(a, '#5c4028'); br = a.m('brass', BRASS); ring = lambda r, t, y: tube([V((cos(q)*r, y, sin(q)*r)) for q in [k/28*6.283 for k in range(29)]], t, 8, False, False); a.add(ring(.42, .032, -.06), w); a.add(ring(.42, .012, -.095), br); a.add(ring(.27, .02, -.06), wd_); a.add(lathe([(.1, 0), (.1, .06), (.06, .09), (.03, .1), (0, .11)], 14, T=Rx(pi/2)), br)
    for k in range(8): a.add(lathe([(.016, .06), (.02, .16), (.013, .24), (.022, .34), (.014, .46), (.024, .53), (.02, .6), (0, .63)], 8, T=Tr(0, -.06, 0) @ Ry(k*pi/4)), wl)
@asset('dartboard', ground=False, ao=.3)
def _(a):
    d = a.m('leather', '#1c1a16'); c = a.m('cloth', '#b09c70'); r = a.m('red', '#6a241c'); g = a.m('green', '#2a4a34'); ir = a.m('iron', '#6a6e70'); a.add(lathe([(.34, 0), (.345, .02), (.33, .045), (0, .045)], 30, T=Rx(pi/2)), d); T = Tr(0, -.047, 0) @ Rx(pi/2) @ Rz(.157)
    for k in range(20):
        t0, t1 = k/20*6.283, (k+1)/20*6.283
        for (r0, r1, m) in ((.03, .13, d if k % 2 else c), (.13, .15, r if k % 2 else g), (.15, .24, d if k % 2 else c), (.24, .26, r if k % 2 else g)): a.add(quadstrip([V((cos(t)*r0, sin(t)*r0, 0)) for t in (t0, t1)], [V((cos(t)*r1, sin(t)*r1, 0)) for t in (t0, t1)]), lambda f, m=m: m, T @ Rx(pi) @ Tr(0, 0, 0))
    a.add(cyl(.03, .03, .004, 12, T=T), g); a.add(cyl(.013, .013, .007, 10, T=T), r)
    for (x, z, rx) in ((.06, .1, .1), (-.02, -.05, -.05), (.17, -.02, .2)): B = Tr(x, -.05, z) @ Rx(pi/2+rx); a.add(cyl(.002, .002, .04, 4, T=B), ir); a.add(cyl(.006, .005, .05, 6, at=(0, 0, .04), T=B), a.m('brass', BRASS)); [a.add(dbl(tri_fan([V((0, 0, .09)), V((.018, 0, .12)), V((.018, 0, .15)), V((0, 0, .14))])), r, B @ Rz(q*2.09)) for q in range(3)]
def fin2(p, y=-.1): return poly_extrude(p, .008, Tr(0, y, 0))
@asset('trophy', ground=False, ao=.6)
def _(a):
    """чучело рыбы на доске: приоткрытая пасть, жаберная крышка, лучистые плавники"""
    w, wd_, wl = wd(a, '#4a3322'); br = a.m('brass', BRASS); f = a.m('fish', '#5c6d62'); b = a.m('fish2', '#9a9a80'); fi = a.m('fin', '#4a4c3c'); ey = a.m('eye', '#c9b040'); pu = a.m('pupil', '#0c0c0a'); a.add(rbox(1.3, .05, .5, (0, -.025, 0), .02, None, 2), w); a.add(rbox(1.16, .02, .38, (0, -.055, 0), .008), wl); a.add(rbox(.22, .012, .05, (0, -.07, -.21), .003), br)
    secs = [(-.52, .02, .035), (-.46, .045, .075), (-.36, .07, .115), (-.2, .085, .145), (.0, .085, .15), (.2, .065, .115), (.36, .04, .07), (.45, .02, .045)]; bm = loft([[V((x, -.1-cos(q)*ry*1.0, sin(q)*rz+.012*sin(x*5))) for q in [k/16*6.283 for k in range(16)]] for (x, ry, rz) in secs]); a.add(bm, lambda f_: b if f_.normal.z < -.45 else f)
    a.add(tube([V((-.53, -.12, .0)), V((-.44, -.165, -.012)), V((-.36, -.18, -.02))], [.004, .007, .003], 5), pu)
    a.add(fin2([(.44, 0), (.62, .17), (.56, .02), (.62, -.15)]), fi); a.add(fin2([(-.18, .12), (.24, .09), (.16, .19), (.04, .22), (-.1, .24)]), fi); a.add(fin2([(-.2, -.03), (-.16, -.09), (-.04, -.1), (-.08, -.02)], -.2), fi); a.add(fin2([(.05, -.12), (.14, -.22), (.24, -.08)]), fi)
    a.add(sph(.022, .012, .022, at=(-.41, -.168, .032), seg=10, rings=7), ey); a.add(sph(.01, .006, .01, at=(-.411, -.18, .032), seg=8, rings=5), pu); a.add(tube([V((-.31, -.183+.012*abs(q), q*.09)) for q in (-1, -.5, 0, .5, 1)], .005, 5), fi)
@asset('sconce', ground=False, ao=.4)
def _(a):
    """настенный рожок со стеклянным колпаком"""
    br = a.m('brass', '#8a6f36'); gl = a.m('lamp', '#f4c574', 1.0); a.add(lathe([(.075, 0), (.08, .01), (.05, .025), (.02, .035), (0, .04)], 14, T=Rx(pi/2)), br); a.add(tube([V((0, -.03, 0)), V((0, -.09, -.05)), V((0, -.16, -.03)), V((0, -.17, .03))], .011, 7), br); a.add(lathe([(.02, .0), (.045, .012), (.05, .02)], 12, T=Tr(0, -.17, .03)), br); a.add(lathe([(.036, .02), (.06, .05), (.066, .09), (.045, .14), (.05, .175), (.056, .19)], 14, T=Tr(0, -.17, .03), cap0=False), gl)
@asset('shelf_sm', ground=False, ao=.6)
def _(a):
    """полка 1.2 м с посудой и мелочами, спина в +Y"""
    w, wd_, wl = wd(a); rr = random.Random(5); cs = BCOL(a); a.add(rbox(1.2, .26, .035, (0, -.13, 0), .008), w); [a.add(poly_extrude([(0, 0), (.0, -.2), (-.03, -.16), (-.08, -.06), (-.2, -.02), (-.2, 0)], .03, Tr(s*.48, 0, -.015) @ Rz(pi/2) @ Rx(0)), wd_) for s in (-1, 1)]; ch = a.m('china', '#a8a394')
    for k in range(3): a.add(lathe([(.04, 0), (.045, .01), (.04, .05), (.046, .09), (.04, .09), (.036, .02), (0, .015)], 12, T=Tr(-.45+k*.13, -.13, .018)), ch)
    bottle(a, .02, -.13, .018, rr, cs); bottle(a, .15, -.11, .018, rr, cs); book_row(a, .26, .5, -.13, .018, rr, .26); a.add(lathe([(.05, 0), (.075, .05), (.06, .12), (.04, .14), (.05, .16)], 12, T=Tr(-.08, -.13, .018)), a.m('clay', '#7d5a42'))
@asset('hanglamp', ground=False, ao=.3)
def _(a):
    """керосиновая лампа на цепи: крюк в нуле, лампа на −.75"""
    ir = a.m('iron', '#2a2c2c'); br = a.m('brass', '#8a6f36'); gl = a.m('lamp', '#f4c574', 1.0)
    for k in range(9): a.add(tube([V((.012*cos(q), 0, -.03-k*.045+.024*sin(q))) for q in [i/8*6.283 for i in range(9)]], .0035, 4, T=Rz(pi/2*(k % 2))), ir)
    a.add(lathe([(.24, -.6), (.235, -.585), (.12, -.52), (.05, -.48), (.02, -.44)], 20, cap0=False), ir); a.add(lathe([(.225, -.598), (.11, -.53), (.04, -.5)], 20, cap0=False), a.m('white', '#a8a08a')); a.add(lathe([(.03, -.86), (.065, -.84), (.07, -.79), (.035, -.76), (.03, -.74)], 14), br); a.add(lathe([(.028, -.74), (.05, -.7), (.045, -.64), (.028, -.58), (.026, -.52)], 14, cap0=False, cap1=False), gl)
    for s in (-1, 1): a.add(tube([V((s*.065, 0, -.8)), V((s*.13, 0, -.72)), V((s*.12, 0, -.6)), V((s*.03, 0, -.46))], .005, 5), ir)
@asset('pipes_run', ground=False, ao=.5)
def _(a):
    """трубы под потолком 4 м с муфтами, вентилем и ржавыми потёками"""
    r1 = a.m('rust', '#5a3f2e'); ir = a.m('iron', '#34393a')
    for (y, z, r, m) in ((0, 0, .06, r1), (.16, -.03, .04, ir), (-.13, .02, .03, ir)):
        a.add(tube([(-2, y, z), (2, y, z)], r, 10), m); [a.add(lathe([(r*1.02, 0), (r*1.35, .01), (r*1.35, .07), (r*1.02, .08)], 10, T=Tr(x, y, z) @ Ry(pi/2), cap0=False, cap1=False), m) for x in (-1.6, -.4, .9)]
    for x in (-1.2, 1.3): a.add(tube([(x, -.2, .1), (x, -.2, -.02), (x, 0, -.09), (x, .23, -.05), (x, .23, .1)], .01, 5), ir)
    a.add(cyl(.02, .02, .14, 6, at=(.3, 0, -.2)), ir); a.add(tube([V((.3+.08*cos(q), .08*sin(q), -.2)) for q in [k/14*6.283 for k in range(15)]], .01, 6, False, False), a.m('red', '#6a2a20')); [a.add(tube([(.3, 0, -.2), (.3+.08*cos(q), .08*sin(q), -.2)], .006, 5), a.m('red', '#6a2a20')) for q in (0, 2.09, 4.19)]
grp('v2_props2.json', 'wall_stone', 'wall_stone2', 'fishbin', 'fishhang', 'cage_bars', 'gurney', 'labchair', 'statue_a', 'statue_b', 'sketch', 'ladder', 'basin')
@asset('wall_stone', ao=.9)
def _(a): wallstone(a, 77)
@asset('wall_stone2', ao=.9)
def _(a): wallstone(a, 81)
def wallstone(a, sd):
    """участок стены 1.5 × 3 м из колотого камня: разные блоки, глубокие швы, сырой мох понизу; спина в +Y, лицевая плоскость y = 0"""
    rr = random.Random(sd); st = [a.m('stone%s' % (i or ''), c) for i, c in enumerate(('#4c5250', '#424846', '#565851', '#3b403f'))]; ms_ = a.m('moss', '#333f2a'); mo = a.m('mortar', '#23282a'); a.add(slab(1.5, .02, 3.0, (0, .0, 1.5), None, ('+y', '+x', '-x', '+z', '-z')), mo); z = 0.0
    while z < 2.99:
        h = min(rr.uniform(.2, .34), 3.0-z); h = 3.0-z if 3.0-z-h < .14 else h; x = -.75
        while x < .749:
            l = rr.uniform(.28, .56); l = .75-x if .75-x-l < .16 else l; d = rr.uniform(.03, .065); bm = bmesh.new(); q = .012; e = .028; j = lambda: rr.uniform(-.008, .008)
            o = [bm.verts.new((x+q, 0, z+q)), bm.verts.new((x+l-q, 0, z+q)), bm.verts.new((x+l-q, 0, z+h-q)), bm.verts.new((x+q, 0, z+h-q))]; i_ = [bm.verts.new((x+q+e+j(), -d+j(), z+q+e+j())), bm.verts.new((x+l-q-e+j(), -d+j(), z+q+e+j())), bm.verts.new((x+l-q-e+j(), -d+j(), z+h-q-e+j())), bm.verts.new((x+q+e+j(), -d+j(), z+h-q-e+j()))]
            for k in range(4): bm.faces.new((o[k], o[(k+1) % 4], i_[(k+1) % 4], i_[k]))
            c = bm.verts.new((x+l/2+j()*3, -d-.012, z+h/2+j()*2)); [bm.faces.new((i_[k], i_[(k+1) % 4], c)) for k in range(4)]; m = st[rr.randint(0, 3)]; wet = z < .5 and rr.random() < .3; a.add(bm, lambda f, m=m, wet=wet: ms_ if wet and f.normal.z > .2 else m); x += l
        z += h
@asset('cage_bars', ao=.6)
def _(a):
    """секция решётки 1.2 × 2.2: кованые прутья, хомуты, ржавчина"""
    r = a.m('rust', '#4a3024'); r2 = a.m('rust2', '#38251c'); rr = random.Random(5); [a.add(tube([V((-.6+k*.15, 0, 0)), V((-.6+k*.15+rr.uniform(-.012, .012), rr.uniform(-.01, .01), 1.1)), V((-.6+k*.15, 0, 2.2))], .017, 6), r if k % 3 else r2) for k in range(9)]
    for z in (.06, .75, 1.5, 2.17): a.add(rbox(1.22, .05, .05 if z in (.75, 1.5) else .07, (0, 0, z), .008), r2); [a.add(rbox(.05, .062, .06, (-.6+k*.15, 0, z), .008), r) for k in range(9)] if z in (.75, 1.5) else None
@asset('gurney', ao=.9)
def _(a):
    """каталка с телом под простынёй"""
    m = a.m('metal', '#5a6264'); ir = a.m('iron', '#2c2e2e'); sh = a.m('cloth', '#8f8a78'); st = a.m('blood', '#3a1612'); [a.add(tube([(sx*.34, sy*.85, .08), (sx*.34, sy*.85, .74)], .016, 6), m) for sx in (-1, 1) for sy in (-1, 1)]; [a.add(tube([(s*.34, -.98, .74), (s*.34, .98, .74)], .018, 6), m) for s in (-1, 1)]; [a.add(tube([(-.34, s*.98, .74), (.34, s*.98, .74)], .018, 6), m) for s in (-1, 1)]; [a.add(lathe([(.05, -.012), (.06, -.008), (.06, .008), (.05, .012)], 12, T=Tr(sx*.34, sy*.85, .06) @ Ry(pi/2)), ir) for sx in (-1, 1) for sy in (-1, 1)]; a.add(rbox(.66, 1.92, .07, (0, 0, .77), .02), ir)
    nx, ny = 16, 30; g = []; bm = bmesh.new()
    for j in range(ny+1):
        y = -1.02+2.04*j/ny; row = []
        for i in range(nx+1):
            u = i/nx*2-1; x = u*.52; o = max(0, abs(x)-.34); h = .82
            body = .17*max(0, 1-(x/.24)**2)**.5*(1 if -.55 < y < .52 else 0)+.1*max(0, 1-((abs(x)-.1)/.09)**2)**.5*(1 if y <= -.55 else 0)*(1 if y > -.92 else 0); body = max(body, .24*max(0, 1-(x/.13)**2-((y-.74)/.15)**2)**.5, .2*max(0, 1-((abs(x)-.1)/.06)**2-((y+.88)/.07)**2)**.5)
            row.append(bm.verts.new((x if not o else (1 if x > 0 else -1)*(.36+o*.12+.015*sin(y*17)), y, h+body+.012*sin(y*9+x*7)-o*2.0*(1+.25*sin(y*5)))))
        g.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]))
    bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True); a.add(bm, lambda f: st if nz(f.calc_center_median(), 4, 3) > .33 and abs(f.calc_center_median().y) < .45 else sh)
    fl = a.m('skin_d', '#7c8478'); a.add(tube([V((.3, .1, .86)), V((.42, .0, .72)), V((.44, -.02, .55))], [.036, .03, .024], 8), fl); a.add(sph(.03, .02, .05, at=(.44, -.03, .5), seg=8, rings=6), fl); [a.add(tube([V((.42+k*.013, -.03, .47)), V((.42+k*.013, -.04, .43)), V((.42+k*.013, -.03, .4))], [.008, .007, .005], 5), fl) for k in range(4)]
@asset('labchair', ao=.9)
def _(a):
    """кресло для процедур: кожа, ремни, головной обруч; сидящий смотрит в −Y"""
    lt = a.m('leather', '#4a3022'); l2 = a.m('leather2', '#2a1c14'); ir = a.m('iron', '#2c2e2e'); m = a.m('metal', '#5a6264'); br = a.m('brass', BRASS); a.add(lathe([(.34, 0), (.35, .03), (.14, .08), (.08, .14), (.08, .36), (.16, .42)], 18), ir); a.add(soft(.66, .7, .13, (0, 0, .5), 2, .25, None, 4, .02), lt); B = Tr(0, .34, .54) @ Rx(-.5); a.add(soft(.64, .13, .92, (0, 0, .46), 3, .06, B, 4), lt); a.add(soft(.34, .14, .24, (0, -.02, 1.04), 4, .1, B, 3), lt); L_ = Tr(0, -.36, .5) @ Rx(.95); a.add(soft(.6, .1, .74, (0, 0, -.38), 5, .06, L_, 4), lt); a.add(rbox(.62, .22, .03, (0, -.1, -.78), .008, L_), m)
    for s in (-1, 1): a.add(tube([V((s*.36, .24, .52)), V((s*.38, .2, .74)), V((s*.38, -.26, .74)), V((s*.36, -.28, .52))], .017, 7), m); a.add(soft(.1, .42, .05, (s*.38, -.02, .765), 6, .1, None, 2), lt)
    for y in (-.16, .06):
        for s in (-1, 1): a.add(tube([V((s*.38+.062*cos(t), y, .785+.05*sin(t))) for t in [k/8*pi for k in range(9)]], .016, 5, sq=1), l2); a.add(rbox(.03, .045, .03, (s*.38, y, .838), .004), br)
    a.add(quadstrip([V((x, -.08, .28+.02)) for x in (-.33, 0, .33)], [V((x, -.08, .35+.02)) for x in (-.33, 0, .33)], T=B), l2); a.add(tube([V((.19*cos(t), -.03+.17*sin(t), 1.14)) for t in [k/18*6.283 for k in range(19)]], .012, 6, False, False, T=B), m); [a.add(tube([V((s*.19, -.03, 1.14)), V((s*.24, .06, 1.2)), V((s*.1, .13, 1.1))], .01, 5, T=B), m) for s in (-1, 1)]
def statue(a, sd):
    c = a.m('clay', '#6e6048'); w, wd_, wl = wd(a, '#4f4030'); a.add(rbox(.72, .72, .1, (0, 0, .85), .02), w); a.add(rbox(.62, .62, .74, (0, 0, .42), .02), wd_); a.add(rbox(.74, .74, .08, (0, 0, .04), .02), w); rr = random.Random(sd); [a.add(ico(rr.uniform(.02, .05), 1, (rr.uniform(-.3, .3), rr.uniform(-.34, -.2), .91)), c) for k in range(6)]
    if sd == 1: fig(a, 2.9, c, a.m('clay2', '#5a4e3a'), a.m('pupil', '#0c0c0a'), Tr(0, .02, .9))
    else:      # незаконченная: ком глины с проступающей головой, проволочный каркас
        bm = sph(.27, .24, .34, at=(0, 0, 1.2), seg=20, rings=14); displace(bm, .09, 4, 3); a.add(bm, c); bm = sph(.17, .18, .2, at=(.02, -.06, 1.62), seg=18, rings=12); displace(bm, .05, 6, 5); a.add(bm, c); c2 = a.m('clay2', '#5a4e3a'); [a.add(tube([V((u*.12, -.2, 1.56)), V((u*.17, -.25, 1.42)), V((u*.2, -.24, 1.26))], [.034, .028, .008], 7), c2) for u in (-1, -.5, 0, .5, 1)]; ir = a.m('iron', IRON); [a.add(tube([V((s*.2, 0, 1.4)), V((s*.42, .05, 1.62)), V((s*.4, .1, 1.95)), V((s*.62, .1, 1.8))], .008, 4), ir) for s in (-1, 1)]; a.add(soft(.5, .3, .03, (.1, -.2, .92), 3, .2, None, 3), a.m('cloth', '#6a6250'))
@asset('statue_a', ao=.8)
def _(a): statue(a, 1)
@asset('statue_b', ao=.8)
def _(a): statue(a, 2)
@asset('sketch', ground=False, ao=.2)
def _(a):
    """угольный набросок щупальцеголового, приколот к стене"""
    pp = a.m('paper', '#b9ae8c'); ink = a.m('ink', '#2a241c'); a.add(dbl(quadstrip([V((-.3, -.004, -.38)), V((0, -.012, -.4)), V((.3, -.035, -.37))], [V((-.3, -.004, .4)), V((0, -.004, .4)), V((.3, -.004, .4))])), pp); y = -.03; L_ = lambda p, r: a.add(tube([V((x, y, z)) for x, z in p], r, 3), ink)
    L_([(cos(t)*.13, .14+sin(t)*.16) for t in [-.5+k/14*4.14 for k in range(15)]], .005); [L_([(u*.09, .04), (u*.13, -.08), (u*.1+.03*sin(k), -.18), (u*.17, -.28)], .004) for k, u in enumerate((-1, -.6, -.2, .2, .6, 1))]; [L_([(s*.05-.02, .16), (s*.05, .15), (s*.05+.02, .165)], .006) for s in (-1, 1)]; [L_([(s*.14, .1), (s*.24, .3), (s*.26, .06), (s*.16, -.02)], .003) for s in (-1, 1)]; [L_([(-.2+.02*k, -.33-.012*k), (.12+.03*k, -.33-.012*k)], .002) for k in range(3)]; nail(a, a.m('iron', IRON), [(0, -.012, .37)]) if 'nail' in globals() else None
@asset('ladder', ao=.4)
def _(a):
    w, wd_, wl = wd(a); [a.add(tube([V((0, s*.24, 0)), V((0, s*.2, 2.9))], [.034, .028], 7), w) for s in (-1, 1)]; [a.add(tube([V((0, -.25+z*.013, z)), V((0, .25-z*.013, z))], .016, 6), wl) for z in [.3+.34*k for k in range(8)]]
@asset('basin', ao=.7)
def _(a):
    """чугунная раковина с краном"""
    c = a.m('china', '#8f8b7c'); br = a.m('brass', '#7a6232'); ir = a.m('iron', '#2c2e2e'); st = a.m('rust', '#5a3f2e'); a.add(lathe([(.1, .62), (.2, .66), (.27, .8), (.29, .86), (.27, .87), (.22, .76), (.06, .7), (0, .7)], 22, T=Sc(1.35, 1, 1)), c); a.add(lathe([(.14, 0), (.07, .06), (.06, .4), (.1, .64)], 14), c); a.add(rbox(.76, .06, .34, (0, .27, .98), .02), c); a.add(tube([V((0, .24, 1.0)), V((0, .1, 1.06)), V((0, .02, 1.02)), V((0, .01, .96))], [.018, .017, .016, .015], 8), br); [a.add(tube([V((s*.14+d, .2, 1.04)), V((s*.14-d, .2, 1.04))], .009, 5), br) for s in (-1, 1) for d in (.04,)]; a.add(tube([V((.0, .0, .705)), V((.01, -.04, .72)), V((0, -.1, .75))], [.016, .012, .004], 4), st)
def onefish(a, l, T, f1, f2, eye): a.add(loft([[V((l*(u-.5), cos(q)*wy, sin(q)*wz)) for q in [j/10*6.283 for j in range(10)]] for u, wy, wz in ((0, .006, .01), (.12, .022, .036), (.35, .03, .05), (.65, .022, .036), (.88, .008, .013))], T=T), f1); a.add(poly_extrude([(0, -.01), (.085, -.06), (.06, 0), (.085, .06), (0, .01)], .005, T @ Tr(l*.37, 0, 0)), f2); a.add(poly_extrude([(-.05, .04), (.02, .085), (.08, .06), (.09, .03)], .004, T), f2); [a.add(sph(.008, at=(-l*.4, s*.02, .008), seg=6, rings=4, T=T), eye) for s in (-1, 1)]
@asset('fishhang', ground=False, ao=.4)
def _(a): f1 = a.m('fish', '#6d7d76'); f2 = a.m('fish2', '#505f5a'); onefish(a, .46, Tr(0, 0, -.26) @ Ry(-pi/2), f1, f2, a.m('pupil', '#0c0c0a')); a.add(tube([(0, 0, 0), (0, 0, -.1)], .004, 4), a.m('rope', '#8a7a5a'))
@asset('fishbin', ao=.8)
def _(a):
    """дощатый ларь с уловом на льду"""
    w, wd_, wl = wd(a, '#574632'); rr = random.Random(5); f1 = a.m('fish', '#7f8d88'); f2 = a.m('fish2', '#5c6b68'); eye = a.m('pupil', '#0c0c0a'); ice = a.m('glass_ice', '#8fa4a8', .02)
    for s in (-1, 1):
        for k in range(3): a.add(rbox(2.0, .035, .175, (0, s*.48, .1+k*.185), .008), [w, wl, wd_][(k+(s > 0)) % 3]); a.add(rbox(.035, .94, .175, (s*.98, 0, .1+k*.185), .008), [w, wl][k % 2])
        for y in (-1, 1): a.add(rbox(.07, .07, .62, (s*.96, y*.47, .31), .01), wd_)
    bm = box(1.94, .92, .3, (0, 0, .3)); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=7, use_grid_fill=True); displace(bm, .05, 11, 4); a.add(bm, ice)
    for i in range(26): onefish(a, rr.uniform(.32, .5), Tr(rr.uniform(-.75, .75), rr.uniform(-.32, .32), .47+.03*(i % 3)) @ Rz(rr.uniform(-.7, .7)+(pi if i % 2 else 0)) @ Rx(pi/2+rr.uniform(-.3, .3)), f1 if i % 3 else f2, f2, eye)
grp('v2_props3.json', 'win_glass', 'win_lancet', 'lantern', 'relief_cth')
def arch(w, h, n=9):
    """контур стрельчатого проёма шириной w и высотой h (x, z)"""
    r = w; z0 = h-r*.87; L_ = [(-w/2, 0), (w/2, 0)]; L_ += [(-w/2+r*cos(t), z0+r*sin(t)) for t in [k/n*pi/3 for k in range(n+1)]]; L_ += [(w/2+r*cos(t), z0+r*sin(t)) for t in [2*pi/3+k/n*pi/3 for k in range(1, n+1)]]; return L_
def inarch(x, z, w, h): z0 = h-w*.87; return abs(x) <= w/2 and 0 <= z <= z0 or z > z0 and hypot(x+w/2, z-z0) <= w and hypot(x-w/2, z-z0) <= w
def lancet(a, w, h, panes, st, st2):
    p = arch(w, h); q = arch(w+.3, h+.2); q = [(x, z-.08) for x, z in q]; n = len(p)
    for i in range(n):
        j = (i+1) % n; A, B, C, D = [V((c[0], y, c[1])) for c, y in ((p[i], -.02), (p[j], -.02), (q[j], -.1), (q[i], -.1))]; E, F = V((q[i][0], .05, q[i][1])), V((q[j][0], .05, q[j][1])); bm = bmesh.new(); f = [bm.verts.new(c) for c in (A, B, C, D, E, F)]; bm.faces.new((f[0], f[3], f[2], f[1])); bm.faces.new((f[3], f[4], f[5], f[2])); a.add(bm, st if i % 2 else st2)
    a.add(rbox(w+.44, .2, .1, (0, -.06, -.1), .02), st)
@asset('win_glass', ao=.2)
def _(a):
    """витраж 1.0 × 2.6: свинцовая сетка, рыба и волна в круге; спина в +Y"""
    rr = random.Random(4); w, h = 1.0, 2.6; st = a.m('stone', '#8a8274'); st2 = a.m('stone2', '#7a7264'); ld = a.m('lead', '#17191a'); G_ = [a.m('gl%d' % i, c, .42) for i, c in enumerate(('#7a5a1e', '#234a68', '#6a2620', '#2c5a3a', '#8a7a4a', '#1c3550'))]; lancet(a, w, h, 0, st, st2); nx, nz_ = 8, 21; cx, cz = 0, 1.45
    def col(x, z):
        d = hypot(x-cx, z-cz)
        if d < .33:
            f = ((x+.03)/.2)**2+((z-cz-.03)/.09)**2 < 1 or (.13 < x < .25 and abs(z-cz-.03) < (x-.1)*.7); return G_[4] if f else G_[5] if z < cz-.1+.04*sin(x*20) else G_[1]
        if d < .41: return G_[0]
        if abs(x) > w/2-.1: return G_[2 if int(z*4) % 2 else 0]
        return G_[(3, 1, 3, 5)[int((x+z)*4.1+50) % 4]] if int((x-z)*4.1+50) % 5 else G_[2]
    bm = bmesh.new(); N = 34; M_ = 88; vs = {}
    def vv(i, j):
        if (i, j) not in vs: vs[i, j] = bm.verts.new((-w/2+w*i/N, 0, h*j/M_))
        return vs[i, j]
    for i in range(N):
        for j in range(M_):
            if inarch(-w/2+w*(i+.5)/N, h*(j+.5)/M_, w+.03, h+.03): bm.faces.new((vv(i, j), vv(i+1, j), vv(i+1, j+1), vv(i, j+1)))
    fc = {f: col(f.calc_center_median().x, f.calc_center_median().z) for f in bm.faces}; bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.y > 0]); a.add(bm, lambda f: col(f.calc_center_median().x, f.calc_center_median().z)); ln = lambda P_, r=.009: a.add(tube([V((x, -.006, z)) for x, z in P_], r, 4), ld)
    [ln([(cx+R_*cos(t), cz+R_*sin(t)) for t in [k/24*6.283 for k in range(25)]]) for R_ in (.33, .41)]; [ln([(s*(w/2-.1), 0), (s*(w/2-.1), h-.62)]) for s in (-1, 1)]; [ln([(-w/2, z), (w/2, z)], .014) for z in (.45, .95, 2.0)]; ln([(0, 0), (0, cz-.41)]); ln([(0, cz+.41), (0, h-.04)])
    [ln([(s*.4, z), (0, z+.42)], .006) for s in (-1, 1) for z in (.0, .45)]
@asset('win_lancet', ao=.3)
def _(a):
    """узкое окно часовни .7 × 1.7: мутное стекло ромбами, решётка; спина в +Y"""
    st = a.m('stone', '#4c5453'); st2 = a.m('stone2', '#414948'); ld = a.m('lead', '#101414'); g = [a.m('glx%d' % i, c, .5) for i, c in enumerate(('#2c6a54', '#245846', '#357a5c'))]; w, h = .7, 1.75; lancet(a, w, h, 0, st, st2); bm = bmesh.new(); p = arch(w, h); f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in p]); bmesh.ops.triangulate(bm, faces=[f]); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=3, use_grid_fill=True); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.y > 0]); a.add(bm, lambda f: g[int(nz(f.calc_center_median(), 5, 2)*9) % 3]); d = .175
    for s in (-1, 1):
        for k in range(-4, 14):
            P_ = [(s*x, k*d*1.5+(x+w/2)*1.5) for x in [-w/2+w*i/12 for i in range(13)]]; P_ = [q for q in P_ if inarch(q[0], q[1], w, h)]
            if len(P_) > 1: a.add(tube([V((x, -.005, z)) for x, z in P_], .006, 3), ld)
    [a.add(tube([(-w/2, -.02, z), (w/2, -.02, z)], .012, 5), ld) for z in (.4, .85, 1.2)]
@asset('lantern', ao=.4)
def _(a):
    """переносной керосиновый фонарь"""
    ir = a.m('iron', '#3a3d3c'); ir2 = a.m('iron2', '#2a2c2c'); a.add(lathe([(0, 0), (.1, 0), (.105, .015), (.1, .06), (.06, .085), (.045, .1), (0, .1)], 18), ir); a.add(lathe([(.025, .1), (.018, .14), (.022, .19), (.004, .235)], 10), a.m('flame', '#ffb85a', 1)); a.add(lathe([(.045, .3), (.066, .31), (.05, .34), (.03, .36), (.035, .385), (0, .39)], 16), ir); [a.add(tube([V((s*.09, 0, .05)), V((s*.1, 0, .2)), V((s*.055, 0, .325))], .007, 6), ir2) for s in (-1, 1)]; [a.add(tube([V((.058*cos(t), .058*sin(t), .1)), V((.07*cos(t), .07*sin(t), .2)), V((.05*cos(t), .05*sin(t), .31))], .003, 3), ir2) for t in [k*pi/3+.5 for k in range(6)]]; a.add(tube([V((.075*cos(t), .075*sin(t), .2)) for t in [k/14*6.283 for k in range(15)]], .003, 3), ir2); a.add(tube([V((.1*cos(t), .03, .3+.17*sin(t))) for t in [k/12*pi for k in range(13)]], .004, 4), ir2)
@asset('relief_cth', ao=.7)
def _(a):
    """барельеф 3.4 × 1.9 на стене часовни: спящий над волнами; спина в +Y"""
    st = a.m('stone', '#4a5553'); s2 = a.m('stone2', '#39423f'); gr = a.m('jade', '#3d6a58', .06); g2 = a.m('jade2', '#2c5044', .04); bm = box(3.4, .1, 1.9, (0, 0, .95)); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges], cuts=9, use_grid_fill=True); displace(bm, .02, 3, 6); a.add(bm, st); fig(a, 3.5, gr, g2, a.m('eyeg', '#7fd8a8', .6), Tr(0, -.05, .2) @ Sc(1.25, .45, 1.04))
    [a.add(rbox(3.5, .16, .12, (0, -.03, z), .03), s2) for z in (.05, 1.87)]; [a.add(rbox(.13, .16, 1.9, (s*1.68, -.03, .95), .03), s2) for s in (-1, 1)]
    for r_ in range(3): [a.add(tube([V((x0+.17*cos(t)*(1-t*.1), -.06-.02*r_, .2+r_*.12+.09*sin(t)*(1-t*.1))) for t in [k/12*4.6 for k in range(13)]], [.026-.0016*k for k in range(13)], 5), st if r_ % 2 else s2) for x0 in [-1.42+(r_ % 2)*.17+.34*k for k in range(9)] if abs(x0) > .5]
    [a.add(ico(.045, 1, (s*(.75+.23*k), -.06, 1.55-.13*(k % 2))), gr) for s in (-1, 1) for k in range(4)]; [a.add(tube([V((s*(.75+.23*k), -.06, 1.55-.13*(k % 2))), V((s*(.75+.23*k+.23), -.06, 1.55-.13*((k+1) % 2)))], .008, 3), s2) for s in (-1, 1) for k in range(3)]
