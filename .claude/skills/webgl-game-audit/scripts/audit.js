#!/usr/bin/env node
// node audit.js [--stage=town,act4_city|all] [--out=папка] [--json=файл]
const H = require('../../../../tools/harness.js'), fs = require('fs'), path = require('path'), os = require('os');
const stages = H.pickStages(['town', 'cellar', 'act4_city']), out = H.arg('out', path.join(os.tmpdir(), 'webgl-audit'));

// ставится до скриптов игры: считает вызовы и живые ресурсы GL
function instrument() {
  const G = (window.WebGL2RenderingContext || WebGLRenderingContext).prototype, C = window.__gl = { draws: 0, verts: 0, uniforms: 0, upload: 0, live: { Buffer: 0, Texture: 0, Framebuffer: 0, Renderbuffer: 0 }, logs: [], stub: false, lostH: false };
  const ael = EventTarget.prototype.addEventListener; EventTarget.prototype.addEventListener = function (t, ...a) { if (t === 'webglcontextlost') C.lostH = true; return ael.call(this, t, ...a); };
  const wrap = (n, f) => { const o = G[n]; G[n] = function (...a) { return f.call(this, o, a); }; };
  wrap('drawArrays', function (o, a) { C.draws++; C.verts += a[2]; if (!C.stub) o.apply(this, a); });
  wrap('drawElements', function (o, a) { C.draws++; C.verts += a[1]; if (!C.stub) o.apply(this, a); });
  wrap('drawElementsInstanced', function (o, a) { C.draws++; C.verts += a[1] * a[4]; if (!C.stub) o.apply(this, a); });
  wrap('bufferData', function (o, a) { C.upload += typeof a[1] === 'number' ? a[1] : a[1] ? a[1].byteLength : 0; o.apply(this, a); });
  for (const n of ['uniform1f', 'uniform1i', 'uniform2fv', 'uniform3fv', 'uniform4fv', 'uniformMatrix4fv']) wrap(n, function (o, a) { C.uniforms++; o.apply(this, a); });
  for (const k in C.live) { wrap('create' + k, function (o, a) { C.live[k]++; return o.apply(this, a); }); wrap('delete' + k, function (o, a) { if (a[0]) C.live[k]--; return o.apply(this, a); }); }
  wrap('linkProgram', function (o, a) { o.apply(this, a); const l = this.getProgramInfoLog(a[0]); if (l && l.trim()) C.logs.push(l.trim()); });
}

