# часть генератора v2 (подключается из zov_v2.py): машина Крейна и камни утонувшего города
grp('v2_more.json', 'car', 'bell', 'a5_facade', 'a5_mono_a', 'a5_mono_b', 'a5_mono_c', 'a5_arch', 'a5_fusehouse', 'a5_vat_broken', 'a5_kelp')
for _n in V2['v2_more.json']: Z.SUBD.discard(_n); Z.SUBD2.discard(_n)
CARW = 1.35                                 # колёса на y = ±1.35
def car_f(p):
    """кузов седана одним полем: крылья, покатый капот, кабина с наклонными стёклами, арки колёс"""
    x = np.abs(p.x); y = p.y; z = p.z
    top = .70+.17*sst(-2.12, -1.25, y)+.05*sst(-1.2, -.55, y)-.05*sst(1.35, 2.15, y); w = .885-.10*sst(1.45, 2.2, np.abs(y))+.022*gs(z-.60, .16)-.05*sst(.38, .2, z)
    qx = x-w+.09; qz = np.maximum(z-top+.07, .27-z); qy = np.abs(y)-2.12+.10; d = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qz, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0)-.08
    d = d+.012*sst(.46, .30, x)*sst(-.75, -1.0, y)*sst(top-.1, top, z)+.010*gs(x-.62, .05)*sst(-.7, -1.0, y)*sst(.5, .8, z)*-1          # продавленная середина капота, гребни крыльев
    cx = x-(.80-.30*np.clip(z-.92, 0, .6)); yf = -.80+1.28*(z-.88); yb = 1.38-1.05*(z-.88); c = smax(smax(cx, z-1.445+.055*(x/.7)**2, .07), smax((yf-y)*.62, (y-yb)*.69, .05), .06); d = smin(d, smax(c, .8-z, .02), .035)
    for wy in (-CARW, CARW): rr_ = np.hypot(y-wy, z-.37); d = smin(d, np.maximum(np.abs(rr_-.435)-.018, np.abs(x-.865)-.035), .03); d = smax(d, -np.maximum(rr_-.415, .52-x), .015)
    return d
def car_side(y, z, h=.0):                    # точка борта на высоте z
    a_, b_ = .3, 1.05
    for _ in range(22):
        m = (a_+b_)/2
        if d1(car_f, V((m, y, z))) < 0: a_ = m
        else: b_ = m
    return a_+h
def car_face(x, z, s, h=.0):                 # точка носа/кормы (s = −1 перед)
    a_, b_ = 1.9, 2.4
    for _ in range(22):
        m = (a_+b_)/2
        if d1(car_f, V((x, s*m, z))) < 0: a_ = m
        else: b_ = m
    return s*(a_+h)
