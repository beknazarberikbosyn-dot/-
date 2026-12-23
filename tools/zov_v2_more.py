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
# ---------------- лаборатория, школа и затопленная улица: простые предметы первой редакции заново, опоры и размеры прежние
_A5S = ('a5_schooldesk', 'a5_lantern', 'a5_valve', 'a5_flywheel', 'a5_pump', 'a5_vat', 'a5_pole', 'a5_trunk', 'a5_roofraft'); V2['v2_more.json'].extend(_A5S)
for _n in _A5S: Z.SUBD.discard(_n); Z.SUBD2.discard(_n)
def bolts(a, m, r, n, T, s=.022, h=.022):  # кольцо шестигранных болтов вокруг оси Z матрицы T
    for k in range(n): t = (k+.5)/n*2*pi; a.add(cyl(s, s*.92, h, 6, T=T @ Tr(cos(t)*r, sin(t)*r, 0) @ Rz(t)), m)
def ringm(r, w, n=28, sec=8, T=None, sq=1.0): return tube([V((cos(t)*r, sin(t)*r, 0)) for t in [k/n*2*pi for k in range(n+1)]], w, sec, False, False, T=T, sq=sq)
@asset('a5_schooldesk')
def _(a):
    """парта: чугунные боковины с завитками, крышка с желобом и чернильницей, скамья с выгнутой спинкой, вырезанные буквы"""
    w = a.m('wood', '#6a4e34'); w2 = a.m('wood2', '#523b28'); w3 = a.m('wood3', '#7a5c3e'); ir = a.m('iron', IRON); ink = a.m('ink', '#16161c'); br = a.m('brass', BRASS); pp = a.m('paper', '#c9bfa0'); rr = random.Random(301)
    T = Tr(0, -.12, .74) @ Rx(.16)
    for i in range(4): a.add(rbox(1.15, .117, .034, (0, -.18+i*.12, rr.uniform(-.001, .001)), .006, T), (w, w3, w)[i % 3])
    a.add(rbox(1.15, .02, .05, (0, -.245, .004), .006, T), w2); a.add(rbox(1.15, .10, .045, (0, .16, .785), .008), w2)
    a.add(tube([(-.3, .15, .8085), (.12, .15, .8085)], .011, 6, sq=.35), ink); a.add(ringm(.040, .007, 16, 6, Tr(.4, .16, .81)), br); a.add(lathe([(.034, .79), (.036, .812), (.022, .814), (.018, .800), (0, .800)], 14, T=Tr(.4, .16, 0)), ink)
    a.add(rbox(1.08, .03, .13, (0, -.30, .62), .006), w2); a.add(rbox(1.08, .40, .02, (0, -.1, .57), .005), w2); a.add(rbox(1.08, .025, .15, (0, .1, .64), .005), w2)
    for x, y, s in ((-.33, -.08, .05), (-.24, -.07, .04), (.16, -.12, .06)): a.add(tube([(x, y, .0185), (x+s*.4, y+s, .0185), (x+s*.8, y, .0185)], .003, 4, T=T), ink)
    a.add(rbox(.21, .29, .004, (.18, -.02, .021), .001, T @ Rz(0)), pp)
    for i in range(3): a.add(rbox(1.15, .10, .032, (0, .52+i*.106, .43-.012*(i == 1)), .008), (w, w3, w2)[i])
    for i in range(3): a.add(rbox(1.15, .028, .10, (0, 0, .57+i*.11), .008, Tr(0, .8, .68) @ Rx(-.14) @ Tr(0, -.012*(i == 1), -.68)), (w3, w, w)[i])
    for x in (-.5, .5):                        # литая боковина
        a.add(tube([(x, -.34, .02), (x, -.24, .035), (x, .2, .03), (x, .7, .035), (x, .84, .02)], [.016, .024, .026, .024, .016], 8), ir)
        a.add(tube([(x, -.22, .035), (x, -.16, .14), (x, -.02, .30), (x, -.06, .46), (x, -.14, .60)], [.026, .020, .022, .018, .022], 8), ir); a.add(tube([(x, .16, .035), (x, .10, .16), (x, .02, .34), (x, .10, .50), (x, .14, .72)], [.026, .020, .022, .018, .020], 8), ir)
        a.add(tube([(x, .70, .035), (x, .62, .18), (x, .66, .32), (x, .60, .41)], [.024, .018, .019, .022], 8), ir); a.add(tube([(x, .72, .42), (x, .80, .52), (x, .81, .66), (x, .87, .85)], [.022, .018, .017, .012], 8), ir); a.add(tube([(x, .46, .415), (x, .78, .415)], .014, 6), ir)
        for cy, cz, r0, s in ((-.02, .16, .085, 1), (.60, .24, .07, -1), (-.0, .47, .06, -1)): a.add(tube([(x, cy+s*cos(q)*r0*(1-q/9), cz+sin(q)*r0*(1-q/9)) for q in [k*.5 for k in range(14)]], .009, 6), ir)
        for y in (-.30, .80): a.add(rbox(.09, .07, .015, (x, y, .008), .004), ir); [a.add(sph(.009, .009, .006, at=(x+s*.03, y, .017), seg=6, rings=4), br) for s in (-1, 1)]
    a.add(tube([(-.5, .02, .30), (.5, .02, .30)], .013, 7), ir)
