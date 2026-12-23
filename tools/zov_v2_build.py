# zov_v2_build.py — дома деревни. Исполняется из zov_v2.py. Размеры, двери и окна — те же, что в HOUSES: столкновения и сюжетные точки не сдвигаются.
grp('v2_build.json', *['house_%d' % i for i in range(len(HOUSES))])
SIDE = {'-y': M.Identity(4), '+y': Rz(pi), '-x': Rz(-pi/2), '+x': Rz(pi/2)}

def slab(sx, sy, sz, at=(0, 0, 0), T=None, open_=()):
    """доска без невидимых граней: open_ — нормали граней, которых нет ('+y' — сторона к стене)"""
    bm = box(sx, sy, sz, at); d = {'+y': V((0, 1, 0)), '-z': V((0, 0, -1)), '+z': V((0, 0, 1)), '-y': V((0, -1, 0)), '+x': V((1, 0, 0)), '-x': V((-1, 0, 0))}
    bm.normal_update(); kill = [f for f in bm.faces if any(f.normal.dot(d[o]) > .9 for o in open_)]
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    return _xf(bm, T) if T is not None else bm
_xf = Z._xf

def window2(a, x, y, z, nrm, lit, rr, trim, wood, glass_l, glass_u, shut, boarded=False):
    """окно: наличники со сливом, утопленное стекло, переплёт 2×3, занавески или тёмная комната, ставни-жалюзи на петлях"""
    T = Tr(x, y, z) @ SIDE[nrm]; O = ('+y',); W, H_ = .92, 1.06; ir = a.m('iron', IRON); sag = rr.uniform(-.012, .012); T = T @ Ry(sag)
    for s in (-1, 1): a.add(slab(.12, .13, H_+.02, (s*(W/2+.05), -.05, 0), T, O), trim)
    a.add(slab(W+.3, .15, .15, (0, -.06, H_/2+.07), T, O), trim); a.add(slab(W+.4, .21, .035, (0, -.09, H_/2+.16), T, O), trim)
    a.add(slab(W+.34, .24, .055, (0, -.1, -H_/2-.03), T, O), trim); a.add(slab(W+.18, .1, .09, (0, -.05, -H_/2-.1), T, O), trim)
    gm = glass_l if lit else glass_u
    if lit:      # стекло светится, занавески темнее и другой формы у каждого окна; изредка кто-то стоит за ними
        a.add(slab(W, .02, H_, (0, -.012, 0), T, O), gm); cu = a.m('lit_c', '#a8672a', .5); cv = a.m('lit_d', '#8a4c1e', .32); k = rr.random(); n = 7
        if k < .8:
            for s in (-1, 1):
                w = W*rr.uniform(.16, .34); tie = rr.random() < .5; up_, lo = [], []
                for i in range(n+1): q = i/n; up_.append(V((s*(W/2-q*w*1.15), -.03-.012*(i % 2), H_/2))); lo.append(V((s*(W/2-q*w*(.5 if tie else 1)), -.03-.012*(i % 2), -H_/2 if not tie else -.12)))
                bm = quadstrip(lo, up_) if s < 0 else quadstrip(up_, lo); a.add(bm, cu)
                if tie: lo2 = [V((p.x+s*w*.02, p.y, -H_/2)) if False else V((s*(W/2-(s*(W/2)-p.x)*s*1.25), p.y, -H_/2)) for p in lo]; a.add(quadstrip(lo2, lo) if s < 0 else quadstrip(lo, lo2), cu)
            a.add(slab(W, .02, .13, (0, -.045, H_/2-.06), T, O) if False else xform(slab(W, .02, .13, (0, -.045, H_/2-.06), None, O), T), cv)
            if False: pass
        # bmesh из quadstrip ещё в местных координатах окна — переносим последние грани
        elif rr.random() < .5: a.add(slab(W, .015, H_*rr.uniform(.25, .5), (0, -.03, H_/2-.16), T, O), cu)
        if rr.random() < .07:
            sil = a.m('dark_sil', '#24140a', .05); sx = rr.uniform(-.14, .14); a.add(sph(.105, .012, .13, at=(sx, -.03, -.02), seg=10, rings=6, T=T), sil); a.add(poly_extrude([(sx-.24, -H_/2), (sx-.22, -.3), (sx-.1, -.19), (sx+.1, -.19), (sx+.22, -.3), (sx+.24, -H_/2)], .015, T @ Tr(0, -.028, 0)), sil)
    else:
        a.add(slab(W, .02, H_, (0, -.012, 0), T, O), gm); cu = a.m('cloth_c', '#4c4a40')
        if rr.random() < .6: a.add(slab(W*.96, .012, H_*rr.uniform(.12, .55), (0, -.026, H_/2-.12), T, O), cu)
    for s in (-1, 1): a.add(slab(.05, .05, H_, (s*(W/2-.025), -.05, 0), T, O), trim)
    a.add(slab(W, .06, .055, (0, -.055, .02), T, O), trim); a.add(slab(W, .05, .05, (0, -.05, H_/2-.025), T, O), trim); a.add(slab(W, .05, .06, (0, -.05, -H_/2+.03), T, O), trim)
    a.add(slab(.032, .045, H_, (0, -.045, 0), T, O), trim)
    for zz in (.29, -.24): a.add(slab(W, .04, .028, (0, -.042, zz), T, O), trim)
    if boarded:
        for k in range(rr.randint(2, 4)): a.add(slab(rr.uniform(1.15, 1.45), .035, rr.uniform(.11, .17), (rr.uniform(-.08, .08), -.15, -.4+k*.29), T @ Ry(rr.uniform(-.2, .2)), O), wood)
    for s in (-1, 1):
        r_ = rr.random()
        if r_ < .14: continue
        op = rr.uniform(.04, .3) if r_ < .84 else rr.uniform(.8, 1.4); S_ = T @ Tr(s*(W/2+.12), -.1, 0) @ Rz(-s*op) @ (Ry(.16*s) @ Tr(0, 0, -.05) if r_ > .95 else M.Identity(4)); w = .46
        for q in (.035, w-.035): a.add(slab(.07, .045, H_+.04, (s*q, 0, 0), S_), shut)
        for zz in (H_/2-.02, 0, -H_/2+.02): a.add(slab(w-.1, .04, .08, (s*w/2, 0, zz), S_), shut)
        for zz in (H_/4, -H_/4):
            for j in range(5):
                if rr.random() > .05: a.add(slab(w-.12, .012, .1, (s*w/2, 0, 0), S_ @ Tr(0, 0, zz+(j-2)*.088) @ Rx(-.55), ('+x', '-x', '+z', '-z')), shut)
        for zz in (.34, -.34): a.add(slab(.18, .02, .03, (s*.08, -.03, zz), S_), ir)
