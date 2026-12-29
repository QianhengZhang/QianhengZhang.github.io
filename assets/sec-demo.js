(() => {
  'use strict';
  const root = document.getElementById('sec-demo');
  const canvas = root.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  // One record per view, grouped by site in sets of four. Locations are in
  // the map's 600 × 516 coordinate system. Cell membership was calculated
  // from the original coordinates before rounding them for display.
  const {sites, models} = JSON.parse(root.querySelector('#sec-data').textContent);
  const choices = [...root.querySelectorAll('.sec-models button')];
  const toggle = root.querySelector('.sec-playback button');
  const range = root.querySelector('input');
  const count = root.querySelector('#sec-count');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const duration = 3800;
  let model, hits, frame = 0, progress = 1;
  ctx.scale(2, 2);

  function draw(t) {
    progress = t;
    const label = t === 0 ? '4 photos' : t === 1 ? model.count + ' photos' : '1 km²';
    if (count.textContent !== label) count.textContent = label;
    range.value = Math.round(t * 100);
    range.setAttribute('aria-valuetext', t === 0 ? 'Actual locations' :
      t === 1 ? 'AI predictions' : range.value + '% of the way to AI predictions');
    ctx.clearRect(0, 0, 600, 516);
    // The segment is a location error, not a route. Keep only the highlighted
    // cell's lines at rest so other predictions remain legible.
    ctx.beginPath();
    for (const i of model.hits) {
      const [x, y] = sites[i >> 2], [u, v] = model.guesses[i];
      ctx.moveTo(x, y);
      ctx.lineTo(x + (u - x) * t, y + (v - y) * t);
    }
    ctx.lineWidth = .85;
    ctx.strokeStyle = 'rgba(169,53,19,.36)';
    ctx.stroke();
    ctx.fillStyle = '#174a49';
    ctx.strokeStyle = '#fffdf5';
    ctx.lineWidth = 1;
    for (const [x, y] of sites) {
      ctx.beginPath();
      ctx.arc(x, y, 2.9 - 1.25 * t, 0, 2 * Math.PI);
      ctx.fill();
      ctx.stroke();
    }
    if (t === 0) return;
    // Draw highlighted guesses last so common destinations stay visible.
    for (const highlighted of [false, true]) {
      ctx.fillStyle = highlighted ? '#ae3415' : '#bd4623b8';
      for (let i = 0; i < model.guesses.length; i++) {
        if (hits.has(i) !== highlighted) continue;
        const [x, y] = sites[i >> 2], [u, v] = model.guesses[i];
        ctx.beginPath();
        ctx.arc(x + (u - x) * t, y + (v - y) * t, highlighted ? 2.5 : 2, 0, 2 * Math.PI);
        ctx.fill();
      }
    }
  }

  function pause() {
    cancelAnimationFrame(frame);
    frame = 0;
    toggle.classList.remove('running');
    toggle.setAttribute('aria-label', progress === 1 ? 'Replay animation' : 'Play animation');
  }

  function play() {
    if (progress === 1) draw(0);
    const start = performance.now() - progress * duration + (progress === 0 ? 500 : 0);
    toggle.classList.add('running');
    toggle.setAttribute('aria-label', 'Pause animation');
    function tick(now) {
      if (now >= start) draw(Math.min(1, (now - start) / duration));
      if (progress === 1) pause();
      else frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
  }

  function select(index, animate) {
    pause();
    model = models[index];
    hits = new Set(model.hits);
    const [x, y] = model.center;
    root.querySelector('#sec-target').setAttribute('transform', 'translate(' + x + ' ' + y + ')');
    root.querySelector('#sec-leader').setAttribute('d', 'M' + (x - 8) + ' ' + y + 'L188 128H154');
    root.querySelector('#sec-total').textContent = model.count;
    root.querySelector('#sec-model').textContent = model.name;
    choices.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
    showExample();
    draw(animate ? 0 : 1);
    if (animate) play();
    else pause();
  }

  // Load Google Street View only after the reader opens the examples.
  const examples = root.querySelector('#sec-examples');
  const scenes = [...examples.querySelectorAll('.example-panorama')];
  const photos = [...examples.querySelectorAll('.example-scene button')];
  const modelsInChat = [...examples.querySelectorAll('.example-chat button')];
  let scene = 0;
  function showExample() {
    if (!examples.open) return;
    const index = models.indexOf(model);
    const reply = scene * models.length + index;
    photos.forEach((button, i) => button.setAttribute('aria-pressed', String(i === scene)));
    modelsInChat.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
    scenes.forEach((figure, i) => { figure.hidden = i !== scene; });
    for (const selector of ['.example-reply', '.example-raw']) {
      examples.querySelectorAll(selector).forEach((el, i) => { el.hidden = i !== reply; });
    }
    const viewer = scenes[scene].querySelector('iframe');
    if (!viewer.hasAttribute('src')) viewer.src = viewer.dataset.src;
    examples.querySelectorAll('pre').forEach(el => { el.scrollTop = 0; });
  }
  photos.forEach((button, i) => button.addEventListener('click', () => {
    scene = i;
    showExample();
  }));
  modelsInChat.forEach((button, i) => button.addEventListener('click', () => select(i, false)));
  examples.querySelectorAll('.example-options').forEach(el => { el.hidden = false; });
  examples.addEventListener('toggle', () => {
    if (examples.open) {
      showExample();
      examples.scrollIntoView({block:'start'});
    }
  });
  function openExamples() {
    if (location.hash === '#sec-examples') examples.open = true;
  }
  window.addEventListener('hashchange', openExamples);
  openExamples();

  choices.forEach((button, i) => button.addEventListener('click', () => select(i, !motion.matches)));
  toggle.addEventListener('click', () => frame ? pause() : play());
  range.addEventListener('pointerdown', pause);
  range.addEventListener('input', () => { draw(Number(range.value) / 100); pause(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  motion.addEventListener('change', () => { if (motion.matches) { draw(1); pause(); } });
  root.querySelector('.sec-models').hidden = false;
  root.querySelector('.sec-playback').hidden = false;
  select(0, false);
  if (!motion.matches && !location.hash && !document.hidden && 'IntersectionObserver' in window) {
    const visible = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting && entries[0].intersectionRatio > .5) {
        visible.disconnect();
        if (!motion.matches && progress === 1 && !frame && model === models[0]) play();
      }
    }, {threshold: .51});
    root.addEventListener('pointerdown', () => visible.disconnect(), {once:true});
    root.addEventListener('keydown', () => visible.disconnect(), {once:true});
    visible.observe(canvas);
  }
})();
