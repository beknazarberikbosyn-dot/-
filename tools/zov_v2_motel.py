# zov_v2_motel.py — наружность мотеля. Исполняется из zov_v2.py. Начало координат — середина дома (в игре x −51, z −32), фасад смотрит в −Y.
# Стены, пол и потолок внутри строит src/2-world.js (MOTEL); модель надевается на них снаружи и нигде не заходит внутрь: ни в проём двери (x 6.3…7.7, z < 2.05), ни под потолок (z < 2.82).
# Двери номеров выходят на галерею, как в придорожном мотеле, но заколочены: войти и выйти можно только мимо стойки.
grp('v2_motel.json', 'motel_out')
crisp('motel_out')
MHX, MHY = 11.17, 6.17                    # наружные плоскости стен (с запасом на плинтус и карниз внутренних панелей)
MRZ, MRS = 5.0, .3                        # конёк и уклон главной кровли
MCX, MCW, MCF, MCZ, MCS = 7.0, 2.95, -9.05, 4.3, .55   # щипец над входом: ось, полуширина со свесом, перёд, конёк, уклон
main_z = lambda y: MRZ-MRS*abs(y)

def mo_shingles(a, B, Lx, L, mats, rr, eh=.42, holes=.05, moss=.2, sag=.08, keep=None, wmax=.8):
    """скат: дранка с напуском на тёмной подложке. B — матрица ската: x вдоль конька, −y вниз по скату, z — наружу"""
    ms = a.m('moss', '#343a29'); und = a.m('under', '#1c1816'); dip = lambda p: V((p.x, p.y, p.z-sag*(1-(2*p.x/Lx)**2)))
    ok = (lambda p: True) if keep is None else (lambda p: keep(B @ p))
    def put(bm, m):
        for v in bm.verts: v.co = dip(v.co)
        a.add(bm, m, B)
    nx, ny = max(2, int(Lx/.9)), max(2, int(L/.45))
    for i in range(nx):
        for j in range(ny):
            c = V((-Lx/2+Lx*(i+.5)/nx, -L*(j+.5)/ny, 0))
            if ok(c): put(slab(Lx/nx, L/ny, .05, (c.x, c.y, -.045), None, tuple(s for s, e in (('-x', i), ('+x', i < nx-1), ('+y', j), ('-y', j < ny-1)) if e)), und)
    rows = max(3, int(L/eh)); eh = L/rows; sd = rr.randint(0, 99)
    for j in range(rows):
        y1 = -(rows-j)*eh-.05; y0 = min(0, y1+eh*1.3); x = -Lx/2-rr.uniform(0, .1)
        while x < Lx/2:
            w = rr.uniform(.34, wmax)
            if x+w > Lx/2-.12: w = Lx/2-x
            r = rr.random()
            if r > holes*.6 and ok(V((x+w/2, (y0+y1)/2, 0))):
                sl = rr.uniform(-.04, .03) if r > holes else -rr.uniform(.08, .2); t = .046+rr.uniform(0, .018); g = .011
                p = [V((x+g, y1+sl, t)), V((x+w-g, y1+sl+rr.uniform(-.02, .02), t)), V((x+w-g, y0, .012)), V((x+g, y0, .012)), V((x+g, y1+sl, -.012)), V((x+w-g, y1+sl, -.012))]
                bm = bmesh.new(); v = [bm.verts.new(q) for q in p]
                for f in ((0, 1, 2, 3), (4, 5, 1, 0)): bm.faces.new([v[k] for k in f])
                put(bm, ms if nz(V((x*.5, j*.4, sd)), 1.1, 3) > .44-moss*.6-(.1 if j < 2 else 0) else mats[rr.randint(0, len(mats)-1)])
            x += w