function measure() {
  const C = __gl, o = {}, errs = new Set(), chk = () => { let e; while ((e = gl.getError())) errs.add('0x' + e.toString(16)); };
  let items = 0, lights = 0, badMat = 0, empty = 0; const by = new Map(), rnd0 = window.render;
  window.render = function (...a) { items = max(items, R.items.length); lights = max(lights, R.lights.length); for (const it of R.items) { if (![...it.mat].every(isFinite)) badMat++; if (!it.m.n) empty++; by.set(it.m, (by.get(it.m) || 0) + 1); } return rnd0.apply(this, a); };
  const snap = () => ({ draws: C.draws, verts: C.verts, uniforms: C.uniforms, upload: C.upload });
  // бюджет кадра при настоящей отрисовке
  R.scale = .3; __step(1); chk(); by.clear(); const a = snap(), N = 3; __step(N); chk(); const b = snap();
  o.draws = Math.round((b.draws - a.draws) / N); o.ktris = Math.round((b.verts - a.verts) / N / 3000); o.uniforms = Math.round((b.uniforms - a.uniforms) / N); o.uploadKB = Math.round((b.upload - a.upload) / N / 1024);
  o.items = items; o.lights = lights; o.NL = NL; o.badMat = badMat; o.empty = empty;
  const world = [['мир', M_world], ['даль', M_far], ['земля', M_ground], ['море', M_sea], ['трава', M_veg], ['интерьеры', M_int]];
  o.top = [...by].map(([m, c]) => ({ m, k: m.n / 3 * c / N })).sort((x, y) => y.k - x.k).slice(0, 5).map(({ m, k }) => { const w = world.find(x => x[1] === m); let n = w && w[0]; if (!n) for (const q in SEGC) if (SEGC[q] === m) n = q.split('|')[0]; return (n || 'меш ' + m.n / 3 + ' тр.') + ': ' + Math.round(k / 1000) + 'к'; });
  // время JS на кадр без видеокарты: отрисовка заглушена. Медиана устойчива к паузам сборщика мусора
  // Отдельно начало этапа (там собираются меши) и прогретая игра после проверки на утечки
  C.stub = true; const time = () => { const ts = []; for (let i = 0; i < 90; i++) { const t = performance.now(); __step(1); ts.push(performance.now() - t); } ts.sort((x, y) => x - y); return [ts[45], ts[85]].map(x => +x.toFixed(1)); };
  o.jsStart = time();
  // утечка: ленивые кэши (модели превращений) растут рывками и выходят на полку, утечка растёт до самого конца.
  // Идём окнами по 300 кадров, пока два окна подряд не дадут прироста; не дождались за 16 окон — утечка
  const hist = [{ ...C.live }]; let calm = 0; DEV.god = true;
  for (let i = 0; i < 16 && calm < 2; i++) { __step(300, 33); const q = { ...C.live }, z = hist[hist.length - 1]; calm = Object.keys(q).some(k => q[k] > z[k]) ? 0 : calm + 1; hist.push(q); }
  o.live = hist[hist.length - 1]; o.frames = (hist.length - 1) * 300; o.leak = {}; if (calm < 2) for (const k in o.live) if (o.live[k] > hist[0][k]) o.leak[k] = hist.map(h => h[k]);
  o.warm = o.live.Buffer - hist[0].Buffer;
  [o.jsMed, o.js95] = time();
  const r0 = { ...C.live }; for (let i = 1; i < 5; i++) depthFB(64 * i, 36 * i);   // напрямую: где туман выключен, кадр сам буфер не трогает
  o.resizeLeak = {}; for (const k of ['Texture', 'Framebuffer', 'Renderbuffer']) if (C.live[k] > r0[k]) o.resizeLeak[k] = C.live[k] - r0[k];
  C.stub = false; __step(1); chk();
  // не пустой ли кадр: читаем пиксели в той же задаче, пока буфер не сброшен
  const px = new Uint8Array(R.w * R.h * 4); gl.readPixels(0, 0, R.w, R.h, gl.RGBA, gl.UNSIGNED_BYTE, px); let s = 0, s2 = 0, n = 0; for (let i = 0; i < px.length; i += 16) { const v = (px[i] + px[i + 1] + px[i + 2]) / 3; s += v; s2 += v * v; n++; } o.lum = +(s / n).toFixed(1); o.dev = +Math.sqrt(max(0, s2 / n - (s / n) ** 2)).toFixed(1); chk();
  window.render = rnd0; o.glErrors = [...errs]; o.logs = C.logs; o.fb = DF.ok; o.mode = S.mode; o.room = S.inside; o.attribs = gl.getParameter(gl.MAX_VERTEX_ATTRIBS);
  o.vecs = { вершинный: gl.getParameter(gl.MAX_VERTEX_UNIFORM_VECTORS), фрагментный: gl.getParameter(gl.MAX_FRAGMENT_UNIFORM_VECTORS) }; o.lost = gl.isContextLost(); o.lostH = C.lostH || !!cv.oncontextlost; return o;
}

