(() => {
  const key = 'click-automator-appearance';
  function apply(theme) {
    document.documentElement.dataset.theme = theme;
    const preview = document.querySelector('.actual .window img');
    if (preview) {
      const screenshot = theme === 'light' ? 'assets/Dashboard-light.png' : 'assets/Dashboard.png';
      preview.src = screenshot;
      preview.closest('a').href = screenshot;
    }
    const button = document.getElementById('theme');
    if (!button) return;
    const dark = theme === 'dark';
    button.textContent = dark ? '☀' : '☾';
    button.title = button.ariaLabel = dark ? 'Switch to light mode' : 'Switch to dark mode';
  }
  let initial;
  try { initial = localStorage.getItem(key); } catch {}
  apply(initial === 'light' ? 'light' : 'dark');
  window.addEventListener('DOMContentLoaded', () => {
    apply(document.documentElement.dataset.theme);
    document.getElementById('theme').addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      apply(next);
      try { localStorage.setItem(key, next); } catch {}
    });
  });
  window.addEventListener('storage', event => {
    if (event.key === key) apply(event.newValue === 'light' ? 'light' : 'dark');
  });
})();
