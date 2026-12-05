(function () {
  const SALT = 'tc-padlet-gate-3d2b9029fd428c85';
  const EXPECTED_HASH = 'b5f034573b441f6c3cd8076f0d8573f8537f4f86c7a0e5167d511527fca7bb4e';
  const STORAGE_KEY = 'tc_padlet_auth_token';

  const gate = document.getElementById('access-gate');
  const form = document.getElementById('gate-form');
  const input = document.getElementById('gate-input');
  const errEl = document.getElementById('gate-error');

  function unlock() {
    document.body.classList.remove('gate-locked');
    if (gate) gate.classList.add('unlocked');
  }

  try {
    if (sessionStorage.getItem(STORAGE_KEY) === EXPECTED_HASH) {
      unlock();
      return;
    }
  } catch (e) {}

  async function sha256Hex(text) {
    const data = new TextEncoder().encode(text);
    const buf = await window.crypto.subtle.digest('SHA-256', data);
    return Array.from(new Uint8Array(buf))
      .map(b => b.toString(16).padStart(2, '0'))
      .join('');
  }

  if (form) {
    form.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (!window.crypto || !window.crypto.subtle) {
        if (errEl) errEl.textContent = '請使用 HTTPS 或本機伺服器環境進行通行驗證。';
        return;
      }
      const val = (input ? input.value : '').trim();
      const digest = await sha256Hex(SALT + ':' + val);
      if (digest === EXPECTED_HASH) {
        try { sessionStorage.setItem(STORAGE_KEY, EXPECTED_HASH); } catch (err) {}
        unlock();
      } else {
        if (errEl) errEl.textContent = '存取金鑰驗證失敗，請重新確認後再試。';
        if (input) { input.value = ''; input.focus(); }
      }
    });
  }
})();
