/* ==========================================================================
   AsYouWant — Moteur d'expérience « Kinetic Couture » (v6)
   Séquence : preloader rideau -> boot du site -> animations au scroll,
   transitions de page « La Couture » sur TOUTES les navigations internes.
   Composants : preloader, rideau de transition à deux épaisseurs avec
   fil d'or et aiguille (sens contextuel + préchauffage de la page
   suivante), fil d'or de progression, curseur créatif infaillible,
   boutons magnétiques, cartes à inclinaison 3D, reveals (voile + mots
   splittés), parallaxe, ruban sensible à la vélocité, aperçu flottant
   des catégories, galerie produit, fondu des photos à l'arrivée, lien
   WhatsApp du formulaire de contact.
   Le site reste intégralement utilisable sans JavaScript : chaque
   animation n'existe qu'en amélioration progressive (classe `js`).
   ========================================================================== */
(function () {
  "use strict";

  var html = document.documentElement;
  html.classList.add("js");

  var reducedMotion =
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ==================================================================
     1. Transition de page « La Couture » — v6
     ------------------------------------------------------------------
     Un rideau de tissu à deux épaisseurs referme la page sur le clic :
     le panneau noir brossé mène, le panneau anthracite le talonne avec
     90 ms de décalage, et un fil d'or pointé à l'aiguille court sur le
     bord d'attaque. Sens contextuel : on descend dans le site (accueil
     -> catégorie -> fiche) le rideau se lève du bas ; on remonte (fiche
     -> accueil) il tombe du haut. La page suivante est préchauffée
     pendant la fermeture : à l'arrivée, le rideau s'ouvre aussitôt sur
     un contenu déjà prêt. Même chorégraphie sur Chrome, Firefox et
     Safari. Sans JS, en reduced-motion ou vers /admin : navigation
     directe, rideau jamais affiché.
     ================================================================== */
  var curtain = document.getElementById("page-curtain");
  var NAV_DELAY = 580;

  function perceivedDepth(pathname) {
    if (pathname === "/" || pathname === "") return 0;
    if (pathname.indexOf("/articles/") === 0) return 2;
    return 1;
  }

  var arrivingDir = null;
  try {
    arrivingDir = window.sessionStorage.getItem("awy-nav-dir");
    window.sessionStorage.removeItem("awy-nav-dir");
  } catch (e) { /* stockage indisponible */ }
  var behindCurtain = Boolean(curtain) && arrivingDir !== null && !reducedMotion;

  if (curtain && behindCurtain) {
    // Le sens de fermeture est rejoué à l'ouverture : continuité du geste.
    curtain.setAttribute("data-dir", arrivingDir === "down" ? "down" : "up");
    // Phase 1 : les panneaux sont posés COUVRANTS avant la première
    // peinture — jamais de flash de la page à nu entre deux navigations.
    curtain.classList.add("is-covered");
    // Phase 2 : après une image stable, le rideau « dézippe ».
    window.requestAnimationFrame(function () {
      window.setTimeout(function () {
        curtain.classList.remove("is-covered");
        curtain.classList.add("is-opening");
        // Phase 3 : ménage après le passage des deux épaisseurs.
        window.setTimeout(function () {
          curtain.classList.remove("is-opening");
        }, 950);
      }, 130);
    });
  }

  if (curtain && !reducedMotion) {
    document.addEventListener("click", function (event) {
      if (event.defaultPrevented || event.button !== 0) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

      var link = event.target.closest("a[href]");
      if (!link) return;
      var href = link.getAttribute("href") || "";
      if (!href || href.charAt(0) === "#") return;            // ancres internes
      if (link.target === "_blank" || link.hasAttribute("download")) return;
      if (link.hostname !== window.location.hostname) return; // WhatsApp, mail…
      if (href.indexOf("/static/") === 0) return;             // fichiers
      if (href.indexOf("/admin") === 0) return;               // back-office

      var targetUrl = new URL(link.href);
      if (targetUrl.pathname + targetUrl.search ===
          window.location.pathname + window.location.search) return;
      if (curtain.classList.contains("is-closing")) return;   // déjà en route

      var dir =
        perceivedDepth(targetUrl.pathname) >=
        perceivedDepth(window.location.pathname) ? "up" : "down";

      event.preventDefault();
      curtain.setAttribute("data-dir", dir);
      curtain.classList.add("is-closing");
      document.body.classList.add("is-navigating");
      try { window.sessionStorage.setItem("awy-nav-dir", dir); } catch (e) {}

      // Préchauffage : la page suivante arrive du cache quand le rideau
      // s'ouvre, jamais d'écran blanc entre les deux gestes.
      try {
        var warm = window.fetch(link.href, { priority: "high", redirect: "follow" });
        if (warm && warm.catch) warm.catch(function () { /* silencieux */ });
      } catch (e) { /* fetch indisponible */ }

      window.setTimeout(function () {
        window.location.href = link.href;
      }, NAV_DELAY);
    }, true);

    // Retour depuis le cache navigateur (bfcache) : le rideau rouvre.
    window.addEventListener("pageshow", function (event) {
      if (event.persisted && curtain.classList.contains("is-closing")) {
        curtain.classList.remove("is-closing");
        document.body.classList.remove("is-navigating");
        curtain.classList.add("is-opening");
        window.setTimeout(function () {
          curtain.classList.remove("is-opening");
        }, 950);
      }
    });
  }

  /* ==================================================================
     2. Preloader « rideau de couture »
     ================================================================== */
  var preloader = document.getElementById("preloader");
  var hero = document.querySelector(".hero");
  var bootDone = false;

  function boot() {
    if (bootDone) return;
    bootDone = true;
    document.body.classList.add("is-booted");
    if (preloader) {
      preloader.classList.add("is-leaving");
      window.setTimeout(function () {
        preloader.classList.add("is-gone");
      }, 1200);
    }
    // Derrière le rideau de transition : le hero se révèle PENDANT le
    // dézippage des panneaux, pas sous le tissu déjà ouvert.
    var heroDelay = behindCurtain ? 420 : 150;
    if (hero) {
      window.setTimeout(function () {
        hero.classList.add("is-in");
      }, heroDelay);
    }
    // Bandeaux d'entrée des pages internes (podium) : même révélation cinétique.
    document.querySelectorAll(".page-hero").forEach(function (band) {
      window.setTimeout(function () {
        band.classList.add("is-in");
      }, heroDelay);
    });
    revealVisible();
  }

  var arrivingBehindCurtain = behindCurtain;

  if (preloader && !reducedMotion && !arrivingBehindCurtain) {
    var count = preloader.querySelector(".preloader-count");
    // Première visite : séquence complète ; pages suivantes : éclair.
    var fullVisit = !window.sessionStorage.getItem("awy-booted");
    var duration = fullVisit ? 1900 : 500;

    try {
      window.sessionStorage.setItem("awy-booted", "1");
    } catch (e) {
      /* stockage indisponible : séquence complète à chaque fois */
    }

    var start = null;
    var step = function (ts) {
      if (!start) start = ts;
      var progress = Math.min((ts - start) / duration, 1);
      // ease-out couture
      var eased = 1 - Math.pow(1 - progress, 3);
      if (count) {
        count.textContent = String(Math.round(eased * 100)).padStart(3, "0") + " %";
      }
      if (progress < 1) {
        window.requestAnimationFrame(step);
      } else {
        window.setTimeout(boot, 220);
      }
    };
    window.requestAnimationFrame(step);
    // Filet de sécurité : quoi qu'il arrive, le site s'affiche.
    window.setTimeout(boot, duration + 2200);
  } else {
    if (preloader) preloader.classList.add("is-gone");
    // Derrière le rideau de transition : le boot se joue pendant que les
    // panneaux s'écartent, le hero est prêt quand le tissu le découvre.
    window.setTimeout(boot, behindCurtain ? 110 : 30);
  }

  /* ==================================================================
     3. Titres splittés par mots (reveal masqué, effet éditorial)
     ================================================================== */
  var canSplit = !reducedMotion && "IntersectionObserver" in window;

  function splitWords(element) {
    var wordIndex = 0;
    var wrapTextNode = function (node, container) {
      var words = node.textContent.split(/(\s+)/);
      var fragment = document.createDocumentFragment();
      words.forEach(function (word) {
        if (!word) return;
        if (/^\s+$/.test(word)) {
          fragment.appendChild(document.createTextNode(" "));
          return;
        }
        var outer = document.createElement("span");
        outer.className = "split-word";
        var inner = document.createElement("span");
        inner.className = "split-inner";
        inner.style.setProperty("--w", String(wordIndex++));
        inner.textContent = word;
        outer.appendChild(inner);
        fragment.appendChild(outer);
      });
      container.replaceChild(fragment, node);
    };

    Array.prototype.slice.call(element.childNodes).forEach(function (node) {
      if (node.nodeType === 3 && node.textContent.trim()) {
        wrapTextNode(node, element);
      } else if (node.nodeType === 1) {
        if (node.tagName === "BR") return;
        // Le contenu des balises internes (em, span) est splitté sur place.
        Array.prototype.slice.call(node.childNodes).forEach(function (child) {
          if (child.nodeType === 3 && child.textContent.trim()) {
            wrapTextNode(child, node);
          }
        });
      }
    });
  }

  if (canSplit) {
    document.querySelectorAll("[data-split]").forEach(splitWords);
  }

  /* ==================================================================
     4. Reveals au scroll (voile + montées)
     ================================================================== */
  var revealTargets = document.querySelectorAll("[data-reveal], [data-split]");

  function revealAll() {
    revealTargets.forEach(function (element) {
      element.classList.add("is-visible");
    });
  }

  function revealVisible() {
    // Secours global : révéler tout ce qui est déjà à l'écran.
    revealTargets.forEach(function (element) {
      var rect = element.getBoundingClientRect();
      if (rect.top < window.innerHeight) {
        element.classList.add("is-visible");
      }
    });
  }

  if ("IntersectionObserver" in window && revealTargets.length > 0 && !reducedMotion) {
    var revealObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    revealTargets.forEach(function (element) {
      revealObserver.observe(element);
    });
    // Filets de sécurité : impression, saut d'ancre, observer manqué.
    window.addEventListener("beforeprint", revealAll);
    window.setTimeout(revealAll, 12000);
  } else {
    revealAll();
  }

  /* ==================================================================
     5. Boucle rAF unique : fil d'or, en-tête, parallaxe, ruban
     ================================================================== */
  var header = document.getElementById("site-header");
  var progressBar = document.querySelector(".thread-progress-bar");
  var progressNeedle = document.querySelector(".thread-progress-needle");
  var marquee = document.querySelector(".marquee");
  var parallaxItems = [];
  document.querySelectorAll("[data-parallax]").forEach(function (element) {
    parallaxItems.push({
      element: element,
      speed: parseFloat(element.getAttribute("data-parallax")) || 0.12,
    });
  });

  var lastScroll = window.scrollY;
  var lastTime = performance.now();
  var marqueeSkew = 0;

  function frameLoop() {
    var y = window.scrollY;
    var docHeight = document.documentElement.scrollHeight - window.innerHeight;
    var progress = docHeight > 0 ? Math.min(y / docHeight, 1) : 0;

    if (progressBar) {
      progressBar.style.transform = "scaleX(" + progress + ")";
    }
    if (progressNeedle) {
      progressNeedle.style.left = (progress * 100).toFixed(2) + "%";
    }

    if (header) {
      header.classList.toggle("is-scrolled", y > 8);
      // Masquage intelligent : on descend loin -> l'en-tête s'efface.
      if (y > 460 && y > lastScroll + 6 && !document.body.classList.contains("menu-open")) {
        header.classList.add("is-hidden-nav");
      } else if (y < lastScroll - 6 || y <= 460) {
        header.classList.remove("is-hidden-nav");
      }
    }

    if (!reducedMotion) {
      // Parallaxe douce basée sur la position au centre du viewport.
      var vh = window.innerHeight;
      parallaxItems.forEach(function (item) {
        var rect = item.element.getBoundingClientRect();
        var delta = rect.top + rect.height / 2 - vh / 2;
        item.element.style.transform =
          "translateY(" + (-delta * item.speed).toFixed(1) + "px)";
      });

      // Ruban sensible à la vélocité : inclinaison selon la vitesse.
      var now = performance.now();
      var dt = Math.max(now - lastTime, 1);
      var velocity = ((y - lastScroll) / dt) * 16; // px/frame ~60fps
      var targetSkew = Math.max(-5, Math.min(5, velocity * 0.55));
      marqueeSkew += (targetSkew - marqueeSkew) * 0.12;
      if (marquee) {
        marquee.style.setProperty("--marquee-skew", marqueeSkew.toFixed(3) + "deg");
      }
    }

    lastScroll = y;
    lastTime = performance.now();
    window.requestAnimationFrame(frameLoop);
  }

  if (progressBar || header || parallaxItems.length > 0 || marquee) {
    window.requestAnimationFrame(frameLoop);
  }

  /* ==================================================================
     6. Curseur créatif — v5 : infaillible.
     - invisible tant que la souris n'a pas bougé (pas de point perdu
       dans un coin, le curseur natif reste disponible) ;
     - le curseur natif n'est masqué qu'au premier mouvement réel ;
     - réapparaît toujours après un alt-tab, un retour d'iframe ou un
       survol de formulaire ; jamais de double curseur.
     ================================================================== */
  var cursor = document.querySelector(".cursor");
  var finePointer =
    window.matchMedia &&
    window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  if (cursor && finePointer && !reducedMotion) {
    var cursorDot = cursor.querySelector(".cursor-dot");
    var cursorRing = cursor.querySelector(".cursor-ring");
    var mouseX = window.innerWidth / 2;
    var mouseY = window.innerHeight / 2;
    var ringX = mouseX;
    var ringY = mouseY;
    var seen = false;

    var onFirstMove = function (event) {
      seen = true;
      mouseX = event.clientX;
      mouseY = event.clientY;
      ringX = mouseX;
      ringY = mouseY;
      cursor.classList.add("is-seen");
      cursor.classList.remove("is-hidden");
      // À partir de maintenant seulement, le curseur natif s'efface.
      html.classList.add("has-custom-cursor");
      document.removeEventListener("mousemove", onFirstMove);
    };
    document.addEventListener("mousemove", onFirstMove, { passive: true });

    document.addEventListener("mousemove", function (event) {
      mouseX = event.clientX;
      mouseY = event.clientY;
      cursorDot.style.transform =
        "translate(" + mouseX + "px," + mouseY + "px) translate(-50%,-50%)";
      if (cursor.classList.contains("is-hidden")) {
        cursor.classList.remove("is-hidden");
      }
    }, { passive: true });

    (function ringLoop() {
      if (seen) {
        ringX += (mouseX - ringX) * 0.16;
        ringY += (mouseY - ringY) * 0.16;
        cursorRing.style.transform =
          "translate(" + ringX.toFixed(1) + "px," + ringY.toFixed(1) +
          "px) translate(-50%,-50%)";
      }
      window.requestAnimationFrame(ringLoop);
    })();

    document.addEventListener("mouseover", function (event) {
      var labelled = event.target.closest("[data-cursor-text]");
      var interactive = event.target.closest("a, button, .chip, input, textarea");
      if (labelled) {
        cursor.classList.add("is-active", "is-label");
        cursorRing.textContent = labelled.getAttribute("data-cursor-text") || "";
      } else if (interactive) {
        cursor.classList.add("is-active");
        cursor.classList.remove("is-label");
        cursorRing.textContent = "";
      } else {
        cursor.classList.remove("is-active", "is-label");
        cursorRing.textContent = "";
      }
    });

    // Pression : le point se resserre, l'anneau respire.
    document.addEventListener("mousedown", function () {
      cursor.classList.add("is-down");
    });
    document.addEventListener("mouseup", function () {
      cursor.classList.remove("is-down");
    });

    // Le curseur ne doit jamais rester bloqué hors écran.
    document.addEventListener("mouseleave", function () {
      cursor.classList.add("is-hidden");
    });
    document.addEventListener("mouseenter", function () {
      cursor.classList.remove("is-hidden");
    });
    window.addEventListener("blur", function () {
      cursor.classList.add("is-hidden");
    });
    window.addEventListener("focus", function () {
      cursor.classList.remove("is-hidden");
    });
  }

  /* ==================================================================
     7. Boutons magnétiques
     ================================================================== */
  if (finePointer && !reducedMotion) {
    document.querySelectorAll("[data-magnetic]").forEach(function (button) {
      var strength = 0.32;
      button.addEventListener("mousemove", function (event) {
        var rect = button.getBoundingClientRect();
        var relX = event.clientX - (rect.left + rect.width / 2);
        var relY = event.clientY - (rect.top + rect.height / 2);
        button.style.transform =
          "translate(" + (relX * strength).toFixed(1) + "px," +
          (relY * strength).toFixed(1) + "px)";
      });
      button.addEventListener("mouseleave", function () {
        button.style.transform = "";
      });
    });
  }

  /* ==================================================================
     8. Cartes à inclinaison 3D (podium) : la photo suit le regard
     ================================================================== */
  if (finePointer && !reducedMotion) {
    document.querySelectorAll("[data-tilt]").forEach(function (card) {
      var photo = card.querySelector(".podium-photo");
      card.addEventListener("mousemove", function (event) {
        var rect = card.getBoundingClientRect();
        var relX = (event.clientX - rect.left) / rect.width - 0.5;
        var relY = (event.clientY - rect.top) / rect.height - 0.5;
        if (photo) {
          photo.style.transform =
            "perspective(900px) rotateY(" + (relX * 5).toFixed(2) + "deg) rotateX(" +
            (-relY * 5).toFixed(2) + "deg)";
        }
      });
      card.addEventListener("mouseleave", function () {
        if (photo) photo.style.transform = "";
      });
    });
  }

  /* ==================================================================
     9. Aperçu flottant des catégories (suit le curseur)
     ================================================================== */
  var indexRows = document.querySelectorAll("[data-preview]");
  if (indexRows.length > 0 && finePointer && !reducedMotion) {
    var preview = document.createElement("div");
    preview.className = "index-preview";
    preview.setAttribute("aria-hidden", "true");
    var previewImg = document.createElement("img");
    previewImg.alt = "";
    preview.appendChild(previewImg);
    document.body.appendChild(preview);

    var pvX = 0;
    var pvY = 0;
    var pvTX = 0;
    var pvTY = 0;

    (function previewLoop() {
      pvX += (pvTX - pvX) * 0.14;
      pvY += (pvTY - pvY) * 0.14;
      preview.style.left = pvX.toFixed(1) + "px";
      preview.style.top = pvY.toFixed(1) + "px";
      window.requestAnimationFrame(previewLoop);
    })();

    indexRows.forEach(function (row) {
      row.addEventListener("mouseenter", function (event) {
        previewImg.src = row.getAttribute("data-preview");
        pvX = pvTX = event.clientX;
        pvY = pvTY = event.clientY;
        preview.classList.add("is-shown");
      });
      row.addEventListener("mousemove", function (event) {
        pvTX = event.clientX;
        pvTY = event.clientY;
      });
      row.addEventListener("mouseleave", function () {
        preview.classList.remove("is-shown");
      });
    });
  }

  /* ==================================================================
     10. Menu mobile
     ================================================================== */
  var menuButton = document.getElementById("mobile-menu-button");
  var mobileMenu = document.getElementById("mobile-menu");

  if (menuButton && mobileMenu) {
    var openIcon = menuButton.querySelector(".icon-open");
    var closeIcon = menuButton.querySelector(".icon-close");

    var setMenuState = function (open) {
      mobileMenu.classList.toggle("is-open", open);
      document.body.classList.toggle("menu-open", open);
      if (openIcon) openIcon.classList.toggle("hidden", open);
      if (closeIcon) closeIcon.classList.toggle("hidden", !open);
      menuButton.setAttribute("aria-expanded", open ? "true" : "false");
      menuButton.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
      // Le burger reste au-dessus du rideau plein écran.
      menuButton.style.zIndex = open ? "500" : "";
    };

    menuButton.addEventListener("click", function () {
      setMenuState(!mobileMenu.classList.contains("is-open"));
    });

    mobileMenu.addEventListener("click", function (event) {
      if (event.target.closest("a")) setMenuState(false);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") setMenuState(false);
    });
  }

  /* ==================================================================
     11. Galerie produit : vignettes avec fondu
     ================================================================== */
  var mainImage = document.getElementById("main-product-image");
  if (mainImage) {
    document.querySelectorAll(".thumbnail").forEach(function (button) {
      button.addEventListener("click", function () {
        var src = button.getAttribute("data-image-src");
        var alt = button.getAttribute("data-image-alt");
        if (!src) return;
        document.querySelectorAll(".thumbnail").forEach(function (thumb) {
          thumb.classList.remove("is-active");
        });
        button.classList.add("is-active");

        mainImage.classList.add("is-swapping");
        var swapImage = new Image();
        swapImage.onload = function () {
          mainImage.src = src;
          if (alt) mainImage.alt = alt;
          window.requestAnimationFrame(function () {
            mainImage.classList.remove("is-swapping");
          });
        };
        swapImage.onerror = function () {
          mainImage.src = src;
          if (alt) mainImage.alt = alt;
          mainImage.classList.remove("is-swapping");
        };
        swapImage.src = src;
      });
    });
  }

  /* ==================================================================
     11 bis. Fondu des photos à la fin du chargement
     ------------------------------------------------------------------
     Les cartes gardent un tissu beige en fond tant que l'image n'est
     pas prête : plus jamais de dalle sombre « vide » pendant le
     chargement, et l'apparition se fait en douceur.
     ================================================================== */
  var mediaImages = document.querySelectorAll(".card-media img, .ranking-thumb img");
  if (mediaImages.length > 0) {
    mediaImages.forEach(function (img) {
      var mark = function () { img.classList.add("is-loaded"); };
      if (img.complete && img.naturalWidth > 0) {
        mark();
      } else {
        img.addEventListener("load", mark);
        img.addEventListener("error", function () {
          // Image introuvable : le squelette tissu reste affiché.
          img.classList.add("is-broken");
        });
      }
    });
  }

  /* ==================================================================
     12. Formulaire de contact : prépare le message WhatsApp
     ================================================================== */
  var whatsappForm = document.getElementById("whatsapp-form");
  if (whatsappForm) {
    whatsappForm.addEventListener("submit", function (event) {
      event.preventDefault();
      var number = whatsappForm.getAttribute("data-whatsapp-number") || "";
      var nameField = whatsappForm.querySelector("#wf-name");
      var messageField = whatsappForm.querySelector("#wf-message");
      if (!number || !messageField) return;

      var name = nameField ? nameField.value.trim() : "";
      var message = messageField.value.trim();
      var fullMessage =
        (name ? "Bonjour, je suis " + name + ". " : "Bonjour, ") +
        message;

      var url =
        "https://wa.me/" + number + "?text=" +
        encodeURIComponent(fullMessage);

      window.open(url, "_blank", "noopener");

      var status = document.getElementById("whatsapp-form-status");
      if (status) status.classList.remove("hidden");
    });
  }

  /* ==================================================================
     13. Compteurs animés (bande de chiffres de l'accueil)
     ================================================================== */
  var counters = document.querySelectorAll("[data-count]");
  if (counters.length > 0) {
    var animateCount = function (element) {
      var target = parseFloat(element.getAttribute("data-count")) || 0;
      var decimals = parseInt(element.getAttribute("data-decimals") || "0", 10);
      var duration = 1500;
      var start = null;
      var render = function (value) {
        if (decimals > 0) {
          element.textContent = value.toFixed(decimals).replace(".", ",");
        } else {
          element.textContent = String(Math.round(value));
        }
      };
      if (reducedMotion) {
        render(target);
        return;
      }
      var tick = function (ts) {
        if (!start) start = ts;
        var progress = Math.min((ts - start) / duration, 1);
        // ease-out expo : départ rapide, arrivée douce
        var eased = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
        render(target * eased);
        if (progress < 1) window.requestAnimationFrame(tick);
        else render(target);
      };
      window.requestAnimationFrame(tick);
    };

    if ("IntersectionObserver" in window) {
      var countObserver = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              animateCount(entry.target);
              countObserver.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.4 }
      );
      counters.forEach(function (element) {
        countObserver.observe(element);
      });
    } else {
      counters.forEach(animateCount);
    }
  }

  /* ==================================================================
     14. Vidéos : lecture uniquement quand visibles, pause hors écran
     ================================================================== */
  var lazyVideos = document.querySelectorAll("video[data-autoplay-when-visible]");
  if (lazyVideos.length > 0 && "IntersectionObserver" in window) {
    var videoObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          var video = entry.target;
          if (entry.isIntersecting) {
            var attempt = video.play();
            if (attempt && attempt.catch) attempt.catch(function () {
              /* autoplay refusé : la poster reste affichée */
            });
          } else {
            video.pause();
          }
        });
      },
      { threshold: 0.35 }
    );
    lazyVideos.forEach(function (video) {
      videoObserver.observe(video);
    });
    document.addEventListener("visibilitychange", function () {
      lazyVideos.forEach(function (video) {
        if (document.hidden) video.pause();
      });
    });
  }

  /* ==================================================================
     15. Carrousel de témoignages (scroll-snap + autoplay discret)
     ================================================================== */
  var testiTrack = document.getElementById("testimonials-track");
  if (testiTrack) {
    var slides = testiTrack.querySelectorAll(".testimonial");
    var dotsBox = document.getElementById("testi-dots");
    var prevArrow = document.getElementById("testi-prev");
    var nextArrow = document.getElementById("testi-next");
    var autoTimer = null;
    var hovered = false;

    var slideIndexFromCenter = function () {
      var center = testiTrack.scrollLeft + testiTrack.clientWidth / 2;
      var best = 0;
      var bestDistance = Infinity;
      slides.forEach(function (slide, index) {
        var slideCenter = slide.offsetLeft + slide.offsetWidth / 2;
        var distance = Math.abs(slideCenter - center);
        if (distance < bestDistance) {
          bestDistance = distance;
          best = index;
        }
      });
      return best;
    };

    var goTo = function (index) {
      if (slides.length === 0) return;
      var clamped = (index + slides.length) % slides.length;
      var slide = slides[clamped];
      // Défilement strictement horizontal : scrollIntoView pourrait sinon
      // déplacer la page entière verticalement vers le carrousel.
      var targetLeft =
        slide.offsetLeft - (testiTrack.clientWidth - slide.offsetWidth) / 2;
      testiTrack.scrollTo({
        left: Math.max(targetLeft, 0),
        behavior: reducedMotion ? "auto" : "smooth",
      });
    };

    if (dotsBox && slides.length > 1) {
      slides.forEach(function (_slide, index) {
        var dot = document.createElement("button");
        dot.type = "button";
        dot.setAttribute("aria-label", "Aller au témoignage " + (index + 1));
        dot.addEventListener("click", function () {
          goTo(index);
        });
        dotsBox.appendChild(dot);
      });
    }

    var syncDots = function () {
      if (!dotsBox) return;
      var current = slideIndexFromCenter();
      dotsBox.querySelectorAll("button").forEach(function (dot, index) {
        dot.classList.toggle("is-active", index === current);
      });
    };
    testiTrack.addEventListener("scroll", syncDots, { passive: true });
    syncDots();

    if (prevArrow) prevArrow.addEventListener("click", function () { goTo(slideIndexFromCenter() - 1); });
    if (nextArrow) nextArrow.addEventListener("click", function () { goTo(slideIndexFromCenter() + 1); });

    if (slides.length > 1 && !reducedMotion) {
      var startAuto = function () {
        if (autoTimer) return;
        autoTimer = window.setInterval(function () {
          if (!hovered && !document.hidden) {
            goTo(slideIndexFromCenter() + 1);
          }
        }, 5200);
      };
      var stopAuto = function () {
        if (autoTimer) {
          window.clearInterval(autoTimer);
          autoTimer = null;
        }
      };
      testiTrack.addEventListener("mouseenter", function () { hovered = true; });
      testiTrack.addEventListener("mouseleave", function () { hovered = false; });
      testiTrack.addEventListener("focusin", stopAuto);
      testiTrack.addEventListener("focusout", startAuto);
      startAuto();
    }
  }

  /* ==================================================================
     16. Année courante dans le pied de page
     ================================================================== */
  var yearElement = document.getElementById("current-year");
  if (yearElement) {
    yearElement.textContent = String(new Date().getFullYear());
  }
})();
