#!/usr/bin/env node
// node physics.js [--stage=town,cellar|all] [--seed=1] [--json=файл]
const H = require('../../../../tools/harness.js'), fs = require('fs');
const stages = H.pickStages(['town', 'cellar', 'act4_city']), seed = +H.arg('seed', 1);

// ---- проверки самих функций движка (один раз; выполняются внутри страницы)
function engine() {
  const out = [], ok = (id, pass, info) => out.push({ id, pass: !!pass, info });
  const free = (x, z, r = .36) => !hitAt(x, z, r);
  // 1. стены не пробиваются ни обычным кадром, ни рывком (просадка FPS × ускорение игры)
  { const bad = []; let n = 0;
    for (const c of cols) { if (c.off) continue; for (const [ax, s] of [['x', 1], ['x', -1], ['z', 1], ['z', -1]]) {
      const mid = ax === 'x' ? 'z' : 'x', o = {}; o[mid] = (c[mid + '0'] + c[mid + '1']) / 2; const face = s > 0 ? c[ax + '0'] : c[ax + '1']; o[ax] = face - s * .6;
      if (!free(o.x, o.z)) continue; n++;
      for (const st of [.11, .34, 1.34, 5]) { const q = { x: o.x, z: o.z }; for (let i = 0; i < 4; i++) moveC(q, ax === 'x' ? s * st : 0, ax === 'z' ? s * st : 0);
        if ((q[ax] - face) * s > -.35) { bad.push({ st, at: [+q.x.toFixed(2), +q.z.toFixed(2)] }); break; } } } }
    ok('стены: нет туннелирования', n > 50 && !bad.length, { проверено: n, пробито: bad.length, примеры: bad.slice(0, 5) }); }
  // 2–3. скорость героя не зависит от FPS и направления
  { const keep = { x: P.x, z: P.z, rot: P.rot, mode: S.mode, inside: S.inside, crouch: S.crouch, frozen: S.frozen }, off = cols.map(c => c.off);
    cols.forEach(c => c.off = true); S.mode = 'play'; S.inside = 'pub'; S.crouch = false; S.frozen = false; const a5on = A5.on; A5.on = false;   // границы акта V мешают свободному бегу
    const run = (keys, dt, T = 2) => { for (const k in K) K[k] = false; keys.forEach(k => K[k] = true); P.x = 0; P.z = 0; P.vx = P.vz = 0; P.rot = 0; P.atk = 0; for (let t = 0; t < T - 1e-9; t += dt) updPlayer(dt); keys.forEach(k => K[k] = false); return hypot(P.x, P.z); };
    const a = run(['KeyW'], 1 / 60), b = run(['KeyW'], 1 / 20), c = run(['KeyW'], 1 / 144), d = run(['KeyW', 'KeyD'], 1 / 60), e = run(['KeyW', 'ShiftLeft'], 1 / 60), f1 = x => +x.toFixed(2);
    ok('ходьба: не зависит от FPS', max(abs(b - a), abs(c - a)) / a < .05, { м_за_2с: { fps20: f1(b), fps60: f1(a), fps144: f1(c) } });
    ok('ходьба: диагональ не быстрее', abs(d - a) / a < .02, { прямо: f1(a), наискосок: f1(d) });
    ok('бег быстрее шага', e > a * 1.3, { шаг: f1(a), бег: f1(e) });
    // вода акта V: глубже — медленнее, на глубине герой плывёт, результат не зависит от FPS
    { const k5 = ['bound', 'rw', 'fy', 'swim', 'dep', 'cx', 'cz', 'vy', 'ride', 'clT'].map(k => [k, A5[k]]), kb = A5R.a5hill, ks = A5.push.slice(); A5.on = true; A5.bound = null; S.inside = 'a5hill'; A5R.a5hill = { base: () => 0 };
      const wet = (rw, dt) => { Object.assign(A5, { rw, fy: 0, swim: false, dep: 0, cx: 0, cz: 0, vy: 0, clT: 0 }); A5.push[0] = A5.push[1] = 0; P.x = P.z = 0; run([], dt, 2); return run(['KeyW'], dt); };
      const dry = wet(-5, 1 / 60), knee = wet(.5, 1 / 60), deep = wet(1.2, 1 / 60), sw = wet(3, 1 / 60), swam = A5.swim && abs(A5.fy - 1.6) < .15, s20 = wet(3, 1 / 20), d20 = wet(1.2, 1 / 20);
      ok('вода: глубже — медленнее', dry > knee && knee > deep && deep > dry * .4, { сухо: f1(dry), колено: f1(knee), грудь: f1(deep) });
      ok('вода: на глубине плывёт', swam, { м_за_2с: f1(sw) });
      ok('вода: не зависит от FPS', abs(s20 - sw) / sw < .06 && abs(d20 - deep) / deep < .06, { плыть: [f1(sw), f1(s20)], вброд: [f1(deep), f1(d20)] });
      A5R.a5hill = kb; k5.forEach(([k, v]) => A5[k] = v); A5.push[0] = ks[0]; A5.push[1] = ks[1]; }
    A5.on = a5on;
    cols.forEach((c, i) => c.off = off[i]); Object.assign(P, { x: keep.x, z: keep.z, rot: keep.rot, vx: 0, vz: 0 }); S.mode = keep.mode; S.inside = keep.inside; S.crouch = keep.crouch; S.frozen = keep.frozen; }
  // 4. обломки: не проваливаются, засыпают, не взрываются по энергии, число ограничено
  { const res = {}; let good = true;
    for (const kind of ['stone', 'wood', 'glass', 'brick']) for (const dt of [1 / 60, 1 / 20, .2]) {
      DBR.length = 0; debris(P.x, 1.5, P.z, 40, kind, { life: 30 }); let below = 0, nan = 0, top = 0;
      for (let t = 0; t < 10; t += dt) { dbrTick(dt); for (const d of DBR) { if (![d.x, d.y, d.z, d.vx, d.vy, d.vz].every(isFinite)) nan++; if (d.y < d.fl + debrisHalfHeight(d) - .01) below++; top = max(top, d.y); } }
      const awake = DBR.filter(d => !d.sleep).length, r = { below, nan, awake, top: +top.toFixed(1) }; if (below || nan || awake || top > 8 || DBR.length !== 40) { good = false; res[kind + ' dt=' + dt.toFixed(3)] = r; } }
    ok('обломки: лежат на полу и засыпают', good, good ? '12 сочетаний материал × шаг' : res);
    DBR.length = 0; debris(P.x, 1, P.z, DBR_MAX + 200); ok('обломки: есть предел', DBR.length <= DBR_MAX, { число: DBR.length, предел: DBR_MAX });
    dbrTick(20); dbrTick(.01); ok('обломки: исчезают', DBR.length === 0, { осталось: DBR.length }); DBR.length = 0; }
  // 5. пружины поз сходятся и на рваных кадрах
  { const bad = []; for (const w of [4, 9, 16, 25]) for (const dt of [1 / 144, 1 / 60, .05, .2]) { const s = { a: 0 }; let peak = 0; for (let t = 0; t < 4; t += dt) { spr(s, 'a', 1, w, dt); peak = max(peak, abs(s.a)); } if (!(abs(s.a - 1) < .02) || peak > 2) bad.push({ w, dt, end: s.a, peak }); }
    ok('пружины поз: сходятся', !bad.length, bad.length ? bad.slice(0, 5) : '16 сочетаний жёсткость × шаг'); }
  // 6. двери: крыльцо и место появления свободны, крыльцо достижимо по навигационной сетке
  { const bad = [], F = field(-28, -10);
    for (const k in XD) { const d = XD[k], r = ROOMS[d.room], [x, z] = d.in, ox = d.x + d.n[0] * 1.4, oz = d.z + d.n[1] * 1.4;
      if (!free(x, z)) bad.push(k + ': появление внутри стены ' + [x, z]);
      if (r && (x < r.x0 || x > r.x1 || z < r.z0 || z > r.z1)) bad.push(k + ': появление вне комнаты ' + [x, z]);
      if (!free(ox, oz)) bad.push(k + ': выход упирается в стену ' + [ox.toFixed(1), oz.toFixed(1)]);
      let near = false; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (F[cellJ(oz + j) * GW + cellI(ox + i)] >= 0) near = true; if (!near) bad.push(k + ': от площади не дойти'); }
    ok('двери: вход, выход, путь', !bad.length, bad.length ? bad : { дверей: Object.keys(XD).length }); }
  // 7. из комнаты с дверью нельзя выйти сквозь стену: заливка от места появления
  { const bad = [], g = .2, M = 12, sizes = {};   // запас M: за дверью бывает туннель (пещера)
    for (const k in XD) { const d = XD[k], r = ROOMS[d.room]; if (!r || sizes[d.room] != null) continue; const seen = new Set(), q = [[0, 0]]; seen.add('0,0'); let leak = null;
      while (q.length && !leak && seen.size < 60000) { const [i, j] = q.pop(); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const I = i + a, J = j + b, key = I + ',' + J; if (seen.has(key)) continue; const x = d.in[0] + I * g, z = d.in[1] + J * g; if (!free(x, z)) continue; seen.add(key);
          if (x < r.x0 - M || x > r.x1 + M || z < r.z0 - M || z > r.z1 + M) { leak = [+x.toFixed(1), +z.toFixed(1)]; break; } q.push([I, J]); } }
      sizes[d.room] = Math.round(seen.size * g * g); if (leak) bad.push(d.room + ': выход за стены в точке ' + leak); }
    ok('комнаты: стены замкнуты', !bad.length, bad.length ? bad : { площадь_м2: sizes }); }
  return out;
}