function judge(o, g) {
  const c = [], add = (lvl, bad, id, info) => c.push({ lvl: bad ? lvl : 'ok', id, info });
  add('ОШИБКА', o.glErrors.length, 'ошибки GL', o.glErrors); add('ОШИБКА', g.errors.length, 'исключения JS', [...new Set(g.errors)].slice(0, 5));
  add('ОШИБКА', o.lost || !o.fb, 'контекст и буфер глубины', { потерян: o.lost, буфер: o.fb }); add('ОШИБКА', o.badMat, 'NaN в матрицах', o.badMat);
  add('ОШИБКА', o.dev < 1.5, 'кадр не пустой', { яркость: o.lum, разброс: o.dev, режим: o.mode, комната: o.room });
  add('ОШИБКА', Object.keys(o.leak).length, 'утечка ресурсов GL', Object.keys(o.leak).length ? o.leak : { кадров: o.frames, ...o.live }); add('ОШИБКА', Object.keys(o.resizeLeak).length, 'утечка при смене размера', o.resizeLeak);
  add('ВНИМАНИЕ', g.glWarn.length || o.logs.length, 'предупреждения драйвера', [...new Set([...g.glWarn, ...o.logs])].slice(0, 5));
  add('ВНИМАНИЕ', o.draws > 1500, 'вызовов отрисовки на кадр (≤1500)', o.draws); add('ВНИМАНИЕ', o.ktris > 3000, 'тыс. треугольников на кадр, все проходы (≤3000)', { всего: o.ktris, тяжёлые: o.top });
  add('ВНИМАНИЕ', o.jsMed > 8, 'мс JS на кадр (≤8)', { медиана: o.jsMed, p95: o.js95 }); add('ВНИМАНИЕ', o.jsStart[0] > 16, 'мс JS на кадр в начале этапа (≤16)', { медиана: o.jsStart[0], p95: o.jsStart[1] }); add('ВНИМАНИЕ', o.uploadKB > 1024, 'КБ загрузки в GPU на кадр (≤1024)', o.uploadKB);
  add('ВНИМАНИЕ', o.empty, 'пустые меши', o.empty); add('ВНИМАНИЕ', !o.lostH, 'обработчик webglcontextlost', o.lostH ? 'есть' : 'нет: после потери контекста экран останется чёрным'); c.push({ lvl: 'инфо', id: 'мешей создано на ходу (кэш, возможны рывки)', info: o.warm });
  c.push({ lvl: 'инфо', id: 'источников света / предел шейдера', info: o.lights + ' / ' + o.NL }); c.push({ lvl: 'инфо', id: 'вызовов uniform на кадр', info: o.uniforms }); return c;
}

(async () => {
  fs.mkdirSync(out, { recursive: true }); const t0 = Date.now(), b = await H.launch(); let res;
  try { res = await H.pool(stages, async st => { let g; try { g = await H.openStage(b, st, { extra: instrument }); const shot = path.join(out, st + '.png');
      // снимок до замеров: они проматывают игру на 20 секунд вперёд. Один кадр в полном разрешении
      await g.page.evaluate(() => { R.scale = 1; __step(1, 16); }); await g.page.screenshot({ path: shot, timeout: 60000 });
      const o = await g.page.evaluate(measure); return { stage: st, shot, raw: o, checks: judge(o, g) }; }
    catch (e) { return { stage: st, checks: [{ lvl: 'ОШИБКА', id: 'этап запускается', info: e.message.slice(0, 400) }] }; } finally { if (g) await g.close(); } }); }
  finally { await b.close(); }
  let bad = 0, warn = 0; for (const r of res) { console.log('\n== ' + r.stage + (r.shot ? '  ' + r.shot : '')); for (const c of r.checks) { if (c.lvl === 'ОШИБКА') bad++; if (c.lvl === 'ВНИМАНИЕ') warn++; console.log('  ' + c.lvl.padEnd(9) + c.id + (c.info != null && !(Array.isArray(c.info) && !c.info.length) && JSON.stringify(c.info) !== '{}' ? '  ' + JSON.stringify(c.info) : '')); } }
  if (H.arg('json')) fs.writeFileSync(H.arg('json'), JSON.stringify(res, null, 1));
  console.log(`\nОшибок: ${bad}, предупреждений: ${warn}. Время: ${((Date.now() - t0) / 1000).toFixed(0)} с. Рендер программный: FPS здесь не измеряется.`); process.exit(bad ? 1 : 0);
})();