@asset('a5_lantern', ground=False)
def _(a):
    """штормовой фонарь: бак с горловиной, боковые трубки, пузатое стекло с проволочной защитой, колпак, дужка"""
    ir = a.m('iron', '#2e3434'); br = a.m('brass', '#a88438', .08); gl = a.m('flame', '#ffd68a', 1.0); g2 = a.m('glass', '#ffe4ac', .8); dk = a.m('dark', '#15191a')
    a.add(tube([V((cos(t)*.088, 0, -.092+sin(t)*.088)) for t in [pi*k/16 for k in range(17)]], .0045, 7), ir); a.add(cyl(.011, .011, .05, 10, T=Tr(-.025, 0, -.004) @ Ry(pi/2)), a.m('wood', '#5a4228'))
    a.add(lathe([(.090, -.42), (.094, -.415), (.095, -.355), (.090, -.345), (.062, -.325), (.046, -.318), (.046, -.300), (.058, -.296)], 24), br); a.add(ringm(.095, .0035, 24, 6, Tr(0, 0, -.385)), br)
    a.add(cyl(.014, .014, .016, 10, T=Tr(.062, -.03, -.338) @ Rx(.3)), dk); a.add(lathe([(.050, -.296), (.064, -.268), (.070, -.235), (.066, -.195), (.050, -.155), (.046, -.140)], 24, cap0=False, cap1=False), g2)
    a.add(lathe([(.010, -.294), (.020, -.268), (.021, -.250), (.012, -.220), (.002, -.188)], 10), gl); a.add(lathe([(.050, -.142), (.060, -.136), (.060, -.124), (.040, -.116), (.040, -.100), (.074, -.092), (.070, -.084), (.034, -.072), (.0, -.068)], 24), br)
    for k in range(6): t = k/6*2*pi+.26; a.add(cyl(.006, .006, .010, 6, T=Tr(cos(t)*.041, sin(t)*.041, -.108) @ Rz(t) @ Ry(pi/2)), dk)
    for s in (-1, 1): a.add(tube([(s*.072, 0, -.345), (s*.092, 0, -.325), (s*.096, 0, -.22), (s*.092, 0, -.125), (s*.066, 0, -.100), (s*.045, 0, -.098)], .0075, 8), ir); a.add(ringm(.010, .003, 10, 5, Tr(s*.088, 0, -.094) @ Rx(pi/2)), ir)
    for z, r in ((-.262, .071), (-.205, .072)): a.add(ringm(r, .0022, 24, 5, Tr(0, 0, z)), ir)
    for k in range(4): t = k/4*2*pi+.78; a.add(tube([(cos(t)*.052, sin(t)*.052, -.298), (cos(t)*.071, sin(t)*.071, -.262), (cos(t)*.074, sin(t)*.074, -.23), (cos(t)*.072, sin(t)*.072, -.205), (cos(t)*.052, sin(t)*.052, -.140)], .0022, 5), ir)
    a.add(tube([(.050, -.03, -.310), (.078, -.055, -.312)], .003, 5), ir); a.add(ringm(.010, .0032, 10, 5, Tr(.086, -.061, -.312)), br)
