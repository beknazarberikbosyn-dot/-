# zov_v2_beasts.py — глубоководные: четыре стадии превращения, вылепленные полями расстояний. Части — в системах своих суставов (как у людей):
# рука и нога висят вдоль −Z от плеча, локтя, запястья, бедра, колена, лодыжки; лицо смотрит в −Y. Исполняется из zov_v2.py после zov_v2_people.py.
DSK = {1: '#bba893', 2: '#a4a28a', 3: '#7f9080', 4: '#566c60'}
for _k, _v in {1: {'scales': .35, 'gills': 0, 'hair_style': 'side', 'part': .4}, 2: {'scales': .9, 'hair_style': 'fringe', 'eshape': 'wide', 'hw': 1.06, 'jw': 1.14, 'ear': .72, 'age': .55, 'socket': 1.6}}.items(): DEEP_HEAD[_k].update(_v)
def scpat(p, s=.0105):
    """чешуя: сдвинутые ряды выпуклых пластинок, 0..1"""
    v = p.z/s*1.25; r = np.floor(v); u = (np.arctan2(p.x, -(p.y-.02))*.085)/s+.5*(r % 2); fu = u-np.floor(u)-.5; fv = v-r; return np.clip(1-(fu*1.9)**2-(fv*.9-.15)**2, 0, 1)*(1-.65*fv)
def scmask(p, k): x = np.abs(p.x); return np.clip(sst(.034, .060, x)*sst(.075, .02, p.z)+sst(-.085, -.105, p.z)+sst(.03, .06, p.y)*.6-(1-k)*.55*(1+np.sin(p.y*70+p.z*55)*.8), 0, 1)*min(1, k*1.2)
if not hasattr(Hd, '_base0'): Hd._base0 = Hd.base; _head20 = head2
def _dbase(s, p, ears=True):
    d = Hd._base0(s, p, ears); k = s.st.get('scales', 0); return d if not k else d-.0016*scpat(p)*scmask(p, k)
Hd.base = _dbase
def head2(a, C, skin, st, part, nm):
    _head20(a, C, skin, st, part, nm); k = st.get('scales', 0); t0 = getattr(a, 'tint', None)
    if k and t0:
        U_ = Hd(dict(st, _sd=sum(map(ord, nm)) % 97, _f=False)).unwarp(C)
        def tint(p, m):
            c = list(t0(p, m))
            if m == 'skin': q = P1(U_(p)); w = float(scmask(q, k)[0]); e = float(scpat(q)[0]); f = (.60+.42*e, .78+.34*e, .74+.34*e); c = [c[i]*(1+(f[i]-1)*w) for i in range(3)]
            return c
        a.tint = tint

NZ = lambda x, y, z, f, s=0: Z.nz(V((x, y, z)), f, s)
def dtint(st, frame='limb', back=1):
    """кожа твари: спина темнее, брюхо бледное, пятна и прожилки"""
    def t(p, m):
        if m in ('fin', 'web'): return (1, 1, 1)
        if m not in ('scalehide', 'jawhide'): return (1, 1, 1)
        x, y, z = p; n = NZ(x, y, z, 9, 3); n2 = NZ(x, y, z, 31, 5); q = max(-1, min(1, y/.10*back)); k = .80-.22*q+.60*n+.30*n2; bl = max(0, -q)*.22; return (k*(1+bl*1.1), k*(1+bl*.9), k*(1+bl*.55))
    return t
def finw(a, B_, T_, mat, ray, sub=5, sag=.28, r=.0042, curl=V((0, 0, 0))):
    """плавник: лучи от основания B_ к концам T_ и перепонка с провисшим краем"""
    n = len(B_); f = lambda i, u: B_[i].lerp(T_[i], u)+curl*(u*u); rows = []; m = 3
    for j in range(sub+1):
        row = []
        for i in range(n-1):
            for k in range(m): v = k/m; sc = 1-sag*sin(pi*v); u = j/sub*sc; row.append(f(i, u).lerp(f(i+1, u), v))
        row.append(f(n-1, j/sub)); rows.append(row)
    a.add(dbl(grid(rows, False)), mat); [a.add(tube([f(i, u) for u in (0, .35, .7, 1.04)], [r, r*.8, r*.5, r*.15], 5), ray) for i in range(n)]
