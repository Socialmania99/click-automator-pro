async function publishedAssets() {
  const status = document.getElementById('release-state');
  try {
    const response = await fetch('https://api.github.com/repos/Socialmania99/Click-Automator-Pro/releases/tags/v2.0', {credentials:'omit',referrerPolicy:'no-referrer'});
    if (response.status === 404) {status.textContent='GitHub has no published v2.0 release yet.';return;}
    if (!response.ok) throw Error();
    const release = await response.json();
    for (const cell of document.querySelectorAll('[data-asset]')) {
      const asset = release.assets.find(file => file.name === cell.dataset.asset && file.state === 'uploaded');
      const expected = 'https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/' + cell.dataset.asset;
      if (asset?.browser_download_url === expected) {
        const link = cell.querySelector('a');link.href = expected;link.textContent = 'Download v2.0';
      } else cell.textContent = 'Awaiting asset';
    }
    status.textContent='Availability checked against GitHub Releases.';
  } catch {status.textContent='Live release status is unavailable. Check the GitHub Releases page.';}
}
publishedAssets();
