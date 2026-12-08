// UI round measure for the tutorial site (ux/README.md).
// usage: node round.mjs <site dir> <round dir> [<baseline.json> | --gates]
// With a baseline it exits 1 when a key is worse than its value beyond its tolerance, better than
// its value (take it into the baseline in the same change), or missing. The keys of the baseline's
// scenario screen-user are read from <round dir>/screen-user.json. With --gates it exits 1
// only when a hard gate fails (gate_fails above 0), and names each failure: what CI holds, where
// fonts differ from the machine the baseline was measured on.
import { chromium } from 'playwright';
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from 'node:fs';
import { join, resolve, dirname, basename } from 'node:path';
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { createHash } from 'node:crypto';

const [, , siteArg, roundArg, baselineArg] = process.argv;
if (!siteArg || !roundArg) {
  console.error('usage: node round.mjs <site dir> <round dir> [<baseline.json> | --gates]');
  process.exit(2);
}
const site = resolve(siteArg);
const round = resolve(roundArg);
const shots = join(round, 'shots');
mkdirSync(join(shots, 'full'), { recursive: true });
const axeSource = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');

const pages = readdirSync(site).filter((f) => f.endsWith('.html')).sort();
const viewports = [
  { name: '1280x800', width: 1280, height: 800, gating: true },
  { name: '390x844', width: 390, height: 844, gating: true },
  { name: '1440x900', width: 1440, height: 900, gating: false },
  { name: '1024x768', width: 1024, height: 768, gating: false },
  { name: '768x1024', width: 768, height: 1024, gating: false },
];
const themes = ['light', 'dark'];
const axeAt = new Set(['1280x800|light', '1280x800|dark', '390x844|light', '390x844|dark']);
const fullAt = new Set(['1280x800|light', '1280x800|dark', '390x844|light', '390x844|dark']);

const measureInPage = () => {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const doc = document.documentElement;
  const scrollable = (el) => {
    for (let p = el.parentElement; p; p = p.parentElement) {
      const o = getComputedStyle(p).overflowX;
      if (o === 'auto' || o === 'scroll') return true;
    }
    return false;
  };
  const name = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    ((el.getAttribute('class') || '').trim() ? '.' + el.getAttribute('class').trim().split(/\s+/).join('.') : '');
  const past = [];
  for (const el of document.body.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if (r.right > vw + 1 && !scrollable(el)) past.push(name(el) + ' right=' + Math.round(r.right));
  }
  // Every element that holds text of its own and is drawn, at the size it is drawn: the computed font
  // size, times the element's scale on screen for SVG text (a drawing scaled to its box scales its
  // labels). The site sets no CSS scale on HTML text.
  const small = [];
  let minFont = 1e9;
  const notDrawn = new Set(['script', 'style', 'noscript', 'template', 'title', 'desc', 'metadata']);
  const owners = new Set();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) if (n.parentElement && n.data.trim()) owners.add(n.parentElement);
  for (const el of owners) {
    if (notDrawn.has(el.localName)) continue;
    const t = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join(' ').trim();
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const st = getComputedStyle(el);
    if (st.visibility === 'hidden') continue;
    let scale = 1;
    if (el instanceof SVGGraphicsElement) {
      const m = el.getScreenCTM();
      if (m) scale = Math.hypot(m.a, m.b);
    }
    const fs = Math.round(parseFloat(st.fontSize) * scale * 100) / 100;
    minFont = Math.min(minFont, fs);
    if (fs < 14) small.push(name(el) + ' ' + fs + 'px: ' + t.slice(0, 40));
  }
  const header = document.querySelector('header.top');
  let headerVisible = null;
  if (header) {
    const r = header.getBoundingClientRect();
    const inView = r.top >= 0 && r.bottom <= vh && r.left >= 0 && r.right <= vw + 1;
    const hit = document.elementFromPoint(Math.min(vw - 1, r.left + r.width / 2), Math.max(0, r.top + Math.min(r.height / 2, 10)));
    headerVisible = inView && !!hit && header.contains(hit);
  }
  const before = window.scrollX;
  window.scrollTo(100000, window.scrollY);
  const reach = window.scrollX;
  window.scrollTo(before, window.scrollY);
  return {
    user_scroll_x: reach,
    inner_width: vw,
    hscroll_layout: doc.scrollWidth > vw + 1,
    scroll_width: doc.scrollWidth,
    page_height: doc.scrollHeight,
    past_viewport: past.slice(0, 8),
    past_count: past.length,
    min_font_px: minFont === 1e9 ? null : minFont,
    small_text_count: small.length,
    small_text: small.slice(0, 6),
    header_visible: headerVisible,
  };
};