def fishhead(t):
    ex, ey, ez, er = .052+.012*t, -.058, .020, .0255+.0065*t; mz = -.050; cv = lambda x: mz-.016*(x/.07)**2-.004*np.cos(x*60)*0; X = lambda p: np.abs(p.x)
    def base(p, eyes=True):
        x = X(p); q = F(x, p.y, p.z); d = ell(q, (0, .022, .030), (.080+.020*t, .102, .084-.012*t)); d = smin(d, ell(q, (0, -.050, -.030), (.062+.030*t, .064+.022*t, .044)), .045); d = smin(d, ell(q, (0, -.040, -.082), (.054+.030*t, .062+.020*t, .030)), .030); d = smin(d, cap(q, (0, .020, -.050), (0, .030, -.205), .066+.016*t, .074+.020*t), .040)
        d = smin(d, cap(q, (.018, -.088-.006*t, .046), (ex+.026, -.030, .052), .010, .013), .018); d = smin(d, cap(q, (.030, -.086, -.012), (.082+.02*t, -.010, -.050), .010, .015), .026)
        if eyes: r_ = np.sqrt((x-ex)**2+(q.y-ey)**2+(q.z-ez)**2); d = smin(d, r_-er*1.12, .012); f = np.sqrt((x-ex-.45*(ey-q.y))**2+(q.z-ez)**2)-er*.74; d = smax(d, -np.maximum(f, r_-er*1.6), .002); d = np.maximum(d, -(r_-er*.97))
        fr = sst(-.02, -.06, q.y); d = d-.0052*(gs(q.z-cv(x)-.0085, .0062)+1.15*gs(q.z-cv(x)+.0095, .0070))*sst(.095+.02*t, .070+.02*t, x)*fr      # губы-валики
        d = d+.0030*gs(np.hypot((x-.013)*1.0, (q.z+.012)*.55), .0050)*fr                                                                                        # ноздри-щели
        d = d+sum(.0062*gs(q.z+.088+k*.0165+(q.y-.0)*.55, .0036) for k in range(4))*gs(q.y-.012, .032)*sst(.03, .055, x)-sum(.0030*gs(q.z+.096+k*.0165+(q.y)*.55, .0036) for k in range(4))*gs(q.y-.012, .032)*sst(.03, .055, x)
        d = d+.0018*np.sin(q.z*260+q.y*90+np.sin(x*70)*2)*gs(q.y+.02, .05)*sst(.02, .06, x)*sst(.06, .0, q.z); d = d-.0022*np.sin(x*190+q.z*60)*np.sin(q.z*170)*sst(.02, .06, q.z)*(.5+t*.5); return d
    def reg(p): x = X(p); return np.maximum(np.maximum(p.z-cv(x), (p.y+.012)*.8+x*.18), -(p.z+.128))
    def slit(p): x = X(p); return np.maximum(np.maximum(np.abs(p.z-cv(x)+.001)-(.0042+.004*t)*np.clip(1-(x/(.086+.02*t))**2, 0, 1)**.5, p.y+.006), x-.088-.02*t)
    return base, reg, slit, (ex, ey, ez, er), cv
def deephead(a, st, part):
    t = .35 if st == 3 else 1.; C = V((0, -.005, 1.725)); base, reg, slit, (ex, ey, ez, er), cv = fishhead(t); sk = a.m('scalehide', DSK[st]); put = lambda bm, m: ([setattr(v, 'co', v.co+C) for v in bm.verts], a.add(bm, m)); g0 = dtint(st)
    def tint(p, m):
        x, y, z = p[0]-C.x, p[1]-C.y, p[2]-C.z; c = list(g0((x, y, z), m))
        if m == 'scalehide':
            q = P1((x, y, z)); d = float(base(q)[0]); dep = max(0, min(1, (-d-.0025)/.004)); mo = gs1(z-float(cv(abs(x))), .010)*max(0, min(1, (-.03-y)/.04)); so = gs1(hypot(abs(x)-ex, z-ez), er*1.25)*max(0, min(1, (.0-y)/.04)); gi = sum(gs1(z+.088+k*.0165+y*.55, .0042) for k in range(4))*gs1(y-.012, .034)*max(0, min(1, (abs(x)-.04)/.015))
            for w, f in ((dep, (.55, .16, .15)), (mo*.65*(1-dep), (.78, .58, .60)), (so*.6, (.58, .60, .60)), (min(1, gi)*.85, (1.15, .42, .40))): c = [c[i]*(1+(f[i]-1)*w) for i in range(3)]
        return c
    a.tint = tint
    if part == 'jaw':
        put(mesh_sdf(lambda p: np.maximum(smax(base(p, False), reg(p), .002), -(base(p, False)+.016)), (0, -.17, -.14), (.13, .02, -.02), .0034, True, 1700), sk)
    else:
        hf = lambda p: smax(base(p)+.0030*sst(0, -.008, reg(p)), -slit(p), .002); put(mesh_sdf(hf, (0, -.175, -.215), (.135, .135, .135), .0032, True, 8200), sk)
        ew = a.m('eyeball', '#6f6a46' if st == 4 else '#a39e80'); ir = a.m('eye_iris', '#a87a1c' if st == 4 else '#5e5c28'); pu = a.m('eye_pupil', '#050504'); gl = a.m('eye_glint', '#f4efe2', .3)
        for s in (-1, 1):
            c = V((s*ex, ey, ez)); ax = V((s*.45, -1, .02)).normalized(); u_ = ax.cross(V((0, 0, 1))).normalized(); w_ = u_.cross(ax); n = 22; R_ = []; bm = bmesh.new(); rs = (.30, .52, .60, .80, .97); o = bm.verts.new(c+ax*er); fm = []
            for r in rs: h = sqrt(1-r*r); R_.append([bm.verts.new(c+ax*er*h+(u_*cos(i/n*6.283)+w_*sin(i/n*6.283))*er*r) for i in range(n)])
            bm.free(); q = lambda r0, r1, m: a.add(grid([[C+c+ax*er*sqrt(max(0, 1-r*r))+(u_*cos(i/n*6.283)+w_*sin(i/n*6.283))*er*r for i in range(n)] for r in [r0+(r1-r0)*j/4 for j in range(5)]], True, True), m)
            q(.50, .99, ew); q(.001, .52, ir)
            a.add(sph(1, 1, 1, seg=14, rings=8), pu, Tr(*(C+c+ax*er*.90)) @ M((tuple(u_)+(0,), tuple(ax)+(0,), tuple(w_)+(0,), (0, 0, 0, 1))).transposed() @ M.Diagonal((er*.13 if st == 4 else er*.2, er*.13, er*.36 if st == 4 else er*.24, 1)))
            put(sph(er*.09, er*.05, er*.09, at=c+ax*er*1.0+w_*er*.28-u_*er*.25*s, seg=7, rings=5), gl)
        fm = a.m('fin', '#6a4640' if st == 3 else '#5c3832'); ry = a.m('finray', mix(DSK[st], '#14100c', .5)); b0 = lambda p: base(p, False)
        on = lambda v, o=-.003: onto(b0, V(v), o)+C
        # гребень на черепе и щёчные плавники
        L_ = [(.05+.0*i, i) for i in range(7)]; B_ = [on((0, -.050+i*.030, .115-.004*i*i*.6)) for i in range(7)]; H = (.030, .052, .066, .072, .066, .052, .034); k = .55 if st == 3 else 1.25; finw(a, B_, [p+V((0, .030*k+.004*i, H[i]*k)) for i, p in enumerate(B_)], fm, ry, 5, .35, .0036)
        for s in (-1, 1):
            B_ = [on((s*.10, .030+.006*i, .030-.026*i)) for i in range(5)]; e = .040 if st == 3 else .095; finw(a, B_, [p+V((s*e*(.75-.08*i), e*(.75-.05*i), e*(.35-.32*i))) for i, p in enumerate(B_)], fm, ry, 4, .32, .0032)
            if st == 4: [a.add(tube([on((s*(.030+.026*j), -.13, -.092)), on((s*(.030+.026*j), -.13, -.092))+V((s*.012, -.020, -.040)), on((s*(.030+.026*j), -.13, -.092))+V((s*.020, -.006, -.095+.02*j))], [.0065, .0042, .0010], 6), fm) for j in range(2)]
    tm = a.m('teeth', '#cfc6a2'); rr = random.Random(st*3+len(part)); n = 9 if st == 3 else 13; up = part != 'jaw'; W = .056+.018*t
    for i in range(n):
        u = (i+.5)/n*2-1; x = u*W; p = onto(lambda p: base(p, False), V((x, -.20, float(cv(abs(x)))+(.006 if up else -.006))), -.0095); L = (.010+.010*t)*rr.uniform(.65, 1.25)*(1.25 if abs(u) > .3 and abs(u) < .6 else 1); s = -1 if up else 1; a.add(tube([C+p+V((0, .002, -s*.004)), C+p+V((0, -.0015, s*L*.5)), C+p+V((0, .002, s*L))], [.0030, .0021, .0004], 5), tm)