@asset('a5_valve', ground=False)
def _(a):
    """штурвал: литой обод с волной под пальцы, изогнутые спицы, ступица, шток с резьбой, стёртая краска"""
    rd = a.m('red', '#a8362a'); rd2 = a.m('red2', '#7e2820'); st = a.m('steel', '#6c7274'); nt = a.m('nut', '#3a3e40'); br = a.m('brass', BRASS); T = Rx(pi/2); n = 60
    a.add(tube([V((cos(t)*(.24+.0045*sin(t*20)), 0, sin(t)*(.24+.0045*sin(t*20)))) for t in [k/n*2*pi for k in range(n+1)]], .023, 10, False, False), rd)
    for k in range(5): t = k/5*2*pi; a.add(tube([(cos(t)*.03, .012, sin(t)*.03), (cos(t+.10)*.09, -.006, sin(t+.10)*.09), (cos(t+.14)*.16, -.014, sin(t+.14)*.16), (cos(t)*.232, 0, sin(t)*.232)], [.023, .016, .014, .019], 8, sq=.75), rd2); a.add(sph(.022, .015, .022, at=(cos(t)*.222, .0, sin(t)*.222), seg=8, rings=6), rd)
    a.add(lathe([(.040, -.05), (.056, -.042), (.060, -.012), (.052, .020), (.036, .032), (.030, .034)], 18, T=T), rd2); a.add(cyl(.029, .029, .020, 6, T=T @ Tr(0, 0, .034)), nt); a.add(cyl(.038, .038, .006, 14, T=T @ Tr(0, 0, .030)), st); a.add(cyl(.013, .011, .022, 10, T=T @ Tr(0, 0, .050)), st)
    a.add(cyl(.020, .020, .27, 12, T=Rx(-pi/2)), st)
    for k in range(9): a.add(ringm(.0205, .0035, 12, 5, Rx(-pi/2) @ Tr(0, 0, .10+k*.013)), st)
    a.add(cyl(.046, .046, .040, 6, T=Rx(-pi/2) @ Tr(0, 0, .225)), br); a.add(lathe([(.055, .262), (.055, .275), (.030, .280)], 14, T=Rx(-pi/2)), nt)
@asset('a5_flywheel', ground=False)
def _(a):
    """маховик на оси X: обод прямоугольного сечения с канавкой, шесть эллиптических спиц, ступица со шпонкой, кривошип"""
    ir = a.m('iron', '#2c3234'); rd = a.m('red', '#8c3226'); st = a.m('steel', '#7d8688'); br = a.m('brass', BRASS); X = Ry(pi/2)
    a.add(lathe([(.565, -.052), (.655, -.058), (.672, -.050), (.672, -.020), (.662, -.014), (.662, .014), (.672, .020), (.672, .050), (.655, .058), (.565, .052), (.555, .040), (.555, -.040), (.565, -.052)], 48, T=X, cap0=False, cap1=False), ir)
    for s in (-1, 1): a.add(ringm(.612, .010, 48, 6, X @ Tr(0, 0, s*.056)), rd)
    for k in range(6): t = k/6*2*pi; a.add(tube([(0, cos(t)*.09, sin(t)*.09), (0, cos(t)*.20, sin(t)*.20), (0, cos(t)*.42, sin(t)*.42), (0, cos(t)*.54, sin(t)*.54), (0, cos(t)*.57, sin(t)*.57)], [.060, .046, .036, .042, .062], 10, sq=.6), rd)
    a.add(lathe([(.055, -.13), (.095, -.125), (.105, -.09), (.125, -.05), (.125, .05), (.105, .09), (.095, .125), (.055, .13)], 24, T=X), rd); bolts(a, ir, .080, 6, X @ Tr(0, 0, .122), .013, .014); a.add(rbox(.27, .022, .018, (0, 0, .050), .003), st)
    a.add(cyl(.045, .045, .9, 18, T=X @ Tr(0, 0, -.45)), st)
    for x in (-.34, .34): a.add(ringm(.052, .012, 18, 6, X @ Tr(0, 0, x)), br)
    a.add(tube([(.16, -.06, -.06), (.17, .10, .0), (.17, .26, 0)], [.050, .040, .050], 10, sq=.55), st); a.add(cyl(.032, .032, .12, 12, T=Tr(.13, .25, 0) @ X), br)