def _curtain_fix(fn):      # занавески строятся в местных координатах: переносим всё, что добавлено без матрицы
    def g(a, x, y, z, nrm, *r, **k):
        T = Tr(x, y, z) @ SIDE[nrm]; o = a.add
        def add(bm, mat, T2=None):
            if mat == a.mats.get('lit_c') and max(abs(v.co.x) for v in bm.verts) < .6 and max(abs(v.co.z) for v in bm.verts) < .6: xform(bm, T)
            return o(bm, mat, T2)
        a.add = add
        try: fn(a, x, y, z, nrm, *r, **k)
        finally: del a.add
    return g
window2 = _curtain_fix(window2)

def gable_roof(a, axis, half, length, h, rh, ov, mats, under, rr, holes=.05, lod=1.0, moss=0.0, sag=.1):
    """кровля из отдельных дранок с напуском: кромки неровные, часть сползла или выпала, конёк чуть провис"""
    run = half+ov; L = sqrt(run*run+(rh+ov*rh/half)**2); ang = atan2(rh, half); Lx = length+.6; ms = a.m('moss', '#343a29'); und2 = a.m('rafter', '#3a2f26')
    dip = lambda p: V((p.x, p.y, p.z-sag*(1-(2*p.x/Lx)**2)))
    for side in (-1, 1):
        B = Tr(0, 0, h+rh) @ ((Rz(pi) if side > 0 else M.Identity(4)) if axis == 'x' else (Rz(pi/2) @ (Rz(pi) if side > 0 else M.Identity(4)))) @ Rx(ang)
        def put(bm, mat, warp=True):
            if warp:
                for v in bm.verts: v.co = dip(v.co)
            a.add(bm, mat, B)
        bm = box(Lx-.1, L, .05, (0, -L/2, -.045)); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.x-e.verts[1].co.x) > 1], cuts=5); put(bm, under)
        eh = .34*lod; rows = max(3, int(L/eh)); eh = L/rows; sd = rr.randint(0, 99)
        for j in range(rows):
            y1 = -(rows-j)*eh-.05; y0 = y1+eh*1.32; x = -Lx/2-rr.uniform(0, .1); lift = .012
            while x < Lx/2:
                w = rr.uniform(.3, .7)*lod*1.25
                if x+w > Lx/2-.1: w = Lx/2-x
                r = rr.random()
                if r > holes*.6:
                    sl = rr.uniform(-.045, .03) if r > holes else -rr.uniform(.08, .2); t = .034+rr.uniform(0, .016); g = .012
                    p = [V((x+g, y1+sl, t+lift)), V((x+w-g, y1+sl+rr.uniform(-.02, .02), t+lift)), V((x+w-g, y0, lift)), V((x+g, y0, lift)), V((x+g, y1+sl, -.012)), V((x+w-g, y1+sl, -.012))]
                    bm = bmesh.new(); v = [bm.verts.new(q) for q in p]; bm.faces.new((v[0], v[1], v[2], v[3])); bm.faces.new((v[4], v[5], v[1], v[0]))
                    
                    mo = moss > 0 and nz(V((x*.6, j*.35*eh, sd)), 1.1, 3) > .42-moss*.6-j*0-(.1 if j < 1 else 0)
                    put(bm, ms if mo else mats[rr.randint(0, len(mats)-1)])
                x += w
        n = int(Lx/.85)      # хвосты стропил под свесом
        for k in range(n+1): put(slab(.075, .55, .13, (-Lx/2+.25+k*(Lx-.5)/n, -L+.3, -.12)), und2)
        put(slab(Lx-.08, .035, .16, (0, -L+.01, -.075)), und2)
        for s in (-1, 1):      # ветровые доски фронтона
            put(slab(.045, L+.03, .2, (s*(Lx/2-.03), -L/2, -.06)), a.m('trim', '#000000'))
    R0 = M.Identity(4) if axis == 'x' else Rz(pi/2); x = -Lx/2-.03
    while x < Lx/2:      # коньковые доски внахлёст
        w = min(rr.uniform(.5, .9), Lx/2+.03-x)
        for s in (-1, 1): bm = slab(w+.05, .2, .03, (0, 0, 0)); xform(bm, Tr(x+w/2, s*.075, h+rh+.045+rr.uniform(0, .012)) @ Rx(-s*ang*.95)); [setattr(v, 'co', dip(v.co)) for v in bm.verts]; a.add(bm, mats[rr.randint(0, len(mats)-1)], R0)
        x += w
    return ang
