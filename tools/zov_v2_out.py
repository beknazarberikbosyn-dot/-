# zov_v2_out.py — уличные предметы, лодки, шхуна, маяк, надгробия, алтарь. Исполняется из zov_v2.py после zov_v2_props.py. Опорные размеры прежние.
grp('v2_out.json', 'crate_a', 'crate_b', 'barrel', 'fence', 'lamp', 'bench', 'cart', 'stall', 'boat_a', 'boat_b', 'ropecoil', 'trap', 'buoy', 'anchor', 'mailbox', 'noticeboard', 'well', 'netrack', 'lighthouse', 'bollard', 'signpost', 'schooner', 'wreck', 'grave_a', 'grave_b', 'grave_c', 'grave_d', 'altar', 'idol', 'idol_shelf', 'safe', 'lectern', 'sculptor_table', 'door', 'motel_sign', 'brazier', 'obelisk')
def text_mesh(body, size=.5, extrude=.02, font=None):
    """надпись без упрощения граней: у букв сохраняются отверстия"""
    cu = bpy.data.curves.new('zov_txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3; ob = bpy.data.objects.new('zov_txt', cu); bpy.context.scene.collection.objects.link(ob); oe = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); oe.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bmesh.ops.triangulate(bm, faces=list(bm.faces)); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update(); xform(bm, Rx(pi/2)); return bm
def fin(pts, t=.004, T=None): return poly_extrude(pts, t, T)
def circ(r, z=0, n=16, c=(0, 0), a0=0.0, a1=6.28319): return [V((c[0]+cos(a0+(a1-a0)*k/n)*r, c[1]+sin(a0+(a1-a0)*k/n)*r, z)) for k in range(n+1)]
def ropering(a, m, r, t, z, T=None, n=20): a.add(tube(circ(r, z, n), t, 6, False, False, T=T), m)
def nail(a, m, pts, T=None, r=.009):
    for p in pts: a.add(sph(r, r*.5, r, at=p, seg=5, rings=3, T=T), m)
def crate(a, lid=True):
    w, wd_, wl = wd(a, '#66503a'); w3 = a.m('wood3', '#5a4835'); fr = a.m('frame', WOODD); dk = a.m('inner', '#17110b'); ir = a.m('iron', IRON); rr = random.Random(11); s = 1.1; ms = [w, wl, w3]
    a.add(box(s-.12, s-.12, s-.1, (0, 0, s/2)), dk)
    for q in range(4):
        T = Rz(q*pi/2)
        for i in range(5): h = (s-.04)/5; a.add(rbox(s-.1+rr.uniform(-.01, .01), .03, h-.014, (0, -s/2+.035+rr.uniform(-.004, .006), .02+h*(i+.5)), .006, T @ Tr(0, 0, 0) @ Ry(rr.uniform(-.006, .006))), ms[rr.randint(0, 2)])
        for x in (-1, 1): a.add(rbox(.11, .035, s, (x*(s/2-.055), -s/2+.012, s/2), .008, T), fr)
        for z in (.06, s-.06): a.add(rbox(s-.24, .035, .11, (0, -s/2+.012, z), .008, T), fr)
        if q % 2 == 0: a.add(rbox(.1, .03, 1.2, (0, 0, 0), .008, T @ Tr(0, -s/2+.014, s/2) @ Ry(.785*(1 if q else -1))), fr)
        else:
            for x in (-.26, .26): a.add(rbox(.1, .03, s-.24, (x, -s/2+.014, s/2), .008, T), fr)
        nail(a, ir, [(x*(s/2-.055)+d, -s/2-.008, z) for x in (-1, 1) for z in (.06, s-.06) for d in (-.025, .025)], T)
        for x in (-1, 1): a.add(slab(.09, .006, .09, (x*(s/2-.05), -s/2-.007, s-.05), T), ir)
    if lid:
        for i in range(6): h = (s-.02)/6; a.add(rbox(s+.01+rr.uniform(-.015, .01), h-.01, .035, (0, -s/2+.01+h*(i+.5), s+.012), .007), ms[rr.randint(0, 2)])
        for x in (-.36, .36): a.add(rbox(.11, s-.04, .03, (x, 0, s+.045), .008), fr)
@asset('crate_a')
def _(a): crate(a)
@asset('crate_b')
def _(a):
    """вскрытый ящик: крышка сдвинута, внутри солома и бутылки, трафарет на боку"""
    crate(a, False); st = a.m('stencil', '#1c1712'); w, wd_, wl = wd(a, '#66503a'); fr = a.m('frame', WOODD); hay = a.m('rope', '#9a8550'); rr = random.Random(12); L_ = Tr(.17, -.08, 1.16) @ Rz(.35) @ Rx(.05)
    for i in range(6): a.add(rbox(1.08, .17, .035, (0, -.45+i*.18, 0), .007, L_), w if i % 2 else wl)
    for x in (-.36, .36): a.add(rbox(.11, 1.04, .03, (x, 0, .033), .008, L_), fr)
    bm = box(.94, .94, .06, (0, 0, 1.02)); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=5, use_grid_fill=True); displace(bm, .06, 7, 5); a.add(bm, hay); cs = BCOL(a)
    for k in range(4): a.add(lathe([(.035, 0), (.035, .12), (.013, .17), (.013, .23), (.016, .235), (0, .235)], 8, T=Tr(-.38+k*.05, -.36+k*.17, .98) @ Rx(rr.uniform(-.4, .4))), cs[k % 4])
    for i in range(3): a.add(text_mesh('ПОРТ'[i:i+1] or 'П', .2, .003).copy() if False else slab(.14, .004, .028, (-.2+i*.2, -.572, .62), None), st)
    a.add(tube([V((x, -.574, z)) for x, z in ((-.13, .4), (0, .5), (.13, .4))], .012, 4, False, False), st)
@asset('barrel')
def _(a):
    w, wd_, wl = wd(a, '#5f4730'); w3 = a.m('wood3', '#54402b'); ir = a.m('iron', '#34302c'); ck = a.m('cork', '#8a6b42'); n = 16; rr = random.Random(13); ms = [w, wl, w3]; pr = [(.355, 0), (.4, .16), (.435, .38), (.445, .55), (.435, .72), (.4, .94), (.355, 1.1)]
    for k in range(n):      # отдельные клёпки со щелями
        t0, t1 = k/n*6.2832+.012, (k+1)/n*6.2832-.012; tm = (t0+t1)/2; o = rr.uniform(-.004, .004); g = [[V((cos(t)*(r+o+(.006 if i == 1 else 0)), sin(t)*(r+o+(.006 if i == 1 else 0)), z)) for i, t in enumerate((t0, tm, t1))] for r, z in pr]; m = ms[rr.randint(0, 2)]
        for i in range(len(g)-1): a.add(quadstrip(g[i], g[i+1]), m)
        a.add(quadstrip([V((p.x*.9, p.y*.9, 1.1)) for p in g[-1]], [V((p.x, p.y, 1.1)) for p in g[-1]][:]) if False else quadstrip(g[-1], [V((p.x*.9, p.y*.9, 1.1)) for p in g[-1]]), m); a.add(quadstrip([V((p.x*.9, p.y*.9, 1.1)) for p in g[-1]], [V((p.x*.9, p.y*.9, 1.045)) for p in g[-1]]), wd_)
    for k in range(5): y0 = -.33+k*.132; f = lambda y: sqrt(max(0, .335**2-y*y)); a.add(tri_fan([V((f(y0+.004), y0+.004, 1.05)), V((f(y0+.128), y0+.128, 1.05)), V((-f(y0+.128), y0+.128, 1.05)), V((-f(y0+.004), y0+.004, 1.05))]), ms[k % 3])
    a.add(cyl(.33, .33, .02, 16, at=(0, 0, 1.025)), wd_); a.add(cyl(.03, .035, .04, 8, at=(.12, .05, 1.045)), ck)
    for z, r0, r1 in ((.05, .368, .385), (.27, .418, .428), (.79, .428, .418), (1.0, .385, .368)): a.add(lathe([(r0+.006, z), (r0+.014, z+.004), (r1+.014, z+.05), (r1+.006, z+.054)], 20, cap0=False, cap1=False), ir); nail(a, ir, [((r0+.014)*cos(1.2), (r0+.014)*sin(1.2), z+.027)], None, .012)
@asset('fence')
def _(a):
    rr = random.Random(12); w, wd_, wl = wd(a, '#5f5343'); w3 = a.m('wood3', '#4d4336'); p = a.m('post', '#443526'); ir = a.m('iron', '#4a3428'); ms = [w, wl, w3]
    bm = rbox(.15, .15, 1.42, (0, 0, .71), .016); jitter(bm, .008, 3); a.add(bm, p, Tr(-1, 0, 0) @ Ry(.02)); a.add(lathe([(.105, 0), (.105, .03), (0, .13)], 4, T=Tr(-.975, 0, 1.4) @ Rz(pi/4)), p)
    for z in (.4, .97): bm = tube([V((-1.02, .06, z)), V((0, .06, z-.025)), V((1, .06, z))], .042, 5, sq=.6); a.add(bm, wd_)
    for i in range(9):
        x = -.82+i*.215
        if i == 5: continue
        h = rr.uniform(1.02, 1.2) if i != 7 else .62; pw = rr.uniform(.13, .165); top = [(pw/2, h-.06), (rr.uniform(-.02, .02), h), (-pw/2, h-.07)] if i != 7 else [(pw/2, h), (.01, h-.09), (-.02, h+.05), (-pw/2, h-.05)]; bm = poly_extrude([(-pw/2, 0), (pw/2, 0)]+top, .026); jitter(bm, .006, i); a.add(bm, ms[rr.randint(0, 2)], Tr(x, .012, .03) @ Ry(rr.uniform(-.05, .05) if i != 3 else .13)); nail(a, ir, [(x, -.018, z) for z in (.4, .96) if z < h], None, .01)
@asset('lamp')
def _(a):
    """чугунный фонарь: каннелированный столб, лестничная перекладина, гранёный колпак"""
    ir = a.m('iron', '#1d2122'); i2 = a.m('iron2', '#2a2f30'); gl = a.m('lamp', '#f6cf70', 1.0); st = a.m('stone', '#3f4544'); fl = lambda t, z: 1+.09*cos(t*8); a.add(rbox(.5, .5, .1, (0, 0, .03), .03), st)
    a.add(lathe([(.2, .07), (.21, .12), (.17, .16), (.15, .3), (.17, .5), (.15, .62), (.1, .7), (.12, .74), (.085, .8)], 18), ir); a.add(lathe([(.075, .8), (.066, 1.5), (.06, 2.3)], 24, fl, cap0=False, cap1=False), ir); a.add(lathe([(.06, 2.28), (.09, 2.33), (.07, 2.4), (.055, 2.5), (.05, 2.82), (.09, 2.88), (.13, 2.95), (.15, 2.98)], 16), ir)
    for k in range(4): t = k*pi/2; a.add(tube([V((cos(t)*.15, sin(t)*.15, .33)), V((cos(t)*.185, sin(t)*.185, .42)), V((cos(t)*.16, sin(t)*.16, .54))], [.012, .022, .008], 6), i2)
    a.add(tube([(-.36, 0, 2.62), (.36, 0, 2.62)], .02, 8), ir); [a.add(sph(.032, at=(s*.37, 0, 2.62), seg=8, rings=6), ir) for s in (-1, 1)]
    for s in (-1, 1): a.add(tube([V((s*.05, 0, 2.45)), V((s*.13, 0, 2.47)), V((s*.18, 0, 2.55)), V((s*.13, 0, 2.6))], .01, 5), i2)
    bot, top = .13, .2
    for k in range(4):
        T = Rz(k*pi/2); a.add(tube([V((-bot, -bot, 3.0)), V((-top, -top, 3.47))], .016, 5, T=T), ir); a.add(quadstrip([V((-bot+.012, -bot+.004, 3.02)), V((bot-.012, -bot+.004, 3.02))], [V((-top+.014, -top+.004, 3.46)), V((top-.014, -top+.004, 3.46))], T=T), gl); a.add(tube([V((-top, -top, 3.47)), V((top, -top, 3.47))], .018, 5, T=T), ir); a.add(tube([V((0, -bot, 3.0)), V((0, -top, 3.47))], .007, 4, T=T), ir)
        a.add(fin([(-.05, 0), (.05, 0), (.0, .09)], .012, T @ Tr(0, -.23, 3.5)), ir)
    a.add(rbox(.3, .3, .03, (0, 0, 2.99), .008), ir); a.add(lathe([(.33, 3.48), (.3, 3.53), (.19, 3.62), (.13, 3.72)], 4, T=Rz(pi/4)), i2); a.add(lathe([(.09, 3.7), (.1, 3.73), (.05, 3.79), (.02, 3.82), (.028, 3.86), (0, 3.93)], 12), ir)