def torso_f(st):
    k = 0. if st == 3 else 1.
    def f(p):
        x = np.abs(p.x); q = F(x, p.y, p.z); z = q.z; d = ell(q, (0, .012, 1.27), (.172+.026*k, .128+.020*k, .205)); d = smin(d, ell(q, (0, -.006-.014*k, 1.03), (.138+.022*k, .110+.026*k, .150)), .07); d = smin(d, ell(q, (0, .002, .885), (.150, .112, .092)), .06); d = smin(d, cap(q, (.09, .0, 1.425), (.196, .0, 1.405), .070, .064), .05); d = smin(d, ell(q, (0, .082+.02*k, 1.395), (.140+.02*k, .078+.026*k, .135)), .05); d = smin(d, cap(q, (0, .020, 1.42), (0, .012, 1.60), .098, .076+.012*k), .05); d = smin(d, cap(q, (.092, 0, .90), (.094, 0, .84), .082, .080), .04)
        d = smin(d, ell(q, (.082, -.092-.012*k, 1.33), (.075, .034, .055)), .035); rb = sst(.02, .07, x)*sst(1.02, 1.12, z)*sst(1.44, 1.33, z)*sst(.12, .02, q.y); d = d+(.0048+.0014*k)*np.sin((z+x*.35+q.y*.2)*175)*rb; d = d+.007*gs(x, .012)*sst(.02, -.06, q.y)*sst(1.0, 1.1, z)*sst(1.45, 1.38, z)
        d = d-(.010+.007*k)*np.clip(np.cos(z*120), 0, 1)**2*gs(x, .020)*sst(.02, .08, q.y)*sst(.86, .95, z)*sst(1.56, 1.48, z); d = d-.012*gs(np.hypot(x-.10, z-1.32-.0), .055)*sst(.05, .10, q.y)
        if k: d = d-.0042*np.abs(np.sin((z-.02*np.cos(x*22))*64))*gs(x, .085)*sst(-.04, -.09, q.y)*sst(.90, .98, z)*sst(1.44, 1.36, z)   # брюшные пластины
        return d
    return f
def rags(a, fb, mat, inn, z0, z1, seed, off=.016, holes=.10, hem=.09, h=.0075, lo=(-.28, -.24), hi=(.28, .26), tris=3600, sleeve=None):
    """рваная ткань: оболочка поля тела, дыры и лохмотья — шумом"""
    s1, s2 = seed*1.7, seed*3.1
    def f(p):
        d = fb(p); t = np.arctan2(p.x, -p.y); n = np.sin(t*2+s1+p.z*5)*.5+np.sin(t*5+s2-p.z*9)*.28+np.sin(t*2-p.z*12+s2)*.32+.10*np.sin(t*23+p.z*40); fo = .0055*np.sin(t*11+n*2.2+p.z*4); sh = np.abs(d-off-fo)-.0042; hm = z0+hem*(np.abs(np.sin(t*4.5+s1))**.7*.75+np.abs(np.sin(t*13+s2))*.35); hole = (.98-holes*2.4)-n; return np.maximum(np.maximum(sh, hm-p.z), np.maximum(p.z-z1-.012*n, -hole*.05))
    a.add(mesh_sdf(f, (lo[0], lo[1], z0-.01), (hi[0], hi[1], z1+.03), h, False, tris), mat)