@asset('a5_pump')
def _(a):
    """паровой насос: рама на анкерах, цилиндр в рейках с латунными обручами, крышки на шпильках, шток, подшипники, маслёнки, маховик отдельно"""
    ir = a.m('iron', '#343c3e'); gr = a.m('green', '#3e5a48'); gr2 = a.m('green2', '#30483a'); br = a.m('brass', BRASS, .04); dk = a.m('dark', '#1c2022'); rust = a.m('rust', '#74472e'); wd = a.m('wood', '#5a3f2a'); st = a.m('steel', '#8a9294'); face = a.m('face', '#e8dfc4', .15); ink = a.m('ink', '#1c1a18'); Y = Tr(0, 0, .72) @ Rx(pi/2)
    a.add(rbox(1.0, 2.3, .10, (0, 0, .05), .02), ir); a.add(rbox(.86, 2.14, .16, (0, 0, .17), .03), gr2)
    for x in (-.44, .44):
        for y in (-1.02, -.35, .35, 1.02): a.add(cyl(.030, .030, .022, 6, at=(x, y, .10)), dk); a.add(cyl(.014, .014, .05, 8, at=(x, y, .11)), st)
    n = 26                                     # цилиндр обшит рейками
    for k in range(n): t = k/n*2*pi; a.add(rbox(.071, .82, .022, (0, .49, 0), .005, Tr(0, 0, .72) @ Ry(t) @ Tr(0, 0, .292)), wd)
    a.add(cyl(.286, .286, .84, 24, T=Tr(0, .91, .72) @ Rx(pi/2)), dk)
    for y in (.22, .49, .76): a.add(lathe([(.300, -.018), (.312, -.014), (.312, .014), (.300, .018)], 32, T=Tr(0, y, .72) @ Rx(pi/2), cap0=False, cap1=False), br)
    for y, s in ((.95, 1), (.02, -1)): a.add(lathe([(.10, -.045), (.34, -.045), (.365, -.035), (.365, .025), (.345, .035), (.20, .045), (.10, .06), (.0, .06)], 32, T=Tr(0, y, .72) @ Rx(-s*pi/2)), gr); bolts(a, st, .325, 10, Tr(0, y, .72) @ Rx(-s*pi/2) @ Tr(0, 0, .034), .020, .024)
    for sx in (-1, 1): a.add(poly_extrude([(-.20, 0), (.20, 0), (.12, .20), (-.12, .20)], .30, T=Tr(sx*.16, .49, .24) @ Rz(pi/2)), gr2)
    for x in (-.32, .32):                      # стойки подшипников
        a.add(poly_extrude([(-.27, 0), (.27, 0), (.24, .06), (.13, .40), (.12, .58), (-.12, .58), (-.13, .40), (-.24, .06)], .11, T=Tr(x, -.7, .25) @ Rz(pi/2)), gr); a.add(poly_extrude([(-.13, .06), (.13, .06), (.07, .36), (-.07, .36)], .125, T=Tr(x, -.7, .25) @ Rz(pi/2)), gr2)
        a.add(cyl(.105, .105, .15, 20, T=Tr(x-.075, -.7, .85) @ Ry(pi/2)), br); a.add(rbox(.13, .27, .06, (x, -.7, .93), .012), gr); [a.add(cyl(.018, .018, .05, 6, at=(x, -.7+s*.10, .955)), st) for s in (-1, 1)]; a.add(lathe([(.016, 0), (.016, .03), (.030, .035), (.032, .075), (.024, .085), (0, .09)], 12, T=Tr(x, -.7, .96)), br)
    a.add(cyl(.024, .024, .46, 12, T=Tr(0, 0, .72) @ Rx(pi/2)), st); a.add(lathe([(.075, 0), (.075, .05), (.045, .07), (.045, .10)], 16, T=Tr(0, -.02, .72) @ Rx(pi/2)), br); a.add(rbox(.13, .11, .20, (0, -.46, .76), .02), st)
    for sx in (-.10, .10): a.add(tube([(sx, -.04, .655), (sx, -.60, .655)], .020, 8), st)
    a.add(tube([(0, -.46, .78), (.02, -.58, .84), (.03, -.66, .92)], [.036, .028, .036], 10, sq=.6), st)
    flange_pipe(a, [(0, .55, 1.0), (0, .55, 1.4), (.1, .62, 1.52), (.8, .62, 1.54)], .08, rust, ir); flange_pipe(a, [(-.28, .8, .6), (-.7, .8, .6), (-.78, .8, .5), (-.78, .8, .05)], .09, rust, ir)
    a.add(rbox(.24, .52, .15, (0, .5, 1.04), .03), gr); [a.add(cyl(.014, .014, .02, 6, at=(sx*.09, .5+sy*.21, 1.115)), st) for sx in (-1, 1) for sy in (-1, 0, 1)]
    a.add(lathe([(.09, 0), (.09, .03), (.055, .05), (.055, .10), (.13, .15), (.15, .24), (.12, .33), (.05, .39), (.028, .42), (.034, .46), (0, .48)], 24, T=Tr(0, .2, 1.0)), br); gauge(a, Tr(.02, -.075, 1.12), .085, face, br, ink); a.add(tube([(.02, -.05, 1.0), (.02, -.05, 1.06)], .014, 7), br)
    T = Tr(.42, .62, 1.54) @ Rx(0); a.add(lathe([(.085, -.075), (.115, -.05), (.115, .05), (.085, .075)], 18, T=Tr(.42, .62, 1.54) @ Ry(pi/2)), ir); a.add(cyl(.018, .018, .20, 8, at=(.42, .62, 1.62)), st); a.add(ringm(.10, .012, 24, 7, Tr(.42, .62, 1.82)), a.m('red', '#8c3226')); [a.add(tube([(.42, .62, 1.82), (.42+cos(q)*.10, .62+sin(q)*.10, 1.82)], .008, 6), a.m('red', '#8c3226')) for q in (0, 1.57, 3.14, 4.71)]