@asset('bench')
def _(a):
    """скамья на чугунных боковинах с завитками"""
    w, wd_, wl = wd(a, '#5c4936'); ir = a.m('iron', '#1f2324'); rr = random.Random(3)
    for k in range(4): a.add(rbox(1.8, .095, .035, (0, -.17+k*.108, .46-.008*(k == 0)), .01), [w, wl][k % 2])
    for k in range(3): a.add(rbox(1.8, .03, .095, (0, 0, 0), .01, Tr(0, .215+k*.022, .6+k*.12) @ Rx(-.17)), [wl, w][k % 2])
    for s in (-1, 1):
        x = s*.72; a.add(tube([V((x, -.22, 0)), V((x, -.17, .06)), V((x, -.2, .25)), V((x, -.22, .42)), V((x, 0, .425)), V((x, .19, .42)), V((x, .23, .6)), V((x, .3, .92))], [.028, .022, .02, .022, .022, .024, .02, .016], 7), ir); a.add(tube([V((x, .18, .42)), V((x, .13, .25)), V((x, .18, .08)), V((x, .24, 0))], [.022, .018, .022, .028], 7), ir)
        a.add(tube([V((x, .02+.08*cos(t)*(1-t/14), .22+.08*sin(t)*(1-t/14))) for t in [k*.6 for k in range(17)]], .011, 5), ir); a.add(tube([V((x, -.21, .43)), V((x, -.24, .58)), V((x, -.16, .66)), V((x, .0, .665)), V((x, .22, .66))], [.018, .018, .022, .022, .014], 7), ir)
def wheel(a, r, T, w_, ir, wd_, n=10):
    a.add(lathe([(r-.055, -.035), (r, -.035), (r, .035), (r-.055, .035), (r-.055, -.035)], 26, T=T, cap0=False, cap1=False), w_); a.add(lathe([(r, -.037), (r+.012, -.034), (r+.012, .034), (r, .037)], 26, T=T, cap0=False, cap1=False), ir); a.add(lathe([(.03, -.11), (.055, -.09), (.07, -.03), (.07, .03), (.055, .09), (.03, .11)], 12, T=T), wd_)
    for k in range(n): t = k/n*6.2832; a.add(tube([V((cos(t)*.05, sin(t)*.05, 0)), V((cos(t)*r*.5, sin(t)*r*.5, 0)), V((cos(t)*(r-.03), sin(t)*(r-.03), 0))], [.02, .015, .018], 6, T=T), wd_)
@asset('cart')
def _(a):
    w, wd_, wl = wd(a, '#5f4c39'); ir = a.m('iron', '#332e2a'); rr = random.Random(8); hay = a.m('rope', '#8f7c4c')
    for k in range(6): a.add(rbox(1.62, .16, .035, (0, -.42+k*.168, .53), .007), [w, wl][rr.randint(0, 1)])
    for s in (-1, 1):
        for k in range(2): a.add(rbox(1.64, .03, .13, (0, s*(.52+.02*k), .63+k*.15), .007, None), [wl, w][k])
        for x in (-.7, 0, .7): a.add(rbox(.06, .05, .4, (x, s*.485, .68), .008), wd_)
        a.add(tube([V((.75, s*.36, .47)), V((-.8, s*.38, .47)), V((-1.4, s*.4, .55)), V((-1.85, s*.4, .68))], [.035, .038, .032, .024], 7), wd_); T = Tr(.1, s*.58, .4) @ Rx(pi/2); wheel(a, .39, T, w, ir, wd_)
    for k in range(2): a.add(rbox(.03, 1.0, .13, (.82+.015*k, 0, .63+k*.15), .007), w)
    a.add(cyl(.028, .028, 1.3, 8, T=Tr(.1, .65, .4) @ Rx(pi/2)), ir); a.add(rbox(.06, .9, .07, (.1, 0, .46), .01), wd_); a.add(tube([V((-.75, .0, .5)), V((-.78, 0, .25)), V((-.8, 0, .0))], .025, 6), wd_); bm = sph(.55, .36, .14, at=(.1, .02, .56), seg=16, rings=8); displace(bm, .09, 6, 3); a.add(bm, hay)
