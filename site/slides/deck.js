/* Token Tycoon deck engine */
(function () {
  const slides = Array.from(document.querySelectorAll('.slide'));
  const total = slides.length;
  let cur = 0;

  const hudPos = document.getElementById('pos');
  const hudBar = document.querySelector('#hud .bar i');
  const notesEl = document.getElementById('notes');
  const stage = document.getElementById('stage');

  function fit() {
    const s = Math.min(window.innerWidth / 1320, window.innerHeight / 790);
    slides.forEach(el => { el.style.transform = `scale(${s})`; });
  }

  function show(i, push = true) {
    cur = Math.max(0, Math.min(total - 1, i));
    slides.forEach((el, j) => el.classList.toggle('active', j === cur));
    hudPos.textContent = `${cur + 1} / ${total}`;
    hudBar.style.width = `${((cur + 1) / total) * 100}%`;
    const n = slides[cur].dataset.notes;
    notesEl.querySelector('.nb').textContent = n || '(no notes for this slide)';
    if (push) {
      const url = new URL(location);
      url.searchParams.set('s', cur + 1);
      history.replaceState(null, '', url);
    }
    document.title = `Slide ${cur + 1}/${total} — Token Tycoon`;
  }

  function startIndex() {
    const url = new URL(location);
    let s = parseInt(url.searchParams.get('s') || '', 10);
    if (!s && location.hash.startsWith('#s=')) s = parseInt(location.hash.slice(3), 10);
    return isNaN(s) ? 0 : s - 1;
  }

  /* overview */
  let gridBuilt = false;
  function buildGrid() {
    const grid = document.getElementById('grid');
    slides.forEach((el, i) => {
      const t = document.createElement('div');
      t.className = 'thumb';
      t.innerHTML = `<span class="num">${i + 1}</span>`;
      const inner = document.createElement('div');
      inner.className = 'inner';
      const clone = el.cloneNode(true);
      clone.classList.add('active');
      clone.style.transform = 'none';
      inner.appendChild(clone);
      t.appendChild(inner);
      t.addEventListener('click', () => { toggleOverview(false); show(i); });
      grid.appendChild(t);
    });
    const scaleThumbs = () => {
      grid.querySelectorAll('.thumb').forEach(t => {
        const w = t.clientWidth;
        t.querySelector('.inner').style.transform = `scale(${w / 1280})`;
      });
    };
    scaleThumbs();
    window.addEventListener('resize', scaleThumbs);
    gridBuilt = true;
  }
  function toggleOverview(force) {
    const on = force !== undefined ? force : !document.body.classList.contains('overview');
    document.body.classList.toggle('overview', on);
    if (on && !gridBuilt) buildGrid();
    else if (on) {
      document.querySelectorAll('#grid .thumb').forEach(t => {
        t.querySelector('.inner').style.transform = `scale(${t.clientWidth / 1280})`;
      });
    }
  }

  /* keys */
  document.addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    switch (e.key) {
      case 'ArrowRight': case 'ArrowDown': case ' ': case 'PageDown': show(cur + 1); e.preventDefault(); break;
      case 'ArrowLeft': case 'ArrowUp': case 'PageUp': show(cur - 1); e.preventDefault(); break;
      case 'Home': show(0); break;
      case 'End': show(total - 1); break;
      case 'n': case 'N': notesEl.classList.toggle('on'); break;
      case 'Escape': case 'o': case 'O': toggleOverview(); break;
    }
  });

  /* click + swipe */
  stage.addEventListener('click', (e) => {
    if (document.body.classList.contains('overview')) return;
    if (window.getSelection().toString()) return;
    if (e.target.closest('a')) return;
    show(e.clientX > window.innerWidth / 2 ? cur + 1 : cur - 1);
  });
  let tx = null;
  document.addEventListener('touchstart', e => { tx = e.touches[0].clientX; }, { passive: true });
  document.addEventListener('touchend', e => {
    if (tx === null) return;
    const dx = e.changedTouches[0].clientX - tx;
    if (Math.abs(dx) > 50) show(dx < 0 ? cur + 1 : cur - 1);
    tx = null;
  }, { passive: true });

  window.addEventListener('resize', fit);
  fit();
  show(startIndex(), false);
})();
