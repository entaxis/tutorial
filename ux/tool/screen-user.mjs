// Screen-only user for the tutorial site (ui-iteration-loop § 7, hard gate 4; ux/README.md).
// usage: node screen-user.mjs <site dir> <scenarios dir> [<result.json>]
// Plays every task of <scenarios dir>/<name>/task.json at 1280x800 and 390x844, light and dark, by
// pointer and by keyboard alone. Deterministic, no model. It uses only what is on screen: a control
// fully inside the viewport and not covered at its centre, found by role and name. A click or a key
// press is one action; a scroll that brings something into view is one look. Exits 1 when a task is
// not completed within its limit of actions.
import { chromium } from 'playwright';
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { join, resolve, dirname } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , siteArg, scenariosArg, resultArg] = process.argv;
if (!siteArg || !scenariosArg) {
  console.error('usage: node screen-user.mjs <site dir> <scenarios dir> [<result.json>]');
  process.exit(2);
}
const site = resolve(siteArg);
const scenarios = resolve(scenariosArg);
const viewports = [
  { name: '1280x800', width: 1280, height: 800 },
  { name: '390x844', width: 390, height: 844 },
];
const themes = ['light', 'dark'];
const modes = ['pointer', 'keyboard'];
const CAP = 200;

const tasks = readdirSync(scenarios, { withFileTypes: true })
  .filter((d) => d.isDirectory() && existsSync(join(scenarios, d.name, 'task.json')))
  .map((d) => d.name).sort()
  .map((name) => {
    const t = JSON.parse(readFileSync(join(scenarios, name, 'task.json'), 'utf8'));
    const legs = t.legs || [{ target: t.target, cues: t.cues || [] }];
    const limit = t.limit || {};
    const problem = typeof limit.pointer !== 'number' || typeof limit.keyboard !== 'number' ? 'no limit {pointer, keyboard}'
      : !t.start || !existsSync(join(site, t.start)) ? `no start page ${t.start}`
      : legs.map((l) => !l.target || !l.target.page ? 'a leg without a target page'
        : !existsSync(join(site, l.target.page)) ? `no target page ${l.target.page}` : '').find(Boolean) || '';
    return { name, about: t.task, start: t.start, limit, legs, problem };
  });
if (!tasks.length) {
  console.error(`no task.json under ${scenarios}`);
  process.exit(2);
}

