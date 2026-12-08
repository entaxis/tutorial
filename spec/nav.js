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

  // the menu: the button opens it at the chapter the reader is in, scrolled to the middle of the
  // menu with focus on it (on the start page: the first link); Escape, the button again, or a
  // click or focus outside it close it; Escape brings focus back to the button
  const button = bar.querySelector('.menu-button');
  const menu = button && document.getElementById(button.getAttribute('aria-controls'));
  if (button && menu) {
    const isOpen = () => button.getAttribute('aria-expanded') === 'true';
    const show = (open, back) => {
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
      menu.hidden = !open;
      if (open) {
        const here = menu.querySelector('a[aria-current="page"]');
        const first = here || menu.querySelector('a[href]');
        if (first) first.focus({ preventScroll: true });
        menu.scrollTop = here && here.offsetParent === menu
          ? Math.max(0, here.offsetTop - (menu.clientHeight - here.offsetHeight) / 2)
          : 0;
      } else if (back) button.focus();
    };
    button.addEventListener('click', () => show(!isOpen(), false));
    // a link followed from the menu closes it, a section of this page too: the page moves to the
    // section and the menu no longer covers it (R-06, F1 of the report reviewer)
    menu.addEventListener('click', (e) => {
      if (isOpen() && e.target.closest('a[href]')) show(false, false);
    });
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

  // the section in view (UXF-026, UXF-047): the last heading whose top has passed a fifth of the
  // window, marked aria-current="location" in "On this page" and its disclosure; in the list of
  // chapters, which holds the sections of level two, the one of level two it is in
  const heads = [...document.querySelectorAll('.prose h2[id], .prose h3[id]')];
  const marks = [...document.querySelectorAll('.toc a[href^="#"], .page-toc a[href^="#"], .contents-sections a[href^="#"]')];
  if (heads.length && marks.length) {
    let shown = '';
    const mark = () => {
      const line = window.innerHeight / 5;
      let at = null;
      let two = null;
      for (const h of heads) {
        if (h.getBoundingClientRect().top > line) break;
        at = h;
        if (h.localName === 'h2') two = h;
      }
      const key = (at ? at.id : '') + ' ' + (two ? two.id : '');
      if (key === shown) return;
      shown = key;
      for (const a of marks) {
        const h = a.closest('.contents-sections') ? two : at;
        if (h && a.getAttribute('href') === '#' + h.id) a.setAttribute('aria-current', 'location');
        else a.removeAttribute('aria-current');
      }
    };
    let queued = false;
    window.addEventListener('scroll', () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; mark(); });
    }, { passive: true });
    window.addEventListener('resize', mark);
    mark();
  }

  // the search: every section of every page, found by the words of its heading, its text and its
  // page; the best first, at most `most`. It answers as search_find of the production does
  // (spec/tutorial/search.spec), which holds the examples.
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
      for (const [id, heading, text, subjects = '', defines = [], also = ''] of parts) {
        sections.push({
          href: id ? href + '#' + id : href,
          page,
          heading,
          top: !id,
          name: (heading + ' ' + also).toLowerCase(),
          subjects: ' ' + subjects + ' ',
          text: ' ' + text + ' ' + subjects + ' ',
          within: page.toLowerCase(),
          defines,
        });
      }
    }
  }));

  // a section's score for the words asked: each word in its heading or the words the outline gives
  // it (8), as a code term one of its paragraphs opens with (6), as a word of its text (4), inside a
  // word of its text (2), in its page's title (1); 0 when one word is in none. The section that
  // defines the term asked, by the glossary, goes ahead of every other (32).
  const score = (s, asked) => {
    let n = s.top ? 1 : 0;
    for (const w of asked) {
      if (s.name.includes(w)) n += 8;
      else if (s.subjects.includes(' ' + w + ' ')) n += 6;
      else if (s.text.includes(' ' + w + ' ')) n += 4;
      else if (s.text.includes(w)) n += 2;
      else if (s.within.includes(w)) n += 1;
      else return 0;
    }
    const phrase = asked.join(' ');
    if (s.defines.some((t) => phrase === t || phrase === t + 's')) n += 32;
    return n;
  };

  // the query stays with the page's entry in the history: Back to the page puts it in the field
  // again (the field is autocomplete=off, so the browser does not), and focus shows its hits
  const keep = (q) => {
    try {
      const was = history.state && typeof history.state === 'object' ? history.state : {};
      history.replaceState(Object.assign({}, was, { search: q }), '');
    } catch (err) { /* a history the page may not write: the query is not kept */ }
  };
  const kept = history.state && typeof history.state === 'object' ? history.state.search : '';
  if (typeof kept === 'string' && kept && !field.value) field.value = kept;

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

  // the words asked: the common words the index script carries are left out unless the query holds
  // nothing else, so a question asks its subject (UXF-043)
  const show = (q) => {
    const all = (q.toLowerCase().match(/[a-z0-9_./'’-]+/g) || []).filter((w) => w.length > 1);
    const common = new Set(self.TUTORIAL_SEARCH_COMMON || []);
    const meant = all.filter((w) => !common.has(w));
    const asked = meant.length ? meant : all;
    panel.replaceChildren();
    if (!asked.length) {
      close();
      say('');
      return;
    }
    const strict = sections.map((s, i) => ({ s, i, n: score(s, asked) })).filter((f) => f.n > 0);
    // no section holds every word: the sections that hold the most of them (UXF-059), as
    // search_part_score of the production ranks them
    const some = strict.length || asked.length < 2 ? [] : sections.map((s, i) => {
      const ns = asked.map((w) => score(Object.assign({}, s, { top: false, defines: [] }), [w]));
      return { s, i, n: 100 * ns.filter((x) => x > 0).length + ns.reduce((a, x) => a + x, 0) };
    }).filter((f) => f.n > 0);
    const found = (strict.length ? strict : some).sort((a, b) => b.n - a.n || a.i - b.i);
    let said = found.length === 0 ? words.none
      : some.length ? words.some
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
    const from = e.relatedTarget;
    load().then(() => {
      if (document.activeElement !== field || !outside(from, box) || !field.value.trim()) return;
      if (panel.childElementCount) panel.hidden = false;
      else show(field.value);
    });
  });
  field.addEventListener('input', () => {
    const q = field.value;
    keep(q);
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
