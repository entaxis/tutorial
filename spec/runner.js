// The interpreter of the language as WebAssembly, run in this page (tutorial-runner).
(() => {
  'use strict';
  const me = document.currentScript && document.currentScript.src;
  const base = me ? me.slice(0, me.lastIndexOf('/') + 1) : 'runner/';
  const json = (x) => JSON.stringify(x);
  // a value as JSON with every mapping's keys sorted: two answers are equal when their values are
  const canon = (x) => Array.isArray(x) ? x.map(canon) : x && typeof x === 'object' ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, canon(x[k])])) : x;
  const quiet = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const pause = (ms) => new Promise((ok) => setTimeout(ok, quiet ? 0 : ms));

  // one request in, one answer out: the module's own call interface
  const caller = (X) => {
    const enc = new TextEncoder(), dec = new TextDecoder();
    return (q) => {
      const req = enc.encode(JSON.stringify(q));
      const p = X.alloc(req.length);
      new Uint8Array(X.memory.buffer, p, req.length).set(req);
      const at = X.call(p, req.length);
      const n = new DataView(X.memory.buffer).getUint32(at, true);
      const r = JSON.parse(dec.decode(new Uint8Array(X.memory.buffer, at + 4, n)));
      X.free(p, req.length);
      X.free(at, 4 + n);
      return r;
    };
  };
  const workerMain = () => {
    let call = null;
    self.onmessage = async (e) => {
      const { id, q, bytes, callerSource } = e.data;
      try {
        if (bytes) {
          const m = await WebAssembly.instantiate(bytes, {});
          call = (0, eval)('(' + callerSource + ')')(m.instance.exports);
        }
        postMessage({ id, r: q ? call(q) : { ready: true } });
      } catch (err) {
        postMessage({ id, r: { error: String((err && err.message) || err) } });
      }
    };
  };

  // the engine: loaded once per page, one request at a time
  let engine = null;
  const script = (name) => new Promise((ok, no) => {
    const s = document.createElement('script');
    s.src = base + name;
    s.onload = ok;
    s.onerror = () => no(new Error(name + ' did not load'));
    document.head.append(s);
  });
  const bytesOf = (b64) => {
    const bin = atob(b64);
    const u = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return u;
  };
  const onPage = async (bytes) => {
    const m = await WebAssembly.instantiate(bytes, {});
    const call = caller(m.instance.exports);
    return { where: 'page', ask: (q) => Promise.resolve().then(() => call(q)) };
  };
  const inWorker = (bytes) => new Promise((ok, no) => {
    let w;
    try {
      w = new Worker(URL.createObjectURL(new Blob(['(' + workerMain + ')()'], { type: 'text/javascript' })));
    } catch (e) { no(e); return; }
    let n = 0;
    const waiting = new Map();
    w.onmessage = (e) => { const f = waiting.get(e.data.id); waiting.delete(e.data.id); if (f) f(e.data.r); };
    w.onerror = (e) => { e.preventDefault(); no(new Error('the worker did not start')); };
    const ask = (q, first) => new Promise((done) => {
      const id = ++n;
      waiting.set(id, done);
      w.postMessage(first ? { id, q, bytes: first, callerSource: String(caller) } : { id, q });
    });
    ask(null, bytes).then((r) => r.error ? no(new Error(r.error)) : ok({ where: 'worker', ask: (q) => ask(q) }));
  });
  const start = async () => {
    await script('units.js');
    await script('module.js');
    const bytes = bytesOf(self.ENTAXIS_MODULE);
    let e;
    try { e = await inWorker(bytes.slice()); } catch (_) { e = await onPage(bytes); }
    let chain = Promise.resolve(), world = null;
    return {
      where: e.where,
      bytes: bytes.length,
      ask: (system, q) => {
        const p = chain.then(async () => {
          if (world !== system) {
            const unit = self.ENTAXIS_UNITS[system];
            const l = await e.ask({ op: 'load', system, world: unit.world });
            if (l.error) throw new Error(l.error);
            world = system;
          }
          return e.ask(q);
        });
        chain = p.catch(() => null);
        return p;
      },
    };
  };
  const ready = () => engine || (engine = start());

  // a runner of one browser unit
  const wire = (sec) => {
    const system = sec.dataset.system;
    const L = JSON.parse(sec.dataset.labels || '{}');
    const status = sec.querySelector('.runner-status');
    const log = sec.querySelector('.runner-log');
    const said = (s) => s.error ? L.error + ': ' + s.error
      : s.accepted ? L.accepted + (s.answer == null ? '' : ' ' + json(s.answer))
      : L.refused + ' ' + (s.refused && (s.refused.refused || s.refused.reason) || '');
    const go = async () => {
      if (!engine) status.textContent = L.loading;
      sec.dataset.busy = 'true';
      const e = await ready();
      if (!sec.dataset.where) {
        sec.dataset.where = e.where;
        status.textContent = L.ready + ' · ' + Math.round(e.bytes / 1048576 * 10) / 10 + ' MB · ' + (e.where === 'worker' ? L.in_worker : L.on_page);
      }
      return e;
    };
    const fail = (err) => { status.textContent = L.error + ': ' + (err && err.message || err); sec.dataset.busy = 'false'; };

    // the scenarios: every row confirmed when the live row equals the command line's
    sec.querySelector('.runner-run').onclick = async () => {
      try {
        const e = await go();
        const unit = self.ENTAXIS_UNITS[system];
        const rows = [...sec.querySelectorAll('.runner-row')];
        let same = 0;
        const t0 = performance.now();
        for (const row of rows) {
          row.dataset.state = 'running';
          const name = row.dataset.scenario;
          const r = await e.ask(system, { op: 'placed', system, scenario: name });
          if (r.error) throw new Error(name + ': ' + r.error);
          const want = unit.expected.scenarios.find((s) => s.scenario === name);
          const eq = json(canon(r)) === json(canon(want));
          if (eq) same++;
          await pause(220);
          row.dataset.state = eq ? 'confirmed' : 'differs';
          row.querySelector('.runner-live').textContent = (r.ok ? L.passed : L.failed) + ' · ' + (eq ? L.confirmed : L.differs);
        }
        status.textContent = same + ' / ' + rows.length + ' ' + L.confirmed + ' · ' + Math.round(performance.now() - t0) + ' ms';
        sec.dataset.busy = 'false';
      } catch (err) { fail(err); }
    };

    // a scenario's steps, one after the other, with the state each left
    for (const details of sec.querySelectorAll('.runner-row details')) {
      const row = details.closest('.runner-row');
      const list = details.querySelector('.runner-steps');
      details.ontoggle = async () => {
        if (!details.open || list.childElementCount || list.ariaBusy === 'true') return;
        list.ariaBusy = 'true';
        try {
          const e = await go();
          const r = await e.ask(system, { op: 'steps', system, scenario: row.dataset.scenario });
          if (r.error) throw new Error(r.error);
          let before = r.start || {};
          for (const s of r.steps) {
            const li = document.createElement('li');
            li.className = s.accepted ? 'ok enter' : 'bad enter';
            const what = document.createElement('code');
            what.textContent = s.do + ' ' + json(s.input || {});
            const res = document.createElement('span');
            res.className = 'runner-said';
            res.textContent = said(s);
            li.append(what, res);
            const after = s.systems || {};
            const moved = [];
            for (const [sys, st] of Object.entries(after)) {
              for (const [k, v] of Object.entries(st || {})) {
                if (json((before[sys] || {})[k]) !== json(v)) moved.push((sys || system) + '.' + k + ' = ' + json(v));
              }
            }
            if (moved.length) {
              const m = document.createElement('span');
              m.className = 'runner-moved';
              m.textContent = moved.join(' · ');
              li.append(m);
            }
            before = after;
            list.append(li);
            await pause(260);
          }
          sec.dataset.busy = 'false';
        } catch (err) { fail(err); }
        finally { list.ariaBusy = 'false'; }
      };
    }

    // the reader's own steps: the module keeps the session, each click sends what is new
    let steps = [], shown = 0;
    const draw = (r, since) => {
      if (!since) { log.textContent = ''; shown = 0; }
      for (const s of r.steps) {
        shown++;
        if (s.from === 'start') continue;
        const li = document.createElement('li');
        li.className = (s.do ? (s.accepted ? 'ok' : 'bad') : '') + ' enter';
        const n = document.createElement('span');
        n.className = 'runner-n';
        n.textContent = String(shown - 1);
        const what = document.createElement('code');
        what.textContent = (s.do || '') + ' ' + json(s.input || {});
        const res = document.createElement('span');
        res.className = 'runner-said';
        res.textContent = said(s);
        li.append(n, what, res);
        log.prepend(li);
      }
      const last = r.steps[r.steps.length - 1];
      if (!last) return;
      const put = (part, field, v) => {
        const dd = sec.querySelector('.runner-part[data-part="' + part + '"] .runner-kv[data-field="' + field + '"] dd');
        if (!dd) return;
        const t = typeof v === 'object' ? json(v) : String(v);
        if (dd.textContent !== t) {
          dd.textContent = t;
          dd.classList.remove('changed');
          void dd.offsetWidth;
          dd.classList.add('changed');
        }
      };
      for (const [part, st] of Object.entries(last.parts || {})) for (const [k, v] of Object.entries(st || {})) put(part, k, v);
      for (const [k, v] of Object.entries(last.measures || {})) put('measures', k, v);
      sec.dataset.refused = last.do && !last.accepted ? 'true' : 'false';
    };
    const session = async (fresh) => {
      try {
        const e = await go();
        const since = fresh ? 0 : shown;
        const r = await e.ask(system, { op: 'session', system, scenario: null, steps, since });
        if (r.error) { steps = steps.slice(0, -1); throw new Error(r.error); }
        draw(r, since);
        sec.dataset.busy = 'false';
      } catch (err) { fail(err); }
    };
    for (const c of sec.querySelectorAll('.runner-control')) {
      c.querySelector('.runner-do').onclick = () => {
        const input = {};
        for (const f of c.querySelectorAll('input[data-field]')) {
          input[f.dataset.field] = f.dataset.kind === 'string' ? f.value : JSON.parse(f.value || 'null');
        }
        steps.push({ do: c.dataset.control, input });
        session(false);
      };
    }
    sec.querySelector('.runner-reset').onclick = () => { steps = []; session(true); };
  };
  const all = () => document.querySelectorAll('.runner').forEach(wire);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
})();
