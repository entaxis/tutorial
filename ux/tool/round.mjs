// UI round measure for the tutorial site (ux/README.md).
// usage: node round.mjs <site dir> <round dir> [<baseline.json> | --gates]
// With a baseline it exits 1 when a key is worse than its value beyond its tolerance, better than
// its value (take it into the baseline in the same change), or missing. The keys of the baseline's
// scenario screen-user are read from <round dir>/screen-user.json. With --gates it exits 1
// only when a hard gate fails (gate_fails above 0), and names each failure: what CI holds, where
// fonts differ from the machine the baseline was measured on.
import { chromium } from 'playwright';
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from 'node:fs';
import { join, resolve, dirname, basename, relative } from 'node:path';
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
  // Code blocks whose text runs past their box (they scroll sideways): UXF-048.
  const codeCut = [...document.querySelectorAll('.code pre')].filter((p) => p.getBoundingClientRect().width > 0 && p.scrollWidth > p.clientWidth + 1).length;
  // Controls and code panels whose edge stands under 3:1 from what is behind them (WCAG 1.4.11):
  // the larger of the contrast of its border and of its own ground against the ground behind it.
  const rgba = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; };
  const over = (top, under) => ({ r: top.r * top.a + under.r * (1 - top.a), g: top.g * top.a + under.g * (1 - top.a), b: top.b * top.a + under.b * (1 - top.a), a: 1 });
  const ground = (el) => {
    const chain = [];
    for (let p = el; p; p = p.parentElement) { const c = rgba(getComputedStyle(p).backgroundColor); if (c && c.a > 0) chain.push(c); if (c && c.a >= 1) break; }
    let g = { r: 255, g: 255, b: 255, a: 1 };
    for (const c of chain.reverse()) g = over(c, g);
    return g;
  };
  const lum = (c) => { const f = (x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // The box drawn for a control is the control's own, or for a summary its details (R-05, T19); a
  // control that draws no box (no border, no ground of its own) reads as text and has no edge.
  const weak = [];
  for (const el of document.querySelectorAll('button, input[type="search"], input[type="text"], summary, .code')) {
    const box = el.localName === 'summary' && el.parentElement && el.parentElement.localName === 'details' ? el.parentElement : el;
    const r = box.getBoundingClientRect();
    if (r.width === 0 || r.height === 0 || getComputedStyle(el).visibility === 'hidden') continue;
    const st = getComputedStyle(box);
    const bc = rgba(st.borderTopColor);
    const bordered = parseFloat(st.borderTopWidth) > 0 && st.borderTopStyle !== 'none' && bc && bc.a > 0;
    const ownColour = rgba(st.backgroundColor);
    if (!bordered && !(ownColour && ownColour.a > 0)) continue;
    const behind = ground(box.parentElement || box);
    const own = ground(box);
    const edge = Math.max(bordered ? ratio(over(bc, own), behind) : 1, ratio(own, behind));
    if (edge < 3) weak.push(name(box) + ' ' + Math.round(edge * 100) / 100 + ':1');
  }
  // Chapters of the side column out of its view at the top of the page: a chapter link (not a
  // section) whose bottom is past the column's visible bottom less its 36 px fade (UXF-056).
  let sideCut = 0;
  const side = document.querySelector('aside.side');
  if (side && side.getBoundingClientRect().width > 0) {
    const sb = Math.min(side.getBoundingClientRect().bottom, vh) - 36;
    for (const a of side.querySelectorAll('.contents a')) {
      if (a.closest('.contents-sections')) continue;
      if (a.getBoundingClientRect().bottom > sb) sideCut++;
    }
  }
  // Controls a finger presses under 44 px tall (UXF-032): buttons, fields, summaries, the pager's
  // links and the start page's cards that are drawn; a link inside a line of text is left out
  // (WCAG 2.5.8 excepts it).
  const smallTargets = [];
  for (const el of document.querySelectorAll('button, input[type="search"], input[type="text"], summary, .pager a, a.card')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0 || getComputedStyle(el).visibility === 'hidden') continue;
    if (r.height < 43.5) smallTargets.push(name(el) + ' ' + Math.round(r.height) + 'px');
  }
  // Tables whose columns run past their box (they scroll sideways): UXF-018.
  const tableCut = [...document.querySelectorAll('.table-wrap')].filter((t) => t.getBoundingClientRect().width > 0 && t.scrollWidth > t.clientWidth + 1).length;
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
    code_cut: codeCut,
    weak_edges: weak.length,
    weak_edge_list: weak.slice(0, 6),
    side_cut: sideCut,
    small_targets: smallTargets.length,
    small_target_list: smallTargets.slice(0, 6),
    table_cut: tableCut,
  };
};

