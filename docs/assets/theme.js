/* Apply the existing preference before the first paint. */
(() => {
  const root = document.documentElement;
  const key = 'click-automator-appearance';
  function apply(mode) {
    const light = mode === 'light';
    root.dataset.theme = light ? 'light' : 'dark';
    document.querySelector('meta[name="theme-color"]').content = light ? '#fffdfa' : '#09090b';
    const b = document.querySelector('#theme');
    if (!b) return;
    b.title = light ? 'Switch to dark mode' : 'Switch to light mode';
    b.setAttribute('aria-label', b.title);
    for (const a of document.querySelectorAll('.theme-shot')) {
      const src = light ? 'assets/Dashboard-light.png' : 'assets/Dashboard.png';
      a.href = src;
      a.querySelector('img').src = src;
    }
    window.dispatchEvent(new Event('appearance'));
  }
  let saved;
  try { saved = localStorage.getItem(key); } catch {}
  apply(saved);
  document.addEventListener('DOMContentLoaded', () => {
    apply(root.dataset.theme);
    document.getElementById('theme').addEventListener('click', () => {
      apply(root.dataset.theme === 'light' ? 'dark' : 'light');
      try { localStorage.setItem(key, root.dataset.theme); } catch {}
    });
  });
  addEventListener('storage', e => { if (e.key === key) apply(e.newValue); });
})();