def gutter(a, p0, p1, r, mat, rr):
    """полукруглый жёлоб с крюками"""
    p0, p1 = V(p0), V(p1); d = (p1-p0).normalized(); s = V((-d.y, d.x, 0)); n = 6
    for f, fl in ((1.0, False), (.82, True)):
        A_ = [p0+s*cos(pi+pi*i/n)*r*f+V((0, 0, sin(pi+pi*i/n)*r*f)) for i in range(n+1)]; B_ = [q+(p1-p0) for q in A_]; a.add(quadstrip(B_, A_) if fl else quadstrip(A_, B_), mat)
    L = (p1-p0).length; k = max(2, int(L/1.6))
    for i in range(k+1): c = p0+d*(L*i/k); a.add(box(.03 if abs(d.x) > .5 else r*2.2, r*2.2 if abs(d.x) > .5 else .03, .02, c+V((0, 0, .004))), mat)
def downpipe(a, x, y, zt, sx, sy, mat):
    a.add(tube([(x, y, zt), (x, y, zt-.12), (x-sx*.2, y-sy*.2, zt-.42), (x-sx*.2, y-sy*.2, .28), (x-sx*.12, y-sy*.12, .14), (x+sx*.12, y+sy*.12, .08)], .045, 7), mat)
    for z in (zt-.7, zt*.5, .6): a.add(cyl(.06, .06, .05, 8, at=(x-sx*.2, y-sy*.2, z)), mat)
def chimney(a, cx, cy, zb, zt, rr, mats, stone, und, w=.7):
    b1, b2 = mats; rows = int((zt-zb)/.135)
    for k in range(rows):
        e = .035*max(0, k-rows+5) if k < rows-1 else .09; n = 3
        for (s, ax) in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
            q = -w/2-e+(.0 if k % 2 else .1)
            while q < w/2+e-.02:
                l = min(.27, w/2+e-q); c = (q+l/2); o = s*(w/2+e-.05)+rr.uniform(-.008, .008)
                if k < rows*.35 or rr.random() > .03: a.add(slab(l-.016, .1, .12, (cx+c, cy+o, zb+k*.135+.066), None, ('+y' if s < 0 else '-y',)) if ax == 0 else slab(.1, l-.016, .12, (cx+o, cy+c, zb+k*.135+.066), None, ('+x' if s < 0 else '-x',)), b1 if rr.random() < .62 else b2)
                q += l
    a.add(box(w-.12, w-.12, rows*.135-.02, (cx, cy, zb+rows*.0675)), und); bm = box(w+.26, w+.26, .08, (cx, cy, zb+rows*.135+.03)); jitter(bm, .015, 5); a.add(bm, stone)
    for s in ((-1, 1) if rr.random() < .55 else (0,)): a.add(lathe([(.12, 0), (.105, .08), (.095, .3), (.115, .33), (.115, .37), (.085, .37), (.08, .1)], 10, T=Tr(cx+s*.16, cy, zb+rows*.135+.06) @ Rx(rr.uniform(-.05, .05)), cap1=False), b1)