@asset('stall')
def _(a):
    """рыбный прилавок: рыба на льду, полосатый провисший навес, весы, корзины"""
    rr = random.Random(5); w, wd_, wl = wd(a, '#5f4c39'); c1 = a.m('awn1', '#6a2f24'); c2 = a.m('awn2', '#a59c82'); f1 = a.m('fish', '#7f8d88'); f2 = a.m('fish2', '#5c6b68'); ice = a.m('glass_ice', '#8fa4a8', .02); eye = a.m('pupil', '#0c0c0a'); br = a.m('brass', BRASS); ir = a.m('iron', IRON); bk = a.m('rope', '#7d6a44'); v1 = a.m('veg', '#5a6a34'); v2 = a.m('veg2', '#7a4c24')
    for k in range(9): a.add(rbox(.27, .03, .66, (-1.12+k*.28, -.48, .4), .006), [w, wl, wd_][rr.randint(0, 2)])
    for s in (-1, 1): a.add(rbox(.03, .95, .66, (s*1.25, .02, .4), .006), w)
    for k in range(4): a.add(rbox(2.66, .265, .04, (0, -.4+k*.27, .82), .008), [w, wl][k % 2])
    for s in (-1, 1): a.add(rbox(.04, 1.1, .1, (s*1.3, 0, .87), .008), wd_)
    a.add(rbox(2.6, .04, .1, (0, -.54, .87), .008), wd_); bm = box(2.5, .98, .08, (0, 0, .88)); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=7, use_grid_fill=True); displace(bm, .035, 12, 4); a.add(bm, ice)
    for sx in (-1.27, 1.27): a.add(rbox(.075, .075, 2.18, (sx, -.52, 1.09), .01), wd_); a.add(rbox(.075, .075, 2.5, (sx, .52, 1.25), .01), wd_); a.add(tube([(sx, -.5, 1.75), (sx, -.1, 2.25)], .022, 5), wd_)
    for (y, z) in ((-.86, 2.14), (.52, 2.5)): a.add(tube([(-1.36, y, z), (1.36, y, z)], .024, 6), wd_)
    n = 10; f = lambda x, t: V((x, -.88+1.42*t, 2.17+.36*t-.07*sin(pi*t)-.02*abs(sin((x+1.36)/2.72*pi*n/2))*sin(pi*t)))
    for k in range(n):
        x0 = -1.36+2.72*k/n; x1 = x0+2.72/n; m = c1 if k % 2 else c2; ts = [i/6 for i in range(7)]; a.add(dbl(quadstrip([f(x1, t) for t in ts], [f(x0, t) for t in ts])), m); xm = (x0+x1)/2; a.add(dbl(tri_fan([V((x0, -.885, 2.17)), V((x1, -.885, 2.17)), V((x1, -.9, 2.03)), V((xm+.06, -.905, 1.98)), V((xm-.06, -.905, 1.98)), V((x0, -.9, 2.03))])), m)
    for i in range(20):      # рыбины рядами: тело, хвост, глаз
        r = i % 2; x = -1.12+(i//2)*.245+rr.uniform(-.02, .02); l = rr.uniform(.34, .44); T = Tr(x, -.27+r*.44, .945) @ Rz(pi/2+rr.uniform(-.2, .2)+(pi if rr.random() < .2 else 0)); m = f1 if rr.random() < .6 else f2; R_ = [[V((l*(u-.5), cos(q)*wy, sin(q)*wz)) for q in [j/8*6.283 for j in range(8)]] for u, wy, wz in ((0, .008, .008), (.12, .034, .026), (.35, .048, .034), (.65, .034, .024), (.88, .012, .012))]; a.add(loft(R_, T=T), m); a.add(fin([(0, -.008), (.075, -.05), (.055, 0), (.075, .05), (0, .008)], .006, T @ Tr(l*.37, 0, 0) @ Rx(pi/2)), f2); a.add(sph(.007, at=(-l*.4, .024, .016), seg=5, rings=4, T=T), eye)
    a.add(tube([(.95, .3, 2.3), (.95, .3, 1.62)], .005, 4), ir); a.add(lathe([(.02, 0), (.1, -.0), (.1, .03), (0, .04)], 14, T=Tr(.95, .3, 1.6) @ Rx(pi/2)), br)
    for q in range(3): t = q*2.09; a.add(tube([V((.95, .3, 1.55)), V((.95+cos(t)*.13, .3+sin(t)*.13, 1.25))], .003, 3), ir)
    a.add(lathe([(.06, 1.21), (.13, 1.24), (.14, 1.26), (.0, 1.225)], 16, T=Tr(.95, .3, 0)), br)
    for (x, y, m) in ((-1.62, .1, v1), (1.62, .2, v2)):
        a.add(lathe([(.17, 0), (.2, .02), (.225, .13), (.24, .25), (.25, .26), (.22, .24), (0, .2)], 16, lambda t, z: 1+.02*cos(t*16+z*40), T=Tr(x, y, 0)), bk); ropering(a, bk, .243, .016, .255, Tr(x, y, 0), 16)
        for j in range(9): t = j*2.4; q = .055*j**.5; b = sph(.062, .062, .056, at=(x+cos(t)*q, y+sin(t)*q, .27+.03*(j < 4)), seg=8, rings=6); displace(b, .012, 9, j); a.add(b, m)
# ---------------------------------------------------------------- лодки: обшивка внакрой по шпангоутам
def boat(a, L, W, Hh, cols, seed, ns=13, strakes=6, miss=(), bow=1, thw=(.3, .55, .76), deck=None, rake=.16, sheer=.2, tw=.72):
    """нос в +Y (bow=1) или −Y. miss — пробитые доски [(доска, секция, сторона)]"""
    hm, h2, inn, trim = cols; rr = random.Random(seed)
    def wid(t): return (tw+(1-tw)*sin(min(1, t/.42)*pi/2)) if t < .42 else max(.012, max(0, cos(min(1, (t-.42)/.58)**1.75*pi/2))**.85)
    def P(t, u, off=0.0):
        k = wid(t); fl = u**(.5+.75*max(0, t-.5)); zb = Hh*(.05+.25*max(0, (t-.72)/.28)**2); zt = Hh*(1+sheer*(2*t-.85)**2); x = W/2*k*fl; y = -L/2+L*(1-rake*.5)*t+L*rake*.5*t*u*u+(-.02*L*u if t < .01 else 0); return V((x+off*(.6+.4*u), y*bow, zb+(zt-zb)*u**1.25))
    ts = [i/ns for i in range(ns+1)]
    for s in (-1, 1):
        S_ = Sc(s, 1, 1); flip = (s*bow) < 0
        for k in range(strakes):
            u0, u1 = k/strakes, (k+1)/strakes+.02; m = h2 if k == strakes-1 else hm
            for i in range(ns):
                if (k, i, s) in miss: continue
                A_ = [P(ts[i], u0, .022), P(ts[i+1], u0, .022)]; B_ = [P(ts[i], min(1, u1), 0), P(ts[i+1], min(1, u1), 0)]; C_ = [P(ts[i], u0, 0), P(ts[i+1], u0, 0)]; Ai, Bi = [p-V((.02, 0, -.008)) for p in A_], [p-V((.02, 0, -.004)) for p in B_]
                f = [(A_, B_, m), (C_, A_, m), (Bi, Ai, inn)]
                for (p, q, mm) in f: p2 = [V((v.x*s, v.y, v.z)) for v in p]; q2 = [V((v.x*s, v.y, v.z)) for v in q]; a.add(quadstrip(q2, p2) if flip else quadstrip(p2, q2), mm)
        g = [P(t, 1) for t in ts]; a.add(tube([V((p.x*s, p.y, p.z+.012)) for p in g], [.032*W/1.5]*len(g), 6, sq=.75), trim)
    for i in range(1, ns, 1 if ns < 14 else 1):
        t = ts[i]-.5/ns; pts = [P(t, u) for u in (0, .12, .35, .65, .97)]; pts = [V((max(0, p.x-.035), p.y, p.z+.02)) for p in pts]; a.add(tube([V((-p.x, p.y, p.z)) for p in reversed(pts)]+pts[1:], .02*W/1.5, 5), inn)
    tr = [P(0, u, .01) for u in [k/6 for k in range(7)]]; poly = [V((p.x, p.y, p.z)) for p in tr]+[V((-p.x, p.y, p.z)) for p in reversed(tr)]; n = len(poly)//2
    for off, fl_ in ((0, bow > 0), (.05, bow < 0)): lft = [V((p.x*(1 if off == 0 else .96), p.y+off*bow, p.z)) for p in poly[:n]]; rgt = [V((-p.x, p.y, p.z)) for p in lft]; a.add(quadstrip(lft, rgt) if not fl_ else quadstrip(rgt, lft), h2 if off == 0 else inn)
    a.add(tube([V((-tr[-1].x, tr[-1].y, tr[-1].z+.01)), V((tr[-1].x, tr[-1].y, tr[-1].z+.01))], .035*W/1.5, 6), trim)
    kl = [P(t, 0) for t in ts]+[P(1, u) for u in (.25, .5, .75, 1)]; a.add(tube([V((0, p.y, p.z-.012)) for p in kl]+[V((0, kl[-1].y, kl[-1].z+.08))], .034*W/1.5, 6), trim)
    for t in thw: p = P(t, .68); a.add(rbox(p.x*2-.06, .2*W/1.5, .032, (0, p.y, p.z), .008), inn)
    if deck: 
        for k in range(ns): p, q = P(ts[k], deck), P(ts[k+1], deck); a.add(quadstrip([V((-p.x, p.y, p.z)), V((-q.x, q.y, q.z))][::bow], [V((p.x, p.y, p.z)), V((q.x, q.y, q.z))][::bow]) if False else tri_fan([V((-p.x, p.y, p.z)), V((p.x, p.y, p.z)), V((q.x, q.y, q.z)), V((-q.x, q.y, q.z))][::bow]), a.m('deckw', '#5c4a38'))
    return P
def oar(a, p, q, m, T=None):
    p, q = V(p), V(q); d = (q-p).normalized(); a.add(tube([p, p+(q-p)*.12, p+(q-p)*.7, q], [.018, .022, .02, .018], 7, T=T), m); up = V((0, 0, 1)); sd = d.cross(up).normalized(); a.add(loft([[q+d*l+sd*(w*cos(t))+up*(.012*sin(t)) for t in [k/8*6.283 for k in range(8)]] for l, w in ((-.02, .02), (.12, .06), (.42, .075), (.5, .05))]), m)
@asset('boat_a')
def _(a):
    m = (a.m('hull', '#5a4a3a'), a.m('hull2', '#3f342a'), a.m('inner', '#64543f'), a.m('trim', '#33291f')); P = boat(a, 3.4, 1.5, .62, m, 1); o = a.m('oar', '#7a6a50'); ir = a.m('iron', IRON); rp = a.m('rope', '#8a7a5a'); oar(a, (-.28, -.9, .5), (-.34, .85, .52), o); oar(a, (.26, -1.05, .5), (.4, .7, .53), o)
    for s in (-1, 1): p = P(.52, 1); a.add(tube([V((s*p.x, p.y-.05, p.z+.11)), V((s*p.x, p.y-.04, p.z+.05)), V((s*p.x, p.y, p.z+.03)), V((s*p.x, p.y+.04, p.z+.05)), V((s*p.x, p.y+.05, p.z+.11))], .01, 5), ir)
    for k in range(3): ropering(a, rp, .15-.03*k, .016, .33+.026*k, Tr(.02, 1.05, 0), 14)
    a.add(slab(.62, 1.9, .012, (0, -.25, .17)), a.m('water_d', '#0c1416')); a.add(lathe([(.08, .17), (.1, .33), (.0, .3)], 10, T=Tr(.2, -.75, 0)), a.m('iron2', '#4a4e50'))
@asset('boat_b')
def _(a):
    m = (a.m('hull', '#4f5a56'), a.m('hull2', '#3a403d'), a.m('inner', '#5f5444'), a.m('trim', '#2a2622')); P = boat(a, 3.0, 1.55, .7, m, 2, thw=(.28, .52)); tarp = a.m('cloth', '#4b4a3e'); net = a.m('net', '#3d4a44'); fl = a.m('cork', '#a08250'); rp = a.m('rope', '#8a7a5a'); n = 9; g = []
    for j in range(8):      # брезент натянут через борта и провисает между банками
        t = .5+.46*j/7; p = P(t, 1, .03); g.append([V((p.x*(2*i/n-1)*1.05, p.y, p.z+.03+.1*(1-(2*i/n-1)**2)-.05*sin(j*1.7+i)-(.14 if i in (0, n) else 0))) for i in range(n+1)])
    for j in range(7): a.add(dbl(quadstrip(g[j], g[j+1])), tarp)
    a.add(tube([V((0, P(.5, 1).y, P(.5, 1).z+.12))]+[g[2*k+1][0 if k % 2 else n] for k in range(3)], .01, 4), rp); rr = random.Random(4)
    bm = sph(.4, .42, .2, at=(0, -.85, .42), seg=16, rings=9); displace(bm, .1, 7, 3); a.add(bm, net); [a.add(sph(.045, at=(rr.uniform(-.28, .28), -.85+rr.uniform(-.28, .28), .6), seg=8, rings=6), fl) for k in range(8)]
    for k in range(10): t = rr.uniform(0, 6.28); a.add(tube([V((cos(t+q)*(.36-.08*q), -.85+sin(t+q)*(.36-.08*q), .46+.09*q)) for q in (0, .5, 1, 1.5)], .008, 3), rp)
@asset('ropecoil')
def _(a):
    r = a.m('rope', '#8a7a5a'); pts = []; n = 16
    for lay in range(4):
        for k in range(n): t = k/n*6.2832; R_ = .3-.012*lay+.012*sin(lay*2.3+t*2); pts.append(V((cos(t)*R_, sin(t)*R_, .045+.062*(lay+k/n)+.006*sin(t*3))))
    pts += [V((.2, .12, .27)), V((.05, .1, .29)), V((-.1, .02, .28)), V((-.16, -.12, .22)), V((-.1, -.2, .1)), V((.06, -.12, .05))]; a.add(tube(pts, .036, 7), r)
    a.add(tube([V((.3, -.05, .04)), V((.4, -.16, .035)), V((.36, -.32, .035)), V((.2, -.36, .035))], .034, 7), r)
@asset('trap')
def _(a):
    """ловушка для омаров: гнутые дуги, рейки, сетка с горловиной"""
    w, wd_, wl = wd(a, '#5e4a36'); nt = a.m('net', '#3e4a44'); rp = a.m('rope', '#8a7a5a'); f = lambda t: (cos(t)*.31, .2+sin(t)*.42 if sin(t) > 0 else .2)
    for x in (-.4, 0, .4): a.add(tube([V((x, -.3, .03)), V((x, -.3, .2))]+[V((x, -cos(k/8*pi)*.3, .24+sin(k/8*pi)*.34)) for k in range(9)]+[V((x, .3, .2)), V((x, .3, .03))], .014, 5), wd_); a.add(rbox(.04, .66, .035, (x, 0, .018), .005), w)
    for k in range(11): t = -.2+k/10*(pi+.4); y, z = -cos(t)*.31, .24+sin(t)*.35; z = max(.06, z); a.add(slab(.88, .035, .012, (0, 0, 0), Tr(0, y, z) @ Rx(-(t-pi/2))), [w, wl][k % 2])
    for k in range(4): a.add(slab(.88, .05, .014, (0, -.24+k*.16, .042)), wl)
    for s in (-1, 1):
        for k in range(5): t = k/4*pi; a.add(tube([V((s*.4, -cos(t)*.29, .24+sin(t)*.33)), V((s*.24, -cos(t)*.09, .28+sin(t)*.09))], .005, 3), nt)
        ropering(a, nt, .09, .008, 0, Tr(s*.24, 0, .29) @ Ry(pi/2), 10); [a.add(tube([V((s*.4, -.29+k*.145, .05)), V((s*.4, -.29+k*.145, .24+.33*sqrt(max(0, 1-((-.29+k*.145)/.3)**2)))) ], .004, 3), nt) for k in range(5)]
    a.add(tube([V((.2, 0, .59)), V((.05, .03, .66)), V((-.15, 0, .6))], .012, 5), rp)
@asset('buoy')
def _(a):
    r = a.m('red', '#7a2a22'); wh = a.m('white', '#a8a28e'); ir = a.m('iron', IRON); mo = a.m('barnacle', '#5a5c4e'); rr = random.Random(3); a.add(lathe([(.06, 0), (.2, .04), (.28, .15), (.3, .29), (.27, .42), (.17, .53), (.07, .58), (.05, .62)], 18), lambda f: wh if .2 < f.calc_center_median().z < .4 else r); ropering(a, ir, .3, .012, .2, None, 20); ropering(a, ir, .292, .012, .38, None, 20); a.add(tube([V((cos(t)*.07, 0, .67+sin(t)*.075)) for t in [k/12*6.283 for k in range(13)]], .014, 6, False, False), ir)
    for k in range(26): t = rr.uniform(0, 6.28); z = rr.uniform(.03, .13); q = .12+z*1.05; a.add(lathe([(.018, 0), (.01, .016), (.0, .01)], 6, T=Tr(cos(t)*q, sin(t)*q, z) @ V((cos(t), sin(t), -.5)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), mo)
@asset('anchor')
def _(a):
    ir = a.m('rust', '#4e3527'); i2 = a.m('rust2', '#3a281f'); T = Rx(-1.35); a.add(tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.42)], [.075, .06, .045], 9, T=T), ir); arc = [V((sin(t)*.56, 0, .52-cos(t)*.56)) for t in [-1.35+k/12*2.7 for k in range(13)]]; a.add(tube(arc, [.03+.045*cos((k-6)/6*1.3) for k in range(13)], 8, T=T), i2)
    for s in (-1, 1): p = arc[0 if s < 0 else -1]; a.add(poly_extrude([(-.13, -.1), (.13, -.1), (.1, .06), (0, .16), (-.1, .06)], .03, T @ Tr(p.x*.93, 0, p.z+.0) @ Ry(s*.5) @ Rz(pi/2)), ir)
    a.add(tube([V((-.0, -.42, 1.27)), V((0, 0, 1.27)), V((0, .42, 1.27))], [.03, .045, .03], 7, T=T), i2); [a.add(sph(.05, at=(0, s*.42, 1.27), seg=8, rings=6, T=T), i2) for s in (-1, 1)]; a.add(tube([V((cos(t)*.12, 0, 1.52+sin(t)*.12)) for t in [k/14*6.283 for k in range(15)]], .026, 7, False, False, T=T), ir)
@asset('mailbox')
def _(a):
    p = a.m('post', '#3a2f24'); b = a.m('metal', '#6a3028'); f = a.m('red', '#8e2c20'); ir = a.m('iron', IRON); wh = a.m('white', '#b0aa94'); a.add(rbox(.1, .1, 1.12, (0, 0, .56), .012), p); a.add(rbox(.12, .44, .04, (0, 0, 1.1), .008), p); a.add(tube([(0, .05, .8), (0, .2, 1.08)], .022, 5), p); pr = [(-.15, 0), (.15, 0), (.15, .15)]+[(cos(t)*.15, .15+sin(t)*.15) for t in [k/10*pi for k in range(1, 10)]]+[(-.15, .15)]
    a.add(poly_extrude(pr, .5, Tr(0, 0, 1.12)), b); a.add(poly_extrude([(x*1.06, z*1.03) for x, z in pr], .025, Tr(0, -.255, 1.115)), b); a.add(tube([V((-.03, -.27, 1.36)), V((0, -.3, 1.36)), V((.03, -.27, 1.36))], .008, 5), ir); a.add(slab(.02, .025, .2, (.165, .1, 1.34)), f); a.add(slab(.02, .11, .07, (.165, .055, 1.42)), f); [a.add(slab(.028, .005, .05, (-.05+k*.05, -.27, 1.24)), wh) for k in range(3)]
