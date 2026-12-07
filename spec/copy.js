// The Copy button of every code block (tutorial-pages, Code): it copies the text of its block, a
// shell block as a reader runs it, and says so in the block's live region. The words it shows come
// from the button's data-done and data-failed.
(() => {
  'use strict';
  const timers = new WeakMap();

  // the text of a block; a shell block that shows prompts gives the commands without them
  const textOf = (figure) => {
    const pre = figure.querySelector('pre');
    const text = pre ? pre.textContent : '';
    if (figure.dataset.lang === 'sh') {
      const lines = text.split('\n');
      const prompt = /^\s*[$#] /;
      if (lines.some((l) => prompt.test(l))) {
        return lines.filter((l) => prompt.test(l)).map((l) => l.replace(prompt, '')).join('\n');
      }
    }
    return text.replace(/\n+$/, '');
  };

  // copying without the clipboard API: a hidden text area, selected and copied
  const copyByCommand = (text) => {
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.top = '0';
    area.style.left = '0';
    area.style.opacity = '0';
    document.body.append(area);
    area.select();
    let done = false;
    try {
      done = document.execCommand('copy');
    } catch (err) {
      done = false;
    }
    area.remove();
    return done;
  };

  const copy = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (err) {
        // fall through to the command
      }
    }
    return copyByCommand(text);
  };

  // what the live region says, cleared after a while so the next copy is said again
  const say = (region, words) => {
    clearTimeout(timers.get(region));
    region.textContent = words;
    timers.set(region, setTimeout(() => { region.textContent = ''; }, 2500));
  };

  document.addEventListener('click', async (e) => {
    const button = e.target instanceof Element ? e.target.closest('.code-copy') : null;
    if (!button) return;
    const figure = button.closest('.code');
    const region = figure && figure.querySelector('.code-copied');
    if (!figure || !region) return;
    const done = await copy(textOf(figure));
    button.focus({ preventScroll: true });
    if (done) {
      say(region, button.dataset.done);
    } else {
      // the reader can still copy by hand: the text of the block is selected
      const range = document.createRange();
      range.selectNodeContents(figure.querySelector('pre'));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      say(region, button.dataset.failed);
    }
  });
})();
