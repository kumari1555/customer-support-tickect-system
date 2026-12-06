document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function () {
      const submit = form.querySelector('button[type="submit"], button:not([type])');
      if (submit && !form.hasAttribute("onsubmit")) {
        submit.dataset.originalText = submit.innerHTML;
        submit.disabled = true;
        submit.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Please wait...';
      }
    });
  });
});