// ---- проверки конкретного этапа
function stageCheck() {
  const out = [], ok = (id, pass, info) => out.push({ id, pass: !!pass, info }), fin = o => [o.x, o.z].every(isFinite);
  ok('герой не застрял в стене', !hitAt(P.x, P.z, .3), { xz: [+P.x.toFixed(2), +P.z.toFixed(2)], комната: S.inside, режим: S.mode });
  let best = 0; for (let a = 0; a < 16; a++) { const q = { x: P.x, z: P.z }; for (let i = 0; i < 12; i++) moveC(q, Math.sin(a * PI / 8) * .1, Math.cos(a * PI / 8) * .1); best = max(best, hypot(q.x - P.x, q.z - P.z)); }
  ok('герою есть куда шагнуть', best > .8, { м: +best.toFixed(2) });
  const stuck = EN.filter(e => e.active && hitAt(e.x, e.z, .2)).map(e => [e.kind, +e.x.toFixed(1), +e.z.toFixed(1)]); ok('активные враги не в стенах', !stuck.length, stuck.length ? stuck : { активных: EN.filter(e => e.active).length });
  // 20 с игры с беспорядочным вводом: ни NaN, ни прохода сквозь стены, ни скачков
  const mode0 = S.mode, keys = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ShiftLeft', 'ArrowLeft', 'ArrowRight']; let nan = 0, inWall = 0, jump = 0, played = 0, last_ = null; DEV.god = true;
  for (let i = 0; i < 600; i++) { if (i % 20 === 0) keys.forEach(k => K[k] = Math.random() < (k === 'KeyW' ? .7 : .25)); const x = P.x, z = P.z, room = S.inside, m = S.mode; __step(1, 1000 / 30);
    if (!fin(P) || !CAM.eye.every(isFinite) || EN.some(e => e.active && !fin(e))) nan++;
    if (S.mode === 'play' && m === 'play') { played++; if (room === S.inside) { const d = hypot(P.x - x, P.z - z); if (d > 1.5) { jump++; last_ = [+x.toFixed(1), +z.toFixed(1), +P.x.toFixed(1), +P.z.toFixed(1)]; } if (hitAt(P.x, P.z, .3)) inWall++; } } }
  keys.forEach(k => K[k] = false); DEV.god = false;
  ok('20 с случайного ввода', !nan && !inWall && !jump, { NaN: nan, в_стене: inWall, скачков: jump, пример: last_, кадров_под_управлением: played + '/600', режим: mode0 + '→' + S.mode });
  return out;
}