def plank_door(a, dx, fy, rr, dr, trim, wood, br, stn, stn2, lit, kind):
    """вход: косяк с карнизом, филёнки или доски на жиковинах, глазок, молоток, щель для писем, порог"""
    ir = a.m('iron', IRON); dk = a.m('door2', mix('#3e2c1e', '#000000', .25)); O = ('+y',)
    for s in (-1, 1): a.add(slab(.15, .17, 2.12, (dx+s*.59, fy, 1.2)), trim); a.add(slab(.19, .2, .16, (dx+s*.59, fy, .22)), trim)
    a.add(slab(1.46, .19, .17, (dx, fy, 2.3)), trim); a.add(slab(1.6, .28, .05, (dx, fy-.03, 2.41)), trim)
    a.add(slab(1.04, .06, 2.08, (dx, fy-.01, 1.2)), dk); T = Tr(dx, fy-.055, 0)
    if rr.random() < .5 or kind in ('doctor', 'post', 'shop'):
        for s in (-1, 1): a.add(slab(.13, .05, 2.0, (s*.44, 0, 1.18), T), dr)
        for z, hh in ((.27, .2), (.98, .16), (1.62, .12), (2.12, .12)): a.add(slab(.76, .05, hh, (0, 0, z), T), dr)
        a.add(slab(.12, .05, 1.8, (0, 0, 1.2), T), dr)
        for s in (-1, 1):
            for z, hh in ((.625, .4), (1.31, .4)): bm = slab(.22, .03, hh-.06, (0, 0, 0)); [setattr(v, 'co', V((v.co.x*(.72 if v.co.y < 0 else 1), v.co.y, v.co.z*(.84 if v.co.y < 0 else 1)))) for v in bm.verts]; a.add(bm, dr, T @ Tr(s*.22, .005, z))
            a.add(slab(.27, .02, .36, (s*.22, .01, 1.87), T), a.m('lit', '#e2a94a', .95) if lit else a.m('unlit', '#1b2b30'))
    else:
        for k in range(6): w = 1.0/6; a.add(slab(w-.012, .045+rr.uniform(0, .012), 2.0+rr.uniform(-.015, .015), (-.5+w*(k+.5), 0, 1.18), T), dr if rr.random() < .7 else wood)
        for z in (.45, 1.85): a.add(slab(.78, .02, .06, (-.1, -.035, z), T), ir); a.add(sph(.035, .02, .035, at=(.27, -.035, z), seg=6, rings=4, T=T), ir); [a.add(sph(.012, at=(-.42+q*.17, -.05, z), seg=5, rings=3, T=T), ir) for q in range(4)]
        a.add(slab(.2, .02, .24, (0, -.03, 1.62), T), a.m('unlit', '#1b2b30')); [a.add(slab(.02, .03, .24, (q*.07, -.035, 1.62), T), ir) for q in (-1, 0, 1)]
    a.add(slab(.09, .02, .2, (.4, -.035, 1.08), T), br); a.add(sph(.038, at=(.4, -.09, 1.1), seg=8, rings=6, T=T), br); a.add(cyl(.016, .016, .06, 6, T=T @ Tr(.4, -.09, 1.1) @ Rx(-pi/2)), br)
    a.add(slab(.24, .015, .06, (-.05, -.035, .98), T), br); a.add(tube([V((-.0+.05*cos(t), -.05, 1.5+.05*sin(t))) for t in [k/8*2*pi for k in range(9)]], .01, 5, T=T), br)
    bm = box(1.56, .62, .17, (dx, fy-.33, .085)); jitter(bm, .015, 3); a.add(bm, stn); bm = box(1.3, .36, .14, (dx, fy-.2, .235)); jitter(bm, .012, 4); a.add(bm, stn2)
def canopy(a, dx, fy, rr, mats, trim, wood, w=1.9, d=.85, z=2.62):
    """навес над входом на гнутых кронштейнах, крыт той же дранкой"""
    T = Tr(dx, fy, z) @ Rx(.42); a.add(slab(w, d, .05, (0, -d/2, 0), T), wood); n = 3
    for j in range(n):
        x = -w/2
        while x < w/2: q = min(rr.uniform(.2, .36), w/2-x); a.add(slab(q-.012, d/n*1.35, .028, (x+q/2, -d+d/n*(j+.5)-.03, .045+.012*rr.random()), T @ Rx(-.03)), mats[rr.randint(0, len(mats)-1)]); x += q
    a.add(slab(w+.04, .04, .1, (0, -d, -.01), T), trim)
    for s in (-1, 1):
        p = [V((dx+s*(w/2-.14), fy-.03, z-.75)), V((dx+s*(w/2-.14), fy-.1, z-.42)), V((dx+s*(w/2-.14), fy-.3, z-.26)), V((dx+s*(w/2-.14), fy-d+.12, z-.34))]; a.add(tube(p, .035, 5), wood); a.add(slab(.07, .06, .85, (dx+s*(w/2-.14), fy-.02, z-.42)), wood); a.add(slab(.06, d-.1, .06, (dx+s*(w/2-.14), fy-d/2, z-.23), None), wood)
def wall_lantern(a, x, y, z, lit):
    ir = a.m('iron', IRON); a.add(tube([(x, y, z+.1), (x, y-.12, z+.2), (x, y-.2, z+.14)], .012, 5), ir); c = V((x, y-.2, z)); a.add(box(.12, .12, .17, c-V((0, 0, .03))), a.m('lamp', '#f6cf70', 1.0) if lit else a.m('unlit', '#1b2b30'))
    for sx in (-1, 1):
        for sy in (-1, 1): a.add(box(.016, .016, .2, c+V((sx*.062, sy*.062, -.03))), ir)
    a.add(lathe([(.1, .07), (.085, .09), (.03, .15), (0, .17)], 8, T=Tr(*c)), ir); a.add(box(.15, .15, .02, c-V((0, 0, .13))), ir)
