/*
 * Token local do Compasso.
 *
 * O aplicativo abre o painel com ?k=<token>. Este script guarda o token, tira-o da barra de
 * endereço e o anexa a toda chamada /api/ deste mesmo endereço. Assim, outro programa ou outra
 * conta do mesmo computador não consegue ler sessões, capturas, câmera ou backup.
 * Precisa carregar antes de qualquer outro script que use fetch.
 */
(function () {
  'use strict';
  const KEY = 'compasso.localToken';
  const params = new URLSearchParams(location.search);
  let token = params.get('k') || params.get('token') || '';
  try {
    if (token) localStorage.setItem(KEY, token);
    else token = localStorage.getItem(KEY) || '';
  } catch (_) { /* armazenamento indisponível: segue só com o token da URL */ }

  if (params.has('k')) {
    params.delete('k');
    const query = params.toString();
    try { history.replaceState(history.state, '', location.pathname + (query ? '?' + query : '') + location.hash); } catch (_) {}
  }

  function isLocalApi(input) {
    try {
      const raw = typeof input === 'string' ? input : (input && input.url) || String(input);
      const url = new URL(raw, location.href);
      return url.origin === location.origin && url.pathname.startsWith('/api/');
    } catch (_) {
      return false;
    }
  }

  let lockedShown = false;
  function showLocked() {
    if (lockedShown || !document.body) return;
    lockedShown = true;
    const box = document.createElement('div');
    box.className = 'compasso-locked';
    box.setAttribute('role', 'alert');
    box.innerHTML = '<b>Compasso protegido</b><span>Para proteger seus dados, abra o Compasso pelo atalho da área de trabalho ou pelo ícone na bandeja do Windows.</span>';
    document.body.append(box);
  }

  const nativeFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    if (!isLocalApi(input)) return nativeFetch(input, init);
    const opts = Object.assign({}, init || {});
    const headers = new Headers(opts.headers || (input instanceof Request ? input.headers : undefined));
    if (token && !headers.has('X-Compasso-Token')) headers.set('X-Compasso-Token', token);
    opts.headers = headers;
    return nativeFetch(input, opts).then((response) => {
      if (response.status === 401) showLocked();
      return response;
    });
  };

  window.compassoToken = () => token;
  window.compassoAuthUrl = (url) => url + (url.includes('?') ? '&' : '?') + 'k=' + encodeURIComponent(token);
})();
