const field = id => document.getElementById(id);
const model = field('model');
const cluster = field('cluster');
const search = field('search');
const dimension = field('dimension');
const canvas = field('plot');
const more = field('more');
const status = field('status');
const menu = field('hover-menu');
const pinned = field('pinned');
const ctx = canvas.getContext('2d');

async function start() {
  const response = await fetch('./baltimore.json');
  if (!response.ok) throw Error('Calendar cluster data is unavailable');
  const models = await response.json();
  let activeModel = model.value;
  let visible = [];
  let screen = [];
  let selected = null;
  let hovered = null;
  let closeTimer;
  let returnFocus = null;
  let limit = 10;

  const report = () => models[activeModel];
  const label = item => `${item.id + 1} · ${item.top_terms.slice(0, 3).join(' / ')}`;
  const topic = id => report().clusters.find(item => item.id === id);
  const color = id => `hsl(${id * 137.508 % 360} 64% 49%)`;
  const percent = value => `${(value * 100).toFixed(1)}%`;
  const is3D = () => dimension.value === '3';

  function closeMenu() {
    clearTimeout(closeTimer);
    menu.hidden = true;
    hovered = null;
  }

  function showMenu(mark) {
    clearTimeout(closeTimer);
    hovered = mark.event;
    field('hover-title').textContent = hovered[0];
    field('hover-topic').textContent = label(topic(hovered[1]));
    menu.hidden = false;
    const { width, height } = canvas.getBoundingClientRect();
    const right = mark.x + 12;
    const left = mark.x - menu.offsetWidth - 12;
    const side = right + menu.offsetWidth <= width ? right : left;
    const below = mark.y + 12;
    const above = mark.y - menu.offsetHeight - 12;
    const top = side >= 0 ? Math.min(mark.y, height - menu.offsetHeight)
      : below + menu.offsetHeight <= height ? below : above;
    menu.style.left = `${Math.max(0, side)}px`;
    menu.style.top = `${Math.max(0, top)}px`;
  }

  function updatePinned() {
    pinned.hidden = selected === null;
    field('event-list').inert = selected !== null;
    if (!selected) return;
    field('pinned-title').textContent = selected[0];
    field('pinned-topic').textContent = label(topic(selected[1]));
    field('pinned-coordinates').textContent = selected.slice(2, is3D() ? 5 : 4)
      .map((value, i) => `PC${i + 1} ${value.toFixed(3)}`).join(' · ');
    field('pinned-link').href = `../?q=${encodeURIComponent(selected[0])}`;
  }

  function pin(event, trigger = null) {
    selected = event;
    returnFocus = trigger;
    closeMenu();
    updatePinned();
    draw();
    field('unpin').focus({preventScroll: !matchMedia('(max-width: 720px)').matches});
  }

  function draw() {
    const { width, height } = canvas.getBoundingClientRect();
    const ratio = window.devicePixelRatio || 1;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    ctx.scale(ratio, ratio);
    const style = getComputedStyle(canvas);
    ctx.strokeStyle = style.getPropertyValue('--line').trim();
    ctx.fillStyle = style.getPropertyValue('--axis').trim();
    ctx.font = '12px system-ui';
    const margin = 25;
    const plotWidth = width - 2 * margin;
    const plotHeight = height - 2 * margin;
    const all = report().points;
    ctx.strokeRect(margin, margin, plotWidth, plotHeight);
    if (is3D()) {
      const radians = id => Number(field(id).value) * Math.PI / 180;
      const yaw = radians('azimuth');
      const pitch = radians('elevation');
      const radius = Math.max(...all.map(p => Math.hypot(p[2], p[3], p[4]))) || 1;
      const scale = Math.min(plotWidth, plotHeight) / (2 * radius);
      screen = visible.map(event => {
        const [, , pc1, pc2, pc3] = event;
        const horizontal = pc1 * Math.cos(yaw) + pc3 * Math.sin(yaw);
        const rotatedDepth = pc3 * Math.cos(yaw) - pc1 * Math.sin(yaw);
        const vertical = pc2 * Math.cos(pitch) - rotatedDepth * Math.sin(pitch);
        const depth = pc2 * Math.sin(pitch) + rotatedDepth * Math.cos(pitch);
        return {x: width / 2 + horizontal * scale, y: height / 2 - vertical * scale, depth, event};
      }).sort((a, b) => a.depth - b.depth);
    } else {
      const xmin = Math.min(...all.map(p => p[2]));
      const xmax = Math.max(...all.map(p => p[2]));
      const ymin = Math.min(...all.map(p => p[3]));
      const ymax = Math.max(...all.map(p => p[3]));
      ctx.fillText('PC2', margin, 16);
      ctx.fillText('PC1', width - margin - 23, height - 7);
      screen = visible.map(event => ({
        x: margin + (event[2] - xmin) / (xmax - xmin) * plotWidth,
        y: height - margin - (event[3] - ymin) / (ymax - ymin) * plotHeight,
        event,
      }));
    }
    for (const {x, y, event} of screen) {
      ctx.beginPath();
      ctx.fillStyle = color(event[1]);
      ctx.globalAlpha = event === selected ? 1 : 0.72;
      ctx.arc(x, y, event === selected ? 7 : 3.6, 0, 2 * Math.PI);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function renderList() {
    field('events').replaceChildren(...visible.slice(0, limit).map(event => {
      const li = document.createElement('li');
      const button = document.createElement('button');
      button.textContent = event[0];
      button.addEventListener('click', () => pin(event, button));
      li.append(button);
      return li;
    }));
    more.hidden = visible.length <= limit;
  }

  function updateView() {
    const variance = report().variance.slice(0, Number(dimension.value));
    status.textContent = `${visible.length} of ${report().points.length} event texts · ${percent(variance.reduce((a, b) => a + b, 0))} of variance shown`;
    field('axes').textContent = variance.map((value, i) => `PC${i + 1} ${percent(value)}`).join(' · ');
    field('rotation').hidden = !is3D();
    closeMenu();
    updatePinned();
    draw();
  }

  function update() {
    const term = search.value.trim().toLowerCase();
    visible = report().points.filter(event =>
      (cluster.value === 'all' || String(event[1]) === cluster.value) && event[0].toLowerCase().includes(term));
    limit = 10;
    renderList();
    updateView();
  }

  function selectModel() {
    const selectedIndex = selected === null ? -1 : report().points.indexOf(selected);
    activeModel = model.value;
    selected = selectedIndex === -1 ? null : report().points[selectedIndex];
    cluster.replaceChildren(new Option('All clusters', 'all'), ...report().clusters.map(item =>
      new Option(`${label(item)} (${item.events})`, item.id)));
    update();
  }

  function nearestMark(event) {
    const box = canvas.getBoundingClientRect();
    let nearest = null;
    let distance = 100;
    for (const mark of screen) {
      const squared = (mark.x - event.clientX + box.left) ** 2 + (mark.y - event.clientY + box.top) ** 2;
      if (squared <= distance) { nearest = mark; distance = squared; }
    }
    return nearest;
  }

  function scheduleClose() {
    clearTimeout(closeTimer);
    closeTimer = setTimeout(closeMenu, 220);
  }

  model.addEventListener('change', selectModel);
  cluster.addEventListener('change', update);
  search.addEventListener('input', update);
  dimension.addEventListener('change', updateView);
  for (const id of ['azimuth', 'elevation']) field(id).addEventListener('input', () => { closeMenu(); draw(); });
  more.addEventListener('click', () => { limit += 20; renderList(); });
  new ResizeObserver(() => { closeMenu(); draw(); }).observe(canvas);
  canvas.addEventListener('pointermove', event => {
    const mark = nearestMark(event);
    if (mark) showMenu(mark);
    else scheduleClose();
  });
  canvas.addEventListener('click', event => {
    const mark = nearestMark(event);
    if (mark) pin(mark.event);
  });
  field('plot-area').addEventListener('pointerleave', scheduleClose);
  menu.addEventListener('pointerenter', () => clearTimeout(closeTimer));
  field('pin-point').addEventListener('click', () => { if (hovered) pin(hovered); });
  field('unpin').addEventListener('click', () => {
    selected = null;
    updatePinned();
    draw();
    (returnFocus?.isConnected ? returnFocus : search).focus({preventScroll: true});
  });
  selectModel();
}

start().catch(error => { status.textContent = error.message; });