@asset('noticeboard')
def _(a):
    w, wd_, wl = wd(a, '#584532'); pp = [a.m('paper%s' % (i or ''), c) for i, c in enumerate(('#b5aa88', '#a3946c', '#9a9a84'))]; ink = a.m('ink', '#2a2018'); ir = a.m('iron', IRON); rr = random.Random(9)
    for s in (-1, 1): a.add(rbox(.11, .11, 2.1, (s*.85, 0, 1.05), .014), wd_); a.add(tube([(s*.85, -.05, 1.75), (s*.85, -.3, 1.98)], .022, 5), wd_)
    for k in range(6): a.add(rbox(1.62, .035, .165, (0, .01, .83+k*.17), .006), [w, wl][k % 2])
    for z in (.72, 1.79): a.add(rbox(1.76, .08, .07, (0, 0, z), .012), wd_)
    for s in (-1, 1):
        for j in range(3): a.add(rbox(1.96, .16, .02, (0, -.09-j*.13, 0), .005, Tr(0, 0, 2.16) @ (Rz(pi) if s > 0 else M.Identity(4)) @ Rx(.5) @ Tr(0, 0, .012*(2-j))), [wd_, w][j % 2])
    for k, (x, z, sw, sh, r) in enumerate(((-.5, 1.42, .34, .46, .05), (.02, 1.5, .28, .36, -.08), (.5, 1.3, .36, .5, .03), (-.12, 1.02, .3, .24, .12), (.18, 1.1, .2, .28, -.2), (-.58, .96, .22, .28, -.06))):
        T = Tr(x, -.018, z) @ Ry(r); a.add(dbl(quadstrip([V((-sw/2, -.002, -sh/2+.03)), V((0, -.012, -sh/2)), V((sw/2, -.03, -sh/2+.02))], [V((-sw/2, 0, sh/2)), V((0, -.002, sh/2)), V((sw/2, 0, sh/2))], T=T)), pp[k % 3]); nail(a, ir, [(0, -.006, sh/2-.02)], T, .009)
        a.add(slab(sw*.6, .003, .022, (0, -.012, sh*.33), T), ink); [a.add(slab(sw*rr.uniform(.45, .8), .002, .007, (rr.uniform(-.02, .02), -.017, sh*.2-j*.03), T), ink) for j in range(int(sh/.055))]
        if k in (0, 2): a.add(sph(.05, .003, .065, at=(0, -.018, -sh*.12), seg=12, rings=5, T=T), ink)
@asset('well')
def _(a):
    rr = random.Random(5); st = [a.m('stone%s' % (i or ''), c) for i, c in enumerate(('#6a716e', '#565c5a', '#767668'))]; ms_ = a.m('moss', '#3f4c30'); w, wd_, wl = wd(a, '#523f2d'); rf = a.m('roof', '#41352f'); rp = a.m('rope', '#8a7a5a'); ir = a.m('iron', IRON); wt = a.m('water_d', '#0a1214'); a.add(lathe([(.98, 0), (.96, .86)], 24, cap0=False, cap1=False), st[1]); a.add(lathe([(.78, .86), (.76, .3)], 24, cap0=False, cap1=False), st[1]); a.add(cyl(.8, .8, .02, 20, at=(0, 0, .42)), wt)
    for lay in range(4):
        n = 13+lay % 2; h = .22
        for i in range(n): t = (i+lay*.43)/n*6.2832; b = rbox(6.2832*1.02/n-.03+rr.uniform(-.02, .02), rr.uniform(.2, .27), h-.022, (0, 0, 0), .03); jitter(b, .014, i+lay*20); a.add(b, (lambda f, q=rr.randint(0, 2): ms_ if f.normal.z > .7 and rr.random() < .3 else st[q]), Tr(cos(t)*1.0, sin(t)*1.0, .11+lay*h) @ Rz(t+pi/2))
    for i in range(11): t = (i+.3)/11*6.2832; b = rbox(.56, .42, .11, (0, 0, 0), .035); jitter(b, .015, i+99); a.add(b, st[i % 3], Tr(cos(t)*.98, sin(t)*.98, .93) @ Rz(t+pi/2))
    for s in (-1, 1): a.add(rbox(.15, .15, 2.2, (s*1.08, 0, 1.12), .018), wd_); a.add(tube([(s*1.08, -.05, 1.75), (s*1.08, -.45, 2.24)], .035, 6), wd_); a.add(tube([(s*1.08, .05, 1.75), (s*1.08, .45, 2.24)], .035, 6), wd_)
    a.add(cyl(.085, .085, 1.96, 12, T=Tr(-.98, 0, 1.72) @ Ry(pi/2)), w); [ropering(a, rp, .095, .018, z, Tr(0, 0, 1.72) @ Ry(pi/2), 12) for z in (.05, .085, .12, .155, .19, .225)]; a.add(rbox(2.42, .1, .1, (0, 0, 2.72), .012), wd_)
    for s in (-1, 1):
        B = Tr(0, 0, 2.8) @ (Rz(pi) if s > 0 else M.Identity(4)) @ Rx(.6)
        for j in range(5):
            x = -1.25
            while x < 1.22: l = min(rr.uniform(.16, .3), 1.25-x); a.add(rbox(l-.012, .24, .022, (x+l/2, -.12-j*.17, .012*(4-j)+rr.uniform(0, .008)), .005, B), [rf, wd_, w][rr.randint(0, 2) if rr.random() < .4 else 0]) if rr.random() > .04 else None; x += l
    a.add(tube([V((.14, -.09, 1.72)), V((.14, -.09, 1.18))], .012, 5), rp); a.add(lathe([(.12, .85), (.15, 1.08), (.155, 1.1), (.135, 1.08), (0, .92)], 14, T=Tr(.14, -.09, 0)), w); [ropering(a, ir, r, .007, z, Tr(.14, -.09, 0), 14) for r, z in ((.13, .9), (.15, 1.05))]; a.add(tube([V((-.0, -.09, 1.09)), V((.14, -.09, 1.2)), V((.29, -.09, 1.09))], .007, 5), ir)
    a.add(tube([V((1.1, 0, 1.72)), V((1.24, 0, 1.72)), V((1.24, -.22, 1.6)), V((1.36, -.22, 1.6))], .018, 6), ir)
@asset('netrack')
def _(a):
    """сеть на просушке: ячейки из шнура, поплавки, водоросли"""
    w, wd_, wl = wd(a, WOODD); nt = a.m('net', '#59665a'); fl = a.m('cork', '#a08250'); wd2 = a.m('weed', '#26382a'); rr = random.Random(6)
    for s in (-1, 1): a.add(tube([V((s*1.6, 0, 0)), V((s*1.61, .01, 1)), V((s*1.6, 0, 2.05))], [.065, .058, .05], 8), wd_); a.add(tube([V((s*1.6, .0, 1.1)), V((s*1.6, .0, 1.1)), V((s*1.6, -.0, 1.1))], .01, 3), wd_) if False else None
    a.add(tube([V((-1.75, 0, 1.96)), V((0, .02, 1.92)), V((1.75, 0, 1.96))], [.05, .045, .05], 8), wd_); nx, ny = 22, 11
    def q(i, j): t = i/nx; v = j/ny; return V((-1.52+3.04*t, .05*sin(i*1.1+j*.7)*v-.03, 1.9-1.5*v+sin(t*pi*3)*.05*(1-v)-sin(pi*t)*.18*v))
    for i in range(nx+1):
        for d in (-1, 1):
            pts = []
            for j in range(ny+1):
                k = i+d*j
                if 0 <= k <= nx: pts.append(q(k, j))
            if len(pts) > 1: a.add(tube(pts, .0055, 3, False, False), nt)
    for d in (1, -1):
        for j0 in range(2, ny, 1):
            pts = [q((0 if d > 0 else nx)+d*k, j0+k) for k in range(0, ny-j0+1)]
            if len(pts) > 1: a.add(tube(pts, .0055, 3, False, False), nt)
    a.add(tube([q(i, ny) for i in range(nx+1)], .012, 4), nt); [a.add(sph(.05, .036, .036, at=q(2+i*2.9, 0)-V((0, .02, .0)), seg=8, rings=6), fl) for i in range(7)]
    for k in range(6): p = q(rr.randint(2, nx-2), rr.randint(4, ny-2)); a.add(tube([p, p+V((.03, -.02, -.12)), p+V((-.02, -.03, -.27))], [.012, .016, .003], 4, sq=.3), wd2)
@asset('bollard')
def _(a): ir = a.m('iron', '#2a2c2c'); a.add(lathe([(.26, 0), (.26, .04), (.17, .07), (.14, .2), (.14, .38), (.2, .46), (.21, .5), (.15, .55), (0, .57)], 16), ir); rp = a.m('rope', '#8a7a5a'); [ropering(a, rp, .165, .026, .15+.05*k, None, 16) for k in range(3)]; a.add(tube([V((.16, 0, .13)), V((.3, -.1, .04)), V((.55, -.08, .025)), V((.7, .1, .025))], .026, 6), rp)
@asset('signpost')
def _(a):
    w, wd_, wl = wd(a, '#584532'); ir = a.m('iron', IRON); a.add(tube([(0, 0, 0), (.01, 0, 1.2), (-.02, 0, 2.3)], [.06, .055, .045], 8), wd_)
    for (z, r, s) in ((2.05, .3, 1), (1.78, -.5, -1), (1.5, 1.2, 1)): a.add(poly_extrude([(-.12, -.08), (.62, -.08), (.76, 0), (.62, .08), (-.12, .08)], .028, Tr(0, 0, z) @ Rz(r) @ Tr(0, -.06, 0) @ Ry(.04*s)), w if s > 0 else wl); nail(a, ir, [(0, -.08, z)], Rz(r), .012)