def dskin(a, fn, lo, hi, h, tris, st, sym=False, mir=False, back=1):
    bm = mesh_sdf(fn, lo, hi, h, sym, tris); mirror_x(bm) if mir else None; a.add(bm, a.m('scalehide', DSK[st])); a.nfn = nfn_of(fn if not sym else (lambda p: fn(F(np.abs(p.x), p.y, p.z))), mir, ('scalehide',)); a.tint = dtint(st, back=back)
HUM = lambda n: BUILDERS[n][0]
def human_part(a, name, s, ren=None):
    t = A('tmp', ao=0); HUM(name)(t); RC = {'cloth': '#7a6248', 'cuff': '#5e4b37', 'trousers': '#34363c'}; idx = {i: a.m((ren or {}).get(nm, nm), RC.get(nm) or '#%02x%02x%02x' % tuple(int(v*255) for v in col), em) for i, (nm, col, em) in enumerate(t.ml)}; bm = t.bm
    if s > 0 and name not in ('foot',): mirror_x(bm)
    a.add(bm, lambda f: idx[f.material_index])
def webs(a, s, mat, tips, bases, sag=.35):
    """перепонка между пальцами; точки заданы для правой руки"""
    X = lambda v: V((-v[0] if s > 0 else v[0], v[1], v[2]))
    for i in range(len(tips)-1):
        rows = []
        for j in range(6): u = j/5; A_ = V(bases[i]).lerp(V(tips[i]), u*.86); B_ = V(bases[i+1]).lerp(V(tips[i+1]), u*.86); rows.append([X(A_.lerp(B_, v)+V((-.003*sin(pi*v), 0, sag*.03*u*sin(pi*v)*(1 if True else 0)))) for v in (0, .25, .5, .75, 1)])
        a.add(dbl(grid(rows, False)), mat)