def firewood(a, x, y, nrm, L, rr):
    """поленница у стены под досочкой"""
    T = Tr(x, y, 0) @ SIDE[nrm]; bk = a.m('bark', '#4d4034'); wd = a.m('wood_l', '#86704e'); rows = 5
    for j in range(rows):
        q = -L/2+(.07 if j % 2 else 0)
        while q < L/2:
            r = rr.uniform(.06, .085); n = 7; bm = cyl(r, r*.94, .38+rr.uniform(-.04, .04), n, T=T @ Tr(q, -.42+rr.uniform(-.03, .03), .09+j*.14) @ Rx(-pi/2) @ Rz(rr.uniform(0, 3))); bm.normal_update(); nd = T.to_3x3() @ V((0, 1, 0)); a.add(bm, lambda f, nd=nd: wd if abs(f.normal.dot(nd)) > .8 else bk); q += r*2.05
    for s in (-1, 1): a.add(slab(.06, .34, .85, (s*(L/2+.06), -.24, .42), T), a.m('wood', WOODD))
    a.add(slab(L+.3, .52, .03, (0, -.27, .9), T @ Tr(0, 0, 0) @ Rx(.12)), a.m('wood', WOODD))
def rainbarrel(a, x, y):
    wd = a.m('wood', WOODD); ir = a.m('iron', IRON); a.add(lathe([(.25, 0), (.31, .25), (.325, .45), (.31, .65), (.265, .88), (.24, .88), (.235, .8), (0, .8)], 14, T=Tr(x, y, .05)), lambda f: a.m('water_d', '#101a1c') if f.calc_center_median().z > .84 and f.normal.z > .9 else wd)
    for z in (.18, .5, .8): a.add(lathe([(.318-.0*z, z), (.334, z+.01), (.334, z+.05), (.318, z+.06)], 14, T=Tr(x, y, 0) @ Sc(1-abs(z-.5)*.16, 1-abs(z-.5)*.16, 1), cap0=False, cap1=False), ir)
def wall_net(a, x, y, z, nrm, rr):
    """сеть с поплавками, развешанная на гвоздях"""
    T = Tr(x, y, z) @ SIDE[nrm]; rp = a.m('net', '#4f4a3a'); fl = a.m('cork', '#8a6b42'); nx, ny = 8, 6; P = lambda i, j: V(((i/nx-.5)*2.4, -.05-.03*sin(i*2.1+j), -(j/ny)*1.35-.22*sin(pi*((i*3/nx) % 1.0))*(1-j/ny*.4)+.05*sin(i*1.7)*j/ny))
    for i in range(nx+1): a.add(tube([P(i, j) for j in range(ny+1)], .006, 3, False, False, T), rp)
    for j in range(ny+1): a.add(tube([P(i, j) for i in range(nx+1)], .006 if j else .013, 3, False, False, T), rp)
    for i in range(0, nx+1, 2): p = P(i, 0); a.add(sph(.05, .05, .035, at=(p.x, p.y-.02, p.z), seg=7, rings=5, T=T), fl)
def wall_ladder(a, x, y, nrm):
    T = Tr(x, y, 0) @ SIDE[nrm] @ Rx(-.12); w = a.m('wood', WOODD)
    for s in (-1, 1): a.add(slab(.05, .07, 2.9, (s*.2, -.42, 1.45), T), w)
    for k in range(8): a.add(cyl(.016, .016, .4, 5, T=T @ Tr(-.2, -.42, .3+k*.34) @ Ry(pi/2)), w)
def buoys(a, x, y, z, nrm, rr):
    T = Tr(x, y, z) @ SIDE[nrm]; rp = a.m('rope', '#7a6a4a'); cs = [a.m('buoy1', '#7d3528'), a.m('buoy2', '#b9b19a'), a.m('buoy3', '#3b5560')]
    for k in range(5): q = -.6+k*.3; l = rr.uniform(.15, .5); a.add(tube([(q, -.05, 0), (q, -.09, -l)], .006, 3, T=T), rp); a.add(lathe([(.02, 0), (.06, .05), (.07, .16), (.045, .25), (.012, .3), (0, .34)], 9, T=T @ Tr(q, -.12, -l-.32)), lambda f, k=k: cs[(k+(1 if .1 < 0 else 0)) % 3])
    a.add(slab(1.5, .04, .07, (0, -.03, 0), T), a.m('wood', WOODD))
def flowerbox(a, x, y, z, nrm, rr):
    T = Tr(x, y, z) @ SIDE[nrm]; a.add(slab(.95, .2, .17, (0, -.22, 0), T), a.m('wood', WOODD)); st = a.m('grass_dry', '#6d6442'); pt = a.m('petal', '#7a4a3e')
    for k in range(13): q = rr.uniform(-.42, .42); h = rr.uniform(.12, .3); e = rr.uniform(-.12, .12); a.add(tube([(q, -.22, .08), (q+e*.4, -.24, .08+h*.7), (q+e, -.28, .08+h*rr.uniform(.6, 1))], [.006, .005, .003], 3, T=T), st); leaf(a, T @ V((q+e, -.28, .08+h*.8)), rnd_dir(rr), .03, pt if k % 3 == 0 else st, rr, True)