# ---------------------------------------------------------------- маяк
@asset('lighthouse')
def _(a):
    """башня с ломаной кладкой, облупленной побелкой, окнами в глубоких нишах, галереей на кронштейнах и фонарной комнатой с линзой"""
    rr = random.Random(51); wh = a.m('plaster', '#a49f8e'); w2 = a.m('plaster2', '#928d7d'); rd = a.m('plaster3', '#76342c'); r2 = a.m('plaster4', '#682c25'); st = [a.m('stone%s' % (i or ''), c) for i, c in enumerate(('#565c5a', '#484e4c', '#626459'))]; ir = a.m('iron', '#1e2224'); rs = a.m('rust', '#4a3024'); gl = a.m('lamp', '#f3e6a0', 1.0); win = a.m('glass_n', '#16242a', .05); wd1, wdd, wdl = wd(a, '#3e2c1e'); br = a.m('brass', BRASS); f = lambda z: 2.86-(z-.6)*.069
    n = 40; zs = [.6]
    while zs[-1] < 12.8: zs.append(min(12.9, zs[-1]+.44))
    bm = bmesh.new(); g = [[bm.verts.new((cos(i/n*6.2832)*(f(z)+.012*nz(V((cos(i/n*6.2832)*3, sin(i/n*6.2832)*3, z)), 1.4, 3)), sin(i/n*6.2832)*(f(z)+.012*nz(V((cos(i/n*6.2832)*3, sin(i/n*6.2832)*3, z)), 1.4, 3)), z)) for i in range(n)] for z in zs]
    for j in range(len(zs)-1):
        for i in range(n): bm.faces.new((g[j][i], g[j][(i+1) % n], g[j+1][(i+1) % n], g[j+1][i]))
    def blot(t0, z0, r0, sz, m, off, seed):      # пятно неправильной формы, лежащее на стене башни
        rg = []; nn = 16
        for q in (0, .35, .7, 1):
            row = []
            for i in range(nn): t = i/nn*6.2832; rr_ = r0*q*(1+.55*nz(V((cos(t)*1.7, sin(t)*1.7, seed)), 1, 1)+.25*nz(V((cos(t)*4, sin(t)*4, seed)), 1, 2)); z = z0+sin(t)*rr_*sz; rad = f(z)+off*(1 if q < 1 else -.4); u = t0+cos(t)*rr_/rad; row.append(V((cos(u)*rad, sin(u)*rad, z)))
            rg.append(row)
        for i in range(3): a.add(quadstrip(rg[i+1]+rg[i+1][:1], rg[i]+rg[i][:1]) if i else quadstrip(rg[1]+rg[1][:1], rg[0]+rg[0][:1]), m)
    for k in range(26):
        z0 = rr.uniform(1.2, 12.0); red = 4.9 < z0 < 8.9; r0 = rr.uniform(.18, .62)
        if min(abs(z0-4.9), abs(z0-8.9)) < r0+.25: continue
        t0 = rr.uniform(0, 6.28); blot(t0, z0, r0*1.3, rr.uniform(.7, 1.5), r2 if red else w2, .008, k); blot(t0+.02, z0, r0, rr.uniform(.6, 1.3), st[2] if k % 3 else st[0], .014, k)
    for k in range(18): t0 = k/18*6.2832; blot(t0, 1.0, rr.uniform(.25, .5), .8, st[k % 3], .012, k+50)
    a.add(bm, lambda f_: rd if 4.9 < f_.calc_center_median().z < 8.9 else wh)
    for (z0, k) in ((4.9, 1), (8.9, 1)): a.add(lathe([(f(z0)+.0, z0-.09), (f(z0)+.07, z0-.06), (f(z0)+.07, z0+.06), (f(z0)+.0, z0+.09)], n, cap0=False, cap1=False), w2)
    for lay in range(3):
        m_ = 18-lay
        for i in range(m_): t = (i+lay*.5)/m_*6.2832; b = rbox(6.2832*3.1/m_-.03, .62-lay*.12, .3-.02, (0, 0, 0), .04); jitter(b, .02, i+lay*30); a.add(b, st[rr.randint(0, 2)], Tr(cos(t)*(3.08-lay*.1), sin(t)*(3.08-lay*.1), .15+lay*.29) @ Rz(t+pi/2))
    for (z, t) in ((3.5, 0), (6.5, 2.2), (9.5, 4.1), (11.4, 1.0), (4.0, 3.9)):
        r = f(z); T = Tr(cos(t)*r, sin(t)*r, z-.45) @ Rz(t+pi/2) @ Rz(pi) @ Rz(pi); T = Tr(cos(t)*r, sin(t)*r, z-.45) @ Rz(t+pi/2); a.add(poly_extrude(arch_poly(.86, 1.16), .26, T=T @ Tr(0, .02, -.1)), w2); a.add(poly_extrude(arch_poly(.54, .92), .06, T=T @ Tr(0, .14 if False else -.115, 0)), win); a.add(slab(.04, .05, .9, (0, -.15, .46), T), wdd); [a.add(slab(.54, .05, .035, (0, -.15, q), T), wdd) for q in (.3, .6)]; a.add(rbox(1.0, .3, .09, (0, -.1, -.12), .02, T), st[1])
        a.add(slab(.05, .012, rr.uniform(.8, 1.6), (.3, -.03, -.9), T @ Rx(0)), rs) if False else None
    D = Tr(-f(1.2)-.0, 0, .3) @ Rz(-pi/2); a.add(poly_extrude(arch_poly(1.5, 2.55), .55, T=D), st[0]); a.add(poly_extrude(arch_poly(1.02, 2.12), .1, T=D @ Tr(0, -.28, 0)), wdd)
    for k in range(5): a.add(rbox(.19, .05, 1.62, (-.4+k*.2, -.34, .84), .01, D), [wd1, wdl][k % 2])
    for z in (.4, 1.3): a.add(slab(.86, .02, .07, (0, -.375, z), D), ir)
    a.add(tube([V((.32+.05*cos(t), -.4, .95+.05*sin(t))) for t in [k/10*6.283 for k in range(11)]], .01, 5, T=D), br); a.add(rbox(1.7, .8, .16, (0, -.55, -.22), .04, D), st[2]); a.add(rbox(1.5, .4, .15, (0, -.42, -.08), .04, D), st[1])
    a.add(lathe([(2.02, 12.5), (2.1, 12.62), (2.35, 12.8), (2.8, 12.95), (2.86, 13.0), (2.86, 13.12), (2.2, 13.14)], n), ir)
    for k in range(16): t = k/16*6.2832; d = V((cos(t), sin(t), 0)); a.add(tube([d*2.04+V((0, 0, 12.1)), d*2.3+V((0, 0, 12.45)), d*2.74+V((0, 0, 12.92))], [.05, .045, .05], 6), ir)
    for k in range(20): t = k/20*6.2832; d = V((cos(t), sin(t), 0)); a.add(tube([d*2.72+V((0, 0, 13.1)), d*2.72+V((0, 0, 14.12))], .022 if k % 5 else .036, 6), ir)
    for z, r in ((14.12, .034), (13.78, .016), (13.45, .016)): a.add(tube(circ(2.72, z, 40), r, 6, False, False), ir)
    a.add(lathe([(1.62, 13.1), (1.62, 13.55), (1.68, 13.6), (1.6, 13.66)], 12), rs); a.add(lathe([(.5, 13.7), (.72, 13.95), (.86, 14.3), (.86, 14.5), (.72, 14.85), (.5, 15.1)], 16, lambda t, z: 1+.02*sin(z*60)), gl)
    for k in range(12):
        t = k/12*6.2832; d = V((cos(t), sin(t), 0)); t2 = (k+1)/12*6.2832; d2 = V((cos(t2), sin(t2), 0)); a.add(tube([d*1.5+V((0, 0, 13.6)), d*1.5+V((0, 0, 15.25))], .034, 6), ir)
        for z in (14.15, 14.7): a.add(tube([d*1.5+V((0, 0, z)), d2*1.5+V((0, 0, z))], .018, 5), ir)
    a.add(lathe([(1.86, 15.2), (1.9, 15.26), (1.72, 15.42), (1.3, 15.85), (.7, 16.3), (.32, 16.5), (.3, 16.75), (.38, 16.8), (.2, 17.0), (0, 17.06)], 24), rs); [a.add(tube([V((cos(t)*1.88, sin(t)*1.88, 15.27)), V((cos(t)*1.32, sin(t)*1.32, 15.87)), V((cos(t)*.34, sin(t)*.34, 16.52))], .028, 5), ir) for t in [k/12*6.2832 for k in range(12)]]
    a.add(cyl(.018, .01, 1.0, 5, at=(0, 0, 17.0)), ir); a.add(fin([(0, 0), (.36, .07), (.36, -.07)], .012, Tr(0, 0, 17.55)), ir)
@asset('schooner', ground=False)
def _(a):
    """шхуна: обшивка внакрой, палуба с досками, рубка, ванты с выбленками, убранные паруса, бушприт; нос в −Y"""
    m = (a.m('hull', '#38332c'), a.m('hull2', '#5a2a22'), a.m('inner', '#4f4232'), a.m('trim', '#2a2119')); P = boat(a, 15, 4.3, 2.3, m, 7, 20, 11, bow=-1, thw=(), rake=.13, sheer=.22, tw=.7); w, wdd, wl = wd(a, '#5c4a38'); rp = a.m('rope', '#4a4034'); sail = a.m('sail', '#8f8670'); win = a.m('lamp', '#e2a94a', .8); ir = a.m('iron', IRON); br = a.m('brass', BRASS); rr = random.Random(8); dz = 1.72
    x = -2.1; ts = [k/20 for k in range(21)]
    while x < 2.08:      # палубный настил по длине
        pw = .21; seg = [t for t in ts if P(t, .8).x-.06 > max(abs(x), abs(x+pw))]
        if len(seg) > 1: y0, y1 = P(seg[0], .8).y, P(seg[-1], .8).y; a.add(slab(pw-.016, abs(y1-y0), .05, (x+pw/2, (y0+y1)/2, dz), None, ('+z',)), [w, wl, wdd][rr.randint(0, 2)])
        x += pw
    a.add(rbox(2.3, 2.5, .1, (0, 2.9, dz+.05), .02), wdd)
    for s in (-1, 1):
        for k in range(9): a.add(rbox(.045, .27, 1.25, (s*1.15, 1.78+k*.28, dz+.7), .006), [w, wl, wdd][rr.randint(0, 2)])
        for y in (2.35, 3.45): a.add(cyl(.2, .2, .06, 16, T=Tr(s*1.15, y, dz+.82) @ Ry(pi/2) @ Tr(0, 0, -.03)), br); a.add(cyl(.15, .15, .08, 16, T=Tr(s*1.15, y, dz+.82) @ Ry(pi/2) @ Tr(0, 0, -.04)), win)
    for y in (1.66, 4.14): [a.add(rbox(.27, .045, 1.25, (-1.0+k*.285, y, dz+.7), .006), [w, wl, wdd][rr.randint(0, 2)]) for k in range(8)]
    a.add(rbox(.72, .06, 1.12, (.1, 1.63, dz+.62), .01), wdd); a.add(sph(.03, at=(.36, 1.58, dz+.65), seg=7, rings=5), br); a.add(rbox(2.7, 2.9, .09, (0, 2.9, dz+1.4), .03), wdd); a.add(rbox(2.56, 2.76, .05, (0, 2.9, dz+1.47), .02), a.m('cloth', '#4b4a3e'))
    HW = Tr(0, 5.2, dz+.95); [a.add(tube(circ(r, 0, 20), t, 6, False, False, T=HW @ Rx(pi/2)), wdd) for r, t in ((.42, .03), (.2, .018))]; [a.add(tube([(0, 0, 0), (cos(q)*.52, 0, sin(q)*.52)], .016, 5, T=HW), wl) for q in [k*pi/4 for k in range(8)]]; a.add(rbox(.16, .3, .95, (0, 5.4, dz+.48), .02), wdd)
    a.add(rbox(1.3, 1.5, .3, (0, -.6, dz+.17), .03), wdd); [a.add(rbox(1.24, .28, .05, (0, -1.15+k*.29, dz+.35), .01), [w, wl][k % 2]) for k in range(5)]
    for (y, hg) in ((-2.6, 9.9), (1.2, 8.6)):
        top = dz+hg; a.add(tube([V((0, y, 1.0)), V((0, y+.05, dz+hg*.5)), V((0, y+.12, top))], [.16, .14, .07], 10), w); [ropering(a, ir, .165, .02, dz+q, Tr(0, y, 0), 12) for q in (.3, 1.1, 1.3)]; bz = dz+1.75; L_ = 3.5
        a.add(tube([V((0, y+.12, bz)), V((0, y+L_, bz-.05))], [.075, .05], 8), wdd); a.add(tube([V((0, y+.14, bz+.5)), V((0, y+L_*.86, bz+.62))], [.05, .035], 7), wdd)
        R_ = [[V((cos(q)*rx*(1+.18*sin(q*4+k)), y+.25+k*(L_*.82)/12, bz+.28+sin(q)*rz*(1+.15*sin(q*3+k*1.4)))) for q in [j/12*6.283 for j in range(12)]] for k, rx, rz in [(k, .12+.05*sin(k*1.3), .2+.05*sin(k*1.9+1)) for k in range(13)]]; a.add(loft(R_), sail); [a.add(tube([V((cos(q)*.2, y+.3+k*.42, bz+.28+sin(q)*.28)) for q in [j/10*6.283 for j in range(11)]], .013, 4, False, False), rp) for k in range(7)]
        a.add(tube([V((0, y+.12, top-.3)), V((0, y+L_-.1, bz+.0))], .012, 4), rp)
        for s in (-1, 1):
            t = .5-y/15; q0 = P(max(.05, min(.95, t)), 1); foot = [V((s*(q0.x+.03), y+d, q0.z)) for d in (.1, .5, .9)]; apex = V((s*.07, y+.1, top-1.6)); [a.add(tube([p_, apex], .014, 4), rp) for p_ in foot]; [a.add(sph(.05, at=p_+V((0, 0, .1)), seg=7, rings=5), wdd) for p_ in foot]
            for k in range(1, 16): u = k/19; a.add(tube([p_.lerp(apex, u) for p_ in foot], .008, 3), rp)
    a.add(tube([V((0, -6.6, 2.35)), V((0, -8.0, 2.72)), V((0, -9.55, 3.1))], [.13, .1, .05], 8), wdd); [a.add(tube([p_, q_], .013, 4), rp) for p_, q_ in ((V((0, -2.5, 11.3)), V((0, -9.4, 3.08))), (V((0, -2.5, 9.6)), V((0, -8.1, 2.78))), (V((0, 1.3, 10.1)), V((0, -2.5, 8.4))), (V((0, -9.4, 3.02)), V((0, -7.15, .95))))]
    for s in (-1, 1): p = P(.9, .75); a.add(cyl(.09, .09, .05, 10, T=Tr(s*(p.x+.0), p.y, p.z) @ Ry(pi/2)), ir)
    for i in range(3): bm = sph(.5, .42, .24, at=(rr.uniform(-.8, .8), -4.5+i*.55, dz+.18), seg=14, rings=8); displace(bm, .12, 5, i); a.add(bm, a.m('net', '#3d4a44'))
    for (x, y) in ((1.2, .2), (-1.25, .5)): a.add(lathe([(.24, 0), (.3, .4), (.24, .8), (.2, .8), (0, .76)], 14, T=Tr(x, y, dz)), w); [ropering(a, ir, r, .014, dz+z, Tr(x, y, 0), 14) for r, z in ((.275, .16), (.28, .62))]