@asset('a5_vat')
def _(a):
    """бак: латунное основание на лапах, стекло с жидкостью, стойки с гайками, обручи, крышка со штуцерами, внутри — свернувшийся зародыш"""
    br = a.m('brass', '#8a6e36', .04); dk = a.m('dark', '#24292a'); st = a.m('steel', '#667072'); lq = a.m('liquid', '#2f8a5e', .55); th = a.m('thing', '#10281f', .04); bub = a.m('bubble', '#8fe0b4', .7); ink = a.m('ink', '#1c1a18'); face = a.m('face', '#e8dfc4', .15); rr = random.Random(62)
    a.add(lathe([(.60, .03), (.66, .05), (.67, .09), (.62, .13), (.56, .18), (.545, .24), (.545, .33), (.59, .36), (.60, .385), (.59, .41), (.50, .41)], 40), br); riv_ring(a, .548, .285, 20, dk, .013); a.add(lathe([(.61, .0), (.63, .0), (.63, .04), (.61, .04)], 32), dk)
    for k in range(4): t = k/4*2*pi+.78; a.add(rbox(.16, .13, .05, (0, 0, 0), .015, Tr(cos(t)*.66, sin(t)*.66, .028) @ Rz(t)), dk); a.add(cyl(.018, .018, .03, 6, at=(cos(t)*.69, sin(t)*.69, .05)), st)
    a.add(cyl(.5, .5, 1.75, 36, at=(0, 0, .4)), lq)
    for k in range(6):
        t = k/6*2*pi; c, s = cos(t)*.545, sin(t)*.545; a.add(tube([(c, s, .38), (c, s, 2.20)], .016, 8), br); [a.add(cyl(.028, .028, .026, 6, at=(c, s, z)), dk) for z in (.41, 2.115)]; [a.add(lathe([(.016, z-.03), (.026, z), (.016, z+.03)], 8, T=Tr(c, s, 0)), br) for z in (.98, 1.6)]
    for z in (.98, 1.6): a.add(lathe([(.505, z-.026), (.532, z-.022), (.532, z+.022), (.505, z+.026)], 40, cap0=False, cap1=False), br)
    a.add(lathe([(.50, 2.13), (.60, 2.13), (.61, 2.16), (.60, 2.20), (.56, 2.22), (.52, 2.31), (.40, 2.39), (.20, 2.45), (.10, 2.47), (.09, 2.50)], 40), br); riv_ring(a, .565, 2.205, 20, dk, .013); flange_pipe(a, [(0, 0, 2.46), (0, 0, 2.9)], .06, st, dk)
    for t, h in ((.9, .14), (2.6, .10), (4.4, .16)): x, y = cos(t)*.33, sin(t)*.33; a.add(cyl(.035, .035, h, 12, at=(x, y, 2.38)), br); a.add(cyl(.045, .045, .025, 6, at=(x, y, 2.38+h)), dk)
    a.add(tube([(cos(.9)*.33, sin(.9)*.33, 2.54), (.34, .40, 2.62), (.52, .44, 2.50), (.62, .42, 2.1), (.62, .40, 1.2), (.60, .36, .30)], .020, 8), dk); gauge(a, Tr(0, -.60, .30), .075, face, br, ink)
    # зародыш прижат к передней стенке: жидкость непрозрачна, поэтому виден плоский силуэт у стекла
    F_ = Tr(0, -.492, 0) @ M.Diagonal((1, .16, 1, 1)) @ Tr(0, .44, 0)
    a.add(tube([(.10, -.40, 1.42), (.17, -.42, 1.33), (.17, -.43, 1.20), (.09, -.44, 1.08), (-.02, -.44, 1.05), (-.09, -.44, 1.11), (-.08, -.44, 1.19)], [.055, .085, .095, .080, .052, .030, .010], 12, T=F_), th); a.add(sph(.115, .10, .125, at=(.03, -.40, 1.47), seg=14, rings=10, T=F_), th); a.add(sph(.022, .012, .026, at=(-.02, -.55, 1.48), seg=8, rings=6, T=F_), a.m('eyeg', '#bfe8c0', .7))
    for q in ((.05, 1.27, -.05, 1.33), (.06, 1.17, -.06, 1.24)): a.add(tube([(q[0]+.03, -.47, q[1]), (q[0]-.03, -.49, q[1]-.03), (q[2], -.485, q[3])], [.024, .016, .010], 7, T=F_), th)
    for k in range(4): a.add(tube([(-.03+k*.03, -.455, 1.40), (-.06+k*.035, -.478, 1.34), (-.05+k*.03, -.485, 1.28)], [.016, .011, .003], 6, T=F_), th)
    for i in range(34): t = rr.uniform(0, 6.28); z = .5+rr.random()**1.4*1.5; r = rr.uniform(.006, .017); a.add(sph(r, at=(cos(t)*.497, sin(t)*.497, z), seg=6, rings=4), bub)
