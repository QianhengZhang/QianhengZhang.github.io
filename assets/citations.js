(() => {
  function save(name, text, type = 'application/x-bibtex;charset=utf-8') {
      const blob = new Blob([text], {type});
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = name;
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }
  const all = document.querySelector('.export a[download$=".bib"]');
  if (all && location.protocol === 'file:') {
    all.addEventListener('click', event => {
      event.preventDefault();
      const entries = Array.from(document.querySelectorAll('.cite pre'), el => el.textContent);
      save(all.download, entries.join('\n\n') + '\n');
    });
  }
  if (location.protocol === 'file:') {
    for (const link of document.querySelectorAll('.export a[download$=".json"]')) {
      const source = document.getElementById('local-' + link.download);
      if (source) link.addEventListener('click', event => {
        event.preventDefault();
        save(link.download, source.textContent, 'application/json;charset=utf-8');
      });
    }
  }
  for (const tpl of document.querySelectorAll('details.cite')) {
    const read = selector => tpl.querySelector(selector).textContent;
    const controls = tpl.querySelector('.cite-controls');
    const [copy, download] = controls.querySelectorAll('button');
    const status = controls.querySelector('[role=status]');

    copy.addEventListener('click', async () => {
      const text = read('.cite-text');
      status.textContent = '';
      try {
        await navigator.clipboard.writeText(text);
        status.textContent = 'Citation copied';
      } catch {
        // Clipboard denied or page not on HTTPS: show selectable text instead.
        const range = document.createRange();
        range.selectNodeContents(tpl.querySelector('.cite-text'));
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        status.textContent = 'Citation selected. Use your device’s Copy command.';
      }
    });

    download.addEventListener('click', () => {
      const name = tpl.dataset.key + '.bib';
      save(name, read('pre') + '\n');
      status.textContent = 'Saving ' + name;
    });

    controls.hidden = false;
  }
})();