@asset('wreck')
def _(a):
    m = (a.m('hull', '#403830'), a.m('hull2', '#2e2822'), a.m('inner', '#362e26'), a.m('trim', '#241f1a')); rr = random.Random(7); miss = {(rr.randint(1, 5), rr.randint(4, 12), s) for s in (-1, 1) for k in range(22)}; boat(a, 4.4, 2.2, 1.1, m, 7, 13, 6, miss, thw=(.3,))
    for v in a.bm.verts:
        if v.co.y > .6: v.co.z -= (v.co.y-.6)*.5
    xform(a.bm, Ry(.45) @ Tr(0, 0, -.25)); w, wd_, wl = wd(a, '#4a3a2c'); nm = a.m('name', '#8f8a78'); rp = a.m('rope', '#5a4e3a'); ws = a.m('weed', '#24382a'); a.add(tube([V((.2, -.3, .35)), V((1.6, -.35, 1.5)), V((3.15, -.2, 2.65))], [.09, .075, .05], 8), w); a.add(tube([V((3.1, -.2, 2.6)), V((2.4, .3, 1.2)), V((1.7, .5, .2))], .012, 4), rp); t = text_mesh('ALERT', .26, .01); xform(t, Tr(0, -2.29, .72)); xform(t, Ry(.45)); a.add(t, nm)
    for k in range(9): x = rr.uniform(-.6, 1.2); y = rr.uniform(-1.6, 1); a.add(tube([V((x, y, .9)), V((x+.1, y+.03, .55)), V((x+.05, y, .2))], [.02, .03, .006], 4, sq=.3), ws)
    for k in range(4): a.add(rbox(rr.uniform(.8, 1.4), .15, .03, (0, 0, 0), .006, Tr(rr.uniform(-.2, 1.5), rr.uniform(-1.8, 1.8), .06) @ Rz(rr.uniform(0, 3)) @ Rx(rr.uniform(-.2, .2))), wl)
# ---------------------------------------------------------------- кладбище и культ
def chip(bm, amt, seed, keepz=.05):
    """выветривание: сколы и волна по кромкам"""
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .16], cuts=2, use_grid_fill=True); bm.normal_update()
    for v in bm.verts:
        if v.co.z > keepz: v.co += V((nz(v.co, 5, seed), nz(v.co, 5, seed+1)*.5, nz(v.co, 5, seed+2)))*amt-v.normal*max(0, nz(v.co, 3, seed+5)-.25)*amt*2
    return bm
def mound(a, seed):
    e = a.m('earth', '#352c22'); bm = sph(.4, .72, .13, (0, -.82, -.01), 18, 8); displace(bm, .06, 6, seed); a.add(bm, e); rr = random.Random(seed); g = a.m('grass', '#3c4228')
    for k in range(26):
        t = rr.uniform(0, 6.28); p = V((cos(t)*.38*rr.uniform(.7, 1.05), -.82+sin(t)*.7*rr.uniform(.7, 1.05), .01))
        for j in range(3): d = V((rr.uniform(-.05, .05), rr.uniform(-.05, .05), rr.uniform(.08, .19))); s = V((.006, .004, 0)); a.add(dbl(tri_fan([p-s, p+s, p+d])), g)
    st = a.m('stone', '#5f6562'); [a.add(ico(rr.uniform(.03, .06), 1, (cos(t)*.42, -.82+sin(t)*.74, .02)), st) for t in [k*.7 for k in range(9)]]
def inscr(a, T, z0, n, w, y, dk, rr): [a.add(slab(w*rr.uniform(.45, .95)*.5, .006, .012, (s*w*.24+rr.uniform(-.01, .01), y, z0-k*.045), T, ('+y',)), dk) for k in range(n) for s in (-1, 1)]
@asset('grave_a')
def _(a):
    rr = random.Random(1); st = a.m('stone', '#666c68'); dk = a.m('engrave', '#2a2f2e'); li = a.m('lichen', '#6f7350'); T = Rx(-.06) @ Ry(.04); prof = [(-.31, -.1), (.31, -.1), (.31, .62), (.25, .66)]+[(cos(t)*.25, .68+sin(t)*.27) for t in [k/12*pi for k in range(1, 12)]]+[(-.25, .66), (-.31, .62)]; bm = poly_extrude(prof, .13); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.is_boundary is False and e.calc_face_angle(0) > 1.2], offset=.012, segments=1, affect='EDGES'); chip(bm, .02, 1); a.add(bm, lambda f: li if nz(f.calc_center_median(), 6, 4) > .38 else st, T)
    a.add(tube([V((cos(t)*.17, -.071, .67+sin(t)*.17)) for t in [k/20*6.283 for k in range(21)]], .008, 4, False, False, T=T), dk); a.add(slab(.035, .012, .2, (0, -.07, .67), T), dk); a.add(slab(.13, .012, .035, (0, -.07, .7), T), dk); inscr(a, T, .42, 6, .42, -.069, dk, rr); a.add(rbox(.76, .32, .12, (0, 0, .02), .03), a.m('stone2', '#545a57')); mound(a, 1)
@asset('grave_b')
def _(a):
    st = a.m('stone', '#666c68'); s2 = a.m('stone2', '#545a57'); dk = a.m('engrave', '#2a2f2e'); T = Ry(-.07) @ Rx(.03)
    for b in (poly_extrude([(-.075, 0), (.075, 0), (.06, .72), (.1, .74), (.1, .9), (.06, .92), (.07, 1.18), (-.07, 1.18), (-.06, .92), (-.1, .9), (-.1, .74), (-.06, .72)], .13), poly_extrude([(-.33, .74), (-.08, .76), (.08, .76), (.33, .74), (.33, .9), (.08, .88), (-.08, .88), (-.33, .9)], .125)): a.add(chip(b, .012, 2), st, T)
    ropering(a, st, .16, .022, 0, T @ Tr(0, 0, .82) @ Rx(pi/2), 20); a.add(rbox(.5, .36, .16, (0, 0, .07), .03), s2); a.add(rbox(.36, .27, .12, (0, 0, .2), .025), st); a.add(slab(.2, .01, .08, (0, -.14, .2)), dk); mound(a, 2)
@asset('grave_c')
def _(a):
    rr = random.Random(3); st = a.m('stone', '#5e6461'); s2 = a.m('stone2', '#6c706a'); dk = a.m('engrave', '#2a2f2e'); ms_ = a.m('moss', '#3f4c30'); bm = rbox(.7, 1.5, .17, (0, -.55, .07), .03); chip(bm, .02, 3, .1); a.add(bm, lambda f: ms_ if f.normal.z > .5 and nz(f.calc_center_median(), 4, 2) > .22 else st); a.add(slab(.012, .9, .004, (.06, -.6, .158), Rz(.12)), dk)
    bm = poly_extrude([(-.28, 0), (.28, 0), (.3, .5), (.2, .57), (.1, .62), (-.05, .55), (-.19, .6), (-.3, .48)], .12); chip(bm, .02, 5); T = Tr(0, .3, 0) @ Rx(.12) @ Ry(-.05); a.add(bm, s2, T); inscr(a, T, .42, 6, .42, -.066, dk, rr); inscr(a, Tr(0, -.5, .157) @ Rx(-pi/2), .3, 9, .5, 0, dk, rr) if False else None
@asset('grave_d')
def _(a):
    w, wd_, wl = wd(a, '#4a3d2f'); T = Ry(.09); a.add(rbox(.09, .06, 1.1, (0, 0, .5), .01, T), w); a.add(rbox(.62, .05, .09, (0, -.01, .8), .01, T @ Ry(.05)), wl); a.add(tube([V((-.12, -.05, .72)), V((.1, -.06, .9))], .012, 5, T=T), a.m('rope', '#8a7a5a')); a.add(tube([V((.12, -.05, .72)), V((-.1, -.06, .9))], .012, 5, T=T), a.m('rope', '#8a7a5a'))
    for s in (-1, 1): a.add(rbox(.045, .03, .42, (0, 0, 0), .006, T @ Tr(s*.16, .01, .99) @ Ry(-s*.75)), wd_)
    st = a.m('stone', '#5f6562'); [a.add(chip(ico(.1+.03*(k % 3), 1, (cos(t)*.17, sin(t)*.13, .04)), .02, k, -1), st) for k, t in enumerate([i*1.05 for i in range(6)])]; mound(a, 4)
@asset('altar')
def _(a):
    """жертвенник: тёсаный монолит, щупальца рельефом обвивают бока, кровосток, цепи с кандалами"""
    rr = random.Random(12); st = a.m('stone', '#4c5351'); s2 = a.m('stone2', '#393f3d'); rel = a.m('stone3', '#424947'); bl = a.m('blood', '#2a0c0a'); ir = a.m('iron', '#3a2f28'); rn = a.m('rune', '#c0402a', .35); bm = rbox(1.36, 2.76, 1.0, (0, 0, .5), .05); chip(bm, .04, 3, -1); a.add(bm, st); bm = rbox(1.72, 3.08, .17, (0, 0, 1.075), .035); chip(bm, .03, 5, -1); a.add(bm, s2); bm = rbox(1.66, 3.02, .14, (0, 0, .06), .04); chip(bm, .02, 6, -1); a.add(bm, s2)
    for s in (-1, 1):
        for k in range(5):
            y0 = -1.15+k*.57; ph = rr.uniform(0, 3); pts = [V((s*(.7+.03*sin(t*4)), y0+.2*sin(t*5+ph)*(1-t*.3)+.12*t, .13+t*.82)) for t in [i/12 for i in range(13)]]; a.add(tube(pts, [.085*(1-i/14) for i in range(13)], 8), rel)
            for i in range(2, 11, 1): p = pts[i]; a.add(lathe([(.02*(1-i/14)+.004, 0), (.014*(1-i/14), .012), (0, .006)], 6, T=Tr(p.x+s*.085*(1-i/14)*.92, p.y, p.z) @ Ry(s*pi/2)), s2)
        for k in range(6):
            T = Tr(s*.695, -1.12+k*.45, .86) @ Rz(s*pi/2); [a.add(tube(q, .006, 4, T=T), rn) for q in ([V((-.05, 0, -.05)), V((0, 0, .06)), V((.05, 0, -.05))], [V((cos(t)*.025, 0, sin(t)*.025)) for t in [i/8*6.283 for i in range(9)]], [V((0, 0, .06)), V((0, 0, -.07))][:1+(k % 2)] or [])[:2+(k % 2)] if len(q) > 1]
    a.add(tube([V((-.6, -1.35, 1.165))]+[V((cos(t)*.6, sin(t)*1.3, 1.165)) for t in [-2.0+i/24*6.0 for i in range(25)]], .02, 5), s2)
    for k in range(5): bm = sph(rr.uniform(.14, .3), rr.uniform(.16, .34), .008, at=(rr.uniform(-.35, .35), rr.uniform(-1.0, 1.0), 1.162), seg=16, rings=4); displace(bm, .06, 6, k); a.add(bm, bl)
    for s in (-1, 1): a.add(slab(.02, .08, .5, (s*.72 if False else s*.867, .3*s, .98), None) if False else tube([V((s*.6, .3*s, 1.165)), V((s*.855, .32*s, 1.165)), V((s*.875, .32*s, 1.05)), V((s*.7, .33*s, .9)), V((s*.7, .3*s, .55))], [.03, .035, .03, .02, .008], 5, sq=.4), bl)
    for s in (-1, 1):
        for y in (-1.15, 1.15):
            for k in range(5): a.add(tube([V((.028*cos(t), .045*sin(t), 0)) for t in [i/10*6.283 for i in range(11)]], .008, 5, False, False, T=Tr(s*(.62-.0*k), y, 1.17) @ Tr(s*(.075*k-.05), 0, .015-.0*k) @ Rz(pi/2) @ Ry(pi/2*(k % 2))), ir)
            a.add(tube([V((s*.5+.075*cos(t), y+.075*sin(t), 1.185)) for t in [i/12*5.6 for i in range(13)]], .016, 6), ir)
