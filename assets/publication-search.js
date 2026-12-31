(() => {
  if (['#sec-demo', '#sec-examples'].includes(location.hash)) {
    location.replace('/sec-demo/' + location.hash);
    return;
  }
  const query = document.getElementById('query');
  const entries = [...document.querySelectorAll('.work')];
  const fold = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .replace(/dall[ ·.-]?e/g, 'dalle').replace(/[\u2010-\u2015]/g, '-').replace(/\s+/g, ' ').trim();
  const groups = [
    ['sec', 'spatial epistemic collapse'],
    ['ijgis', 'international journal of geographical information science'],
    ['food flow', 'food flows', 'foodflow'],
    ['mobility flow', 'mobility flows'],
    ['county', 'counties'],
    ['gnn', 'gnns', 'graph neural network', 'graph neural networks'],
    ['gis', 'geographic information system', 'geographic information systems'],
    ['geoai', 'geo ai', 'geospatial ai', 'geospatial artificial intelligence']
  ];
  const authors = new Set();
  const records = entries.map(entry => {
    const copy = entry.cloneNode(true);
    copy.querySelectorAll('.cite, .links').forEach(el => el.remove());
    const names = fold(copy.querySelector('.byline').textContent).replace(/†/g, '').split(/,\s*/);
    names.forEach(name => authors.add(name));
    const text = fold([copy.textContent, entry.id, entry.dataset.status].join(' '));
    const words = ' ' + text.replace(/[^\p{L}\p{N}]+/gu, ' ') + ' ';
    return {entry, names, text, words};
  });

  // Prefer full author names and known phrases. Keep other hyphenated
  // queries intact so "inter-county" cannot match "International ... Counties".
  const known = new Map();
  groups.forEach(group => group.forEach(term => {
    known.set(term, row => group.some(alias => row.words.includes(' ' + alias + ' ')) || row.text.includes(term));
  }));
  authors.forEach(name => known.set(name, row => row.names.includes(name)));
  const longest = Math.max(...Array.from(known.keys(), key => key.split(' ').length));
  function filters(raw) {
    const parts = fold(raw).split(' ');
    const tests = [];
    for (let i = 0; i < parts.length;) {
      let n = Math.min(longest, parts.length - i);
      let test;
      for (; n > 0; n--) {
        const phrase = parts.slice(i, i + n).join(' ');
        test = known.get(phrase) || known.get(phrase.replace(/-/g, ' '));
        if (test) break;
      }
      const word = parts[i];
      tests.push(test || (row => row.text.includes(word)));
      i += n || 1;
    }
    return tests;
  }
  function filter() {
    const tests = filters(query.value);
    let shown = 0;
    for (const row of records) {
      row.entry.hidden = !tests.every(test => test(row));
      if (!row.entry.hidden) shown++;
    }
    document.getElementById('count').value = shown + ' of ' + records.length;
    document.getElementById('no-works').hidden = shown !== 0;
  }
  function restoreList() {
    filter();
    const target = document.getElementById(location.hash.slice(1));
    if (entries.includes(target) && target.hidden) {
      query.value = '';
      filter();
      target.scrollIntoView({block:'start'});
    }
  }
  query.parentElement.hidden = false;
  query.addEventListener('input', filter);
  restoreList();
  window.addEventListener('hashchange', restoreList);
  window.addEventListener('pageshow', () => setTimeout(restoreList, 0));
})();