// Halfway down a chapter, whether typing into the search of the bar moves the page (UXF-052): a
// click in the field, two characters typed, the page's scroll compared; then the field is emptied
// and left.
const typingScroll = async (page) => {
  const has = await page.evaluate(() => !!document.querySelector('main.main') && !!document.querySelector('#site-search'));
  if (!has) return null;
  await page.evaluate(() => window.scrollTo(0, (document.documentElement.scrollHeight - window.innerHeight) / 2));
  await page.waitForTimeout(200);
  const y0 = await page.evaluate(() => window.scrollY);
  // a click at the field's place, as a reader's: page.click() first scrolls the sticky field into
  // view, which moves the page by itself (R-05)
  const at = await page.evaluate(() => { const r = document.querySelector('#site-search').getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
  await page.mouse.click(at.x, at.y);
  await page.keyboard.type('ab');
  await page.waitForTimeout(300);
  const y1 = await page.evaluate(() => window.scrollY);
  await page.keyboard.press('Control+A');
  await page.keyboard.press('Backspace');
  await page.keyboard.press('Escape');
  await page.evaluate(() => { document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); });
  await page.waitForTimeout(100);
  return Math.abs(y1 - y0) > 2;
};

// Below 64rem, whether the menu stays open over the page after a reader follows the link to a
// section of the chapter in it (R-06, F1 of the report reviewer): the Menu button and the first
// section link clicked at their places, as a reader's clicks.
const menuStaysOpen = async (page) => {
  const at = await page.evaluate(() => {
    const b = document.querySelector('.menu-button');
    if (!b || !document.querySelector('#site-menu .contents-sections a') || b.getBoundingClientRect().width === 0) return null;
    const r = b.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
  });
  if (!at) return null;
  await page.mouse.click(at.x, at.y);
  await page.waitForTimeout(200);
  const link = await page.evaluate(() => {
    const a = document.querySelector('#site-menu .contents-sections a');
    a.scrollIntoView({ block: 'center' });
    const r = a.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
  });
  await page.mouse.click(link.x, link.y);
  await page.waitForTimeout(300);
  const open = await page.evaluate(() => document.querySelector('.menu-button').getAttribute('aria-expanded') === 'true');
  if (open) await page.keyboard.press('Escape');
  await page.evaluate(() => {
    const b = document.querySelector('.menu-button');
    if (b.getAttribute('aria-expanded') === 'true') b.click();
    if (document.activeElement) document.activeElement.blur();
    history.replaceState(history.state, '', location.pathname);
    window.scrollTo(0, 0);
  });
  return open;
};

// Halfway down a chapter, whether a link to a section of the page (in "On this page", its
// disclosure or the list of chapters) says which section is in view: aria-current (UXF-026, UXF-047).
const sectionMarked = async (page) => {
  const has = await page.evaluate(() => document.querySelectorAll('.prose h2[id]').length > 0 && !!document.querySelector('main.main'));
  if (!has) return null;
  await page.evaluate(() => window.scrollTo(0, (document.documentElement.scrollHeight - window.innerHeight) / 2));
  await page.waitForTimeout(300);
  const marked = await page.evaluate(() => [...document.querySelectorAll('a[aria-current][href^="#"]')].length > 0);
  await page.evaluate(() => window.scrollTo(0, 0));
  return marked;
};

// Tab from the top through the first stops of a page, each element once (the walk ends where it
// comes round again); a stop is unseen when no ring is drawn for it: it or a box around it at
// opacity under 0.1, hidden, or neither an outline nor a box shadow (T10 of R-03, UXF-045); it
// has the browser's ring when its outline style is `auto`, a ring the site does not draw (R-05).
// Counted by stop (T17 of R-05).
const focusWalk = async (page, stops) => {
  const unseen = [];
  const browserRing = [];
  for (let i = 0; i < stops; i++) {
    await page.keyboard.press('Tab');
    const r = await page.evaluate(() => {
      const a = document.activeElement;
      if (!a || a === document.body) return null;
      if (a.dataset.uxWalked) return { again: true };
      a.dataset.uxWalked = '1';
      let op = 1;
      for (let p = a; p; p = p.parentElement) op *= parseFloat(getComputedStyle(p).opacity);
      const st = getComputedStyle(a);
      const ring = (st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) > 0) || st.boxShadow !== 'none';
      const name = a.tagName.toLowerCase() + (a.className ? '.' + String(a.className).trim().split(/\s+/).join('.') : '') + (a.getAttribute('href') ? '[' + a.getAttribute('href') + ']' : '');
      return { name, seen: op >= 0.1 && st.visibility !== 'hidden' && ring, auto: st.outlineStyle === 'auto' && st.boxShadow === 'none' };
    });
    if (r && r.again) break;
    if (r && !r.seen) unseen.push(r.name);
    else if (r && r.auto) browserRing.push(r.name);
  }
  await page.evaluate(() => {
    for (const e of document.querySelectorAll('[data-ux-walked]')) delete e.dataset.uxWalked;
    if (document.activeElement) document.activeElement.blur();
    window.scrollTo(0, 0);
  });
  return { unseen, browserRing };
};