// Installed in every page: what the user can see, by role and name.
const inPage = () => {
  const norm = (s) => (s || '').replace(/\s+/g, ' ').trim();
  const shown = (el) => {
    if (el.closest('[aria-hidden="true"]')) return false;
    const st = getComputedStyle(el);
    return st.display !== 'none' && st.visibility !== 'hidden';
  };
  const text = (el) => {
    let s = '';
    for (const n of el.childNodes) {
      if (n.nodeType === 3) s += n.textContent;
      else if (n.nodeType === 1 && shown(n)) s += ' ' + text(n) + ' ';
    }
    return s;
  };
  const role = (el) => {
    const r = el.getAttribute('role');
    if (r) return r;
    const tag = el.tagName.toLowerCase();
    if (tag === 'a' && el.hasAttribute('href')) return 'link';
    if (tag === 'button' || tag === 'summary') return 'button';
    if (tag === 'input') {
      const type = (el.getAttribute('type') || 'text').toLowerCase();
      if (type === 'search') return 'searchbox';
      if (['button', 'submit', 'reset'].includes(type)) return 'button';
      return 'textbox';
    }
    if (/^h[1-6]$/.test(tag)) return 'heading';
    return '';
  };
  const name = (el) => {
    if (el.getAttribute('aria-label')) return norm(el.getAttribute('aria-label'));
    const by = el.getAttribute('aria-labelledby');
    if (by) return norm(by.split(/\s+/).map((id) => document.getElementById(id)).filter(Boolean).map(text).join(' '));
    if (el.tagName === 'INPUT') {
      const lab = el.labels && el.labels[0];
      return norm(lab ? text(lab) : el.getAttribute('placeholder') || el.getAttribute('title') || '');
    }
    return norm(text(el));
  };
  // The texts a sighted reader reads off a control: its name and what each element in it shows
  // (a card's title, the pager's "Next").
  const own = (el) => norm([...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' '));
  const labels = (el) => [name(el), own(el), ...[...el.querySelectorAll('*')].filter(shown).map((c) => norm(text(c)))]
    .filter(Boolean).map((s) => s.toLowerCase());
  const matches = (el, cue) => {
    if (cue.role && role(el) !== cue.role) return false;
    if (cue.level && el.tagName.toLowerCase() !== 'h' + cue.level) return false;
    if (cue.name === undefined) return true;
    const m = /^\/(.*)\/([a-z]*)$/.exec(cue.name);
    if (m) return new RegExp(m[1], m[2]).test(name(el));
    return labels(el).includes(cue.name.toLowerCase());
  };
  const vw = () => document.documentElement.clientWidth;
  const vh = () => window.innerHeight;
  const inside = (r) => r.width > 0 && r.height > 0 && r.left >= -1 && r.top >= -1 && r.right <= vw() + 1 && r.bottom <= vh() + 1;
  // Fully inside the viewport (each line of a text), and not covered at its centre.
  const seen = (el, rects) => {
    rects = rects || [el.getBoundingClientRect()];
    if (!rects.length || !rects.every(inside) || !shown(el)) return false;
    const r = rects[0];
    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return !!hit && (hit === el || el.contains(hit));
  };
  const rendered = (el) => shown(el) && el.getClientRects().length > 0 && !el.closest('details:not([open]) > :not(summary)');
  const controls = () => [...document.querySelectorAll('a[href], button, summary, input, [role=button], [role=link], [role=searchbox], [role=textbox]')]
    .filter((el) => !el.disabled && rendered(el));
  const focusable = (el) => el.tabIndex >= 0 && !el.disabled && rendered(el) && !el.closest('[inert]');
  const focusOrder = () => {
    const all = [...document.querySelectorAll('a[href], button, summary, input, select, textarea, [tabindex]')].filter(focusable);
    return [...all.filter((e) => e.tabIndex > 0).sort((a, b) => a.tabIndex - b.tabIndex), ...all.filter((e) => e.tabIndex === 0)];
  };
  const here = () => location.href.split('#')[0];
  const page = () => decodeURIComponent(here().split('/').pop());
  // A control that would change nothing: a link to where the reader is, a disclosure already open,
  // a field that already holds the query, a page the reader has left.
  // On the target page only a control that stays on it counts.
  const progress = (el, cue, left, onTarget) => {
    if (el.tagName === 'SUMMARY') return !(el.parentElement && el.parentElement.open);
    if (el.getAttribute('aria-expanded') === 'true') return false;
    if (cue.type !== undefined) return el.value !== cue.type;
    if (role(el) === 'link' && el.href) {
      const [doc, frag] = el.href.split('#');
      if (doc === here() && (frag === undefined || '#' + frag === location.hash)) return false;
      if (doc !== here() && (onTarget || left.includes(decodeURIComponent(doc.split('/').pop())))) return false;
    }
    return true;
  };
  const targetOf = (t) => {
    if (page() !== t.page) return null;
    if (t.text) {
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = w.nextNode(); n; n = w.nextNode()) {
        const i = n.data.indexOf(t.text);
        if (i < 0 || !rendered(n.parentElement)) continue;
        const range = document.createRange();
        range.setStart(n, i);
        range.setEnd(n, i + t.text.length);
        return { el: n.parentElement, rect: () => range.getBoundingClientRect(), rects: () => [...range.getClientRects()].filter((q) => q.width > 0) };
      }
      return null;
    }
    const el = [...document.querySelectorAll(t.selector || 'h1, h2, h3, h4, h5, h6, a[href], button, summary, input, [role]')]
      .find((e) => rendered(e) && (t.selector || matches(e, t)));
    return el ? { el, rect: () => el.getBoundingClientRect(), rects: () => [el.getBoundingClientRect()] } : null;
  };
  window.__su = {
    page,
    // What the reader sees now: whether the target is in view, the first cue (by the task's order)
    // with a control in view, and the first cue with a control on the page but out of view.
    scan(target, cues, left, keyboard) {
      const t = targetOf(target);
      const out = { page: page(), reached: !!t && seen(t.el, t.rects()), target: !!t, visible: null, out_of_view: null };
      const ctl = controls();
      window.__su.ctl = ctl;
      for (let c = 0; c < cues.length && !out.visible; c++) {
        for (let i = 0; i < ctl.length; i++) {
          const el = ctl[i];
          if (!matches(el, cues[c]) || !progress(el, cues[c], left, !!t)) continue;
          if (keyboard && !focusable(el)) continue;
          const pick = { cue: c, index: i, role: role(el), name: name(el), href: el.href || null, summary: el.tagName === 'SUMMARY' };
          if (seen(el)) { out.visible = pick; break; }
          if (!out.out_of_view) out.out_of_view = pick;
        }
      }
      return out;
    },
    centre(i) {
      const r = window.__su.ctl[i].getBoundingClientRect();
      return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    },
    // One screen of scrolling toward a control (index) or the target, in the box that scrolls it.
    look(i, target) {
      const t = i === null ? targetOf(target) : null;
      const el = i === null ? (t && t.el) : window.__su.ctl[i];
      const r = i === null ? (t ? t.rect() : null) : el.getBoundingClientRect();
      let box = null;
      for (let p = el && el.parentElement; p && p !== document.body; p = p.parentElement) {
        const o = getComputedStyle(p).overflowY;
        if ((o === 'auto' || o === 'scroll') && p.scrollHeight > p.clientHeight + 1) { box = p; break; }
      }
      const scroller = box || document.scrollingElement;
      const view = box ? box.getBoundingClientRect() : { top: 0, height: vh() };
      const before = scroller.scrollTop;
      const delta = r ? r.top - (view.top + view.height * 0.3) : view.height * 0.85;
      const step = Math.max(-view.height * 0.85, Math.min(view.height * 0.85, delta));
      scroller.scrollTop = before + step;
      return Math.abs(scroller.scrollTop - before) >= 1;
    },
    // Where focus is in the focus order, and whether the reader sees it: a box of the focused
    // control (a line of a wrapped link) in the viewport, not covered at the centre of its part in
    // view.
    focus() {
      const el = document.activeElement;
      if (!el || el === document.body) return { at: -1, seen: true };
      const what = `${role(el) || el.tagName.toLowerCase()} "${name(el).slice(0, 40)}"`;
      const visible = [...el.getClientRects()].some((r) => {
        const x0 = Math.max(0, r.left), x1 = Math.min(vw(), r.right), y0 = Math.max(0, r.top), y1 = Math.min(vh(), r.bottom);
        const hit = x1 > x0 && y1 > y0 ? document.elementFromPoint((x0 + x1) / 2, (y0 + y1) / 2) : null;
        return !!hit && (hit === el || el.contains(hit));
      });
      return { at: focusOrder().indexOf(el), seen: visible, what };
    },
    position(i) { return focusOrder().indexOf(window.__su.ctl[i]); },
  };
};