def deep_part(st, part):
    def fn(a):
        s = 0 if '_' not in part else (-1 if part[-1] == 'R' else 1); pt = part.split('_')[0]; m = s > 0; shirt, trs = '#7a6248', '#34363c'; hum = st <= 2
        if pt in ('head', 'jaw') and hum:
            nm = 'deep%d' % st; return head2(a, (0, -.005, 1.725), DSK[st], DEEP_HEAD[st], pt, nm)
        if pt in ('head', 'jaw'): return deephead(a, st, pt)
        fm = a.m('fin', '#6a4640' if st < 4 else '#5c3832'); ry = a.m('finray', mix(DSK[st], '#14100c', .5)); wm = a.m('web', mix(DSK[st], '#b87a6a', .4)); cl = a.m('claw', '#1e1a16'); T = lambda v: V((-v[0] if m else v[0], v[1], v[2]))
        if pt == 'body':
            if hum:
                cfg = {'cloth': shirt, 'skin': DSK[st], 'trousers': trs, 'nobelt': 0}; torso(a, cfg); c2 = a.m('cloth2', mix(shirt, '#000000', .2)); collar(a, cfg, 1.49, 1.54, .018, c2); bv = body_bvh(a); cband(a, bv, V((0, 0, 0)), [(-.013, 1.46), (.013, 1.46)], [(-.013, .99), (.013, .99)], c2, .003); buttons(a, body_bvh(a), [(0, z) for z in (1.42, 1.32, 1.22, 1.12, 1.02)], a.m('button', '#2a2016'), .0075); patch_pocket(a, cfg, a.m('cloth', shirt), c2, .055, .125, 1.24, 1.33); return
            f = torso_f(st); dskin(a, f, (0, -.24, .80), (.285, .27, 1.62), .0095, 9000, st, True)
            a.add(tube([V((0, .105+.02*(st == 4), .93+i*.01)) for i in range(2)], .004, 4), ry); on = lambda z: onto(f, V((0, .30, z)), -.006); n = 9 if st == 3 else 12; B_ = [on(.94+i*(.60/(n-1))) for i in range(n)]; k = .045 if st == 3 else .15
            finw(a, B_, [p+V((0, k*sin(pi*(.16+.74*i/(n-1)))**.7*(1.12 if i % 2 else .9), k*.35)) for i, p in enumerate(B_)], fm, ry, 5, .34, .0050)
            if st == 3:
                rg = a.m('rag', mix(shirt, '#5a4a38', .3)); rags(a, f, rg, None, .93, 1.485, 2.0, holes=.075, hem=.17, h=.0066, tris=5200); tr = a.m('trousers', trs); g = lambda p: f(p)-.004; a.add(mesh_sdf(lambda p: np.maximum(np.abs(g(p)-.008)-.004-.003*np.sin(np.arctan2(p.x, -p.y)*9+p.z*30), np.maximum(p.z-1.0-.006*np.sin(p.x*60), .80-p.z)), (0, -.20, .79), (.24, .20, 1.03), .0075, True, 1500), tr); beltv(a, {}, .975, .034, .020, a.m('belt', '#2a2018'))
            else:
                rags(a, f, a.m('rag', '#3a3a32'), None, .66, .985, 5.0, off=.020, holes=.05, hem=.16, tris=2200); [a.add(tube([V((cos(t)*.172, sin(t)*.132-.004, .975+dz+.006*sin(t*3))) for t in [i/26*6.283 for i in range(27)]], .010, 6, False, False), a.m('rope', '#6a5a3a')) for dz in (0, .018)]
                [a.add(tube([V((x_, -.142, .972)), V((x_*1.2, -.158, .86)), V((x_*1.05, -.150, .76))], [.010, .009, .012], 6), a.m('rope', '#6a5a3a')) for x_ in (.03, .055)]
            return
        if hum:
            if pt == 'au': return human_part(a, 'arm_up', s)
            if pt == 'al':
                human_part(a, 'arm_lo', s, {'skin': 'skin'})
                if st == 2: B_ = [V((0, .046-.010*(i/5), -.04-.034*i)) for i in range(6)]; finw(a, B_, [p+V((0, .030*sin(pi*(.2+.7*i/5)), .012)) for i, p in enumerate(B_)], fm, ry, 4, .3, .0028)
                return
            if pt in ('hd', 'fg'):
                base_ = hand_f if pt == 'hd' else FING; f = (lambda p: base_(p)-.0011*st*scpat(F(p.y, p.x, p.z), .0085)*sst(.004, -.004, p.x)); n = [((.012, -.058, -.094), .0065)] if pt == 'hd' else [((.0135, y, -L+r*1.1), r*.62) for y, L, r in FY]; handmesh(a, s, f, *(((-.036, -.080, -.116), (.045, .050, .042), 2300) if pt == 'hd' else ((-.018, -.050, -.092), (.040, .046, .024), 2700)), n); t0 = a.tint; KN[f] = []
                bm_c = hx(DSK[st]); ns = hx(NSKIN); r_ = [bm_c[i]/ns[i] for i in range(3)]; w0 = .55 if st == 1 else 1.
                def tint(p, mm):
                    c = t0(p, mm); x = -p[0] if m else p[0]; e = float(scpat(P1((p[1], x, p[2])), .0085)[0]); w = max(0, min(1, (.004-x)/.008))*w0; g = (.62+.40*e, .80+.32*e, .76+.32*e); return [c[i]*(1+(g[i]-1)*w)*(r_[i] if mm == 'skin' else 1) for i in range(3)]
                a.tint = tint if True else None
                if st == 2 and pt == 'fg': tp = [(.0205*.86, y*1.0, -L*.92) for y, L, r in FY]; bs = [(-.001, y, .004) for y, L, r in FY]; webs(a, s, wm, tp, bs, .5)
                return
            if pt == 'lu': return human_part(a, 'leg_up', s)
            if pt == 'll': return human_part(a, 'leg_lo', s)
            return human_part(a, 'foot', s)
        k = 1. if st == 4 else .3
        if pt == 'au':
            f = lambda p: smin(smin(cap(p, (0, 0, -.01), (0, 0, -.29), .058+.008*k, .040+.004*k), ell(p, (-.008, .0, -.055), (.056+.01*k, .062+.008*k, .085)), .03), smin(ell(p, (0, -.022, -.165), (.036, .036+.006*k, .080)), ell(p, (0, .024, -.175), (.036, .034+.006*k, .085)), .02), .02)-.0016*np.sin(p.z*150+np.arctan2(p.x, p.y)*2)*gs(p.z+.27, .04); dskin(a, f, (-.09, -.09, -.35), (.09, .09, .085), .0070, 1700, st, False, m)
            if st == 3: rags(a, f, a.m('rag', mix(shirt, '#5a4a38', .3)), None, -.20, .02, 1.0+s, off=.012, holes=.08, hem=.10, h=.006, lo=(-.1, -.1), hi=(.1, .1), tris=1100)
            else: B_ = [V(T((-.030, .045, -.06-.036*i))) for i in range(5)]; finw(a, B_, [p+T((-.012, .034*sin(pi*(.2+.7*i/4)), .012)) for i, p in enumerate(B_)], fm, ry, 4, .3, .0034)
        elif pt == 'al':
            f = lambda p: smin(smin(cap(p, (0, 0, .0), (0, 0, -.27), .041+.004*k, .027+.004*k), ell(p, (-.004, -.012, -.075), (.040+.006*k, .044+.006*k, .085)), .025), ell(p, (0, .030, -.012), (.018, .018, .030)), .02)-.0022*(gs(p.x-.012, .006)+gs(p.x+.012, .006))*sst(-.12, -.2, p.z)*sst(0, -.02, p.y); dskin(a, f, (-.075, -.085, -.315), (.075, .085, .06), .0060, 1900, st, False, m)
            n = 7; B_ = [T((-.006, .036-.012*(i/6)**.7, -.030-.036*i)) for i in range(n)]; e = .055 if st == 3 else .105; finw(a, B_, [p+T((-.02, e*sin(pi*(.2+.68*i/6))**.8, .030+.02*k)) for i, p in enumerate(B_)], fm, ry, 5, .34, .0042)
        elif pt == 'hd':
            f = lambda p: smin(smin(rbx(p, (0, 0, -.055), (.017+.003*k, .043+.006*k, .050), .015)+.010*sst(-.045, .0, p.z)*sst(.012, .04, np.abs(p.y)), cap(p, (0, 0, .024), (0, 0, -.015), .026+.003*k, .028), .02), chain(p, [(.004, -.030, -.024), (.018, -.062, -.056), (.026, -.080, -.092), (.028, -.084, -.122-.016*k)], [.0145, .0125, .0100, .0060], .004), .012)-.0030*sum(gs(p.y-y*1.18, .0042) for y in (-.0305, -.0105, .0098, .029))*sst(.0, -.012, p.x)*sst(-.01, -.05, p.z); dskin(a, f, (-.045, -.105, -.155), (.055, .062, .052), .0038, 1900, st, False, m)
            q = T((.028, -.084, -.120-.016*k)); a.add(tube([q, q+T((.004, -.003, -.018)), q+T((.012, -.002, -.034))], [.0058, .0040, .0005], 6), cl); webs(a, s, wm, [(.026, -.080, -.100), (-.001, -.036, -.106)], [(.002, -.030, -.030), (-.001, -.034, -.070)], .9)
        elif pt == 'fg':
            G = [(-.036, .108+.02*k, .0100), (-.0125, .122+.024*k, .0105), (.0118, .112+.022*k, .0100), (.0345, .090+.018*k, .0088)]; sp = 1.42; J = lambda y, L: [(-.001, y, .014), (.004, y*1.12, -.38*L), (.014, y*1.28, -.70*L), (.028, y*sp, -L)]
            def f(p):
                d = None
                for y, L, r in G: P_ = J(y, L); q = chain(p, P_, [r*1.08, r*.94, r*.84, r*.52], .004); [None for _ in ()]; q = smin(q, np.sqrt(sum((c-e)**2 for c, e in zip((p.x, p.y, p.z), P_[1])))-r*1.12, .006); q = smin(q, np.sqrt(sum((c-e)**2 for c, e in zip((p.x, p.y, p.z), P_[2])))-r*1.0, .005); d = q if d is None else smin(d, q, .003)
                return d
            dskin(a, f, (-.022, -.066, -.160), (.046, .066, .028), .0032, 2600, st, False, m)
            for y, L, r in G: q = T(J(y, L)[3]); a.add(tube([q+T((-.002, 0, .004)), q+T((.005, .0, -.014)), q+T((.016, .0, -.028))], [r*.55, r*.38, .0005], 6), cl)
            webs(a, s, wm, [J(y, L)[3] for y, L, r in G], [(-.001, y, .010) for y, L, r in G], .9)
        elif pt == 'lu':
            f = lambda p: smin(smin(cap(p, (0, 0, .0), (0, 0, -.42), .078+.008*k, .046+.006*k), ell(p, (0, -.030, -.17), (.060+.008*k, .052+.008*k, .150)), .03), ell(p, (0, .030, -.19), (.050, .046+.008*k, .150)), .03)
            if st == 3: human_part(a, 'leg_up', s); return
            dskin(a, f, (-.115, -.115, -.49), (.115, .115, .11), .0085, 1800, st, False, m)
        elif pt == 'll':
            f = lambda p: smin(smin(cap(p, (0, 0, 0), (0, 0, -.40), .047+.006*k, .030+.006*k), ell(p, (0, .024, -.12), (.044+.006*k, .046+.008*k, .095)), .03), ell(p, (0, -.030, -.004), (.030, .024, .036)), .02)-.0030*gs(p.x, .008)*sst(-.02, -.035, p.y)*sst(-.05, -.12, p.z); dskin(a, f, (-.085, -.09, -.46), (.085, .10, .075), .0070, 1700, st, False, m)
            if st == 3: rags(a, f, a.m('trousers', trs), None, -.27, .05, 4.0+s, off=.016, holes=.03, hem=.12, h=.0065, lo=(-.1, -.1), hi=(.1, .11), tris=1500)
            else: B_ = [V((0, .066-.028*(i/6), -.09-.045*i)) for i in range(7)]; finw(a, B_, [p+V((0, .085*sin(pi*(.18+.7*i/6))**.8, -.018)) for i, p in enumerate(B_)], fm, ry, 5, .34, .0042)
        elif pt == 'ft':
            A_ = -ANKLE; G = [(-.052, -.205, .0125), (-.018, -.232, .0130), (.020, -.226, .0125), (.054, -.192, .0115)]; e = 1+.14*k
            f = lambda p: smin(smin(cap(p, (0, .004, .03), (0, .010, -.040), .036+.006*k, .034+.006*k), ell(p, (0, .022, A_+.030), (.034*e, .042, .030)), .022), smin(ell(p, (0, -.055, A_+.024), (.046*e, .085, .026)), smin(smin(*[chain(p, [(y*.55, -.075, A_+.022), (y*.85, -.145, A_+.026), (y*1.1*e, l_*e, A_+.012)], [r*1.15, r, r*.72], .004) for y, l_, r in G[:2]], .004), smin(*[chain(p, [(y*.55, -.075, A_+.022), (y*.85, -.145, A_+.026), (y*1.1*e, l_*e, A_+.012)], [r*1.15, r, r*.72], .004) for y, l_, r in G[2:]], .004), .004), .014), .022)
            dskin(a, lambda p: np.maximum(f(p), A_+.001-p.z), (-.105, -.30, A_-.002), (.105, .085, .075), .0056, 2100, st, False, m); X = [T((y*1.1*e, l_*e, A_+.012)) for y, l_, r in G]
            [a.add(tube([q+V((0, .006, .002)), q+V((0, -.016, .003)), q+V((0, -.034, -.009))], [.0085, .0058, .0006], 6), cl) for q in X]; B_ = [T((y*.75, -.095, A_+.016)) for y, l_, r in G]
            for i in range(3): a.add(dbl(grid([[B_[i].lerp(X[i], u*.88).lerp(B_[i+1].lerp(X[i+1], u*.88), v)+V((0, .030*u*sin(pi*v), 0)) for v in (0, .25, .5, .75, 1)] for u in (0, .25, .5, .75, 1)], False)), wm)
    return fn