// A scrollable canvas passes the page overflow check even if it hides half the graph.
// Check both clip boundaries. A translated node can also leave the SVG itself.
const clippedGraphs = () => [...document.querySelectorAll('figure[data-graph]')].flatMap((figure) => {
  const box = figure.querySelector('.sg-canvas');
  const svg = box.querySelector('svg');
  const a = box.getBoundingClientRect();
  const b = svg.getBoundingClientRect();
  const marks = [...svg.querySelectorAll('.sg-node, text')];
  const clipped = marks.some((mark) => {
    const r = mark.getBoundingClientRect();
    return !r.width || !r.height || r.left < Math.max(a.left, b.left) - 0.1
      || r.right > Math.min(a.right, b.right) + 0.1 || r.top < Math.max(a.top, b.top) - 0.1
      || r.bottom > Math.min(a.bottom, b.bottom) + 0.1
      || (mark.localName === 'text' && parseFloat(getComputedStyle(mark).fontSize) * mark.getScreenCTM().d < 14);
  });
  return !marks.length || clipped || box.scrollWidth > box.clientWidth + 1
    ? [figure.dataset.graph + ' at ' + innerWidth + 'px'] : [];
});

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
      m.section_marked = await sectionMarked(page);
      const walk = vp.name === '1280x800' ? await focusWalk(page, 80) : { unseen: [], browserRing: [] };
      m.focus_unseen = walk.unseen;
      m.focus_browser_ring = walk.browserRing;
      m.typing_scrolls = vp.gating ? await typingScroll(page) : null;
      m.menu_stays_open = vp.name === '390x844' ? await menuStaysOpen(page) : null;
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
      m.graph_failures = await page.evaluate(clippedGraphs);
      if (phone && await page.locator('figure[data-graph]').count()) {
        // A 320 px window can reserve up to 16 px for its vertical scrollbar.
        for (const width of [304, 308, 320, 375]) {
          await page.setViewportSize({ width, height: vp.height });
          m.graph_failures.push(...await page.evaluate(clippedGraphs));
        }
        await page.setViewportSize({ width: vp.width, height: vp.height });
      }
      results.push({ page: id, viewport: vp.name, gating: vp.gating, theme, shot, ...m, axe });
    }
    await context.close();
  }
}
await browser.close();

