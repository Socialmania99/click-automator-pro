/* The three static links also work offline once the user reconnects. */
(async () => {
  const state = document.getElementById('release-state');
  const cells = [...document.querySelectorAll('[data-asset]')];
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(),6500);
  try {
    const response = await fetch('https://api.github.com/repos/Socialmania99/click-automator-pro/releases/tags/v2.0', {
      signal:controller.signal, credentials:'omit', referrerPolicy:'no-referrer'
    });
    if (!response.ok) throw new Error('GitHub unavailable');
    const release = await response.json();
    if (release.tag_name !== 'v2.0' || !Array.isArray(release.assets)) throw new Error('Unexpected release');
    let count=0;
    for (const cell of cells) {
      const link = cell.querySelector('a');
      const asset = release.assets.find(file => file.name === cell.dataset.asset && file.state === 'uploaded');
      if (asset && asset.browser_download_url === link.href) {
        count++;
      } else {
        cell.textContent = 'Currently unavailable';
      }
    }
    state.textContent = count === cells.length ? 'Availability checked against GitHub Releases.' : 'Some files are unavailable. Check GitHub Releases for updates.';
  } catch {
    state.textContent = 'Live status unavailable. The links use the published v2.0 release.';
  } finally {
    clearTimeout(timeout);
  }
})();