@asset('car', ao=.9)
def _(a):
    """седан Крейна: гладкий кузов, хром, стёкла в резинках, колёса с протектором и колпаками, грязь по низу и ржавчина у арок"""
    bd = a.m('enamel', '#7d8a8c'); gl = a.m('glass', '#141f23'); ch = a.m('chrome', '#a9adad'); rb = a.m('rubber', '#141516'); tr_ = a.m('tire', '#17181a'); dk = a.m('dark', '#0e1011'); hl = a.m('headlight', '#ffe9a8', 1.0); tl = a.m('taillight', '#d0352a', .9); ind = a.m('amber', '#c8701e', .15); rr = random.Random(77)
    a.add(mesh_sdf(car_f, (0, -2.3, .10), (1.06, 2.3, 1.56), .024, True, 13000), bd); a.nfn = nfn_of(car_f, False, ('enamel',))
    def tint(p, m):
        if m != 'enamel': return (1, 1, 1)
        x, y, z = p; n = NZ(x, y, z, 2.1, 3); n2 = NZ(x, y, z, 9, 5); mud = max(0, min(1, (.55+.22*n-z)/.28))*(.75+.8*n2); k = 1+.10*n+.05*n2; wy = min(abs(y-CARW), abs(y+CARW)); ru = max(0, min(1, (.055-abs(hypot(wy, z-.37)-.45)+.05*n2)/.05))*max(0, min(1, (n2+.12)*4)); mud = max(0, min(1, mud))
        c = [k*(1-mud*.52), k*(1-mud*.60), k*(1-mud*.70)]; return (c[0]*(1-ru)+.62*ru, c[1]*(1-ru)+.33*ru, c[2]*(1-ru)+.20*ru)
    a.tint = tint; line = lambda pts, r, m, seg=5: a.add(tube(pts, r, seg), m)
    # стёкла: лист точно по кабине, резиновый уплотнитель и хромовая полоска
    def pane(q, out, nu=8, nv=5, rim=.014):
        rows = [[q(i/nu, j/nv) for i in range(nu+1)] for j in range(nv+1)]; bm = grid(rows, False); bm.normal_update(); c = sum((f.normal*f.calc_area() for f in bm.faces), V((0, 0, 0)))
        if c.dot(V(out)) < 0: bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        a.add(bm, gl); e = rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2::-1]]; a.add(tube(e, rim, 6, False, False), rb); o = V(out).normalized()*.008; a.add(tube([p+o for p in e], rim*.45, 5, False, False), ch)
    def yz(x, z, s):                         # лобовое и заднее стекло: по лучу сверху-спереди
        lo, hi = (-1.0, .1) if s < 0 else (1.6, .4)
        for _ in range(24):
            m = (lo+hi)/2
            if d1(car_f, V((x, m, z))) > 0: lo = m
            else: hi = m
        return lo+s*.013
    pane(lambda u, v: (lambda z: (lambda x: V((x, yz(x, z, -1), z)))((u*2-1)*(.70-.14*v)))(.972+.39*v), (0, -1, .7)); pane(lambda u, v: (lambda z: (lambda x: V((x, yz(x, z, 1), z)))((u*2-1)*(.68-.14*v)))(.99+.37*v), (0, 1, .7))
    for s in (-1, 1):
        def side(y0, y1, y2, y3): return lambda u, v: (lambda z, y: V((s*car_side(y, z, .010), y, z)))(.965+.385*v, (y0+(y1-y0)*u)*(1-v)+(y2+(y3-y2)*u)*v)
        pane(side(-.60, .26, -.16, .26), (s, 0, .3), 6, 4, .011); pane(side(.34, 1.06, .34, .74), (s, 0, .3), 5, 4, .011)
        bz = lambda y: .885
        for pts in ([(-.66, .885), (-.66, .6), (-.62, .32)], [(.30, .9), (.30, .6), (.30, .30)], [(1.10, .9), (1.06, .74), (.93, .62)], [(-.62, .325), (-.1, .30), (.30, .30), (.78, .31)]):   # стыки дверей
            P_ = [V((s*car_side(y, z, .0005), y, z)) for (y0, z0), (y1, z1) in zip(pts, pts[1:]) for y, z in [(y0+(y1-y0)*t, z0+(z1-z0)*t) for t in (0, .33, .66, 1)]]; line(P_, .0042, dk, 4)
        line([V((s*car_side(y, .60, .004), y, .60)) for y in [-.90+i*.09 for i in range(20)]], .0085, ch)                   # молдинг
        for y in (.17, .98): z = .76; x = car_side(y, z); line([V((s*x, y-.07, z)), V((s*(x+.03), y-.055, z+.004)), V((s*(x+.032), y+.05, z+.004)), V((s*x, y+.065, z))], .009, ch, 6)
        x = car_side(-.62, .93); line([V((s*x, -.60, .93)), V((s*(x+.09), -.62, .965))], .012, ch, 6); a.add(sph(.062, .034, .044, at=(s*(x+.13), -.625, .985), seg=12, rings=8), ch); a.add(cyl(.036, .036, .006, 12, T=Tr(s*(x+.13), -.59, .985) @ Rx(pi/2) @ Sc(1.4, 1, 1)), gl)
        for y in (-CARW, CARW):                # колесо: шина с протектором, обод, колпак, гайки
            W = Tr(s*.80, y, .36) @ Ry(s*pi/2); a.add(lathe([(.205, -.085), (.30, -.098), (.345, -.085), (.36, -.055), (.36, .055), (.345, .085), (.30, .10), (.215, .088), (.20, .06)], 28, T=W, cap0=False, cap1=False), tr_)
            for k in range(28): g = k*2*pi/28; [a.add(box(.018, .045, .022, (0, 0, 0), T=W @ Rz(g+.05*q) @ Tr(.358, 0, q*.03)), rb) for q in (-1, 1)]
            a.add(lathe([(.214, .055), (.214, .088), (.195, .092), (.18, .070), (.135, .066), (.11, .085), (.055, .102), (0, .106)], 24, T=W, cap0=False), ch)
            for k in range(8): g = k*pi/4; a.add(sph(.017, .010, .006, at=(cos(g)*.158, sin(g)*.158, .068), seg=6, rings=4, T=W @ Rz(0)), dk)
            a.add(cyl(.19, .19, .02, 16, T=W @ Tr(0, 0, -.09)), dk)
        yf = car_face(.60, .635, -1); L_ = Tr(s*.60, yf+.028, .635) @ Rx(pi/2)                                                 # фара: чаша, стекло, ободок
        a.add(lathe([(.112, .0), (.130, .035), (.124, .058), (.106, .055)], 20, T=L_, cap0=False, cap1=False), ch); a.add(lathe([(.108, .046), (.09, .062), (.05, .073), (0, .077)], 18, T=L_, cap0=False), hl); a.add(rbox(.10, .03, .045, (s*.79, car_face(.77, .50, -1)-.004, .50), .008), ind)
        yb = car_face(.62, .635, 1); a.add(rbox(.32, .05, .135, (s*.62, yb-.004, .635), .015), tl); a.add(tube([(s*(.62+q[0]*.165), yb+.018, .635+q[1]*.072) for q in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .008, 5), ch); a.add(rbox(.06, .056, .115, (s*.50, yb-.003, .635), .01), a.m('lens', '#b9b4a4', .1))
        line([V((s*.08, yz(.08, .955, -1)-.012, .95)), V((s*.30, yz(.30, .99, -1)-.013, .975)), V((s*.52, yz(.5, 1.01, -1)-.014, .985))], .006, dk, 4)     # дворники
        for yb_, s_ in ((-2.215, -1), (2.215, 1)): a.add(rbox(.055, .05, .19, (s*.42, yb_+s_*.03, .40), .012), ch)
    for s_, zc in ((-1, .385), (1, .40)):      # бамперы огибают углы
        P_ = [V((x, s_*(2.215-.10*abs(x/.9)**4), zc)) for x in [-.90+i*.15 for i in range(13)]]; P_ = [V((-.915, s_*1.93, zc))]+P_+[V((.915, s_*1.93, zc))]; a.add(tube(P_, .052, 10, sq=.75), ch)
    yf = car_face(0, .60, -1); a.add(rbox(.84, .04, .20, (0, yf+.002, .60), .02), dk); a.add(tube([(q[0]*.43, yf-.022, .60+q[1]*.105) for q in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .011, 6), ch)
    for k in range(6): a.add(tube([(-.42, yf-.022, .52+k*.032), (.42, yf-.022, .52+k*.032)], .0055, 5), ch)
    for k in range(5): a.add(box(.008, .02, .2, (-.28+k*.14, yf-.018, .60)), ch)
    for s_, z in ((-1, .30), (1, .53)): a.add(rbox(.36, .012, .11, (0, s_*2.235 if s_ < 0 else car_face(0, .53, 1)+.012, z if s_ < 0 else .55), .005), a.m('plate', '#cfc9b6')); a.add(rbox(.27, .004, .045, (0, (s_*2.235 if s_ < 0 else car_face(0, .53, 1)+.012)+s_*.007, z if s_ < 0 else .55), .001), a.m('ink', '#23282a'))
    zt = lambda x, y: next(z for z in [1.6-.004*i for i in range(400)] if d1(car_f, V((x, y, z))) < 0)
    for x in (-.70, .70): line([V((x*(1-.05*sst(-1.2, -2.0, y)), y, zt(x*(1-.05*sst(-1.2, -2.0, y)), y)+.0005)) for y in [-.86-.13*i for i in range(9)]], .004, dk, 4)       # кромки капота
    line([V((x, -.86, zt(x, -.86)+.0005)) for x in [-.70+.1*i for i in range(15)]], .004, dk, 4); line([V((x, 1.46, zt(x, 1.46)+.0005)) for x in [-.68+.0971*i for i in range(15)]], .004, dk, 4); line([V((0, y, zt(0, y)+.002)) for y in [-.95-.12*i for i in range(9)]], .006, ch, 4)
    line([V((.78, -.80, .90)), V((.80, -.74, 1.25)), V((.815, -.69, 1.62))], [.006, .004, .002], ch, 4); a.add(box(1.5, 3.9, .05, (0, 0, .27)), dk); a.add(tube([(-.5, 1.7, .26), (-.5, 2.26, .25)], .028, 8), a.m('rust', '#4a3326')); [a.add(tube([(-.78, y, .36), (.78, y, .36)], .035, 6), dk) for y in (-CARW, CARW)]
@asset('bell', ao=.5)
def _(a):
    """настольный звонок: чашка с ободком, кнопка на стержне, лакированное основание на ножках"""
    br = a.m('brass', '#b08f3e'); dk = a.m('wood', '#2b1d14'); ir = a.m('iron', '#2a2a2a'); a.add(lathe([(.088, .006), (.094, .010), (.094, .020), (.086, .027), (.03, .029)], 28), dk); a.add(cyl(.012, .012, .03, 10, at=(0, 0, .025)), ir)
    a.add(lathe([(.070, .036), (.078, .036), (.079, .041), (.074, .047), (.070, .062), (.060, .082), (.042, .097), (.022, .104), (.010, .106)], 32, cap0=False), br); a.add(lathe([(.012, .105), (.012, .109), (.005, .111), (.005, .124), (.013, .126), (.014, .131), (.008, .135), (0, .1355)], 14), br)
    for k in range(3): g = k*2.094+.4; a.add(sph(.010, .010, .007, at=(cos(g)*.07, sin(g)*.07, .005), seg=8, rings=5), ir)
@asset('a5_facade', ground=False, ao=.7)
def _(a):
    """фасад 7 × 4.6 м, падающий целиком: доски внахлёст с рваным верхом, окна с переплётом и битым стеклом, выбитая дверь, каркас и дранка с изнанки; ось — нижняя кромка"""
    rr = random.Random(93); wl = '#80745e'; ms = [a.m('wall', wl), a.m('wall2', mix(wl, '#000000', .16)), a.m('wall3', mix(wl, '#d8d0b8', .14)), a.m('wall4', mix(wl, '#3c4a40', .25))]; tr = a.m('trim', '#b8ae96'); wd_ = a.m('wood', WOODD); w2 = a.m('woodl', '#6e5a40'); gl = a.m('glass', '#16242a'); ir = a.m('iron', '#38302a')
    hs = [(-2.7, -1.7, 1.2, 2.3), (1.7, 2.7, 1.2, 2.3), (-.6, .6, 0, 2.2), (-2.0, -1.1, 3.0, 3.9), (1.1, 2.0, 3.0, 3.9)]; top = lambda x: 4.55-.55*max(0, sin(x*1.3+1))-.22*abs(sin(x*4.1)); z = .02; bh = .175; k = 0
    while z < 4.6:
        seg = [(-3.5, 3.5)]
        for a0, a1, b0, b1 in hs:
            if b0-.05 < z+bh/2 < b1+.05: seg = [q for u, v in seg for q in ([(u, v)] if a1 <= u or a0 >= v else [(u, a0), (a1, v)]) if q[1]-q[0] > .05]
        for u, v in seg:
            x = u
            while x < v-.02:
                e = min(v, x+rr.uniform(1.1, 2.6)); e = v if v-e < .3 else e; c = (x+e)/2
                if z+bh < top(c)+rr.uniform(-.1, .12) and rr.random() > .035:
                    dz = [rr.uniform(-.006, .006) for _ in range(2)]; bm = box(e-x-.006, .022, bh+.03, (0, 0, 0)); bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=M.Rotation(.09, 3, 'X')); bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=M.Rotation(rr.gauss(0, .006), 3, 'Y')); a.add(bm, ms[rr.choice((0, 0, 0, 1, 2, 3))], Tr(c, -.062, z+bh/2+dz[0]))
                    for xn in (x+.05, e-.05): a.add(cyl(.006, .006, .006, 5, T=Tr(xn, -.076, z+.05) @ Rx(pi/2)), ir)
                x = e
        z += bh; k += 1
    for x0, x1, z0, z1 in hs:
        w = x1-x0; h = z1-z0; c = (x0+x1)/2
        for x in (x0-.05, x1+.05): a.add(rbox(.12, .045, h+.14, (x, -.095, (z0+z1)/2), .006), tr)
        a.add(rbox(w+.32, .06, .13, (c, -.10, z1+.09), .006), tr); a.add(rbox(w+.40, .10, .035, (c, -.115, z1+.17), .006), tr)
        if z0 > 0:
            a.add(rbox(w+.34, .13, .05, (c, -.115, z0-.05), .008), tr); a.add(rbox(w+.2, .035, .10, (c, -.09, z0-.12), .005), tr)
            for x in (x0+.03, c, x1-.03): a.add(rbox(.045 if x != c else .028, .04, h, (x, -.03, (z0+z1)/2), .004), tr)
            for zz in (z0+.03, z0+h/2, z1-.03): a.add(rbox(w, .045, .05 if zz != z0+h/2 else .06, (c, -.03, zz), .004), tr)
            for i in range(2):
                for j in range(2):             # уцелевшие углы стекла
                    xa = x0+.05+i*w/2; za = z0+.05+j*h/2; ww = w/2-.08; hh = h/2-.08
                    if rr.random() < .35: a.add(box(ww, .006, hh, (xa+ww/2, -.02, za+hh/2)), gl); continue
                    for q in range(2): qx, qz = rr.choice((0, 1)), rr.choice((0, 1)); b = bmesh.new(); vs = [b.verts.new((xa+(ww if qx else 0)+(-1 if qx else 1)*u, -.02, za+(hh if qz else 0)+(-1 if qz else 1)*v)) for u, v in ((0, 0), (rr.uniform(.12, .3), 0), (rr.uniform(.05, .12), rr.uniform(.08, .16)), (0, rr.uniform(.12, .36)))]; b.faces.new(vs); a.add(dbl(b), gl)
        else: a.add(rbox(w+.1, .20, .07, (c, -.06, .035), .01), w2); [a.add(rbox(.09, .02, .035, (x0+.0, -.12, zz), .004), ir) for zz in (.5, 1.7)]
    xs = [-3.44+i*.55 for i in range(13)]                                   # изнанка: стойки, обвязки, раскосы, остатки дранки
    for x in xs:
        cut = [(b0, b1) for a0, a1, b0, b1 in hs if a0-.04 < x < a1+.04]; z0 = .1; T_ = top(x)-.05
        for b0, b1 in cut+[(T_, 9)]:
            if min(b0, T_)-z0 > .1: a.add(rbox(.055, .13, min(b0, T_)-z0, (x+rr.gauss(0, .01), .035, (z0+min(b0, T_))/2), .005), wd_)
            z0 = b1
    for z_, x0, x1 in ((.06, -3.5, -.62), (.06, .62, 3.5), (2.62, -3.5, 3.5), (2.72, -3.5, 3.5)): a.add(rbox(x1-x0, .14, .09, ((x0+x1)/2, .035, z_), .006), wd_)
    for q in ([(-3.3, .06, .2), (-2.85, .06, 2.5)], [(3.3, .06, .2), (2.85, .06, 2.5)], [(-.9, .06, 2.8), (.7, .06, 4.1)]): a.add(tube(q, .045, 5), w2)
    for i in range(46): x = rr.uniform(-3.2, 2.6); z_ = .25+int(rr.random()*42)*.098; L = rr.uniform(.4, 1.3); (z_ < top(x)-.3 and not any(a0-L < x < a1 and b0-.05 < z_ < b1+.05 for a0, a1, b0, b1 in hs)) and a.add(box(L, .010, .035, (x+L/2, .105, z_), T=None), w2)
