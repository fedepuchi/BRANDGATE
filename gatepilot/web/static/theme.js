// Aplica el tema antes de pintar (evita el parpadeo). Sin dependencias.
(function () {
  var theme = null;
  try { theme = localStorage.getItem('gp-theme'); } catch (e) { /* sin almacenamiento */ }
  if (theme !== 'light' && theme !== 'dark') {
    theme = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  document.documentElement.setAttribute('data-theme', theme);
})();
