// Общий запускатель игры в headless Chromium для навыков game-physics-testing и webgl-game-audit.
// Страница грузится сразу на нужный этап (#dev=этап), затем игровой цикл останавливается,
// и кадры шагаются вручную: __step(n, ms). Math.random засеян, поэтому прогоны повторяемы.
const path = require('path'), os = require('os'), { pathToFileURL } = require('url');
let pw; try { pw = require('playwright'); } catch (e) { console.error('Нужен Playwright: ' + e.message); process.exit(2); }
// --html=файл — проверить другую сборку (например, до и после правки)
const htmlArg = process.argv.find(x => x.startsWith('--html='));
const INDEX = htmlArg ? path.resolve(htmlArg.slice(7)) : path.resolve(__dirname, '..', 'index.html');

function initScript({ draw, seed }) {
  let s = seed >>> 0;
  Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const raf = window.requestAnimationFrame.bind(window);
  window.__hold = false;
  window.requestAnimationFrame = f => window.__hold ? 0 : raf(t => { if (!window.__hold) f(t); });
  if (!draw) for (const C of [WebGLRenderingContext, WebGL2RenderingContext]) C.prototype.drawArrays = C.prototype.drawElements = C.prototype.drawElementsInstanced = function () {};            // физике картинка не нужна, а кадры идут в разы быстрее
}

async function launch() { return pw.chromium.launch(); }

// draw=false выключает отрисовку; extra — ещё один init-скрипт (инструментирование GL)
async function openStage(browser, stage, { draw = true, seed = 1, w = 640, h = 360, extra, timeout = 90000 } = {}) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h } }), page = await ctx.newPage(), errors = [], glWarn = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { const t = m.text();
    if (/ReadPixels/.test(t)) return;                  // шум SwiftShader, не ошибка игры
    if (/WebGL|GL_|GL Driver/.test(t)) glWarn.push(t); else if (m.type() === 'error') errors.push(t); });
  await page.addInitScript(initScript, { draw, seed });
  if (extra) await page.addInitScript(extra);
  await page.goto(pathToFileURL(INDEX).href + '#dev=' + stage, { timeout });
  await page.waitForFunction(() => window.DBG, null, { timeout });
  if (draw) await page.evaluate(() => { R.scale = .3; });
  // опечатка в имени этапа молча даёт не тот этап, поэтому сверяем со списком игры
  const known = await page.evaluate(() => DEV_ST.flatMap(g => g[1].map(x => x[0])));
  if (!known.includes(stage)) { await ctx.close(); throw new Error('нет этапа «' + stage + '»; есть: ' + known.join(', ')); }
  await page.waitForFunction(() => document.getElementById('dev'), null, { timeout });   // devBuild() — последний шаг загрузки этапа
  await page.evaluate(() => {
    window.__hold = true;
    window.__step = (n = 1, ms = 1000 / 60) => { for (let i = 0; i < n; i++) frame(last + ms); };
  });
  return { page, errors, glWarn, known, close: () => ctx.close() };
}

// параллельно, но не больше числа ядер: программный рендер иначе захлёбывается
async function pool(items, fn, n = Math.max(1, Math.min(4, os.cpus().length - 1))) {
  const out = []; let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, async () => { while (i < items.length) { const k = i++; out[k] = await fn(items[k], k); } }));
  return out;
}
const arg = (name, def) => { const a = process.argv.find(x => x.startsWith('--' + name + '=')); return a ? a.slice(name.length + 3) : process.argv.includes('--' + name) ? true : def; };
const STAGES = ['town','pub','back','cellar','alarm','stalk','doctor','play','upstairs','paul','church','churchin','cave','rlyeh','return','chase','defense','escort','chapelend','act4_chapel','act4_street','act4_church','act4_records','act4_first_change','act4_market','act4_city','act4_escort','act4_revelation','act4_quay','act4_finale','act5_quay','act5_church','act5_walter','act5_flood','act5_lab','act5_boat','act5_bell','act5_road','act5_last','act5_epilogue'];
const pickStages = def => { const s = arg('stage'); return !s || s === true ? def : s === 'all' ? STAGES : s.split(','); };
module.exports = { launch, openStage, pool, arg, pickStages, STAGES, INDEX };
