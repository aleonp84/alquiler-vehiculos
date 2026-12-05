'use strict';
document.querySelectorAll('form[data-confirm]').forEach(form => form.addEventListener('submit', event => { if (!window.confirm(form.dataset.confirm)) event.preventDefault(); }));
// Evita doble envío (dos alquileres por doble clic) sin desactivar el botón que indica la acción.
document.querySelectorAll('form[method="post"]').forEach(form => form.addEventListener('submit', event => { if (event.defaultPrevented) return; if (form.dataset.enviando) { event.preventDefault(); return; } form.dataset.enviando = '1'; }));
document.querySelectorAll('[data-print]').forEach(button => button.addEventListener('click', () => window.print()));