# ---------------- камни утонувшего города: неправильная кладка, что скручивается вместе с башней; швы, сколы, ил у подножия, ушедшие в камень знаки
def d1a(fn, v): return float(fn(F(np.array([v[0]]), np.array([v[1]]), np.array([v[2]])))[0])        # как d1, но без зеркальной симметрии
def nrma(fn, v, e=.004): g = V([d1a(fn, v+q)-d1a(fn, v-q) for q in (V((e, 0, 0)), V((0, e, 0)), V((0, 0, e)))]); return g.normalized() if g.length > 1e-9 else V((0, 0, 1))
def ontoa(fn, v, h=0.0, it=7):
    v = V(v)
    for _ in range(it): v = v-nrma(fn, v)*(d1a(fn, v)-h)
    return v
def cyclo_f(prof, seed, seg, twist, lean, sc=1.):
    rr = random.Random(seed); H_ = prof[-1][1]; rs = np.array([q[0] for q in prof]); zs = np.array([q[1] for q in prof]); cr = [rr.uniform(.86, 1.12) for _ in range(seg)]; cz = [0.]
    while cz[-1] < H_: cz.append(cz[-1]+rr.uniform(.055, .10)*max(H_, 7))
    off = [rr.uniform(0, 1) for _ in cz]; nb = [rr.randint(4, 7) for _ in cz]; bump = [[rr.uniform(-.05, .05) for _ in range(8)] for _ in cz]; cza = np.array(cz)
    def f(p):
        t = np.clip(p.z/H_, 0, 1); x = p.x-lean[0]*t**2; y = p.y-lean[1]*t**2; an = np.arctan2(y, x)-twist*t; r = np.hypot(x, y)+1e-6; R = np.interp(p.z, zs, rs); u = (an/(2*pi) % 1.)*seg; i = np.floor(u).astype(int) % seg; g = u-np.floor(u); c0 = np.array(cr)[i]; c1 = np.array(cr)[(i+1) % seg]
        sec = (c0*(1-g)+c1*g)*(.30+.70*cos(pi/seg)/np.cos((g-.5)*2*pi/seg)); d = (r-R*sec)*.86; k = np.clip(np.searchsorted(cza, p.z)-1, 0, len(cz)-1); zb = np.abs(p.z-cza[k]); zt = np.abs(np.append(cza, 1e3)[k+1]-p.z); m = np.minimum(R, 1.2)
        v = ((an/(2*pi)+np.array(off)[k]) % 1.)*np.array(nb)[k]; j = np.floor(v).astype(int); e = np.minimum(v-j, 1-(v-j))/np.array(nb)[k]*2*pi*R; sm = np.minimum(np.minimum(zb, zt), e); d = d+.12*sc*np.exp(-(sm/(.075*sc+.03))**2)*np.clip(m, .15, 1); d = d-np.array(bump)[k, j % 8]*sc*np.clip(m, .2, 1)
        n = np.sin(p.x*2.3+seed)*np.sin(p.y*2.7+1.3)*np.sin(p.z*1.9+seed*.7); n2 = np.sin(p.x*6.1+p.z*2.2)*np.sin(p.y*5.3-p.z*3.1+seed)*np.sin(p.z*6.7+p.x*1.7); d = d+.07*sc*n+.032*sc*n2; return smax(d, p.z-H_, .2*sc)
    return f, rr, H_
