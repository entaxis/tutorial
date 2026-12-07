// The bar on top of every page (tutorial-pages, TopBar): the search, answered from the index the
// production wrote (search-index.js, loaded on first use: a page from the file system can load a
// script, not fetch), and the menu that holds the parts and the chapters on a narrow screen. The
// words it shows come from the search's `data-labels`.
(() => {
  'use strict';
  const me = document.currentScript && document.currentScript.src;
  const base = me ? me.slice(0, me.lastIndexOf('/') + 1) : '';
  const bar = document.querySelector('header.top');
  if (!bar) return;
  const outside = (el, ...boxes) => !el || !boxes.some((b) => b && b.contains(el));

  // the menu: the button opens it and focus goes to its first link; Escape, the button again, or a
  // click or focus outside it close it; Escape brings focus back to the button
  const button = bar.querySelector('.menu-button');
  const menu = button && document.getElementById(button.getAttribute('aria-controls'));
  if (button && menu) {
    const isOpen = () => button.getAttribute('aria-expanded') === 'true';
    const show = (open, back) => {
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
      menu.hidden = !open;
      if (open) {
        const first = menu.querySelector('a[href]');
        if (first) first.focus();
      } else if (back) button.focus();
    };
    button.addEventListener('click', () => show(!isOpen(), false));
    bar.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && isOpen() && !outside(e.target, menu, button)) {
        e.preventDefault();
        show(false, true);
      }
    });
    bar.addEventListener('focusout', (e) => {
      if (isOpen() && e.relatedTarget && outside(e.relatedTarget, menu, button)) show(false, false);
    });
    document.addEventListener('pointerdown', (e) => {
      if (isOpen() && outside(e.target, menu, button)) show(false, false);
    });
    const wide = window.matchMedia('(min-width: 64rem)');
    const onWide = () => { if (wide.matches && isOpen()) show(false, false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide);
  }

  // the search: every section of every page, found by the words of its heading, its text and its
  // page; the best first, at most `most`
  const box = bar.querySelector('.search');
  const field = box && box.querySelector('input[type="search"]');
  const panel = field && document.getElementById(field.getAttribute('aria-controls'));
  if (!field || !panel) return;
  const status = box.querySelector('[role="status"]');
  let words = {};
  try { words = JSON.parse(box.dataset.labels || '{}'); } catch (err) { words = {}; }
  const most = 10;
  field.setAttribute('autocomplete', 'off');
  field.setAttribute('spellcheck', 'false');

  let sections = null;
  let loading = null;
  const load = () => loading || (loading = new Promise((done) => {
    if (self.TUTORIAL_SEARCH) return done();
    const s = document.createElement('script');
    s.src = base + 'search-index.js';
    s.onload = done;
    s.onerror = done;
    document.head.append(s);
  }).then(() => {
    sections = [];
    for (const [href, page, parts] of self.TUTORIAL_SEARCH || []) {
      for (const [id, heading, text] of parts) {
        sections.push({
          href: id ? href + '#' + id : href,
          page,
          heading,
          top: !id,
          title: heading.toLowerCase(),
          within: page.toLowerCase(),
          text: ' ' + text + ' ',
        });
      }
    }
  }));

  // a section's score for the words asked: each word in its heading, as a word of its text, inside
  // a word of its text, or in its page's title; 0 when one word is in none
  const score = (s, asked) => {
    let n = s.top ? 1 : 0;
    for (const w of asked) {
      if (s.title.includes(w)) n += 8;
      else if (s.text.includes(' ' + w + ' ')) n += 4;
      else if (s.text.includes(w)) n += 2;
      else if (s.within.includes(w)) n += 1;
      else return 0;
    }
    return n;
  };

  let sayLater = 0;
  const say = (t) => {
    clearTimeout(sayLater);
    sayLater = setTimeout(() => { if (status) status.textContent = t; }, 400);
  };
  const close = () => { panel.hidden = true; };
  const links = () => [...panel.querySelectorAll('a[href]')];
  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };

  const show = (q) => {
    const asked = q.toLowerCase().split(/[^\p{L}\p{N}_./'’-]+/u).filter((w) => w.length > 1);
    panel.replaceChildren();
    if (!asked.length) {
      close();
      say('');
      return;
    }
    const found = sections.map((s, i) => ({ s, i, n: score(s, asked) })).filter((f) => f.n > 0)
      .sort((a, b) => b.n - a.n || a.i - b.i);
    let said = found.length === 0 ? words.none
      : found.length + ' ' + (found.length === 1 ? words.one : words.many);
    if (found.length > most) said += ', ' + words.first + ' ' + most;
    panel.append(el('p', 'search-count', said));
    if (found.length) {
      const list = el('ol', 'search-list');
      for (const { s } of found.slice(0, most)) {
        const a = el('a');
        a.href = s.href;
        a.append(el('span', 'search-heading', s.heading));
        if (!s.top) a.append(el('span', 'search-page', s.page));
        const li = el('li');
        li.append(a);
        list.append(li);
      }
      panel.append(list);
    }
    panel.hidden = false;
    say(said);
  };

  field.addEventListener('focus', (e) => {
    load();
    if (outside(e.relatedTarget, box) && field.value.trim() && panel.childElementCount) panel.hidden = false;
  });
  field.addEventListener('input', () => {
    const q = field.value;
    load().then(() => { if (field.value === q) show(q); });
  });
  field.addEventListener('keydown', (e) => {
    const l = links();
    if (e.key === 'ArrowDown' && l.length) {
      e.preventDefault();
      panel.hidden = false;
      l[0].focus();
    } else if (e.key === 'Enter' && l.length && !panel.hidden) {
      e.preventDefault();
      l[0].click();
    } else if (e.key === 'Escape' && !panel.hidden) {
      e.preventDefault();
      close();
    }
  });
  panel.addEventListener('keydown', (e) => {
    const l = links();
    const i = l.indexOf(document.activeElement);
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (i < l.length - 1) l[i + 1].focus();
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (i > 0) l[i - 1].focus();
      else field.focus();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      close();
      field.focus();
    }
  });
  panel.addEventListener('click', (e) => { if (e.target.closest('a')) close(); });
  box.addEventListener('focusout', (e) => {
    if (e.relatedTarget && !box.contains(e.relatedTarget)) close();
  });
  document.addEventListener('pointerdown', (e) => { if (!box.contains(e.target)) close(); });
})();
