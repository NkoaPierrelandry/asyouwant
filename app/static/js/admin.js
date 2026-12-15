/* ==========================================================================
   AsYouWant — Interface d'administration v4
   Progressif : confirmations de suppression, flash auto-masqué,
   ouverture du menu latéral sur mobile, aperçu des fichiers choisis.
   ========================================================================== */
(function () {
  "use strict";

  /* Confirmation avant action destructive */
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      var message = form.getAttribute("data-confirm") || "Confirmer cette action ?";
      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });

  /* Flash : disparition automatique après 5 secondes */
  var flashes = document.querySelectorAll(".admin-flash");
  if (flashes.length > 0) {
    window.setTimeout(function () {
      flashes.forEach(function (flash) {
        flash.style.transition = "opacity .6s ease, transform .6s ease";
        flash.style.opacity = "0";
        flash.style.transform = "translateY(-6px)";
        window.setTimeout(function () {
          flash.remove();
        }, 650);
      });
    }, 5000);
  }

  /* Menu latéral mobile */
  var burger = document.getElementById("admin-burger");
  var sidebar = document.getElementById("admin-sidebar");
  if (burger && sidebar) {
    burger.addEventListener("click", function () {
      var open = sidebar.classList.toggle("is-open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function (event) {
      if (
        sidebar.classList.contains("is-open") &&
        !sidebar.contains(event.target) &&
        event.target !== burger &&
        !burger.contains(event.target)
      ) {
        sidebar.classList.remove("is-open");
        burger.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* Champ fichier : afficher le nombre de photos choisies */
  var fileInput = document.getElementById("f-images");
  if (fileInput) {
    fileInput.addEventListener("change", function () {
      var count = fileInput.files ? fileInput.files.length : 0;
      var uploadLabel = document.querySelector(".admin-upload span strong");
      if (uploadLabel && count > 0) {
        uploadLabel.textContent =
          count + " photo" + (count > 1 ? "s" : "") + " sélectionnée" + (count > 1 ? "s" : "");
      }
    });
  }
})();