def mo_siding(a, S_, q0, q1, z0, top, mats, rr, holes=()):
    """обшивка внахлёст между q0 и q1; top(q) — высота верха, holes — прямоугольники (q0, q1, z0, z1), где обшивки нет"""
    bh = .19; z = z0
    while True:
        cut = [(max(q0, h[0]), min(q1, h[1])) for h in holes if h[2] < z+bh*.6 and h[3] > z+bh*.4 and h[1] > q0 and h[0] < q1]; run = []; q = q0
        for c in sorted(cut): run.append((q, c[0])); q = c[1]
        run.append((q, q1)); done = True
        for b0, b1 in run:
            n = max(1, int((b1-b0)/.2)); xs = [b0+(b1-b0)*k/n for k in range(n+1)]; xs = [x for x in xs if top(x) > z+bh*.75]       # под скатом фронтона доска короче
            if len(xs) < 2: continue
            done = False; q, e = xs[0], xs[-1]
            for x0, sg in ((q, -1), (e, 1)):      # скошенный конец доски под скатом
                x1 = x0
                while abs(x1) < max(abs(b0), abs(b1)) and top(x1) > z+.01: x1 += sg*.02
                if top(x0) < z+bh*2.2 and abs(x1-x0) > .04: P = [V((x0, -.05, z)), V((x1, -.05, z)), V((x0, -.036, top(x0)))]; a.add(tri_fan(P if sg > 0 else [P[0], P[2], P[1]]), mats[0], S_)
            while q < e-.03:
                l = rr.uniform(1.5, 3.4)
                if e-q-l < .5: l = e-q
                a.add(slab(l-.01, .028, bh+.03, (0, 0, 0), Tr(q+l/2, -.035, z+bh/2) @ Rx(.1) @ Ry(rr.uniform(-.003, .003) if rr.random() > .04 else rr.uniform(-.014, .014)), ('+y', '+z', '+x', '-x')), mats[rr.randint(0, len(mats)-1)], S_); q += l
        z += bh
        if done: return

def mo_masonry(a, S_, q0, q1, z0, z1, mats, rr, dep=.13, holes=(), fine=False):
    """облицовка колотым камнем: неровные ряды, у каждого камня свой выступ"""
    z = z0
    while z < z1-.03:
        h = min(rr.uniform(.17, .27), z1-z); h = z1-z if z1-z-h < .1 else h; q = q0
        while q < q1-.02:
            l = min(rr.uniform(.2, .56), q1-q); l = q1-q if q1-q-l < .13 else l
            if not any(q+l/2 > c[0] and q+l/2 < c[1] and z+h/2 > c[2] and z+h/2 < c[3] for c in holes):
                d = dep+rr.uniform(-.025, .035); 
                if fine: b = rbox(l-.018, d, h-.018, (0, -d/2+.02, 0), .02)
                else:      # вдали от глаз хватает скола по краю лица, задней грани нет
                    b = slab(l-.012, d, h-.012, (0, -d/2+.02, 0), None, ('+y',))
                    for v in b.verts:
                        if v.co.y < -.05: v.co.x -= .02*(1 if v.co.x > 0 else -1); v.co.z -= .02*(1 if v.co.z > 0 else -1)
                jitter(b, .008, int(q*91+z*37)); a.add(b, mats[rr.randint(0, len(mats)-1)], S_ @ Tr(q+l/2, 0, z+h/2))
            q += l
        z += h

def mo_window(a, S_, q, z, w, h, rr, trim, state, boards=0):
    """широкое окно номера: рама с импостом и форточкой, занавески складками; state — 'lit' | 'dim' | 'dark'"""
    T = S_ @ Tr(q, 0, z); O = ('+y',); fr = a.m('trim2', '#6e675a'); wood = a.m('wood', WOODD)
    gm = a.m('lit', '#e2a94a', .95) if state == 'lit' else a.m('glow', '#8a6a3c', .4) if state == 'dim' else a.m('unlit', '#1b2b30')
    a.add(slab(w, .02, h, (0, -.03, 0), T, O), gm)
    for s in (-1, 1): a.add(rbox(.11, .12, h+.04, (s*(w/2+.05), -.06, 0), .008, T), trim)
    a.add(rbox(w+.32, .14, .13, (0, -.07, h/2+.07), .008, T), trim); a.add(rbox(w+.4, .19, .035, (0, -.095, h/2+.15), .006, T), trim); a.add(rbox(w+.36, .21, .05, (0, -.105, -h/2-.03), .008, T), trim)
    cu = a.m('lit_c', '#a8672a', .5) if state == 'lit' else a.m('curt_d', '#5a4630', .12) if state == 'dim' else a.m('curtain', '#4c4a40'); n = 9
    for s in (-1, 1):      # складки занавески
        cw = w*(rr.uniform(.3, .4) if state == 'lit' else rr.uniform(.46, .5) if state == 'dim' else rr.uniform(.2, .44)); up_ = [V((s*(w/2-cw*i/n), -.045-.016*(i % 2), h/2)) for i in range(n+1)]; lo = [V((p.x+s*.02*sin(i), p.y-.006, -h/2+.01)) for i, p in enumerate(up_)]
        a.add(quadstrip(lo, up_) if s < 0 else quadstrip(up_, lo), cu, T)
    for s in (-1, 1): a.add(slab(.05, .05, h, (s*(w/2-.02), -.07, 0), T, O), fr)
    for s in (-1, 1): a.add(slab(w, .05, .05, (0, -.07, s*(h/2-.022)), T, O), fr)
    a.add(slab(.045, .06, h, (w*.17, -.075, 0), T, O), fr); a.add(slab(w*.33, .045, .035, (w*.335, -.07, .12), T, O), fr)
    for k in range(boards): a.add(rbox(w+rr.uniform(.25, .45), .035, rr.uniform(.13, .19), (rr.uniform(-.05, .05), -.17, -h*.32+k*h*.62/max(1, boards-1)), .006, T @ Ry(rr.uniform(-.1, .1))), wood)