const settle = async (page) => {
  for (let i = 0; ; i++) {
    await page.waitForLoadState('load');
    try {
      await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
      return;
    } catch (e) {
      if (i >= 3) throw e;
    }
  }
};

// After a click or Enter on a control: wait for the page it opens, or the fragment, to settle.
const follow = async (page, pick, before) => {
  if (pick.href && pick.href.split('#')[0] !== before.split('#')[0]) {
    await page.waitForURL((u) => u.href.split('#')[0] === pick.href.split('#')[0], { waitUntil: 'load', timeout: 5000 }).catch(() => {});
  }
  await settle(page);
};

const play = async (browser, task, vp, theme, mode) => {
  const phone = vp.width < 500;
  const context = await browser.newContext({ viewport: { width: vp.width, height: vp.height }, colorScheme: theme, reducedMotion: 'reduce', isMobile: phone, hasTouch: phone, deviceScaleFactor: phone ? 3 : 1 });
  await context.addInitScript(inPage);
  const page = await context.newPage();
  const keyboard = mode === 'keyboard';
  const run = { task: task.name, viewport: vp.name, theme, mode, completed: false, actions: 0, limit: task.limit[mode], looks: 0, hidden_focus: 0, path: [task.start], reason: task.problem, steps: [] };
  if (task.problem) {
    await context.close();
    return run;
  }
  await page.goto(pathToFileURL(join(site, task.start)).href);
  await settle(page);
  // A Tab or Shift+Tab; the reader must see where focus lands.
  const press = async (key) => {
    if (run.actions >= run.limit) throw new Error(`over the limit of ${run.limit} actions`);
    await page.keyboard.press(key);
    run.actions++;
    await settle(page);
    const f = await page.evaluate(() => window.__su.focus());
    run.steps.push(`${key} ${f.what || 'page'}${f.seen ? '' : ' (hidden)'}`);
    if (!f.seen) run.hidden_focus++;
  };
  try {
    for (const leg of task.legs) {
      const left = [];
      let reached = false;
      for (let step = 0; step < CAP && !reached; step++) {
        const s = await page.evaluate(([t, c, l, k]) => window.__su.scan(t, c, l, k), [leg.target, leg.cues, left, keyboard]);
        if (run.path[run.path.length - 1] !== s.page) run.path.push(s.page);
        if (s.reached) { reached = true; break; }
        const before = page.url();
        if (s.visible) {
          const cue = leg.cues[s.visible.cue];
          if (keyboard) {
            for (let n = 0; n < CAP; n++) {
              const f = await page.evaluate(() => window.__su.focus());
              const at = await page.evaluate((i) => window.__su.position(i), s.visible.index);
              if (at < 0) throw new Error(`${s.visible.role} "${s.visible.name}" is not in the focus order`);
              if (f.at === at) break;
              await press(f.at < 0 || f.at < at ? 'Tab' : 'Shift+Tab');
            }
            if (cue.type === undefined) {
              if (run.actions >= run.limit) throw new Error(`over the limit of ${run.limit} actions`);
              await page.keyboard.press('Enter');
              run.actions++;
              run.steps.push(`Enter ${s.visible.role} "${s.visible.name.slice(0, 40)}"`);
            }
          } else {
            if (run.actions >= run.limit) throw new Error(`over the limit of ${run.limit} actions`);
            const c = await page.evaluate((i) => window.__su.centre(i), s.visible.index);
            await page.mouse.click(c.x, c.y);
            run.actions++;
            run.steps.push(`click ${s.visible.role} "${s.visible.name.slice(0, 40)}"`);
          }
          for (const ch of cue.type || '') {
            if (run.actions >= run.limit) throw new Error(`over the limit of ${run.limit} actions`);
            await page.keyboard.type(ch);
            run.actions++;
          }
          if (cue.type) run.steps.push(`type "${cue.type}"`);
          await follow(page, s.visible, before);
          if (page.url().split('#')[0] !== before.split('#')[0]) left.push(decodeURIComponent(before.split('#')[0].split('/').pop()));
          continue;
        }
        if (s.target || (!keyboard && s.out_of_view)) {
          const moved = await page.evaluate(([i, t]) => window.__su.look(i, t), [s.target ? null : s.out_of_view.index, leg.target]);
          if (!moved) throw new Error(s.target ? 'the target cannot be scrolled into view' : `${s.out_of_view.role} "${s.out_of_view.name}" cannot be scrolled into view`);
          run.looks++;
          run.steps.push(s.target ? 'look for the target' : `look for ${s.out_of_view.role} "${s.out_of_view.name.slice(0, 40)}"`);
          await settle(page);
          continue;
        }
        if (keyboard) {
          const f = await page.evaluate(() => window.__su.focus());
          await press('Tab');
          const g = await page.evaluate(() => window.__su.focus());
          if (g.at <= f.at && f.at >= 0) throw new Error('tabbed through the page: no cue');
          continue;
        }
        if (s.page === leg.target.page) throw new Error(`the target is not on ${s.page}`);
        throw new Error(`no cue on ${s.page}: ${leg.cues.map((c) => `${c.role || ''} "${c.name}"`).join(', ')}`);
      }
      if (!reached) throw new Error('no end after ' + CAP + ' steps');
    }
    run.completed = true;
  } catch (e) {
    run.reason = e.message.split('\n')[0];
  }
  if (!run.completed && resultArg) {
    const dir = join(dirname(resolve(resultArg)), 'screen-user');
    mkdirSync(dir, { recursive: true });
    run.shot = `${task.name}--${vp.name}--${theme}--${mode}.png`;
    await page.screenshot({ path: join(dir, run.shot) }).catch(() => {});
  }
  await context.close();
  return run;
};