DPL = []
for _st in (1, 2, 3, 4):
    for _pt in ['body', 'head', 'jaw']+[q+'_'+d for q in ('au', 'al', 'hd', 'fg', 'lu', 'll', 'ft') for d in 'RL']: _n = 'deep%d_%s' % (_st, _pt); BUILDERS[_n] = (deep_part(_st, _pt), {'ao': .75, 'ground': False, 'aod': .10}); DPL.append(_n); Z.SUBD.discard(_n); Z.SUBD2.discard(_n)
grp('v2_deep.json', *DPL)

# ================================================================ «бесы» — крылатое племя Древнего: иссохшее тело, череп-спрут, перепончатые крылья. Начало координат — грудь.
def imp_f():
    armA = [(.205, .03, .30), (.40, -.24, .02), (.31, -.60, -.24)]; legA = [(.115, .05, -.52), (.20, -.24, -.70), (.165, .07, -.98)]
    TN = [[(x0, -.135-.02*(i % 2), .545-.012*i), (x0*1.25+.01, -.215, .43-.03*(i % 2)), (x0*1.5+.012*(i-1), -.185-.03*(i % 2), .30-.05*(i % 3)), (x0*1.2+.03*(i % 2), -.235, .20-.04*(i % 3))] for i, x0 in enumerate((.012, .042, .070, .094))]
    def f(p):
        x = np.abs(p.x); q = F(x, p.y, p.z); z = q.z; y = q.y
        d = ell(q, (0, .0, .17), (.205, .150, .235)); d = smin(d, ell(q, (0, .035, -.20), (.105, .085, .20)), .10); d = smin(d, ell(q, (0, .045, -.50), (.135, .095, .095)), .07); d = smin(d, ell(q, (0, .095, .30), (.17, .095, .15)), .06)
        d = smin(d, cap(q, (.07, .03, .345), (.215, .03, .31), .070, .060), .05); d = smin(d, cap(q, (0, .05, .34), (0, -.03, .58), .078, .068), .05)
        rb = sst(.015, .06, x)*sst(-.10, .02, z)*sst(.36, .24, z)*sst(.12, .0, y); d = d+.0105*np.sin((z+x*.45+y*.3)*98)*rb+.012*gs(x, .012)*sst(0, -.08, y)*sst(-.05, .05, z)*sst(.36, .28, z)
        d = d+.018*gs(np.hypot(x, (z+.10)*.6), .06)*sst(0, -.04, y)-.020*np.clip(np.cos(z*62), 0, 1)**3*gs(x, .020)*sst(.02, .08, y)*sst(-.55, -.45, z)*sst(.50, .42, z)
        # череп: вытянут назад, надбровья, впалые глазницы, щупальца вместо рта
        h = ell(q, (0, .035, .735), (.118, .175, .125)); h = smin(h, ell(q, (0, .185, .80), (.075, .150, .085)), .07); h = smin(h, ell(q, (0, -.085, .640), (.080, .080, .085)), .05); h = smin(h, cap(q, (.018, -.140, .705), (.105, -.075, .765), .016, .022), .022)
        h = smax(h, -ell(q, (.054, -.150, .680), (.032, .045, .020)), .014); h = h+.010*gs(np.hypot((x-.095), (z-.61)*.8), .028)*sst(.03, -.03, y); d = smin(d, h, .030)
        for i, P_ in enumerate(TN): d = smin(d, chain(q, P_, [.021, .017, .012, .004], .010), .012)
        S_, E_, W_ = armA; m1 = tuple(S_[i]*.55+E_[i]*.45 for i in range(3)); m2 = tuple(E_[i]*.68+W_[i]*.32 for i in range(3))
        ar = chain(q, [S_, m1, E_], [.066, .050, .034], .02); ar = smin(ar, chain(q, [E_, m2, W_], [.036, .043, .024], .02), .012); ar = smin(ar, ell(q, (W_[0], W_[1]-.03, W_[2]-.02), (.042, .050, .026)), .02); d = smin(d, ar, .035)
        S_, E_, W_ = legA; m1 = tuple(S_[i]*.55+E_[i]*.45 for i in range(3)); m2 = tuple(E_[i]*.65+W_[i]*.35 for i in range(3))
        lg = chain(q, [S_, m1, E_], [.082, .066, .038], .02); lg = smin(lg, chain(q, [E_, m2, W_], [.040, .046, .024], .02), .012); lg = smin(lg, cap(q, (W_[0], W_[1]+.02, W_[2]), (W_[0]+.01, W_[1]-.11, W_[2]-.035), .028, .024), .02); d = smin(d, lg, .04)
        return d-.0028*np.sin(x*62+z*31)*np.sin(z*71+y*40)
    return f