def mo_room(a, S_, q, num, rr, trim, lit):
    """дверь номера: косяк, филёнки, номер, ручка с замком, коврик, фонарь; поверх — две доски и гвозди"""
    T = S_ @ Tr(q, 0, 0); dr = a.m('door', '#6b352b'); dp = a.m('door2', '#54281f'); br = a.m('brass', BRASS); ir = a.m('iron', IRON); wood = a.m('wood', WOODD); w2 = a.m('wood2', '#5f4a36')
    for s in (-1, 1): a.add(rbox(.12, .15, 2.13, (s*.52, -.07, 1.1), .008, T), trim)
    a.add(rbox(1.22, .17, .15, (0, -.08, 2.2), .008, T), trim); a.add(slab(.92, .04, 2.08, (0, -.03, 1.09), T, ('+y',)), dp); a.add(rbox(1.0, .26, .05, (0, -.12, .07), .01, T), a.m('stone2', '#5a6260'))
    for s in (-1, 1): a.add(rbox(.13, .035, 2.06, (s*.395, -.06, 1.09), .006, T), dr)
    for z, h in ((.19, .24), (.98, .15), (2.05, .13)): a.add(rbox(.68, .035, h, (0, -.06, z), .006, T), dr)
    a.add(rbox(.1, .035, 1.8, (0, -.06, 1.1), .006, T), dr)
    for s in (-1, 1):
        for z, h in ((.605, .56), (1.52, .88)):
            bm = box(.27, .03, h)
            for v in bm.verts:
                if v.co.y < 0: v.co.x *= .72; v.co.z *= .9
            a.add(bm, dr, T @ Tr(s*.19, -.055, z))
    t = text_mesh(str(num), .24, .012); a.add(t, br, T @ Tr(0, -.095, 1.78) @ Ry(.13 if num == 5 else 0))
    a.add(rbox(.06, .015, .2, (.4, -.085, 1.02), .004, T), br); a.add(sph(.036, at=(.4, -.13, 1.04), seg=8, rings=6, T=T), br)
    for z, g in ((.72, .1), (1.42, -.13)):
        a.add(rbox(1.36, .035, .15, (0, 0, 0), .006, T @ Tr(rr.uniform(-.03, .03), -.165, z) @ Ry(g)), wood if z < 1 else w2)
        for s in (-1, 1):
            for e in (-.03, .03): a.add(sph(.013, at=(s*.56+e, -.185, z-s*.56*(sin(g)/cos(g))+e), seg=5, rings=3, T=T), ir)
    bm = box(.8, .45, .018, (0, -.5, .068)); jitter(bm, .006, num); a.add(bm, a.m('rug', '#3d3a30'), T); mo_lantern(a, T @ Tr(-.86, 0, 1.86), lit)

def mo_lantern(a, T, lit):
    """фонарь-колпак на гнутом кронштейне"""
    ir = a.m('iron', IRON); a.add(cyl(.06, .06, .025, 10, T=T @ Rx(pi/2)), ir); a.add(tube([(0, -.02, 0), (0, -.13, .1), (0, -.24, .08), (0, -.25, 0)], .012, 6, T=T), ir)
    a.add(lathe([(.13, -.1), (.125, -.085), (.07, -.02), (.03, .02), (0, .025)], 12, T=T @ Tr(0, -.25, 0), cap0=False), ir); a.add(lathe([(0, -.17), (.045, -.15), (.055, -.1), (.035, -.05), (0, -.04)], 9, T=T @ Tr(0, -.25, 0)), a.m('lamp', '#f6cf70', 1.0) if lit else a.m('unlit', '#1b2b30'))