def fig(a, s, m, m2, gl=None, T=None):
    """сидящий идол: голова спрута, щупальца на коленях, сложенные крылья"""
    T = (T or M.Identity(4)) @ Sc(s, s, s); rr = random.Random(5); bm = sph(.085, .07, .1, (0, .005, .2), 14, 10); a.add(bm, m, T); bm = sph(.062, .072, .078, (0, -.008, .335), 16, 11); [setattr(v, 'co', v.co+V((0, .018*max(0, (v.co.z-.34)/.07), .012*max(0, (v.co.z-.34)/.07)))) for v in bm.verts]; a.add(bm, m, T)
    for k in range(9): u = (k-4)/4; L_ = .17-.05*abs(u); a.add(tube([V((u*.045, -.058+.02*abs(u), .31)), V((u*.07, -.09, .27)), V((u*.075+.012*sin(k*2), -.085, .22)), V((u*.06+.02*sin(k*3), -.075, .29-L_)), V((u*.05+.03*sin(k*3), -.09, .295-L_))], [.013, .012, .01, .007, .003], 6), m2 if k % 2 else m, T)
    for q in (-1, 1):
        a.add(sph(.012, .008, .008, (q*.03, -.071, .345), 8, 5), gl or m2, T); a.add(tube([V((q*.075, .0, .265)), V((q*.115, -.03, .2)), V((q*.09, -.075, .15))], [.028, .022, .017], 8), m, T); [a.add(tube([V((q*(.09+d*.013), -.075, .15)), V((q*(.09+d*.018), -.092, .135)), V((q*(.09+d*.018), -.093, .115))], [.007, .006, .002], 5), m2, T) for d in (-1, 0, 1)]
        a.add(tube([V((q*.05, .01, .13)), V((q*.1, -.06, .17)), V((q*.095, -.085, .1)), V((q*.09, -.08, .085))], [.042, .034, .024, .02], 8), m, T); [a.add(tube([V((q*(.09+d*.014), -.085, .087)), V((q*(.092+d*.02), -.12, .083)), V((q*(.092+d*.022), -.128, .072))], [.009, .007, .002], 5), m2, T) for d in (-1, 0, 1)]
        rt = V((q*.05, .055, .29)); tips = [V((q*.13, .09, .43)), V((q*.175, .085, .33)), V((q*.16, .08, .2)), V((q*.1, .07, .13))]; [a.add(tube([rt, rt.lerp(t_, .55)+V((0, .02, .015)), t_], [.011, .008, .003], 5), m2, T) for t_ in tips]
        for i in range(3): mid = tips[i].lerp(tips[i+1], .5).lerp(rt, .22); a.add(dbl(tri_fan([rt, tips[i], mid, tips[i+1]])), m, T)
    a.add(rbox(.22, .2, .07, (0, -.0, .035), .008), m2, T); a.add(rbox(.19, .17, .04, (0, 0, .085), .008), m, T); [a.add(tube([V((-.08+k*.032, -.101, .02)), V((-.075+k*.032, -.103, .045)), V((-.09+k*.034, -.101, .055))], .003, 4), m, T) for k in range(6)]
@asset('idol')
def _(a): fig(a, .92, a.m('jade', '#4a7a5c', .2), a.m('jade2', '#33604a', .14), a.m('eyeg', '#8fe0b0', .7))
@asset('idol_shelf')
def _(a):
    rr = random.Random(9); st = [a.m('stone%s' % (i or ''), c) for i, c in enumerate(('#5f6664', '#4d5351', '#6b6d63'))]; j1 = a.m('jade', '#4a7a5c', .2); j2 = a.m('jade2', '#33604a', .14); bn = a.m('bone', '#9f967e'); wxs = [-1, -.33, .33, 1]; z = 0
    a.add(box(2.7, .5, .88, (0, .02, .44)), st[1])
    for lay in range(4):
        x = -1.4
        while x < 1.38: l = min(rr.uniform(.3, .55), 1.4-x); b = rbox(l-.016, .1, .21, (x+l/2, -.26, .11+lay*.22), .02); jitter(b, .008, int(x*50)+lay); a.add(b, st[rr.randint(0, 2)]); x += l
    bm = rbox(2.95, .7, .1, (0, 0, .945), .025); chip(bm, .015, 4, -1); a.add(bm, st[0])
    for i, x in enumerate(wxs):
        a.add(lathe([(.13, 1.0), (.14, 1.02), (.12, 1.06), (.08, 1.09), (.075, 1.3), (.1, 1.36), (.09, 1.39)], 14, T=Tr(x, 0, 0)), j2)
        if i == 0: a.add(tube([V((x+cos(t)*.013*t, -.0, 1.52+sin(t)*.013*t)) for t in [k*.35 for k in range(30)]], [.016+.0004*k for k in range(30)], 7), j1)
        elif i == 1: a.add(rbox(.001, .001, .001), j1); a.add(poly_extrude([(cos(pi/2+k*pi/5)*(.14 if k % 2 == 0 else .058), sin(pi/2+k*pi/5)*(.14 if k % 2 == 0 else .058)) for k in range(10)], .05, T=Tr(x, 0, 1.52)), j1); a.add(sph(.045, .04, .045, (x, 0, 1.52), 12, 8), j2)
        elif i == 2: a.add(tube([V((x+cos(t)*.11, 0, 1.52+sin(t)*.11)) for t in [pi*.3+k/16*pi*1.4 for k in range(17)]], [.006+.034*sin(k/16*pi) for k in range(17)], 9), j1)
        else: a.add(sph(.12, .05, .075, (x, 0, 1.52), 18, 11), j1); a.add(sph(.045, .025, .045, (x, -.04, 1.52), 14, 9), bn); a.add(sph(.02, .01, .034, (x, -.062, 1.52), 10, 7), a.m('pupil', '#0c0c0a')); [a.add(tube([V((x-.13, 0, 1.52)), V((x, -.035, 1.52+q*.085)), V((x+.13, 0, 1.52))], .011, 6), j2) for q in (-1, 1)]
    for k, x in enumerate((-.66, 0, .68)): candle1(a, x, -.12, .99, (.1, .06, .13)[k], .024, 60+k, True)
    for i in range(6): p = V((-1.35+i*.07, rr.uniform(-.28, -.1), 1.0)); a.add(tube([p, p+V((.09, .05, .008)), p+V((.16, rr.uniform(.02, .12), 0))], [.007, .005, .008], 5), bn)
@asset('safe')
def _(a):
    ir = a.m('metal', '#2f3a3c'); i2 = a.m('metal2', '#252e30'); br = a.m('brass', BRASS); w, wd_, wl = wd(a, WOODD); a.add(rbox(.6, .56, .8, (0, 0, .44), .025, None, 2), ir); a.add(rbox(.5, .03, .68, (0, -.285, .44), .012), i2); a.add(rbox(.42, .012, .6, (0, -.302, .44), .006), ir); T = Tr(-.04, -.31, .5) @ Rx(pi/2); a.add(lathe([(.075, 0), (.078, .012), (.06, .016), (.055, .04), (.045, .05), (0, .05)], 24, lambda t, z: 1+.03*cos(t*24)*(z > .015), T=T), br); [a.add(slab(.003, .004, .012, (0, 0, 0), T @ Rz(k*pi/6) @ Tr(0, .068, .014) @ Rx(-pi/2)), i2) for k in range(12)]
    H_ = Tr(.12, -.32, .4); a.add(cyl(.02, .02, .03, 10, T=H_ @ Rx(pi/2)), br); [a.add(tube([V((0, -.025, 0)), V((cos(q)*.06, -.03, sin(q)*.06)), V((cos(q)*.075, -.03, sin(q)*.075))], [.008, .007, .011], 6, T=H_), br) for q in (pi/2, pi/2+2.09, pi/2+4.19)]
    for z in (.2, .68): a.add(cyl(.018, .018, .1, 8, at=(-.265, -.29, z-.05)), br)
    a.add(slab(.2, .006, .05, (0, -.31, .7)), br); [a.add(sph(.035, at=(sx*.24, sy*.2, .03), seg=8, rings=6), i2) for sx in (-1, 1) for sy in (-1, 1)]
    # прислонённая филёнка и рабочий стол рядом — как в прежней модели
    B = Tr(-1.3, .25, .0) @ Rx(-.03); a.add(rbox(.9, .06, 1.95, (0, 0, .975), .01, B), wd_); [panel(a, .8, .85, (0, -.035, z), B, w, wl) for z in (.52, 1.42)]
    for k in range(3): a.add(rbox(1.4, .16, .035, (0, .44+k*.165, .9), .007), [w, wl][k % 2])
    for s in (-1, 1): a.add(rbox(.06, .45, .88, (s*.64, .6, .44), .01), wd_)
    a.add(tube([(-.6, .6, .2), (.6, .6, .2)], .025, 6), wd_)
@asset('lectern')
def _(a):
    w, wd_, wl = wd(a, '#4a3322'); br = a.m('brass', BRASS); a.add(rbox(.5, .45, .06, (0, 0, .03), .015), w); a.add(rbox(.36, .32, .06, (0, 0, .09), .015), wl); a.add(lathe([(.1, .12), (.11, .16), (.06, .22), (.075, .4), (.085, .55), (.05, .7), (.06, .78), (.05, .9), (.11, 1.0)], 14), wd_); T = Tr(0, 0, 1.05) @ Rx(.35); a.add(rbox(.66, .5, .04, (0, 0, 0), .012, T), w); a.add(rbox(.62, .03, .05, (0, -.24, .03), .008, T), wl)
    ob = a.bm if False else None; pg = a.m('page', '#c2b793'); ink = a.m('ink', '#2a2018'); cv = a.m('cover', '#3a2a20'); a.add(rbox(.54, .38, .01, (0, .01, .027), .003, T), cv); f = lambda t: .034+.032*sin(min(1, t*3.2)*pi/2)*(1-t*.6); n = 6; rr = random.Random(3)
    for s in (-1, 1):
        A_ = [V((s*.255*i/n, -.165, f(i/n))) for i in range(n+1)]; B_ = [V((p.x, .185, p.z)) for p in A_]; a.add(quadstrip(A_, B_, T=T) if s > 0 else quadstrip(B_, A_, T=T), pg)
        for k in range(9): y = .15-k*.032; l = rr.uniform(.5, .95); ii = [.14+.72*l*i/3 for i in range(4)]; g = (lambda t: t) if s > 0 else (lambda t: 1.03-t); a.add(quadstrip([V((s*.255*g(t), y, f(g(t))+.0015)) for t in ii], [V((s*.255*g(t), y+.006, f(g(t))+.0015)) for t in ii], T=T), ink)
    S_ = Tr(.42, -.05, .9); a.add(tube([V((.0, 0, -.0)), V((-.1, 0, .06)), V((-.2, 0, .1))], .012, 5, T=S_), br); a.add(tube([V((cos(t)*.16, 0, sin(t)*.16)) for t in [pi*.12+k/14*pi*.76 for k in range(15)]], .009, 6, T=S_), br); [a.add(tube([(0, 0, 0), (cos(q)*.16, 0, sin(q)*.16)], .007, 5, T=S_), br) for q in (pi*.15, pi*.5, pi*.85)]; a.add(cyl(.022, .022, .07, 10, T=S_ @ Rx(pi/2) @ Tr(0, 0, -.035)), br); a.add(tube([V((0, -.02, 0)), V((.05, -.022, .15)), V((.055, -.022, .2))], [.008, .006, .003], 5, T=S_), br)