const gateFails = results.filter((r) => r.gating && (r.hscroll || r.graph_failures.length || r.past_count > 0 || r.header_visible === false || (r.axe && r.axe.serious_or_critical > 0)));
const git = (args) => { try { return execSync('git -C ' + JSON.stringify(dirname(site)) + ' ' + args, { encoding: 'utf8' }).trim(); } catch { return null; } };
const summary = {
  build: {
    commit: git('rev-parse HEAD'),
    dirty_files: (git('status --porcelain') || '').split('\n').filter((l) => l && !l.slice(3).startsWith('ux/rounds/')).length,
    site: relative(dirname(round.replace(/\/ux\/rounds\/.*/, '/ux')), site) || '.',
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
  longest_page_px: Math.max(...results.filter((r) => r.viewport === '1280x800').map((r) => r.page_height)),
  code_cut_390: results.filter((r) => r.viewport === '390x844' && r.theme === 'light').reduce((a, r) => a + r.code_cut, 0),
  weak_edges: results.filter((r) => r.gating).reduce((a, r) => a + r.weak_edges, 0),
  focus_browser_ring: results.reduce((a, r) => a + r.focus_browser_ring.length, 0),
  pages_390_px: results.filter((r) => r.viewport === '390x844' && r.theme === 'light').reduce((a, r) => a + r.page_height, 0),
  focus_unseen: results.reduce((a, r) => a + r.focus_unseen.length, 0),
  section_unmarked: results.filter((r) => r.section_marked === false).length,
  typing_scroll: results.filter((r) => r.typing_scrolls === true).length,
  side_cut_1024: results.filter((r) => r.viewport === '1024x768' && r.theme === 'light').reduce((a, r) => a + r.side_cut, 0),
  small_targets_390: results.filter((r) => r.viewport === '390x844' && r.theme === 'light').reduce((a, r) => a + r.small_targets, 0),
  table_cut_390: results.filter((r) => r.viewport === '390x844' && r.theme === 'light').reduce((a, r) => a + r.table_cut, 0),
  menu_stays_open: results.filter((r) => r.menu_stays_open === true).length,
};
writeFileSync(join(round, 'round.json'), JSON.stringify({ summary, results }, null, 1) + '\n');

// The baseline's verdict (T7 of R-03): every key worse than its value beyond its tolerance, better
// than it (take it in), or missing. The keys of scenario screen-user are the summary of the
// screen-only user's result, <round dir>/screen-user.json (screen-user.mjs run before this).
const problems = [];
if (baselineArg && baselineArg !== '--gates') {
  const baseline = JSON.parse(readFileSync(resolve(baselineArg), 'utf8'));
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
}

const row = (r) => `| ${r.page} | ${r.viewport}${r.gating ? ' (gate)' : ''} | ${r.theme} | ${r.hscroll ? 'yes' : 'no'} | ${r.past_count} | ${r.header_visible} | ${r.min_font_px} | ${r.small_text_count} | ${r.axe ? r.axe.serious_or_critical : '–'} | ${r.cls} |`;
const orNone = (l) => (l.length ? l : ['none']);
const shown = (k, v) => k === 'build' ? `site measured: ${v.site}, commit ${v.commit}, uncommitted files ${v.dirty_files}, style.css sha256 ${v.style_sha256}` : v;
const lines = [
  `# ${basename(dirname(round))} ${basename(round)} measure: the tutorial site`,
  '',
  `${summary.pages} pages x ${viewports.length} viewports x ${themes.length} themes = ${summary.runs} runs. Gating viewports 1280x800 and 390x844.`,
  '',
  '## Baseline',
  '',
  ...(baselineArg && baselineArg !== '--gates' ? [`Compared with ${baselineArg}: ${problems.length ? problems.length + ' key(s) off' : 'every key holds'}.`, '', ...problems.map((x) => `- ${x}`)] : ['not compared']),
  '',
  '## Summary',
  '',
  ...Object.entries(summary).map(([k, v]) => `- ${k}: ${shown(k, v)}`),
  '',
  '## Gate failures (gating viewports)',
  '',
  ...(gateFails.length ? gateFails.map((r) => `- ${r.page} ${r.viewport} ${r.theme}: hscroll ${r.hscroll}, past ${r.past_count} ${r.past_viewport.join('; ')}, header ${r.header_visible}, clipped graphs ${r.graph_failures.join(', ') || 'none'}, axe ${r.axe ? JSON.stringify(r.axe.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical')) : '–'}`) : ['none']),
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
  '',
  '## Focus stops without a drawn ring (1280x800, the Tab stops up to 80; focus_unseen counts stops)',
  '',
  ...orNone(results.filter((r) => r.focus_unseen.length).map((r) => `- ${r.page} ${r.theme}: ${r.focus_unseen.length}; ${r.focus_unseen.slice(0, 6).join(' | ')}`)),
  '',
  '## Focus stops with the ring of the browser, not of the site (1280x800; focus_browser_ring)',
  '',
  ...orNone(results.filter((r) => r.focus_browser_ring.length).map((r) => `- ${r.page} ${r.theme}: ${r.focus_browser_ring.length}; ${r.focus_browser_ring.slice(0, 6).join(' | ')}`)),
  '',
  '## Chapters that mark no section halfway down (section_unmarked)',
  '',
  ...orNone(results.filter((r) => r.section_marked === false).map((r) => `- ${r.page} ${r.viewport} ${r.theme}`)),
  '',
  '## Control and code-panel edges under 3:1 (gating viewports; weak_edges)',
  '',
  ...orNone(results.filter((r) => r.gating && r.weak_edges > 0).map((r) => `- ${r.page} ${r.viewport} ${r.theme}: ${r.weak_edges}; ${r.weak_edge_list.join(' | ')}`)),
  '',
  '## Controls under 44 px tall at 390x844 light (small_targets_390)',
  '',
  ...orNone(results.filter((r) => r.viewport === '390x844' && r.theme === 'light' && r.small_targets > 0).map((r) => `- ${r.page}: ${r.small_targets}; ${r.small_target_list.join(' | ')}`)),
  '',
  '## Tables that scroll sideways at 390x844 light (table_cut_390)',
  '',
  ...orNone(results.filter((r) => r.viewport === '390x844' && r.theme === 'light' && r.table_cut > 0).map((r) => `- ${r.page}: ${r.table_cut}`)),
  '',
  '## Code blocks that scroll sideways at 390x844 light (code_cut_390)',
  '',
  ...orNone(results.filter((r) => r.viewport === '390x844' && r.theme === 'light' && r.code_cut > 0).map((r) => `- ${r.page}: ${r.code_cut}`)),
  '',
  '## Page height at 1280x800 (longest_page_px is the largest)',
  '',
  ...results.filter((r) => r.viewport === '1280x800' && r.theme === 'light').map((r) => `- ${r.page}: ${r.page_height}`),
  '',
  '## Page height at 390x844 light (pages_390_px is the sum)',
  '',
  ...results.filter((r) => r.viewport === '390x844' && r.theme === 'light').map((r) => `- ${r.page}: ${r.page_height}`),
];
writeFileSync(join(round, 'report.md'), lines.join('\n') + '\n');
console.log(JSON.stringify(summary));

if (baselineArg === '--gates') {
  for (const r of gateFails) console.error(`gate: ${r.page} ${r.viewport} ${r.theme}: hscroll ${r.hscroll}, past ${r.past_count} ${r.past_viewport.join('; ')}, header ${r.header_visible}, clipped graphs ${r.graph_failures.join(', ') || 'none'}, axe ${r.axe ? r.axe.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical').map((v) => v.id).join(' ') : '–'}`);
  if (gateFails.length) process.exit(1);
} else if (baselineArg) {
  for (const x of problems) console.error(x);
  if (problems.length) process.exit(1);
}