def mo_ac(a, S_, q, z):
    """кондиционер под окном: короб, решётка, потёк ржавчины"""
    T = S_ @ Tr(q, 0, z); m = a.m('enamel', '#8b8a7c'); dk = a.m('dark_m', '#23282a'); a.add(rbox(.74, .3, .4, (0, -.17, 0), .02, T), m); a.add(slab(.64, .02, .29, (0, -.325, .02), T, ('+y',)), dk)
    for k in range(7): a.add(slab(.64, .035, .012, (0, -.335, -.1+k*.041), T @ Tr(0, 0, 0), ('+y',)), m)
    for s in (-1, 1): a.add(tube([(s*.3, -.02, -.42), (s*.3, -.28, -.2)], .014, 5, T=T), a.m('iron', IRON))
    a.add(slab(.12, .006, .3, (.16, -.056, -.36), T, ('+y',)), a.m('rust', '#5a3524'))

def mo_post(a, x, y, zt, rr, trim):
    """столб галереи: каменная пятка, фаска, подкосы к прогону"""
    st = a.m('stone', '#6f7775'); bm = rbox(.34, .34, .3, (x, y, .19), .03); jitter(bm, .008, int(x*7)); a.add(bm, st); a.add(rbox(.15, .15, zt-.3, (x, y, .3+(zt-.3)/2), .02), trim); a.add(rbox(.23, .23, .07, (x, y, zt-.05), .012), trim); a.add(rbox(.21, .21, .08, (x, y, .4), .012), trim)
    for s in (-1, 1): a.add(tube([V((x+s*.05, y, zt-.55)), V((x+s*.2, y, zt-.33)), V((x+s*.46, y, zt-.03))], .04, 4), trim)

def mo_chair(a, x, y, r):
    """жестяное кресло-«ракушка» на гнутых полозьях"""
    T = Tr(x, y, .05) @ Rz(r); m = a.m('metal', '#4f6a68'); ir = a.m('iron2', '#3a3a38')
    for s in (-1, 1): a.add(tube([(s*.25, .2, .02), (s*.25, -.27, .02), (s*.26, -.3, .1), (s*.27, -.24, .58), (s*.27, .16, .6), (s*.24, .24, .55)], .016, 6, T=T), ir)
    pr = [(-.24, .4), (-.05, .37), (.14, .38), (.22, .5), (.28, .72), (.33, .92)]; n = 6; rows = []
    for j, (yy, zz) in enumerate(pr): rows.append([V(((i/n-.5)*(.5-.07*max(0, j-3)), yy-.05*(2*i/n-1)**2*(j > 2), zz+.05*(2*i/n-1)**2*(j < 3))) for i in range(n+1)])
    for j in range(len(pr)-1): a.add(dbl(quadstrip(rows[j], rows[j+1])), m, T)

def mo_icebox(a, x, y):
    """морозильный ларь со льдом у входа"""
    T = Tr(x, y, .05); m = a.m('enamel', '#a9b2ae'); m2 = a.m('enamel2', '#48707a'); ir = a.m('iron', IRON); a.add(rbox(1.1, .66, 1.45, (0, 0, .82), .03, T), m); a.add(slab(1.0, .58, .1, (0, 0, .05), T), ir)
    a.add(rbox(1.0, .03, .34, (0, -.335, 1.34), .008, T), m2); t = text_mesh('ЛЁД', .26, .008); a.add(t, a.m('neon2', '#9fd8dc', .6), T @ Tr(0, -.36, 1.33))
    for s in (-1, 1): a.add(rbox(.49, .035, .92, (s*.255, -.335, .66), .012, T), m); a.add(tube([(s*.06, -.35, .55), (s*.06, -.39, .58), (s*.06, -.39, .78), (s*.06, -.35, .81)], .012, 5, T=T), a.m('chrome', '#8d9290'))

def mo_trash(a, x, y, rr, lid=True):
    m = a.m('metal2', '#5b6260'); T = Tr(x, y, 0) @ Rz(rr.uniform(0, 6)); a.add(lathe([(.23, 0), (.25, .02), (.255, .25), (.27, .27), (.265, .29), (.275, .5), (.29, .52), (.285, .54), (.295, .76), (.31, .78), (.29, .79), (.28, .5), (0, .45)], 16, T=T), m)
    if lid: a.add(lathe([(.32, .78), (.325, .81), (.2, .88), (0, .9)], 16, T=T @ Tr(.04, 0, .02) @ Rx(.08), cap0=False), m); a.add(tube([(-.07, 0, .9), (-.05, 0, .97), (.07, 0, .97), (.1, 0, .9)], .012, 5, T=T), m)