(async () => {
  const t0 = Date.now(), b = await H.launch(); let res;
  try { res = await H.pool(stages, async (st, i) => { let g; try { g = await H.openStage(b, st, { draw: false, seed }); const checks = i === 0 ? await g.page.evaluate(engine) : []; checks.push(...await g.page.evaluate(stageCheck));
      checks.push({ id: 'нет исключений JS', pass: !g.errors.length, info: [...new Set(g.errors)].slice(0, 5) }); return { stage: st, checks }; }
    catch (e) { return { stage: st, checks: [{ id: 'этап запускается', pass: false, info: e.message.slice(0, 400) }] }; } finally { if (g) await g.close(); } }); }
  finally { await b.close(); }
  let bad = 0; for (const r of res) { console.log('\n== ' + r.stage); for (const c of r.checks) { if (!c.pass) bad++; console.log((c.pass ? '  ok    ' : '  ПРОВАЛ ') + c.id + (c.info && (!Array.isArray(c.info) || c.info.length) ? '  ' + JSON.stringify(c.info) : '')); } }
  if (H.arg('json')) fs.writeFileSync(H.arg('json'), JSON.stringify(res, null, 1));
  console.log(`\nПровалов: ${bad}. Время: ${((Date.now() - t0) / 1000).toFixed(0)} с. seed=${seed}`); process.exit(bad ? 1 : 0);
})();
