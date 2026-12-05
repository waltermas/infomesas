(() => {
  // Mobile nav
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('is-open', !open);
      toggle.setAttribute('aria-label', open ? 'Abrir menú' : 'Cerrar menú');
    });

    nav.querySelectorAll('a').forEach((a) => {
      a.addEventListener('click', () => {
        toggle.setAttribute('aria-expanded', 'false');
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-label', 'Abrir menú');
      });
    });

    window.addEventListener('resize', () => {
      if (window.innerWidth > 800) {
        toggle.setAttribute('aria-expanded', 'false');
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-label', 'Abrir menú');
      }
    });
  }

  // Lightbox
  const dialog = document.getElementById('lightbox');
  const triggers = Array.from(document.querySelectorAll('.js-lightbox'));
  if (!dialog || triggers.length === 0) return;

  const img = document.getElementById('lightbox-img');
  const caption = document.getElementById('lightbox-caption');
  const counter = document.getElementById('lightbox-counter');
  const closeBtn = document.getElementById('lightbox-close');
  const prevBtn = document.getElementById('lightbox-prev');
  const nextBtn = document.getElementById('lightbox-next');
  let index = 0;

  const items = triggers.map((btn) => ({
    src: btn.dataset.src || '',
    alt: btn.dataset.alt || '',
    caption: btn.dataset.caption || '',
  }));

  function show(i) {
    if (items.length === 0) return;
    index = (i + items.length) % items.length;
    const item = items[index];
    img.src = item.src;
    img.alt = item.alt;
    caption.textContent = item.caption;
    counter.textContent = items.length > 1 ? `${index + 1} / ${items.length}` : '';
    const many = items.length > 1;
    prevBtn.hidden = !many;
    nextBtn.hidden = !many;
  }

  function open(i) {
    show(i);
    if (typeof dialog.showModal === 'function') {
      dialog.showModal();
    } else {
      // Fallback: open image directly
      window.open(items[i].src, '_blank', 'noopener');
    }
  }

  function close() {
    if (dialog.open) dialog.close();
  }

  triggers.forEach((btn, i) => {
    btn.addEventListener('click', () => open(i));
  });

  closeBtn.addEventListener('click', close);
  prevBtn.addEventListener('click', () => show(index - 1));
  nextBtn.addEventListener('click', () => show(index + 1));

  dialog.addEventListener('click', (e) => {
    if (e.target === dialog) close();
  });

  dialog.addEventListener('keydown', (e) => {
    if (!dialog.open) return;
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(index - 1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); show(index + 1); }
  });

  dialog.addEventListener('close', () => {
    img.src = '';
  });
})();