def cyclopean2(a, prof, seed, seg=9, twist=.0, lean=(0, 0), glyph=6, tris=5200):
    f, rr, H_ = cyclo_f(prof, seed, seg, twist, lean, max(.55, min(1., prof[-1][1]/14))); st = a.m('stone', '#24453e'); gy = a.m('glyph', '#58e0a8', .85); ba = a.m('barn', '#7f9486'); wd_ = a.m('weed', '#2f4a30'); R = max(q[0] for q in prof)*1.25+max(abs(lean[0]), abs(lean[1])); h = max(.085, H_/118)
    a.add(mesh_sdf(f, (-R, -R, -h*.5), (R, R, H_+.3), h, False, tris), st); nf = nfn_of(f, False, ('stone',)); old = getattr(a, 'nfn', None); a.nfn = nf
    def tint(p, m):
        if m != 'stone': return (1, 1, 1)
        x, y, z = p; n = NZ(x, y, z, .55, seed % 17); n2 = NZ(x, y, z, 2.3, 5); w = max(0, min(1, (H_*.17+n*3-z)/(H_*.10))); k = .92+.75*n+.35*n2; return (k*(1-.15*w), k*(1+.04*w), k*(1-.30*w))
    a.tint = tint
    for i in range(glyph):                    # знаки: ломаная, дуга и точки, утопленные в грань
        z = H_*rr.uniform(.14, .80); t = rr.uniform(0, 6.28); g_ = rr.uniform(.35, .75)*max(.6, H_/16); c0 = V((lean[0]*(z/H_)**2, lean[1]*(z/H_)**2, 0)); dr = V((cos(t), sin(t), 0)); td = V((-sin(t), cos(t), 0)); Pj = lambda u, v: ontoa(f, c0+dr*float(np.interp(z+v, [q[1] for q in prof], [q[0] for q in prof]))+td*u+V((0, 0, z+v)), -.012)
        a.add(tube([Pj(u*g_, v*g_) for u, v in ((-.5, -.6), (-.3, -.35), (-.1, -.1), (-.22, .2), (-.35, .5), (0, .6), (.3, .7))], .032*g_+.012, 5), gy); a.add(tube([Pj(cos(q*.42+1)*.45*g_+.2*g_, sin(q*.42+1)*.45*g_-.1*g_) for q in range(9)], .028*g_+.012, 5), gy); a.add(sph(.055*g_+.02, at=Pj(.25*g_, -.1*g_), seg=8, rings=6), gy)
    for i in range(46):                       # морские жёлуди гроздьями и водоросли у подножия
        z = rr.uniform(.05, H_*.30)**1.0; t = rr.uniform(0, 6.28); p = ontoa(f, V((cos(t)*R*.8, sin(t)*R*.8, z)), 0, 8); q = rr.uniform(.04, .10)
        if abs(d1a(f, p)) < .05: n = nrma(f, p); a.add(lathe([(q, -.02), (q*.85, q*.4), (q*.55, q*.8), (q*.4, q*.78), (q*.3, q*.5)], 7, T=Tr(p.x, p.y, p.z) @ V((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4(), cap0=False), ba)
    for i in range(16):
        z = rr.uniform(.1, H_*.20); t = rr.uniform(0, 6.28); p = ontoa(f, V((cos(t)*R*.8, sin(t)*R*.8, z)), 0, 8); L = rr.uniform(.4, 1.1); td = V((-sin(t), cos(t), 0)); dr = V((cos(t), sin(t), 0)); rows = [[p+dr*(.03+.05*sin(k*1.3+i))+td*((u-.5)*.13*(1-k/7)+.05*sin(k*.9+i))-V((0, 0, L*k/6)) for u in (0, .5, 1)] for k in range(7)]
        if p.z-L > -.1: a.add(dbl(grid(rows, False)), wd_)
@asset('a5_mono_a', ao=.9, aod=.5)
def _(a): cyclopean2(a, [(2.2, 0), (1.9, 5), (1.45, 11), (.9, 15.5), (.12, 17)], 101, 8, 1.1, (1.6, .4), 9)
@asset('a5_mono_b', ao=.9, aod=.5)
def _(a): cyclopean2(a, [(3.4, 0), (3.1, 2.4), (2.5, 2.6), (2.3, 6), (3.0, 6.3), (2.7, 8.2), (.5, 9)], 102, 10, .5, (0, .8), 9)
@asset('a5_mono_c', ao=.9, aod=.5)
def _(a): cyclopean2(a, [(1.1, 0), (1.35, 3), (.8, 6), (1.5, 8.2), (1.0, 8.8), (.1, 9.4)], 103, 7, 2.3, (-1.4, 0), 6)
@asset('a5_fusehouse', ao=.8)
def _(a):
    """дом Грейхейвена, сквозь который проросла башня"""
    b = Z.A('t'); cyclopean2(b, [(2.3, 0), (2.0, 3), (1.5, 7), (.7, 10), (.1, 11)], 105, 8, 1.4, (1.2, -.6), 7, 4200); T = Tr(1.3, .6, -.2); f0 = cyclo_f([(2.3, 0), (2.0, 3), (1.5, 7), (.7, 10), (.1, 11)], 105, 8, 1.4, (1.2, -.6), max(.55, 11/14))[0]; a.nfn = nfn_of(lambda p: f0(F(p.x-1.3, p.y-.6, p.z+.2)), False, ('c_stone',)); tb = b.tint
    a.tint = lambda p, m: tb((p[0]-1.3, p[1]-.6, p[2]+.2), 'stone') if m == 'c_stone' else (1, 1, 1)
    for mn, col, em in b.ml: a.m('c_'+mn, col, em)
    ids = [a.mats['c_'+x[0]] for x in b.ml]; b.bm.faces.ensure_lookup_table(); a.add(b.bm, lambda f: ids[f.material_index], T); ruin(a, 7, 6, 4.6, '#6e6a5c', 104)
@asset('a5_arch', ao=.9, aod=.5)
def _(a):
    """арка, чьи опоры стоят под разными углами: каменная лента переворачивается, пока идёт поверху"""
    N_ = 40; C = []; U_ = []; W_ = []; w_ = []
    for i in range(N_+1): t = i/N_; an = pi*t; tw = t*pi; C.append((-cos(an)*6.2, sin(t*2*pi)*1.5, sin(an)**.8*9.5-(.6 if i in (0, N_) else 0))); v = V((-cos(an), 0, sin(an))); e = V((0, 1, 0)); U_.append(tuple(e*cos(tw)+v*sin(tw))); W_.append(tuple(v*cos(tw)-e*sin(tw))); w_.append(1.25+.5*abs(cos(an)))
    C, U_, W_, w_ = np.array(C), np.array(U_), np.array(W_), np.array(w_)
    def f(p):
        sh = np.shape(p.x); P = np.stack([np.ravel(p.x), np.ravel(p.y), np.ravel(p.z)], 1).astype(np.float64); out = np.empty(len(P))
        for q in range(0, len(P), 60000):
            Q = P[q:q+60000]; A_, B_ = C[:-1], C[1:]; ab = B_-A_; L2 = (ab**2).sum(1); t = np.clip(((Q[:, None, :]-A_[None])*ab[None]).sum(2)/L2[None], 0, 1); D = ((Q[:, None, :]-A_[None]-t[..., None]*ab[None])**2).sum(2); k = D.argmin(1); r = np.arange(len(Q)); tt = t[r, k]; g = lambda X: X[k]*(1-tt)[:, None]+X[k+1]*tt[:, None]; d = Q-g(C); u = (d*g(U_)).sum(1); v = (d*g(W_)).sum(1); w = w_[k]*(1-tt)+w_[k+1]*tt
            s = (k+tt)/N_*13; e = np.minimum(s-np.floor(s), 1-(s-np.floor(s)))*1.9; b = np.sin(np.floor(s)*12.9)*.07; qx = np.abs(u)-w*(1+b)+.22; qy = np.abs(v)-w*.62*(1+b)+.22; o = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2)+np.minimum(np.maximum(qx, qy), 0)-.22; o = o+.11*np.exp(-(e/.10)**2)+.05*np.exp(-((np.abs(u)-w*.72)/.05)**2)
            o = o+.06*np.sin(Q[:, 0]*2.3)*np.sin(Q[:, 1]*2.9+1)*np.sin(Q[:, 2]*2.1)+.028*np.sin(Q[:, 0]*6.3+Q[:, 2]*2)*np.sin(Q[:, 1]*5.7)*np.sin(Q[:, 2]*6.1); out[q:q+60000] = np.maximum(o, -.6-Q[:, 2])
        return out.reshape(sh)
    st = a.m('stone', '#24453e'); gy = a.m('glyph', '#58e0a8', .85); a.add(mesh_sdf(f, (-8.6, -3.6, -.7), (8.6, 3.6, 11.4), .15, False, 5600), st); a.nfn = nfn_of(f, False, ('stone',)); a.tint = lambda p, m: (lambda n, n2, w: ((.92+.75*n+.35*n2)*(1-.15*w), (.92+.75*n+.35*n2)*(1+.04*w), (.92+.75*n+.35*n2)*(1-.3*w)))(NZ(*p, .5, 4), NZ(*p, 2.3, 5), max(0, min(1, (2.2-p[2])/1.5))) if m == 'stone' else (1, 1, 1)
    for i in range(3, N_-2, 3):
        c, u, v, w, n = V(C[i]), V(U_[i]), V(W_[i]), w_[i], (V(C[i+1])-V(C[i-1])).normalized()
        for s in (-1, 1):
            b = c+v*(s*w*.62); Pj = lambda x, y: ontoa(f, b+u*x+n*y, -.012); a.add(tube([Pj(x, y) for x, y in ((-.45, -.18), (-.2, .16), (.05, -.12), (.3, .2), (.48, -.05))], .034, 5), gy); (i % 2) and a.add(sph(.06, at=Pj(0, .32), seg=8, rings=6), gy)
@asset('a5_vat_broken', ao=.8)
def _(a):
    """разбитый бак: рваный край толстого стекла с трещинами, гнутые латунные стойки, вытекший раствор, осколки"""
    br = a.m('brass', '#8a6e36', .04); dk = a.m('iron', '#24292a'); gl = a.m('glass', '#86aba3', .12); ed = a.m('glint', '#cfe6de', .35); sl = a.m('slime', '#3f9a6c', .45); rr = random.Random(61); a.add(lathe([(.62, 0), (.66, .03), (.66, .06), (.61, .10), (.60, .16), (.54, .22), (.54, .34), (.58, .36), (.58, .40), (.53, .42)], 30), lambda f: dk if f.calc_center_median().z < .2 else br); riv_ring(a, .585, .36, 18, dk, .015)
    N_ = 54; hp = [.10+.60*max(0, sin(i/N_*6.283*1.5+1.1))**2+.34*abs(((i*7) % 11)/11-.5)+(.0 if i % 9 else .22) for i in range(N_)]; hp = [max(.05, h if (i//6) % 4 != 1 else h*.35) for i, h in enumerate(hp)]; pt = lambda i, r, z: V((cos(i/N_*6.283)*r, sin(i/N_*6.283)*r, z))
    for r, fl in ((.505, False), (.480, True)): a.add(grid([[pt(i, r, .36+hp[i]*k/4) for i in range(N_)] for k in range(5)], True, fl), gl)
    a.add(grid([[pt(i, .505, .36+hp[i]) for i in range(N_)], [pt(i, .480, .36+hp[i]) for i in range(N_)]], True, False), ed)
    for i in range(7): k = rr.randint(0, N_-1); a.add(tube([pt(k+q*.7*(1 if i % 2 else -1), .5075, .36+hp[k % N_]*(1-q*.22)) for q in range(5)], [.0028, .0025, .002, .0016, .0006], 3), ed)
    a.add(lathe([(0, .44), (.30, .438), (.44, .444), (.482, .456)], 24, cap0=False, cap1=False), sl)
    for k in range(6): t = k/6*2*pi+.2; b = rr.uniform(-.25, .35); L = rr.choice((.5, .9, 1.35, 1.7)); a.add(tube([(cos(t)*.545, sin(t)*.545, .38), (cos(t)*.545, sin(t)*.545, .38+L*.5), (cos(t+b*.3)*(.55+abs(b)*.2), sin(t+b*.3)*(.55+abs(b)*.2), .38+L*.8), (cos(t+b)*(.56+abs(b)*.9), sin(t+b)*(.56+abs(b)*.9), .38+L)], .019, 7), br)
    a.add(lathe([(.51, .78), (.548, .79), (.548, .83), (.51, .84)], 28, cap0=False, cap1=False, rf=lambda an, z: 1+.02*sin(an*3)), br)
    for i in range(5): t = -1.3+i*.52; s_ = rr.uniform(.7, 1.2); a.add(tube([(cos(t)*.50, sin(t)*.50, .46), (cos(t)*.565, sin(t)*.565, .425), (cos(t+.03)*.59, sin(t+.03)*.59, .33), (cos(t)*.615, sin(t)*.615, .20), (cos(t-.02)*.66, sin(t-.02)*.66, .10), (cos(t)*.70, sin(t)*.70, .015)], [.05*s_, .045*s_, .032*s_, .026*s_, .034*s_, .05*s_], 8), sl)
    for q, (cx, cy, r) in enumerate(((.82, -.30, .42), (.95, .20, .30), (.55, -.72, .25))): rows = [[V((cx+cos(k/18*6.283)*r*u*(1+.18*sin(k*1.1+q)), cy+sin(k/18*6.283)*r*u*(1+.16*sin(k*.9+q)), .018*(1-u**3)+.001)) for k in range(18)] for u in (.02, .5, .85, 1)]; a.add(grid(rows, True, True), sl)
    for i in range(16):
        t = rr.uniform(0, 6.28); d = rr.uniform(.62, 1.35); s = rr.uniform(.04, .17); n = rr.randint(3, 5); b = bmesh.new(); q = [V((cos(k/n*6.283+rr.uniform(-.4, .4))*s, sin(k/n*6.283+rr.uniform(-.4, .4))*s*.7, 0)) for k in range(n)]; lo = [b.verts.new(v) for v in q]; hi_ = [b.verts.new(v+V((0, 0, .012))) for v in q]; b.faces.new(hi_); b.faces.new(lo[::-1]); [b.faces.new((lo[k], lo[(k+1) % n], hi_[(k+1) % n], hi_[k])) for k in range(n)]
        a.add(b, gl if i % 3 else ed, Tr(cos(t)*d, sin(t)*d, .006) @ Rz(t*3) @ Rx(rr.uniform(-.25, .25)))
@asset('a5_kelp', ground=False, ao=.3)
def _(a):
    """плавающая ламинария: стебли с пузырями и волнистые ленты, расходятся по поверхности"""
    ks = [a.m('kelp%s' % (i or ''), c) for i, c in enumerate(('#4a5226', '#37451f', '#5e5628'))]; st = a.m('stem', '#3a331a'); fl = a.m('kelpb', '#7a6a2c'); rr = random.Random(107)
    for i in range(6):
        t = i*1.05+rr.uniform(-.3, .3); L = rr.uniform(1.3, 2.3); P_ = [V((cos(t+.35*sin(k*.6+i))*L*k/9, sin(t+.35*sin(k*.6+i))*L*k/9, .02+.035*sin(k*1.1+i))) for k in range(10)]; a.add(tube(P_, [.018-.0014*k for k in range(10)], 5), st)
        for k in range(1, 10):
            for s in (-1, 1):
                if rr.random() < .15: continue
                p = P_[k]; d = (P_[k]-P_[k-1]).normalized(); g = V((-d.y, d.x, 0))*s; o = (d*.55+g).normalized(); a.add(sph(.022, .022, .018, at=p+o*.04, seg=7, rings=5), fl); q = V((-o.y, o.x, 0)); l = rr.uniform(.28, .62)*(1.15-k*.05); w = rr.uniform(.035, .06)
                rows = [[p+o*(.05+l*u)+q*((v-1)*w*sin(pi*min(1, u*.9+.12))**.7+.05*sin(u*4+k)*u)+V((0, 0, .015+.022*sin(u*9+v*2.2+k)*(1 if v != 1 else .2)-.05*u*u)) for v in range(3)] for u in [j/6 for j in range(7)]]; a.add(dbl(grid(rows, False)), ks[(i+k) % 3])
# ---------------- старая часовня: прежние стены и кровля, а поверх — всё, чего не хватало вблизи
_chapel0 = BUILDERS['chapel'][0]; V2['v2_more.json'].append('chapel'); Z.SUBD.discard('chapel'); Z.SUBD2.discard('chapel')
@asset('chapel', ao=.8)
def _(a):
    """сланец на шпиле, угловые камни, свинцовые переплёты и роза, дощатая дверь на жиковинах, отливы контрфорсов, жалюзи звонницы, водостоки, пояса, мох"""
    _chapel0(a); rr = random.Random(141); st = a.m('stone', '#6c7472'); st2 = a.m('stone2', '#5c6462'); st3 = a.m('stone3', '#7a807c'); fr = a.m('frame_s', '#3a4240'); ld = a.m('iron_l', '#1c2122'); ir = a.m('iron', IRON); sl = [a.m('slate', '#2f3a3c'), a.m('slate2', '#263032'), a.m('slate3', '#3a4648')]; wd1, wd2, wd3 = a.m('wood_d', '#3a2a1e'), a.m('wood_e', '#2c1f16'), a.m('wood_f', '#4a3727'); ms = a.m('moss', '#3b4a2c'); tx, ty = -4, -5.5
    R0 = 2.4*cos(pi/4); H0, H1 = 8.72, 12.9; n = 15; sl_a = atan2(H1-H0, R0)
    for k in range(4):                         # шпиль: ряды сланца на каждой грани
        for j in range(n):
            u = j/n; w = 2*R0*(1-u)+.10; nz_ = max(1, int(round(w/.34))); x = -w/2+(0 if j % 2 else -.10)
            for i in range(nz_+1):
                x0 = max(-w/2, x+i*w/nz_); x1 = min(w/2, x+(i+1)*w/nz_)
                if x1-x0 < .06 or rr.random() < .02: continue
                c = V(((x0+x1)/2, -(R0*(1-u-.5/n)+.035), H0+(H1-H0)*(u+.5/n))); a.add(box(x1-x0-.012, .026, hypot(H1-H0, R0)/n*1.35+rr.uniform(-.02, .02), (0, 0, 0), T=Tr(tx, ty, 0) @ Rz(k*pi/2) @ Tr(*c) @ Rx(-(pi/2-sl_a)-.05)), sl[rr.choice((0, 0, 1, 2))])
        e = [V((-(R0*(1-u)+.03), -(R0*(1-u)+.03), H0+(H1-H0)*u)) for u in (0, .5, 1)]; a.add(tube(e, .05, 6, T=Tr(tx, ty, 0) @ Rz(k*pi/2)), ld)
    a.add(lathe([(.16, 12.62), (.10, 12.86), (.14, 12.95), (.05, 13.1)], 10, T=Tr(tx, ty, 0)), ld)
    def quoin(x, y, h, sx, sy, z=.0):
        i = 0
        while z < h-.1: hh = rr.uniform(.34, .46); hh = min(hh, h-z); l, s = (.62, .36) if i % 2 else (.36, .62); a.add(rbox(l, s, hh-.02, (x-sx*(l/2-.07), y-sy*(s/2-.07), z+hh/2), .03), (st3, st, st2)[rr.randint(0, 2)]); z += hh; i += 1
    for x, y in ((6, -7.5), (6, 7.5), (-6, 7.5)): quoin(x, y, 4.55, 1 if x > 0 else -1, 1 if y > 0 else -1)
    for sx in (-1, 1):
        for sy in (-1, 1): quoin(tx+sx*1.72, ty+sy*1.72, 8.45, sx, sy, 0 if sx < 0 or sy < 0 else 6.5)
    for z, w in ((5.05, 3.62), (8.42, 3.74)): [a.add(rbox(w, .16, .15, (0, 0, 0), .03, T=Tr(tx, ty, z) @ Rz(k*pi/2) @ Tr(0, -w/2+.06, 0)), st3) for k in range(4)]
    def tracery(T, w, h, nx, nz_, y=-.13):     # свинцовый переплёт: ромбы, средник, каменный валик по арке
        L_ = arch(w, h, 8); P_ = [V((x, y, z)) for x, z in L_]; a.add(tube(P_+[P_[0]], .045, 7, False, False, T=T), fr); q = .5
        for s in (-1, 1):
            for i in range(-nz_, nz_+3):
                pts = [(-w/2+w*k/24, i*h/nz_+s*(k/24-.5)*w*1.5) for k in range(25)]; run = [V((x, y+.045, z)) for x, z in pts if inarch(x, z, w-.02, h-.02) and z > .02]
                if len(run) > 2: a.add(tube([run[0], run[-1]], .009, 4, T=T), ld)
        a.add(rbox(.07, .07, h*.80, (0, y+.01, h*.40), .012, T), fr); a.add(rbox(w, .06, .06, (0, y+.01, h*.52), .012, T), fr); a.add(rbox(w+.5, .26, .12, (0, y+.03, -.10), .03, T), st3)
    for sx in (-1, 1):
        for y in (-2.25, 2.25, 6.3): tracery(Tr(sx*6.33, y, 1.3) @ Rz(sx*pi/2), 1.0, 2.4, 3, 5)
        for y in (-4.5, 0, 4.5):               # отливы и цоколь контрфорсов
            for (z, d, w) in ((3.24, .80, .92), (4.24, .60, .80)): a.add(rbox(w, d, .10, (0, 0, 0), .02, T=Tr(sx*6.32, y, z) @ Rz(pi/2) @ Rx(sx*-.42)), st3)
            a.add(rbox(.95, 1.0, .34, (sx*6.34, y, .17), .04), st2)
        a.add(tube([(sx*6.42, y, 4.42) for y in (-8.0, -4, 0, 4, 8.0)], .075, 8), ir)
        for y in (-7.86, 7.86): a.add(tube([(sx*6.42, y, 4.42), (sx*6.30, y, 4.15), (sx*6.17, y, 3.95), (sx*6.17, y, .35), (sx*6.32, y-.0, .16)], .055, 8), ir); [a.add(rbox(.16, .15, .04, (sx*6.17, y, z), .006), ir) for z in (1.0, 2.4, 3.7)]
    for i in range(12): t = i/12*2*pi; a.add(tube([(cos(t)*.10, -7.86, 5.6+sin(t)*.10), (cos(t)*.70, -7.86, 5.6+sin(t)*.70)], .028, 6), fr); a.add(tube([(cos(t+q)*r, -7.87, 5.6+sin(t+q)*r) for q, r in ((.0, .42), (.10, .55), (.26, .62), (.42, .55), (.5236, .42))], .022, 5), fr)
    a.add(tube([(cos(i/24*6.283)*.80, -7.84, 5.6+sin(i/24*6.283)*.80) for i in range(25)], .085, 8, False, False), st3); a.add(tube([(cos(i/12*6.283)*.13, -7.89, 5.6+sin(i/12*6.283)*.13) for i in range(13)], .035, 6, False, False), fr)
    for i in range(7):                         # дверь: доски, жиковины с завитками, гвозди, кольцо
        x = -.86+i*.287; h = next((z for z in [3-.05*k for k in range(60)] if inarch(x, z, 1.96, 2.96)), 2.2); a.add(rbox(.272, .05, h-.04, (x, -7.875, h/2), .010), (wd1, wd2, wd3)[rr.randint(0, 2)])
    for z in (.55, 1.55, 2.2):
        for s in (-1, 1): a.add(tube([(s*.95, -7.915, z), (s*.5, -7.925, z), (s*.22, -7.92, z+.015), (s*.12, -7.92, z+.09), (s*.20, -7.92, z+.13)], [.034, .028, .018, .013, .006], 6), ir); [a.add(sph(.019, .012, .019, at=(s*(.35+k*.25), -7.945, z), seg=7, rings=5), ir) for k in range(3)]
    a.add(tube([(.34+cos(t/14*6.283)*.09, -7.95, 1.32+sin(t/14*6.283)*.09) for t in range(15)], .014, 6, False, False), ir)
    P_ = arch(2.2, 3.2, 10)[1:]+[(-1.1, 0)]; m = len(P_)
    for i in range(0, 26):                     # клинчатые камни портала
        u = i/26*(m-1); k = int(u); f = u-k; x = P_[k][0]*(1-f)+P_[k+1][0]*f; z = P_[k][1]*(1-f)+P_[k+1][1]*f; dx, dz = P_[k+1][0]-P_[k][0], P_[k+1][1]-P_[k][1]; a.add(rbox(.27, .26, .30, (0, 0, 0), .03, T=Tr(x*1.09, -7.86, z*1.04+.02) @ Ry(-atan2(dz, dx))), (st, st2, st3)[i % 3])
    for dx_, dy_, rz in ((0, -1.72, 0), (0, 1.72, pi), (-1.72, 0, -pi/2), (1.72, 0, pi/2)):      # звонница: жалюзи и обвод
        T = Tr(tx+dx_, ty+dy_, 6.3) @ Rz(rz); P2 = [V((x, -.13, z)) for x, z in arch(1.0, 1.6, 8)]; a.add(tube(P2+[P2[0]], .07, 7, False, False, T=T), st3); a.add(rbox(1.36, .24, .11, (0, -.10, -.07), .03, T), st3)
        for k in range(7): z = .12+k*.19; w = next((2*x for x in [.48-.02*i for i in range(24)] if inarch(x, z+.05, 1, 1.6)), .2); a.add(box(w, .16, .022, (0, 0, 0), T=T @ Tr(0, -.12, z) @ Rx(.6)), wd2)
    cy = -7.62; a.add(rbox(.13, .13, .95, (0, cy, H1-4.1), .02), st3); a.add(rbox(.56, .13, .13, (0, cy, H1-3.95), .02), st3)
    for i in range(70):                        # мох у цоколя и на кровле
        s = rr.choice((-1, 1)); 
        if i < 40: y = rr.uniform(-7.4, 7.4); p = (s*6.02, y, rr.random()**2*.9)
        else: u = rr.random()**1.6; p = (s*(6.2-u*5.5), rr.uniform(-7.4, 7.4), 4.52+u*5.5*.6+.10)
        r = rr.uniform(.07, .2); a.add(sph(r*(.35 if i < 40 else 1), r*1.2, r*(1 if i < 40 else .22), at=p, seg=7, rings=5), ms)