@asset('motel_out', ao=.85, aod=1.6)
def _(a):
    rr = random.Random(1959); wall = '#7c8a80'; O = ('+y',); F, Bk, L_, R_ = (SIDE[k] @ Tr(0, -d, 0) for k, d in (('-y', MHY), ('+y', MHY), ('-x', MHX), ('+x', MHX)))
    W3 = [a.m('wall', wall), a.m('wall', wall), a.m('wall2', mix(wall, '#000000', .14)), a.m('wall3', mix(wall, '#d8d0b8', .14))]; trim = a.m('trim', '#a89f88'); wood = a.m('wood', WOODD); beam = a.m('beam', '#4a3a2c')
    st = [a.m('stone', '#6f7775'), a.m('stone2', '#5a6260'), a.m('stone3', '#7d7a6c')]; rf = '#453c3a'; RF = [a.m('roof', rf), a.m('roof', rf), a.m('roof2', mix(rf, '#000000', .1)), a.m('roof3', mix(rf, '#8a8a7a', .09))]; pipe = a.m('pipe', '#3a3e3e'); und = a.m('under', '#1c1816'); ir = a.m('iron', IRON)
    RX = [-10.05, -4.95, .15]; WX = [-7.6, -2.5, 2.55]; DX = MCX; OX = 9.55      # двери номеров, окна номеров, вход, окно конторы
    # --- стены: каменный цоколь, обшивка внахлёст, угловые доски; контора у входа — из камня по пояс и выше
    dz = [(x-.58, x+.58, 0, 2.28) for x in RX]+[(x-.98, x+.98, .85, 2.32) for x in WX]; door = (DX-.86, DX+.86, 0, 2.32); ow = (OX-.93, OX+.93, .92, 2.32)
    tz = lambda q: main_z(MHY)-.1
    BW = [(7.5, 1.5, 1.42, 1.22, 'dim', 0), (.6, 1.75, .9, .8, 'dark', 2), (-7.0, 1.7, 1.3, 1.0, 'dark', 0)]; RW = (1.6, 1.65, 1.3, 1.1); LW = (1.2, 1.7, 1.2, 1.0)      # окна двора (первое — комната №3, в игре x −58.5) и торцов
    mo_masonry(a, F, -MHX-.1, 4.35, 0, .42, st, rr, .11, [h for h in dz if h[2] == 0]); mo_siding(a, F, -MHX, 4.35, .42, tz, W3, rr, dz)
    mo_masonry(a, F, 4.35, MHX+.1, 0, 1.0, st, rr, .16, [door]); a.add(rbox(1.72, .22, .07, (5.24, -.09, 1.03), .015, F), st[1]); a.add(rbox(3.36, .22, .07, (9.55, -.09, 1.03), .015, F), st[1]); mo_siding(a, F, 4.35, MHX, 1.06, tz, W3, rr, [door, ow])
    a.add(slab(.12, .1, main_z(MHY)-.5, (4.35, -.05, .45+(main_z(MHY)-.5)/2), F, O), trim)
    hole = lambda q, z, w, h: (q-w/2-.08, q+w/2+.08, z-h/2-.05, z+h/2+.1)      # проём в обшивке под окно
    mo_masonry(a, Bk, -MHX-.1, MHX+.1, 0, .42, st, rr, .11); mo_siding(a, Bk, -MHX, MHX, .42, tz, W3, rr, [hole(*w[:4]) for w in BW])
    gt = lambda q: main_z(q)-.12
    for S_ in (L_, R_):
        mo_masonry(a, S_, -MHY-.1, MHY+.1, 0, .42 if S_ is L_ else 1.0, st, rr, .12); mo_siding(a, S_, -MHY, MHY, .42 if S_ is L_ else 1.0, gt, W3, rr, [hole(*(LW if S_ is L_ else RW))]); a.add(slab(MHY*2+.1, .06, .16, (0, -.07, 2.92), S_, O), trim)
        for s in (-1, 1): a.add(slab(.15, .1, 2.75, (s*(MHY-.02), -.05, 1.75), S_, O), trim)
        a.add(slab(1.1, .1, .62, (0, -.06, 3.75), S_, O), trim); a.add(slab(.94, .1, .46, (0, -.07, 3.75), S_, O), und)      # решётка чердака
        for k in range(5): a.add(slab(.94, .015, .11, (0, 0, 0), Tr(0, -.12, 3.56+k*.095) @ Rx(-.6)), trim, S_)
    for S_ in (F, Bk):
        for s in (-1, 1): a.add(slab(.15, .1, 2.7, (s*(MHX-.02), -.05, 1.75), S_, O), trim)
        a.add(slab(MHX*2, .06, .15, (0, -.065, 3.0), S_, O), trim)
    # --- галерея: бетонный настил с трещинами, столбы, прогон, стропила, тёмная подшивка
    x = -MHX-.35
    while x < MHX+.3:
        w = min(rr.uniform(1.5, 2.1), MHX+.35-x); bm = rbox(w-.02, 2.35, .16, (x+w/2, -MHY-1.17, -.025+rr.uniform(-.006, .006)), .015); a.add(bm, st[1] if rr.random() < .35 else a.m('stone4', '#64675f')); x += w
    a.add(rbox(4.9, 1.0, .15, (DX, -8.95, -.03), .015), a.m('stone4', '#64675f'))
    PY, PZ = -8.0, main_z(8.0)-.22; PXS = [-11.05, -6.25, -1.2, 3.3, 11.05]
    for x in PXS: mo_post(a, x, PY, PZ-.13, rr, trim)
    a.add(rbox(15.1, .13, .2, (-3.65, PY, PZ-.03), .012), beam); a.add(rbox(1.7, .13, .2, (10.35, PY, PZ-.03), .012), beam)
    ang = atan2(MRS, 1)
    for k in range(29):
        x = -11.3+k*.807
        if abs(x-MCX) > 2.6: a.add(slab(.07, 2.55, .12, (0, 0, 0), Tr(x, -MHY-1.2, main_z(MHY+1.2)-.13) @ Rx(ang)), a.m('rafter', '#4a3d30'))
    # --- главная кровля: спереди скат длиннее и накрывает галерею
    Lx = MHX*2+1.1; c = cos(ang); inv = lambda p: not (abs(p.x-MCX) < MCW-.05 and p.y < 0 and MCZ-MCS*abs(p.x-MCX) > main_z(p.y)+.1)
    mo_shingles(a, Tr(0, 0, MRZ) @ Rx(ang), Lx, 8.55/c, RF, rr, .42, .05, .24, .1, inv, .62); mo_shingles(a, Tr(0, 0, MRZ) @ Rz(pi) @ Rx(ang), Lx, 6.75/c, RF, rr, .5, .08, .3, .1, None, .72)
    x = -Lx/2-.03
    while x < Lx/2:
        w = min(rr.uniform(.5, .9), Lx/2+.03-x); d = .1*(1-(2*(x+w/2)/Lx)**2)
        for s in (-1, 1): a.add(slab(w+.05, .24, .03, (0, 0, 0), Tr(x+w/2, s*.1, MRZ+.05-d) @ Rx(-s*ang)), RF[rr.randint(0, 3)])
        x += w
    for s in (-1, 1):      # ветровые доски
        for sd, L in ((0, 8.6), (pi, 6.8)): a.add(slab(.05, L/c, .2, (s*(Lx/2-.02)*(1 if not sd else -1), -L/c/2, -.06), Tr(0, 0, MRZ) @ Rz(sd) @ Rx(ang)), trim)
    fz = main_z(8.55); a.add(slab(15.85, .035, .17, (-3.85, -8.56, fz-.05)), trim); a.add(slab(1.7, .035, .17, (10.85, -8.56, fz-.05)), trim); a.add(slab(Lx, .035, .17, (0, 6.76, main_z(6.76)-.05)), trim)
    gutter(a, (-Lx/2, -8.65, fz-.03), (3.95, -8.65, fz-.07), .075, pipe, rr); gutter(a, (-Lx/2, 6.86, main_z(6.86)-.03), (Lx/2, 6.86, main_z(6.86)-.08), .075, pipe, rr)
    downpipe(a, -11.35, -8.65, fz-.08, 0, -2.6, pipe); downpipe(a, 11.3, 6.86, main_z(6.86)-.1, 0, 2.3, pipe)
    # --- щипец над входом на каменных столбах
    ca = atan2(MCS, 1); cy0, cy1 = MCF, -2.0; Lc = cy1-cy0; kp = lambda p: p.y < -8.45 or p.z > main_z(p.y)-.12
    for s in (-1, 1): B = Tr(MCX, (cy0+cy1)/2, MCZ) @ (Rz(pi/2) if s > 0 else Rz(-pi/2)) @ Rx(ca); mo_shingles(a, B, Lc, MCW/cos(ca), RF, rr, .4, .04, .2, .03, kp, .62)
    y = cy0-.03
    while y < -2.4:
        w = rr.uniform(.45, .8)
        for s in (-1, 1): a.add(slab(.22, w+.05, .03, (0, 0, 0), Tr(MCX+s*.08, y+w/2, MCZ+.045) @ Ry(s*ca)), RF[rr.randint(0, 3)])
        y += w
    gy = MCF+.32; hw = 2.42; ez = MCZ-MCS*hw-.08
    for s in (-1, 1):      # каменные тумбы и парные стойки
        px = MCX+s*2.15; T = Tr(px, gy, 0)
        for q in range(4): mo_masonry(a, T @ Rz(q*pi/2) @ Tr(0, -.2, 0), -.26, .26, 0, 1.05, st, rr, .08, (), True)
        a.add(box(.4, .4, 1.04, (0, 0, .52), T=T), st[1]); a.add(rbox(.66, .66, .08, (0, 0, 1.09), .02, T), st[1])
        for e in (-.12, .12): a.add(rbox(.13, .13, ez-1.2, (e, 0, 1.12+(ez-1.2)/2), .015, T), trim)
        a.add(rbox(.46, .2, .07, (0, 0, ez-.12), .01, T), trim); a.add(rbox(.13, 2.2, .18, (0, 1.1, ez-.02), .012, T), beam)
        a.add(slab(.05, MCW/cos(ca)+.04, .21, (0, -MCW/cos(ca)/2, -.05), Tr(MCX, MCF-.02, MCZ) @ (Rz(pi/2) if s > 0 else Rz(-pi/2)) @ Rx(ca)), trim)
    a.add(rbox(hw*2+.2, .17, .24, (MCX, gy, ez+.04), .015), beam)
    n = 15      # фронтон: вертикальные доски, стойка и подкосы
    for k in range(n): q = -hw+hw*2*(k+.5)/n; zt = MCZ-MCS*abs(q)-.1; a.add(slab(hw*2/n-.012, .04, max(.05, zt-ez), (MCX+q, gy+.02+rr.uniform(0, .008), ez+max(.05, zt-ez)/2)), W3[rr.randint(0, 3)])
    a.add(rbox(.14, .07, MCZ-ez-.15, (MCX, gy-.04, ez+(MCZ-ez)/2), .01), beam)
    for s in (-1, 1): a.add(tube([V((MCX+s*.08, gy-.04, ez+.95)), V((MCX+s*1.35, gy-.04, ez+.25))], .055, 4), beam)
    # вывеска под брусом и лампа над ней
    sz = ez-.31; a.add(rbox(2.5, .06, .4, (MCX, gy-.02, sz), .012), a.m('sign', '#2c3a36')); t = text_mesh('РЕГИСТРАЦИЯ', .27, .01); a.add(t, a.m('neon', '#ffb45a', .85), Tr(MCX, gy-.06, sz))
    for z in (sz-.21, sz+.21): a.add(rbox(2.6, .08, .04, (MCX, gy-.02, z), .006), trim)
    for s in (-1, 1): a.add(rbox(.04, .08, .46, (MCX+s*1.28, gy-.02, sz), .006), trim); a.add(tube([(MCX+s*.9, gy, sz+.2), (MCX+s*.9, gy, ez-.05)], .01, 5), ir)
    # --- вход: косяк, фрамуга, распашные двери со стеклом откинуты к стене
    for s in (-1, 1): a.add(rbox(.14, .2, 2.12, (DX+s*.79, -MHY-.05, 1.09), .01), trim)
    a.add(rbox(1.86, .22, .2, (DX, -MHY-.06, 2.23), .01), trim); a.add(rbox(1.98, .28, .045, (DX, -MHY-.09, 2.35), .01), trim); a.add(rbox(1.42, .3, .035, (DX, -MHY-.12, .06), .008), a.m('brass2', '#7c6a3c'))
    dr = a.m('door', '#6b352b')
    for s in (-1, 1):
        T = Tr(DX+s*.76, -MHY-.2, .05) @ Rz(-s*.16) @ Tr(s*.36, 0, 0)
        for e in (-1, 1): a.add(rbox(.1, .045, 2.02, (e*.3, 0, 1.03), .008, T), dr)
        for z, h in ((.2, .36), (.95, .1), (1.98, .12)): a.add(rbox(.52, .045, h, (0, 0, z), .008, T), dr)
        a.add(slab(.52, .012, .5, (0, 0, .64), T), dr); a.add(slab(.52, .012, .92, (0, 0, 1.46), T), a.m('glow', '#8a6a3c', .4)); a.add(slab(.025, .03, .92, (0, 0, 1.46), T), dr); a.add(tube([(s*.3, -.03, .9), (s*.3, -.08, .93), (s*.3, -.08, 1.2), (s*.3, -.03, 1.23)], .013, 6, T=T), a.m('brass', BRASS))
    a.add(slab(1.3, .7, .02, (DX, -MHY-.75, .068)), a.m('rug', '#3d3a30'))
    mo_window(a, F, OX, 1.62, 1.62, 1.12, rr, trim, 'lit'); t = text_mesh('ОТКРЫТО', .17, .008); a.add(t, a.m('neon3', '#ff5a3a', 1.0), F @ Tr(OX-.22, -.13, 1.93)); mo_lantern(a, F @ Tr(DX-1.2, 0, 1.95), True)
    # --- номера
    for i, x in enumerate(RX): mo_room(a, F, x, 4+i, rr, trim, i == 1)
    for i, x in enumerate(WX): mo_window(a, F, x, 1.6, 1.7, 1.2, rr, trim, ('dark', 'dim', 'dark')[i], 3 if i == 0 else 0); mo_ac(a, F, x+.1, .62)
    mo_chair(a, -3.85, -6.85, .25); mo_chair(a, 1.15, -6.85, -.35); mo_icebox(a, 5.0, -6.72); a.add(lathe([(.09, 0), (.11, .24), (.1, .25), (.09, .1), (0, .06)], 10, T=Tr(1.62, -6.75, .05)), ir)
    # --- восточный торец: окно конторы, счётчик с кабелем, газовые баллоны
    mo_window(a, R_, *RW, rr, trim, 'lit'); mo_lantern(a, R_ @ Tr(-3.6, 0, 2.3), False)
    T = R_ @ Tr(-1.5, 0, 1.5); a.add(rbox(.34, .16, .46, (0, -.1, 0), .015, T), a.m('metal2', '#5b6260')); a.add(cyl(.1, .1, .1, 14, T=T @ Tr(0, -.18, .05) @ Rx(pi/2)), a.m('glass_m', '#26363a')); a.add(tube([(0, -.09, .22), (0, -.09, 1.6), (0, -.2, 1.75)], .018, 6, T=T), ir)
    for k in (0, 1): T = R_ @ Tr(4.0+k*.5, -.38, 0); a.add(lathe([(.19, .02), (.2, .06), (.2, 1.05), (.15, 1.2), (.06, 1.26), (.06, 1.34), (0, 1.35)], 16, T=T), a.m('metal3', '#7a3d30' if False else '#6d6f64')); a.add(tube([(0, 0, 1.34), (0, .15, 1.5), (0, .33, 1.4)], .012, 5, T=T), a.m('brass2', '#7c6a3c'))
    # --- западный торец и двор: глухие заколоченные окна, баки, поленница, лестница
    mo_window(a, L_, *LW, rr, trim, 'dark', 3)
    for q, z, w, h, state, nb in BW: mo_window(a, Bk, q, z, w, h, rr, trim, state, nb)
    firewood(a, -2.6, MHY+.05, '+y', 2.4, rr); mo_trash(a, 4.3, MHY+.5, rr); mo_trash(a, 5.0, MHY+.45, rr, False); wall_ladder(a, -MHX-.05, 1.8, '-x'); rainbarrel(a, 10.75, MHY+.75)
    # --- на крыше: камин, вытяжки, антенна, заплата
    chimney(a, 9.6, 1.4, 3.9, 6.0, rr, (st[0], st[2]), st[1], und, .95)
    for x, y in ((-8.4, 2.4), (-3.1, 2.2), (2.2, -2.6)): z = main_z(y); a.add(cyl(.06, .06, .5, 9, at=(x, y, z-.05)), pipe); a.add(lathe([(.12, .4), (.1, .46), (0, .54)], 10, T=Tr(x, y, z)), pipe)
    T = Tr(-1.5, .3, MRZ-.15) @ Rx(.05); a.add(cyl(.018, .014, 2.1, 6, T=T), ir)
    for k in range(5): a.add(cyl(.007, .007, 1.1-.14*k, 4, T=T @ Tr(-(1.1-.14*k)/2, -.45+k*.22, 1.95) @ Ry(pi/2)), ir)
    a.add(tube([(0, -.5, 1.95), (0, .5, 1.95)], .01, 5, T=T), ir)
    a.add(slab(1.5, 1.1, .03, (0, 0, 0), Tr(-6.3, -4.6, main_z(4.6)-.0) @ Rx(ang) @ Rz(.06) @ Tr(0, 0, .07)), a.m('rust', '#5a3524'))