@asset('sculptor_table')
def _(a):
    w, wd_, wl = wd(a, '#5e4a36'); cl = a.m('clay', '#7d6e52'); c2 = a.m('clay2', '#655840'); ir = a.m('iron', '#6a6e70'); rr = random.Random(4)
    for k in range(4): a.add(rbox(1.72, .172, .05, (0, -.262+k*.175, .875), .008), [w, wl][k % 2])
    for sx in (-1, 1):
        for sy in (-1, 1): a.add(rbox(.08, .08, .85, (sx*.76, sy*.28, .425), .01), wd_)
        a.add(rbox(.05, .5, .06, (sx*.76, 0, .2), .008), wd_)
    a.add(rbox(1.5, .05, .1, (0, .3, .8), .008), wd_); a.add(rbox(1.5, .5, .03, (0, 0, .22), .008), w)
    # барельеф: чудовище над городом, разбит трещиной
    T = Tr(0, .15, 1.2) @ Rx(-.35); bm = rbox(.78, .07, .62, (0, 0, 0), .015); chip(bm, .02, 8, -1); a.add(bm, cl, T); a.add(sph(.1, .05, .1, (0, -.05, .14), 16, 10), c2, T)
    for k in range(9): u = (k-4)/4; a.add(tube([V((u*.07, -.06, .09)), V((u*.12, -.07, .0)), V((u*.13+.02*sin(k*2), -.062, -.09)), V((u*.18, -.055, -.16+.04*abs(u)))], [.02, .017, .013, .005], 6, T=T), c2)
    for s in (-1, 1): a.add(sph(.018, .012, .012, (s*.045, -.1, .15), 8, 5), cl, T); [a.add(tube([V((s*.09, -.045, .13)), V((s*(.22+.03*k), -.05, .24-.09*k)), V((s*.34, -.042, .22-.13*k))], [.016, .012, .005], 5, T=T), c2) for k in range(3)]
    for k in range(8): h = rr.uniform(.05, .13); a.add(rbox(.05, .03, h, (-.33+k*.094, -.045, -.29+h/2), .006, T @ Ry(rr.uniform(-.12, .12))), c2)
    a.add(tube([V((.12, -.045, .31)), V((.06, -.045, .16)), V((.16, -.045, .02)), V((.09, -.045, -.12)), V((.15, -.045, -.31))], .006, 4, T=T), a.m('pupil', '#0c0c0a')); [a.add(tube([V((s*.2, .3, .9)), V((s*.16, .22, 1.2))], .02, 5), wd_) for s in (-1, 1)]
    for i in range(12): b = ico(rr.uniform(.015, .05), 1, (rr.uniform(-.75, .75), rr.uniform(-.3, .0), .915)); displace(b, .015, 20, i); a.add(b, cl)
    for k, x in enumerate((-.62, -.52, -.42, .45, .56)): q = Rz(.3*(k % 3)-.2); B = Tr(x, -.17, .91) @ q; a.add(tube([V((0, -.1, .0)), V((0, .02, .0))], [.012, .01], 6, T=B), wl); a.add(tube([V((0, .02, 0)), V((0, .1, 0)), V((0, .13, .002))], [.005, .004, .007], 5, T=B, sq=.5), ir)
    a.add(lathe([(.07, .9), (.08, .92), (.085, 1.03), (.078, 1.04), (.0, 1.0)], 14, T=Tr(.66, .12, 0)), a.m('iron2', '#4a4e50')); a.add(soft(.26, .2, .04, (-.55, .14, .92), 3, .2, None, 3), a.m('cloth', '#6a6250'))
@asset('door')
def _(a):
    """филёнчатая дверь с двух сторон: петли, латунная ручка с накладкой, номерок"""
    w, wd_, wl = wd(a, '#4c3826'); br = a.m('brass', BRASS); ir = a.m('iron', '#2a2826'); a.add(box(1.18, .06, 1.88, (0, 0, .95)), wd_)
    for s in (-1, 1):
        T = Rz(0 if s < 0 else pi)
        for x in (-1, 1): a.add(rbox(.15, .03, 1.9, (x*.525, -.035, .95), .007, T), w)
        for z, h in ((.11, .22), (.93, .16), (1.82, .16)): a.add(rbox(.9, .03, h, (0, -.035, z), .007, T), w)
        a.add(rbox(.12, .03, 1.7, (0, -.035, .95), .007, T), w)
        for x in (-1, 1):
            for z, h in ((.535, .6), (1.375, .7)):
                bm = box(.36, .03, h, (x*.255, -.03, z))
                for v in bm.verts:
                    if v.co.y < -.03: v.co.x = x*.255+(v.co.x-x*.255)*.78; v.co.z = z+(v.co.z-z)*.88
                a.add(bm, wl, T)
        hx = .5 if s < 0 else -.5; a.add(rbox(.055, .012, .19, (hx, -.055, .95), .005, T), br); a.add(lathe([(.012, 0), (.011, .03), (.032, .045), (.034, .06), (.02, .078), (0, .08)], 12, T=T @ Tr(hx, -.06, .98) @ Rx(pi/2)), br); a.add(cyl(.006, .006, .004, 6, T=T @ Tr(hx, -.061, .9) @ Rx(pi/2)), ir)
    for z in (.3, 1.6): a.add(slab(.12, .012, .09, (-.53, -.054, z)), ir); a.add(cyl(.012, .012, .1, 7, at=(-.595, -.05, z-.05)), ir)
    a.add(rbox(.11, .01, .075, (0, -.055, 1.62), .004), br)
@asset('motel_sign')
def _(a):
    ir = a.m('iron', '#263034'); fr = a.m('metal', '#1a2226'); lt = a.m('neon', '#ff5a3a', 1.0); dim = a.m('dim', '#6a4030', .3); bd = a.m('metal2', '#24302f'); tb = a.m('neon2', '#3fae9a', .75); bl = a.m('bulb', '#f0c878', .8); st = a.m('stone', '#4a4e4c'); a.add(rbox(.6, .6, .12, (0, 0, .05), .03), st)
    for s in (-1, 1): a.add(cyl(.05, .045, 4.05, 9, at=(s*.12, 0, .1)), ir)
    for k in range(9): a.add(tube([V((-.12, 0, .25+k*.26)), V((.12, 0, .51+k*.26))] if k % 2 else [V((.12, 0, .25+k*.26)), V((-.12, 0, .51+k*.26))], .012, 5), ir)
    sh = [(-1.32, 2.62), (1.12, 2.62), (1.34, 3.12), (1.12, 3.7), (-1.0, 3.7), (-1.32, 3.35)]; a.add(poly_extrude(sh, .2), fr); a.add(poly_extrude([(x*.965, 3.15+(z-3.15)*.93) for x, z in sh], .225), bd)
    for sy in (-1, 1):
        rot = Rz(pi) if sy > 0 else M.Identity(4); t = text_mesh('МОТЕЛЬ', .42, .02); xform(t, rot); xform(t, Tr(0, sy*.125, 3.27)); a.add(t, lt); t2 = text_mesh('МЕСТА ЕСТЬ', .16, .01); xform(t2, rot); xform(t2, Tr(0, sy*.12, 2.88)); a.add(t2, dim); o = [V((x*.92, sy*.135, 3.15+(z-3.15)*.84)) for x, z in sh]; a.add(tube(o+[o[0]], .013, 6, False, False), tb)
    for k in range(9): u = k/8; p = V((1.12, 0, 2.62)).lerp(V((1.34, 0, 3.12)), u*2) if u < .5 else V((1.34, 0, 3.12)).lerp(V((1.12, 0, 3.7)), u*2-1); a.add(sph(.035, at=p+V((.03, 0, 0)), seg=8, rings=6), bl)
    ar = [V((-1.0, 0, 3.72)), V((-.5, 0, 4.12)), V((.3, 0, 4.2)), V((.95, 0, 3.95))]; a.add(tube(ar, .03, 7), ir); a.add(fin([(-.16, .1), (.0, .12), (.12, -.1), (-.2, -.06)], .05, Tr(1.0, 0, 3.86)), ir)
@asset('brazier')
def _(a):
    rr = random.Random(3); st = a.m('stone', '#4f5755'); ir = a.m('iron', '#1e2222'); co = a.m('ember', '#ff6a20', 1.0); ch = a.m('soot', '#15100d'); wd_ = a.m('wood_ch', '#1c120c'); bm = lathe([(.32, 0), (.33, .1), (.25, .18), (.2, .3), (.19, .8), (.21, 1.3), (.27, 1.45), (.28, 1.55)], 16); displace(bm, .025, 6, 2); a.add(bm, st)
    for k in range(3): t = k*2.09; a.add(tube([V((cos(t+q*2.2)*.21, sin(t+q*2.2)*.21, .2+q*1.1)) for q in [i/14 for i in range(15)]], [.05-.045*i/14 for i in range(15)], 7), st)
    a.add(lathe([(.14, 1.52), (.34, 1.62), (.44, 1.8), (.46, 1.92), (.43, 1.92), (.38, 1.78), (0, 1.72)], 20), ir); [a.add(tube([V((cos(t)*.44, sin(t)*.44, 1.88)), V((cos(t)*.5, sin(t)*.5, 1.98)), V((cos(t)*.46, sin(t)*.46, 2.06))], [.02, .017, .004], 5), ir) for t in [k/8*6.283 for k in range(8)]]
    for i in range(26): t = rr.uniform(0, 6.28); q = rr.uniform(0, .33); a.add(chip(ico(rr.uniform(.045, .08), 1, (cos(t)*q, sin(t)*q, 1.82+.06*(1-q/.33))), .02, i, -9), co if rr.random() < .55 else ch)
    for k in range(4): t = k*1.7; a.add(tube([V((cos(t)*.32, sin(t)*.32, 1.84)), V((0, 0, 2.02)), V((-cos(t)*.1, -sin(t)*.1, 2.12))], [.035, .03, .022], 6), wd_)
    f1 = a.m('flamec', '#ffb040', 1.0)
    for k in range(5): t = k*2.4; q = .05+.03*k; a.add(lathe([(.05, 0), (.075, .08), (.05, .22), (.02, .36), (0, .44+.05*(k % 3))], 8, T=Tr(cos(t)*q, sin(t)*q, 1.86) @ Rx(.12*sin(k*3)) @ Ry(.12*cos(k*2))), f1)
@asset('obelisk')
def _(a):
    rr = random.Random(6); st = a.m('stone', '#4f5855'); s2 = a.m('stone2', '#404846'); rn = a.m('rune', '#7fffe0', .55); ms_ = a.m('moss', '#3a4830')
    for q, z, h in ((1.7, .11, .26), (1.35, .36, .26)): bm = rbox(q, q, h, (0, 0, z), .035); chip(bm, .04, int(q*10), -1); a.add(bm, lambda f: ms_ if f.normal.z > .6 and nz(f.calc_center_median(), 3, 3) > .12 else s2)
    zz = [.46+i*.24 for i in range(14)]; bm = lathe([(.6-.052*(z-.46), z) for z in zz]+[(.0, 4.25)], 4, T=None); xform(bm, Rz(pi/4)); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z) < .01], cuts=3, use_grid_fill=True); chip(bm, .035, 9, -1); a.add(bm, lambda f: ms_ if f.calc_center_median().z < 1.5 and nz(f.calc_center_median(), 3, 6) > .2 else st)
    for q in range(4):
        for k in range(7):
            z = 1.0+k*.36; T = Rz(q*pi/2) @ Tr(0, -(.6-.052*(z-.46))*.7071-.012, z); g = [[(-.07, -.08), (0, .1), (.07, -.08)], [(-.08, 0), (.08, 0)], [(0, .1), (0, -.1)], [(-.06, .08), (.06, .02), (-.06, -.05), (.05, -.1)]]; a.add(tube([V((x, 0, y)) for x, y in g[(k+q) % 4]], .009, 5, T=T), rn); a.add(tube([V((cos(t)*.05, 0, sin(t)*.05+(.0 if k % 2 else .03))) for t in [i/10*(6.283 if k % 3 else 4) for i in range(11)]], .008, 5, T=T), rn)