def vane(a, x, y, z, rr):
    ir = a.m('iron', IRON); a.add(cyl(.014, .01, 1.0, 5, at=(x, y, z)), ir)
    for g in (0, pi/2): a.add(box(.5, .014, .014, T=Tr(x, y, z+.5) @ Rz(g)), ir)
    T = Tr(x, y, z+.86) @ Rz(rr.uniform(0, 6)); a.add(poly_extrude([(-.34, .0), (-.26, .07), (-.05, .1), (.12, .06), (.3, .13), (.24, .0), (.3, -.12), (.12, -.05), (-.05, -.08), (-.24, -.06)], .015, T), ir)   # рыба

def house2(a, w, d, h=3.2, rh=2.2, wall=None, roof=None, lit=.4, noCh=False, door_dx=0, seed=0, lod=1.0):
    rr = random.Random(seed*31+7); wall = wall or WALLS[rr.randint(0, 3)]; roof = roof or ROOFS[rr.randint(0, 3)]; S2 = random.Random(seed*101+5); O = ('+y',)
    wm = a.m('wall', wall); wm2 = a.m('wall2', mix(wall, '#000000', .16)); wm3 = a.m('wall3', mix(wall, '#d8d0b8', .12)); core = a.m('core', mix(wall, '#000000', .55))
    trim = a.m('trim', mix(wall, '#c9c2b0', .42)); wood = a.m('wood', WOODD); stn = a.m('stone', '#6f7775'); stn2 = a.m('stone2', '#5a6260')
    r1 = a.m('roof', roof); r2 = a.m('roof2', mix(roof, '#000000', .22)); r3 = a.m('roof3', mix(roof, '#8a8a7a', .18)); und = a.m('under', '#1c1816')
    gl = a.m('lit', '#e2a94a', .95); gu = a.m('unlit', '#1b2b30'); shut = a.m('shutter', S2.choice(['#3f4a3c', '#4a3a30', '#3a4250', '#5a4a3a', '#5a322a', '#2f4644'])); dr = a.m('door', S2.choice(['#3e2c1e', '#4a2620', '#2c3a34', '#33302c'])); br = a.m('brass', BRASS); brick = a.m('brick', '#6a4a3e'); brick2 = a.m('brick2', '#58402f'); pipe = a.m('pipe', '#3a3e3e')
    ridge_x = w >= d; style = ['clap', 'batten', 'shake', 'clap', 'half', 'clap', 'shake'][seed % 7] if seed not in (0, 13, 15, 17) else 'clap'
    ang0 = atan2(rh, (d if ridge_x else w)/2)
    a.add(box(w-.1, d-.1, h, (0, 0, h/2)), core)
    if ridge_x: a.add(poly_extrude([(-d/2+.05, h-.2), (d/2-.05, h-.2), (0, h+rh-.32)], w-.1, Rz(pi/2)), core)
    else: a.add(poly_extrude([(-w/2+.05, h-.2), (w/2-.05, h-.2), (0, h+rh-.32)], d-.1), core)
    for side in ('-y', '+y', '-x', '+x'):
        along = side in ('-y', '+y'); span = w if along else d; off = d/2 if along else w/2; S_ = SIDE[side] @ Tr(0, -off, 0); gab = (not along) if ridge_x else along
        for j in range(2):      # цоколь из двух рядов тёсаного камня
            q = -span/2-.12
            while q < span/2+.12:
                l = min(rr.uniform(.35, .85), span/2+.12-q)
                if l < .15: break
                b = slab(l-.022, .2, .235, (q+l/2, -.03-rr.uniform(0, .025), .115+j*.235), None, O); jitter(b, .012, int(q*31+j*7+seed)); a.add(b, stn if rr.random() < .6 else stn2, S_); q += l
        half = span/2; wid = lambda z: span if z <= h else span*max(0, 1-(z-h)/rh)
        top_z = h+(rh if gab else 0); z = .47
        if style == 'batten':      # вертикальные доски с нащельниками
            q = -half; bw = .3
            while q < half-.02:
                l = min(bw, half-q); c = q+l/2; zt = h+(rh*(1-abs(c)/half) if gab else 0)-.03; b = slab(l-.012, .035, zt-.45, (c, -.03-rr.uniform(0, .008), .45+(zt-.45)/2), None, O); a.add(b, [wm, wm, wm2, wm3][rr.randint(0, 3)], S_)
                a.add(slab(.055, .03, zt-.5, (q, -.06, .45+(zt-.5)/2), None, O), wm2 if rr.random() < .8 else wm3, S_); q += l
        elif style == 'shake':      # обшивка «рыбьей» дранкой
            rh_ = .3
            while z < top_z-.1:
                W_ = wid(z+rh_*.6); q = -W_/2+(rr.uniform(-.15, 0))
                while q < W_/2-.02:
                    l = min(rr.uniform(.24, .52), W_/2-q); hh = rh_+rr.uniform(0, .05)
                    b = slab(l-.012, .022, hh, (max(q, -W_/2)+l/2, 0, 0), Tr(0, -.045, z+rh_/2-.02) @ Rx(.1), ('+y', '+z', '+x', '-x')); a.add(b, [wm, wm, wm2, wm3][rr.randint(0, 3)], S_); q += l
                z += rh_
        else:      # горизонтальная обшивка: доски со стыками вразбежку, редкие щели и провисшие концы
            bh = .235; zlim = h if style == 'half' else 99
            while z < top_z-.08:
                W_ = wid(z+bh*.7); q = -W_/2
                if style == 'half' and z > 1.6 and gab is not None: break
                while q < W_/2-.02:
                    l = rr.uniform(1.6, 3.6)
                    if W_/2-q-l < .5: l = W_/2-q
                    tilt = rr.uniform(-.004, .004) if rr.random() > .04 else rr.uniform(-.02, .02); b = slab(l-.012, .03, bh+.035, (0, 0, 0), Tr(q+l/2, -.042, z+bh/2) @ Rx(.085) @ Ry(tilt), ('+y', '+z', '+x', '-x')); a.add(b, [wm, wm, wm2, wm3][rr.randint(0, 3)], S_); q += l
                z += bh
            if style == 'half':      # верх — штукатурка между чёрными брусьями
                pl = a.m('plaster', mix(wall, '#cfc6b0', .35)); a.add(slab(span, .03, h-1.6, (0, -.03, 1.6+(h-1.6)/2), None, O), pl, S_)
                if gab: a.add(tri_fan([V((-half, -.045, h)), V((half, -.045, h)), V((0, -.045, h+rh))]), pl, S_)
                bmz = a.m('beam', '#33281f'); a.add(slab(span+.06, .09, .17, (0, -.05, 1.62), None, O), bmz, S_); a.add(slab(span+.06, .09, .17, (0, -.05, h-.06), None, O), bmz, S_); n = max(2, int(span/1.7))
                for k in range(n+1):
                    q = -half+span*k/n; a.add(slab(.15, .08, h-1.6, (max(-half+.08, min(half-.08, q)), -.048, 1.6+(h-1.6)/2), None, O), bmz, S_)
                    if k < n and (k == 0 or k == n-1): L_ = hypot(span/n, h-1.75); a.add(slab(.11, .07, L_, (0, 0, 0), Tr(q+span/n/2, -.046, 1.6+(h-1.6)/2) @ Ry((1 if k else -1)*atan2(span/n, h-1.75)), O), bmz, S_)
                if gab:
                    for k in (-1, 0, 1): zt = rh*(1-abs(k)*.5); a.add(slab(.14, .07, zt, (k*half*.5, -.055, h+zt/2-.05), None, O), bmz, S_)
        if style != 'half':
            for s in (-1, 1): a.add(slab(.15, .11, h-.42, (s*(half-.03), -.05, .45+(h-.42)/2), None, O), trim, S_)
            if gab: a.add(slab(span+.1, .06, .15, (0, -.075, h-.02), None, O), trim, S_)
            else: a.add(slab(span+.1, .07, .2, (0, -.06, h-.1), None, O), trim, S_)
        if gab:      # слуховое окошко или решётка под коньком
            zc = h+rh*.42
            if (seed+(side in '+y+x')) % 3: 
                a.add(slab(.62, .1, .74, (0, -.06, zc), None, O), trim, S_); a.add(slab(.46, .1, .58, (0, -.07, zc), None, O), und, S_)
                for k in range(6): a.add(slab(.46, .015, .11, (0, 0, 0), Tr(0, -.12, zc-.24+k*.096) @ Rx(-.6)), trim, S_)
            else: a.add(cyl(.36, .36, .1, 14, T=Tr(0, -.02, zc) @ Rx(pi/2)), trim, S_); a.add(cyl(.27, .27, .1, 14, T=Tr(0, -.035, zc) @ Rx(pi/2)), gl if lit >= 1 and seed % 2 else gu, S_); a.add(slab(.04, .05, .54, (0, -.15, zc)), trim, S_); a.add(slab(.54, .05, .04, (0, -.15, zc)), trim, S_)
    ov = .45; length = (w if ridge_x else d)+.5; half = (d if ridge_x else w)/2
    gable_roof(a, 'x' if ridge_x else 'y', half, length, h, rh, ov, [r1, r1, r2, r3], und, rr, lod=1.0 if w*d < 130 else 1.45, moss=[.08, .26, 0, .36, .15, .3, .05][seed % 7], sag=[.05, .12, .08, .17, .1][seed % 5], holes=.05 if lit > 0 else .12)
    dx = door_dx; fy = -d/2-.06; seed in (15, 22, 23) or plank_door(a, dx, fy, rr, dr, trim, wood, br, stn, stn2, lit >= 1, None); seed in (13, 15, 22, 23) or canopy(a, dx, fy, rr, [r1, r2, r3], trim, wood, w=1.9+.3*(seed % 2)); wall_lantern(a, dx+.95, fy-.02, 2.02, lit >= .6)
    # жёлоб и трубы вдоль свесов
    ez = h-ov*rh/half-.1; e = half+ov+.06; Lh = length/2+.28
    for s in (-1, 1):
        if ridge_x: gutter(a, (-Lh, s*e, ez), (Lh, s*e, ez-.05), .075, pipe, rr)
        else: gutter(a, (s*e, -Lh, ez), (s*e, Lh, ez-.05), .075, pipe, rr)
    if ridge_x: downpipe(a, w/2+.1, -e, ez-.04, 0, -1.9, pipe)
    else: downpipe(a, e, -d/2-.1, ez-.04, 1.9, 0, pipe)
    wins = []
    for wx in (-w/2+1.5, w/2-1.5):
        if abs(wx-dx) > 1.45: wins.append((wx, -d/2-.06, '-y'))
    for wx in ((-w/2+1.6, w/2-1.6) if w > 5 else (0,)): wins.append((wx, d/2+.06, '+y'))
    for wy in ((-d/2+1.8, d/2-1.8) if d > 6.5 else (0,)): wins.append((-w/2-.06, wy, '-x')); wins.append((w/2+.06, wy, '+x'))
    for i, (x, y, n) in enumerate(wins):
        window2(a, x, y, 1.85, n, rr.random() < (lit if n == '-y' else lit*.5), rr, trim, wood, gl, gu, shut, boarded=(n == '+y' and rr.random() < .45))
        if n == '-y' and (seed+i) % 3 == 0: flowerbox(a, x, y, 1.15, n, rr)
    if not noCh:
        cx, cy = -w/2+1.2, .5; zb = h+rh*(1-abs(cy if ridge_x else cx)/half)-.5; chimney(a, cx, cy, zb, h+rh+.85+.25*(seed % 3), rr, (brick, brick2) if seed % 4 else (stn, stn2), stn2, und, .66+.08*(seed % 3))
    k = seed % 5      # своя мелочь у каждого двора
    if k == 0: firewood(a, w/2+.02, d*.12, '+x', 1.8, rr)
    if k == 1: wall_net(a, -w/2-.05, d*.05, 2.55, '-x', rr); wall_ladder(a, w/2+.02, d*.28, '+x')
    if k == 2: buoys(a, w/2+.05, -d*.02, 2.5, '+x', rr); rainbarrel(a, -w/2-.4, -d/2+.4)
    if k == 3: wall_ladder(a, -w/2-.02, d*.1, '-x'); firewood(a, 0, d/2+.02, '+y', 2.2, rr)
    if k == 4: rainbarrel(a, w/2+.42, d/2-.6); wall_net(a, w*.0, d/2+.05, 2.5, '+y', rr)
    if seed % 6 == 2: vane(a, w*.3 if ridge_x else 0, 0 if ridge_x else d*.3, h+rh, rr)
