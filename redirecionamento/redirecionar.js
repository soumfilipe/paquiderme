// Leva ao Social do Life OS mantendo a consulta (compartilhar para o app usa ?text=&url=) e o hash.
// Antes, desinstala o service worker antigo, para o app velho não voltar do cache.
(async () => {
  const destino = new URL('https://os.filipecosta.eti.br/social/');
  destino.search = location.search;
  destino.hash = location.hash;
  document.getElementById('ir').href = destino.href;
  try {
    if ('serviceWorker' in navigator) {
      const regs = await navigator.serviceWorker.getRegistrations();
      await Promise.all(regs.map((r) => r.unregister()));
    }
    if ('caches' in window) {
      const chaves = await caches.keys();
      await Promise.all(chaves.map((c) => caches.delete(c)));
    }
  } catch { /* segue mesmo assim */ }
  location.replace(destino.href);
})();