const browser = await chromium.launch();
const runs = [];
for (const task of tasks) {
  for (const vp of viewports) {
    for (const theme of themes) {
      for (const mode of modes) {
        const r = await play(browser, task, vp, theme, mode);
        runs.push(r);
        console.log(`${r.completed ? 'ok  ' : 'FAIL'} ${task.name} ${vp.name} ${theme} ${mode}: actions ${r.actions} of ${r.limit}, looks ${r.looks}` +
          (r.hidden_focus ? `, hidden focus ${r.hidden_focus}` : '') + `; ${r.path.join(' > ')}` + (r.reason ? `; ${r.reason}` : ''));
      }
    }
  }
}
await browser.close();

const summary = {
  tasks: tasks.length,
  runs: runs.length,
  completed: runs.filter((r) => r.completed).length,
  not_completed: runs.filter((r) => !r.completed).length,
  actions_max: Math.max(...runs.map((r) => r.actions)),
  looks_max: Math.max(...runs.map((r) => r.looks)),
  hidden_focus: runs.reduce((a, r) => a + r.hidden_focus, 0),
};
if (resultArg) writeFileSync(resolve(resultArg), JSON.stringify({ summary, tasks: tasks.map((t) => ({ name: t.name, task: t.about })), runs }, null, 1) + '\n');
console.log(JSON.stringify(summary));
if (summary.not_completed) process.exit(1);
