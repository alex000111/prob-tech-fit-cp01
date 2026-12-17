/*
 * Tela de permissões do Compasso.
 * Aparece na primeira execução (e uma vez para quem atualizou) e pode ser reaberta em
 * "Revisar permissões", no rodapé. Cada opção é independente; nada automático roda antes do "Começar".
 */
(function () {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const KEYS = ['startup', 'continuous', 'camera'];
  let opened = false;

  function fill(consent) {
    KEYS.forEach((k) => {
      const box = $('consent_' + k);
      if (box) box.checked = Boolean(consent && consent[k]);
    });
    const review = Boolean(consent && !consent.needed);
    $('consentTitle').textContent = review ? 'Suas permissões' : 'Antes de começar';
    $('consentSave').textContent = review ? 'Salvar' : 'Começar';
    $('consentCancel').hidden = !review;
  }

  async function currentConsent() {
    const r = await fetch('/api/state', { cache: 'no-store' });
    if (!r.ok) return null;
    const st = await r.json();
    return st.consent || null;
  }

  function open(consent) {
    const dlg = $('consentDialog');
    if (!dlg || dlg.open) return;
    fill(consent);
    $('consentError').hidden = true;
    dlg.showModal();
    opened = true;
  }

  async function save(event) {
    event.preventDefault();
    const body = {};
    KEYS.forEach((k) => { body[k] = Boolean($('consent_' + k)?.checked); });
    const btn = $('consentSave');
    btn.disabled = true;
    try {
      const r = await fetch('/api/consent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      const data = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(data.error || 'Não foi possível salvar.');
      $('consentDialog').close();
      if ($('cameraAuto')) $('cameraAuto').checked = body.camera;
      if ($('startup')) $('startup').checked = body.startup;
    } catch (e) {
      $('consentError').textContent = e.message;
      $('consentError').hidden = false;
    } finally {
      btn.disabled = false;
    }
  }

  async function boot(tries = 0) {
    try {
      const consent = await currentConsent();
      if (consent && consent.needed && !opened) open(consent);
      else if (!consent && tries < 20) setTimeout(() => boot(tries + 1), 1000);
    } catch (_) {
      if (tries < 20) setTimeout(() => boot(tries + 1), 1000);
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    $('consentForm')?.addEventListener('submit', save);
    $('consentCancel')?.addEventListener('click', () => $('consentDialog').close());
    // A primeira vez não pode ser fechada com Esc: a pessoa precisa escolher.
    $('consentDialog')?.addEventListener('cancel', (e) => { if ($('consentCancel').hidden) e.preventDefault(); });
    $('reviewConsent')?.addEventListener('click', async () => open(await currentConsent()));
    boot();
  });
})();
