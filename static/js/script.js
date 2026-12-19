// Small shared script: mobile navigation and delete confirmation only.
document.querySelectorAll('form[data-confirm]').forEach(function(form) {
  form.addEventListener('submit', function(event) {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
  });
});