@asset('imp_body', ground=False, flip=True, ao=1.0, aod=.4)
def _(a):
    f = imp_f(); sk = a.m('scalehide', '#33463f'); cl = a.m('claw', '#1a1613'); sp = a.m('claw2', '#2a2620'); ey = a.m('eye', '#ff3a1c', 1.0); a.add(mesh_sdf(f, (0, -.70, -1.06), (.52, .40, .92), .0095, True, 7000), sk)
    a.nfn = nfn_of(f, False, ('scalehide',))
    def tint(p, m):
        if m != 'scalehide': return (1, 1, 1)
        x, y, z = p; n = NZ(x, y, z, 5, 3); n2 = NZ(x, y, z, 17, 5); k = .92-.9*max(-.25, min(.25, y))+.55*n+.3*n2; w = max(0, min(1, (.60-z)/.1))*max(0, min(1, (z-.12)/.1))*max(0, min(1, (-.14-y)/.05)); r = max(0, .5-abs(z-.10))*max(0, -y-.05)*1.6
        c = [k*(1+r*.7), k*(1+r*.4), k*(1+r*.2)]; return tuple(c[i]*(1+((1.25, .72, .74)[i]-1)*w) for i in range(3))
    a.tint = tint
    for s in (-1, 1):
        E_ = V((s*.40, -.24, .02)); W_ = V((s*.31, -.64, -.265)); d0 = (W_-E_).normalized()
        for o in (-1.5, -.5, .5, 1.5):   # когти: сустав и крюк
            b = W_+V((o*.021, .012, .004)); k = b+d0*.075+V((o*.026, -.02, .022)); t = k+d0*.11+V((o*.012, -.005, -.10)); a.add(tube([b, b.lerp(k, .55)+V((0, 0, .010)), k], [.0155, .0125, .0125], 7), cl); a.add(tube([k, k.lerp(t, .5)+V((0, -.026, .018)), t], [.0135, .0095, .001], 7), sp)
        b = W_+V((-s*.03, .03, 0)); a.add(tube([b, b+V((-s*.05, -.03, -.03)), b+V((-s*.045, -.06, -.11))], [.015, .012, .001], 7), sp)
        An = V((s*.172, -.045, -1.012))
        for o in (-1, 0, 1): b = An+V((o*.020, 0, 0)); a.add(tube([b, b+V((o*.022, -.075, .012)), b+V((o*.036, -.135, -.045))], [.015, .011, .001], 7), sp)
        a.add(tube([V((s*.172, .09, -.975)), V((s*.176, .135, -.985)), V((s*.176, .165, -1.03))], [.015, .010, .001], 6), sp)
        a.add(tube([V((s*.215, .05, .345)), V((s*.27, .10, .45)), V((s*.275, .17, .56))], [.026, .016, .001], 7), sp); a.add(tube([V((s*.40, -.215, .02)), V((s*.45, -.17, .06)), V((s*.49, -.09, .09))], [.017, .011, .001], 6), sp)
        a.add(sph(.0135, .0135, .0095, at=(s*.053, -.128, .682), seg=12, rings=8), ey)
    for i in range(7):
        z = -.34+i*.115; p0 = V((0, .30, z)); p = onto(f, p0, -.008); a.add(tube([p, p+V((0, .045, .012)), p+V((0, .075, .050+.008*(i % 2)))], [.015, .010, .001], 6), sp)