@asset('a5_pole', ground=False)
def _(a):
    """телеграфный столб: растрескавшийся ствол, две траверсы на раскосах, стеклянные изоляторы, скобы, обрывки провода"""
    w = a.m('wood', '#4c3e30'); w2 = a.m('wood2', '#3a2f25'); ir = a.m('iron', IRON); gl = a.m('ins', '#7fa89a', .1); rr = random.Random(302); ph = [rr.uniform(.93, 1.07) for _ in range(14)]
    a.add(tube([(0, 0, -.4), (.015, 0, 1.2), (.025, .005, 3), (.012, 0, 5), (0, 0, 6.9), (0, 0, 7.02)], [.18, .165, .145, .125, .108, .085], 14), w)
    for i in range(26): t = rr.uniform(0, 6.28); z = rr.uniform(-.2, 6.2); L = rr.uniform(.4, 1.3); r = .176-.0105*z; a.add(tube([(cos(t)*r, sin(t)*r, z), (cos(t+.03)*(r-.003), sin(t+.03)*(r-.003), z+L*.5), (cos(t)*(r-.011*L), sin(t)*(r-.011*L), min(z+L, 6.85))], [.003, .007, .003], 5), w2)
    a.add(lathe([(.105, 6.98), (.115, 7.0), (.02, 7.09), (0, 7.09)], 14), ir)
    for z in (6.5, 5.9):
        a.add(rbox(2.0, .10, .13, (0, -.145, z), .012), w2); a.add(cyl(.020, .020, .36, 8, T=Tr(0, .15, z) @ Rx(pi/2)), ir); a.add(cyl(.034, .034, .02, 6, T=Tr(0, -.195, z) @ Rx(pi/2)), ir)
        for s in (-1, 1): a.add(tube([(s*.62, -.205, z-.03), (s*.10, -.17, z-.42)], .015, 6, sq=.5), ir); a.add(cyl(.016, .016, .02, 6, T=Tr(s*.62, -.205, z-.03) @ Rx(pi/2)), ir)
        for x in (-.85, -.45, .45, .85): a.add(cyl(.013, .013, .12, 7, at=(x, -.145, z+.06)), ir); a.add(lathe([(.030, 0), (.052, .0), (.055, .03), (.044, .045), (.050, .055), (.048, .085), (.030, .098), (.034, .118), (.024, .135), (0, .140)], 14, T=Tr(x, -.145, z+.13)), gl)
    a.add(tube([(-.85, -.145, 6.13), (-.95, -.30, 5.6), (-.90, -.36, 4.7), (-1.0, -.30, 3.9), (-.92, -.24, 3.7)], .009, 5), ir); a.add(tube([(.45, -.145, 6.73), (.62, -.24, 6.42), (.85, -.145, 6.13)], .009, 5), ir); a.add(tube([(-.5, -.15, 5.9), (0, -.13, 5.45), (.5, -.15, 5.9)], .012, 6), ir)
    for i in range(9): z = 1.9+i*.45; s = 1 if i % 2 else -1; a.add(tube([(s*.10, 0, z), (s*.27, -.05, z), (s*.27, -.05, z+.03)], .011, 6), ir)
    a.add(rbox(.20, .012, .26, (.02, -.158, 1.8), .003), a.m('plate', '#6a6f6c')); [a.add(rbox(.12, .004, .022, (.02, -.166, 1.86-k*.06), .001), ir) for k in range(3)]
