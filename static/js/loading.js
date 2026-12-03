// Small vanilla script (no frameworks): loading indicator (FR-17) and print button (FR-13).
(function () {
  var overlay = document.getElementById("loading");

  document.querySelectorAll("form.js-loading").forEach(function (form) {
    form.addEventListener("submit", function () {
      if (overlay) overlay.hidden = false;
      var btn = form.querySelector("button[type=submit]");
      if (btn) btn.disabled = true;
    });
  });

  // Hide the overlay if the user comes back with the browser's Back button.
  window.addEventListener("pageshow", function () {
    if (overlay) overlay.hidden = true;
    document.querySelectorAll("form.js-loading button[type=submit]").forEach(function (b) {
      b.disabled = false;
    });
  });

  document.querySelectorAll(".js-print").forEach(function (btn) {
    btn.addEventListener("click", function () { window.print(); });
  });
})();