const browser = await chromium.launch();
const results = [];
for (const vp of viewports) {
  for (const theme of themes) {
    const phone = vp.width < 500;
    const context = await browser.newContext({ viewport: { width: vp.width, height: vp.height }, colorScheme: theme, reducedMotion: 'reduce', isMobile: phone, hasTouch: phone, deviceScaleFactor: phone ? 3 : 1 });
    await context.addInitScript(() => {
      window.__cls = 0;
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
        .observe({ type: 'layout-shift', buffered: true });
    });
    const page = await context.newPage();
    for (const file of pages) {
      const id = file.replace(/\.html$/, '');
      await page.goto('file://' + join(site, file), { waitUntil: 'load' });
      await page.waitForTimeout(400);
      const m = await page.evaluate(measureInPage);
      m.cls = await page.evaluate(() => Math.round(window.__cls * 10000) / 10000);
      m.layout_wider = m.inner_width > vp.width;
      m.hscroll = m.user_scroll_x > 0 || m.layout_wider;
      const shot = `${id}--${vp.name}--${theme}.png`;
      await page.screenshot({ path: join(shots, shot) });
      if (fullAt.has(vp.name + '|' + theme)) await page.screenshot({ path: join(shots, 'full', shot), fullPage: true });
      let axe = null;
      if (axeAt.has(vp.name + '|' + theme)) {
        await page.addScriptTag({ content: axeSource });
        const r = await page.evaluate(async () => (await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })).violations
          .map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, target: v.nodes[0] && v.nodes[0].target.join(' ') })));
        axe = { serious_or_critical: r.filter((v) => v.impact === 'serious' || v.impact === 'critical').length, nodes: r.reduce((a, v) => a + v.nodes, 0), violations: r };
        if (vp.name === '1280x800' && theme === 'light') {
          axe.best_practice = await page.evaluate(async () => (await window.axe.run(document, { runOnly: { type: 'tag', values: ['best-practice'] } })).violations
            .map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, target: v.nodes[0] && v.nodes[0].target.join(' ') })));
        }
      }
      results.push({ page: id, viewport: vp.name, gating: vp.gating, theme, shot, ...m, axe });
    }
    await context.close();
  }
}
await browser.close();

const gateFails = results.filter((r) => r.gating && (r.hscroll || r.past_count > 0 || r.header_visible === false || (r.axe && r.axe.serious_or_critical > 0)));
const git = (args) => { try { return execSync('git -C ' + JSON.stringify(dirname(site)) + ' ' + args, { encoding: 'utf8' }).trim(); } catch { return null; } };
const summary = {
  build: {
    commit: git('rev-parse HEAD'),
    dirty_files: (git('status --porcelain') || '').split('\n').filter(Boolean).length,
    style_sha256: createHash('sha256').update(readFileSync(join(site, 'style.css'))).digest('hex').slice(0, 16),
  },
  pages: pages.length,
  user_scroll_x: results.filter((r) => r.user_scroll_x > 0).length,
  layout_wider: results.filter((r) => r.layout_wider).length,
  axe_nodes: results.reduce((a, r) => a + (r.axe ? r.axe.nodes : 0), 0),
  axe_best_practice: results.filter((r) => r.axe && r.axe.best_practice).reduce((a, r) => a + r.axe.best_practice.length, 0),
  runs: results.length,
  gate_fails: gateFails.length,
  hscroll: results.filter((r) => r.hscroll).length,
  past_viewport: results.filter((r) => r.past_count > 0).length,
  header_not_visible: results.filter((r) => r.header_visible === false).length,
  small_text_runs: results.filter((r) => r.small_text_count > 0).length,
  min_font_px: Math.min(...results.map((r) => r.min_font_px ?? 99)),
  axe_serious_or_critical: results.reduce((a, r) => a + (r.axe ? r.axe.serious_or_critical : 0), 0),
  max_cls: Math.max(...results.map((r) => r.cls)),
};
writeFileSync(join(round, 'round.json'), JSON.stringify({ summary, results }, null, 1) + '\n');

