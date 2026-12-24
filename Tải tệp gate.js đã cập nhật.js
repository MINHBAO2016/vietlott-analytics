/* KHOA GIAO DIEN DEMO. Khong bao ve ma nguon hay du lieu tren GitHub Pages.
   Thay mat khau o dong ben duoi. */
(() => {
  'use strict';
  const PASSWORD = 'Trancaolam'; // DOI MAT KHAU TAI DAY
  const KEY = 'vietlott-gate-session';
  if (sessionStorage.getItem(KEY) === PASSWORD) return;
  const css = document.createElement('style');
  css.textContent = `#vl-gate{position:fixed;inset:0;z-index:2147483647;background:#071b28;color:#eefafa;display:flex;align-items:center;justify-content:center;padding:18px;font:16px system-ui,sans-serif}#vl-gate .vl-box{background:#123343;border:1px solid #367084;border-radius:18px;padding:26px;max-width:390px;width:100%;box-shadow:0 20px 60px #0007}#vl-gate input{display:block;width:100%;margin:14px 0;padding:13px;background:#071f2a;border:1px solid #6b929e;border-radius:10px;color:white;font:inherit}#vl-gate button{background:#29c5a1;color:#052b2b;border:0;border-radius:10px;padding:12px 20px;font:700 16px system-ui;cursor:pointer}#vl-gate button:focus-visible,#vl-gate input:focus-visible{outline:3px solid #f8cf57}#vl-gate .vl-error{color:#ffbaaa;min-height:22px}`;
  document.head.appendChild(css);
  const overlay = document.createElement('div');
  overlay.id = 'vl-gate';
  overlay.innerHTML = '<form class="vl-box"><h2>🔐 Vietlott Analytics</h2><p>Nhập mật khẩu để mở giao diện.</p><label for="vl-password">Mật khẩu</label><input id="vl-password" type="password" required autocomplete="current-password"><button type="submit">Mở website</button><p class="vl-error" role="alert" aria-live="polite"></p><small>Đây chỉ là khóa giao diện, không bảo vệ dữ liệu công khai.</small></form>';
  document.body.appendChild(overlay);
  overlay.querySelector('form').addEventListener('submit', (e) => {
    e.preventDefault();
    if (overlay.querySelector('input').value === PASSWORD) {
      sessionStorage.setItem(KEY, PASSWORD);
      overlay.remove();
    } else {
      overlay.querySelector('.vl-error').textContent = 'Mật khẩu chưa đúng.';
      overlay.querySelector('input').value = '';
      overlay.querySelector('input').focus();
    }
  });
  overlay.querySelector('input').focus();
})();