@asset('a5_trunk')
def _(a):
    """вырванное дерево: кора бороздами, комель с землёй и рваными корнями, обломанные сучья, мох"""
    bk = a.m('bark', '#4a3c2e'); b2 = a.m('bark2', '#362c22'); wd = a.m('wood', '#a08058'); so = a.m('soil', '#2a221a'); ms = a.m('moss', '#3e4e2c'); rr = random.Random(96)
    P_ = [(0, -3.2, .30), (.06, -2.2, .335), (.1, -1, .34), (.02, .2, .33), (-.08, 1.2, .32), (-.04, 2.2, .355), (0, 2.85, .4), (0, 3.15, .42)]; R_ = [.19, .22, .27, .295, .32, .345, .42, .50]; seg = 22
    bm = tube(P_, R_, seg, True, True); ph = [rr.uniform(0, 6.28) for _ in range(5)]
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y) > .25], cuts=3)
    for v in bm.verts: c = V((0, v.co.y, .34)); d = v.co-c; t = atan2(d.z, d.x); k = 1+.055*sin(t*9+sin(v.co.y*1.7+ph[0])*1.6)+.03*sin(t*17+v.co.y*2.6+ph[1])+.05*sin(v.co.y*2.3+t*2+ph[2]); v.co = c+V((d.x*k, d.y, d.z*k))
    a.add(bm, bk); a.add(lathe([(.17, 0), (.15, .02), (.06, .012), (0, .02)], 16, T=Tr(0, -3.2, .30) @ Rx(pi/2)), wd)
    bm = ico(.55, 3, (0, 0, 0)); displace(bm, .16, 3.2, 7); xform(bm, Tr(0, 3.12, .44) @ M.Diagonal((1.08, .42, 1.0, 1))); a.add(bm, so)
    for i in range(17):
        t = i/17*6.283+rr.uniform(-.12, .12); r = rr.uniform(.75, 1.4); y = 3.05+rr.uniform(-.1, .15); q = [(cos(t)*.22, y, .42+sin(t)*.22), (cos(t+.06)*.5, y+.22, .42+sin(t+.06)*.5), (cos(t+.2)*r*.8, y+.30+rr.uniform(-.15, .2), .42+sin(t+.2)*r*.8), (cos(t+.42)*r, y+.36+rr.uniform(-.2, .3), .42+sin(t+.42)*r)]; w = rr.uniform(.07, .14); q = [(x, yy, max(z, .04)) for x, yy, z in q]; a.add(tube(q, [w*1.2, w*.8, w*.42, .010], 9), (bk, b2)[i % 2])
        for _k in range(2): b = V(q[2]); a.add(tube([b, b+V((rr.uniform(-.2, .2), rr.uniform(.05, .25), rr.uniform(-.2, .15))), b+V((rr.uniform(-.35, .35), rr.uniform(.1, .4), rr.uniform(-.3, .2)))], [w*.3, w*.18, .004], 5), b2)
    for i in range(7):
        y = -2.8+i*.62; s = 1 if i % 2 else -1; L = rr.uniform(.6, 1.15); z = rr.uniform(.3, .42); q = [(s*.1, y, z), (s*(.1+L*.45), y-L*.32, z+.14), (s*(.1+L*.9), y-L*.8, z+rr.uniform(.1, .4))]; a.add(tube(q, [.085, .055, .024], 9), bk)
        if i % 3 == 0: a.add(tube([q[1], (s*(.2+L*.6), y-L*.1, z+.45)], [.036, .012], 7), b2)
        else: a.add(cyl(.026, .010, .06, 7, T=Tr(*q[2]) @ Ry(s*.9)), wd)
    for i in range(26): y = rr.uniform(-2.6, 2.6); t = rr.uniform(.5, 2.6); r = .235+.018*(y+3); a.add(sph(rr.uniform(.05, .13), rr.uniform(.08, .2), .035, seg=8, rings=5, T=Tr(cos(t)*r, y, .335+sin(t)*r) @ Ry(pi/2-t)), ms)