const row = (r) => `| ${r.page} | ${r.viewport}${r.gating ? ' (gate)' : ''} | ${r.theme} | ${r.hscroll ? 'yes' : 'no'} | ${r.past_count} | ${r.header_visible} | ${r.min_font_px} | ${r.small_text_count} | ${r.axe ? r.axe.serious_or_critical : '–'} | ${r.cls} |`;
const orNone = (l) => (l.length ? l : ['none']);
const shown = (k, v) => k === 'build' ? `commit ${v.commit}, uncommitted files ${v.dirty_files}, style.css sha256 ${v.style_sha256}` : v;
const lines = [
  `# ${basename(round)} measure: the tutorial site`,
  '',
  `${summary.pages} pages x ${viewports.length} viewports x ${themes.length} themes = ${summary.runs} runs. Gating viewports 1280x800 and 390x844.`,
  '',
  '## Summary',
  '',
  ...Object.entries(summary).map(([k, v]) => `- ${k}: ${shown(k, v)}`),
  '',
  '## Gate failures (gating viewports)',
  '',
  ...(gateFails.length ? gateFails.map((r) => `- ${r.page} ${r.viewport} ${r.theme}: hscroll ${r.hscroll}, past ${r.past_count} ${r.past_viewport.join('; ')}, header ${r.header_visible}, axe ${r.axe ? JSON.stringify(r.axe.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical')) : '–'}`) : ['none']),
  '',
  '## Every run',
  '',
  '| page | viewport | theme | hscroll | past viewport | header visible | min font px | text < 14px | axe serious+critical | CLS |',
  '|---|---|---|---|---|---|---|---|---|---|',
  ...results.map(row),
  '',
  '## Small text (rendered under 14 px, every run, first 6 of each)',
  '',
  ...orNone(results.filter((r) => r.small_text_count > 0).map((r) => `- ${r.page} ${r.viewport} ${r.theme}: ${r.small_text_count}; ${r.small_text.join(' | ')}`)),
  '',
  '## Axe violations (all impacts)',
  '',
  ...orNone(results.filter((r) => r.axe && r.axe.violations.length).map((r) => `- ${r.page} ${r.viewport} ${r.theme}: ${r.axe.violations.map((v) => `${v.id} (${v.impact}, ${v.nodes}) ${v.target}`).join('; ')}`)),
  '',
  '## Axe best-practice violations (1280x800 light; axe_best_practice counts them)',
  '',
  ...orNone(results.filter((r) => r.axe && r.axe.best_practice).flatMap((r) => r.axe.best_practice.map((v) => `- ${r.page}: ${v.id} (${v.impact}, ${v.nodes} nodes) ${v.target}`))),
];
writeFileSync(join(round, 'report.md'), lines.join('\n') + '\n');
console.log(JSON.stringify(summary));

if (baselineArg === '--gates') {
  for (const r of gateFails) console.error(`gate: ${r.page} ${r.viewport} ${r.theme}: hscroll ${r.hscroll}, past ${r.past_count} ${r.past_viewport.join('; ')}, header ${r.header_visible}, axe ${r.axe ? r.axe.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical').map((v) => v.id).join(' ') : '–'}`);
  if (gateFails.length) process.exit(1);
} else if (baselineArg) {
  const baseline = JSON.parse(readFileSync(resolve(baselineArg), 'utf8'));
  const problems = [];
  // The keys of scenario screen-user are the summary of the screen-only user's result,
  // <round dir>/screen-user.json (screen-user.mjs run before this).
  const screenUserFile = join(round, 'screen-user.json');
  let screenUser = null;
  try { screenUser = JSON.parse(readFileSync(screenUserFile, 'utf8')).summary; } catch { screenUser = null; }
  for (const [scenario, keys] of Object.entries(baseline.scenarios)) {
    const values = scenario === 'screen-user' ? screenUser : summary;
    for (const [key, { value, tolerance }] of Object.entries(keys)) {
      const now = values ? values[key] : undefined;
      if (typeof now !== 'number') problems.push(`${scenario} ${key}: missing` + (values ? '' : ` (no ${screenUserFile}: run screen-user.mjs site ux/scenarios ${screenUserFile} first)`));
      else if (now > value + tolerance) problems.push(`${scenario} ${key}: ${now}, worse than ${value}`);
      else if (now < value - tolerance) problems.push(`${scenario} ${key}: ${now}, better than ${value}; take it into the baseline`);
    }
  }
  for (const p of problems) console.error(p);
  if (problems.length) process.exit(1);
}
