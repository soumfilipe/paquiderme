// Service worker de despedida: substitui o do app antigo em quem já tinha o Paquiderme instalado.
// Assume na hora, apaga os caches, se desinstala e recarrega as abas abertas, que então caem no redirecionamento.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const chaves = await caches.keys();
    await Promise.all(chaves.map((c) => caches.delete(c)));
    await self.registration.unregister();
    const abas = await self.clients.matchAll({ type: 'window' });
    abas.forEach((a) => a.navigate(a.url));
  })());
});