def signboard2(a, x, y, z, w, h, col, ink):
    """вывеска на кованых тягах: рама, доски, буквы нечитаемы"""
    fr = a.m('wood', WOODD); ir = a.m('iron', IRON); sg = a.m('sign', col); ik = a.m('ink', ink); n = 3
    for k in range(n): a.add(slab(w, .05, h/n-.008, (x, y, z-h/2+h/n*(k+.5))), sg)
    for s in (-1, 1): a.add(slab(.07, .08, h+.12, (x+s*(w/2+.02), y-.005, z)), fr); a.add(slab(w+.14, .08, .07, (x, y-.005, z+s*(h/2+.02))), fr); a.add(tube([(x+s*w*.36, y, z+h/2+.04), (x+s*w*.36, y+.1, z+h/2+.3)], .012, 5), ir)
    rr = random.Random(int(w*100+z*10)); q = -w/2+.22
    while q < w/2-.2:      # засечные «буквы» из штрихов
        bw = rr.uniform(.09, .16); hh = h*.46; T = Tr(x+q+bw/2, y-.032, z)
        a.add(slab(.028, .014, hh, (-bw/2, 0, 0), T), ik); t = rr.randint(0, 3)
        if t != 1: a.add(slab(.026, .014, hh*(1 if t == 0 else .55), (bw/2, 0, 0 if t == 0 else hh*.2), T), ik)
        for zz in ((0,) if t == 0 else (hh/2-.012, 0) if t == 2 else (hh/2-.012, -hh/2+.012)): a.add(slab(bw, .014, .024, (0, 0, zz), T), ik)
        q += bw+.07 if rr.random() > .14 else bw+.2
def awning2(a, x, y, w, z, depth, cols):
    """полосатая маркиза: ткань провисает между рёбрами, фестоны по краю"""
    n = max(4, int(w/.24)); sw = w/n; ir = a.m('iron', IRON); m = 5; f = lambda q, t: V((x-w/2+q, y-depth*t, z-.36*depth*t-.05*sin(pi*t)-.02*abs(sin(q*3.1))))
    for k in range(n):
        bm = quadstrip([f(k*sw, j/m) for j in range(m+1)], [f((k+1)*sw, j/m) for j in range(m+1)]); a.add(dbl(bm), cols[k % 2]); p, q = f(k*sw, 1), f((k+1)*sw, 1); c = (p+q)/2
        a.add(dbl(tri_fan([p, q, q-V((0, 0, .1)), c-V((0, 0, .17)), p-V((0, 0, .1))])), cols[k % 2])
    for s in (0, w): a.add(tube([f(s, 0)-V((0, 0, .55)), f(s, 1)-V((0, 0, .02))], .014, 5), ir)
    a.add(tube([f(0, 1), f(w, 1)], .016, 5), ir)
Z.window = window2; Z.house_build = house2; Z.signboard = signboard2; Z.awning = awning2