@asset('a5_roofraft')
def _(a):
    """кусок крыши, на котором можно стоять: стропила, обрешётка, гонт рядами внахлёст, гвозди, оторванный край с дранкой, отлив, мох"""
    rr = random.Random(94); wd = a.m('wood', WOODD); w2 = a.m('wood2', '#5a4632'); wl = a.m('woodl', '#8a7050'); sl = [a.m('slate', '#3c3836'), a.m('slate2', '#2e2b2a'), a.m('slate3', '#4a4642')]; ir = a.m('iron', IRON); ms = a.m('moss', '#3e4e2c')
    for x in (-2.1, -1.05, 0, 1.05, 2.1): L = 3.5+rr.uniform(-.3, .5); y = rr.uniform(-.1, .1); a.add(rbox(.13, L, .18, (x, y, .1), .014), wd); [a.add(tube([(x+k*.03, y+L/2-.02, .1+k*.04), (x+k*.035, y+L/2+rr.uniform(.06, .22), .1+k*.05)], [.024, .003], 5), wl) for k in (-1, 0, 1)]
    for i in range(12): L = 5+rr.uniform(-.8, .3); a.add(rbox(L, .24, .03, (rr.uniform(-.15, .15), -1.62+i*.295, .205), .005), w2)
    for j in range(14):
        x = -2.5+rr.uniform(0, .15); y = -1.62+j*.245
        while x < 2.4:
            L = rr.uniform(.16, .34); edge = abs(x+L/2) > 1.95 or j > 12
            if rr.random() < (.60 if edge else .945): a.add(box(L-.012, .37, .013, (0, 0, 0), T=Tr(x+L/2, y, .236+rr.uniform(0, .004)) @ Rz(rr.uniform(-.02, .02)+(rr.uniform(-.15, .15) if edge else 0)) @ Rx(-.045)), sl[(0, 0, 1, 2)[rr.randint(0, 3)]])
            x += L
    a.add(tube([(2.2, -1.2, .2), (2.65, -1.38, .34), (3.0, -1.5, .5)], [.055, .05, .02], 7), wd); a.add(tube([(-2.2, 1.2, .2), (-2.6, 1.6, .26), (-2.9, 1.9, .35)], [.055, .05, .02], 7), wd)
    a.add(tube([(-2.45, -1.84, .20), (-.8, -1.86, .19), (.9, -1.85, .20), (1.9, -1.93, .12)], .055, 8, sq=.7), ir)
    for i in range(24): a.add(sph(rr.uniform(.05, .14), rr.uniform(.04, .10), .018, at=(rr.uniform(-2, 2), -1.7+rr.random()**1.5*3, .255), seg=8, rings=5), ms)