def imp_wing2(a, side):
    P = lambda x, y, z: V((side*x, y, z)); mem = a.m('web', '#3d2422'); bone = a.m('scalehide', '#2b3933'); ray = a.m('finray', '#231c1a'); cl = a.m('claw', '#1a1613'); rr = random.Random(95); W = P(.60, .30, .45); r0 = P(0, 0, 0)
    tips = [P(1.02, .34, 1.17), P(1.62, .40, .98), P(1.97, .40, .50), P(1.78, .32, -.16), P(1.18, .20, -.44)]; end = P(.22, .04, -.52)
    a.add(tube([r0, r0.lerp(W, .45)+P(.02, .03, -.03), W], [.058, .042, .036], 10), bone); a.add(sph(.047, at=W, seg=10, rings=8), bone); a.add(tube([W, W+P(-.04, -.05, .10), W+P(-.08, -.14, .15)], [.024, .015, .001], 7), cl)
    B_ = lambda t, u: W.lerp(t, u)+P(0, .05*sin(pi*u), .07*sin(pi*u)*(1 if t.z > .3 else .3))
    for t in tips: a.add(tube([B_(t, u) for u in (0, .2, .45, .5, .55, .8, 1.03)], [.026, .017, .013, .019, .013, .008, .001], 7), ray)
    def sheet(fa, fb, sag, nu=12, nv=8, sd=1):
        rows = []
        for j in range(nu+1):
            u = j/nu; row = []
            for k in range(nv+1):
                v = k/nv; e = 1-sag*sin(pi*v)*u; tr = 0 if j < nu or k in (0, nv) else .05*NZ(v*7+sd, sd*3, 0, 1.7); q = fa(u*(e-tr)).lerp(fb(u*(e-tr)), v); q += P(0, .055*sin(pi*v)*sin(pi*min(1, u*1.1))+.010*sin(u*21+v*9+sd), 0); row.append(q)
            rows.append(row)
        a.add(dbl(grid(rows, False)), mem)
    for i in range(len(tips)-1): sheet(lambda u, t=tips[i]: B_(t, u), lambda u, t=tips[i+1]: B_(t, u), .30, sd=i+1)
    sheet(lambda u: B_(tips[-1], u), lambda u: W.lerp(r0, min(1, u*1.6)) if u < .625 else r0.lerp(end, (u-.625)/.375), .22, 14, 9, 9)
    def tint(p, m):
        if m != 'web': return (1, 1, 1)
        x, y, z = p; n = NZ(x*side, y, z, 4, 7); n2 = abs(NZ(x*side, y*.3, z, 9, 11)); d = hypot(x*side-.6, z-.45); vein = max(0, 1-n2*14); k = .82+.5*n+.22*d; return (k*(1+.35*vein), k*(1-.25*vein), k*(1-.22*vein))
    a.tint = tint
@asset('imp_wing_L', ground=False, flip=True, ao=.5, aod=.4)
def _(a): imp_wing2(a, 1)
@asset('imp_wing_R', ground=False, flip=True, ao=.5, aod=.4)
def _(a): imp_wing2(a, -1)
for _n in ('imp_body', 'imp_wing_L', 'imp_wing_R'): Z.SUBD.discard(_n); Z.SUBD2.discard(_n)
grp('v2_imp.json', 'imp_body', 'imp_wing_L', 'imp_wing_R')
