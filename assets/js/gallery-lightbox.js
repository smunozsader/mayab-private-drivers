// Mayab Private Drivers — lightbox for tour-page photo galleries ("Our Fleet"-style tap-to-enlarge)
(function () {
  "use strict";

  var overlay, imgWrap, imgEl, counterEl, prevBtn, nextBtn;
  var currentImgs = [];
  var currentIdx = 0;

  function buildOverlay() {
    overlay = document.createElement("div");
    overlay.className = "lightbox-overlay";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.innerHTML =
      '<button type="button" class="lightbox-close" aria-label="Cerrar">&times;</button>' +
      '<button type="button" class="lightbox-prev" aria-label="Anterior">&#8249;</button>' +
      '<div class="lightbox-img-wrap"><img alt=""></div>' +
      '<button type="button" class="lightbox-next" aria-label="Siguiente">&#8250;</button>' +
      '<div class="lightbox-counter"></div>';
    document.body.appendChild(overlay);

    imgWrap = overlay.querySelector(".lightbox-img-wrap");
    imgEl = overlay.querySelector("img");
    counterEl = overlay.querySelector(".lightbox-counter");
    prevBtn = overlay.querySelector(".lightbox-prev");
    nextBtn = overlay.querySelector(".lightbox-next");

    overlay.querySelector(".lightbox-close").addEventListener("click", closeLightbox);
    prevBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      showIndex(currentIdx - 1);
    });
    nextBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      showIndex(currentIdx + 1);
    });
    overlay.addEventListener("click", function (e) {
      if (e.target === overlay || e.target === imgWrap) closeLightbox();
    });
    document.addEventListener("keydown", function (e) {
      if (!overlay.classList.contains("open")) return;
      if (e.key === "Escape") closeLightbox();
      else if (e.key === "ArrowLeft") showIndex(currentIdx - 1);
      else if (e.key === "ArrowRight") showIndex(currentIdx + 1);
    });

    var touchStartX = null;
    overlay.addEventListener(
      "touchstart",
      function (e) {
        touchStartX = e.changedTouches[0].clientX;
      },
      { passive: true }
    );
    overlay.addEventListener(
      "touchend",
      function (e) {
        if (touchStartX === null) return;
        var dx = e.changedTouches[0].clientX - touchStartX;
        if (Math.abs(dx) > 40) {
          if (dx < 0) showIndex(currentIdx + 1);
          else showIndex(currentIdx - 1);
        }
        touchStartX = null;
      },
      { passive: true }
    );
  }

  function showIndex(i) {
    var n = currentImgs.length;
    currentIdx = (i + n) % n;
    var src = currentImgs[currentIdx].currentSrc || currentImgs[currentIdx].src;
    imgEl.src = src;
    imgEl.alt = currentImgs[currentIdx].alt || "";
    var multi = n > 1;
    prevBtn.style.display = multi ? "" : "none";
    nextBtn.style.display = multi ? "" : "none";
    counterEl.style.display = multi ? "" : "none";
    counterEl.textContent = currentIdx + 1 + " / " + n;
  }

  function openLightbox(imgs, idx) {
    if (!overlay) buildOverlay();
    currentImgs = imgs;
    showIndex(idx);
    overlay.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    if (!overlay) return;
    overlay.classList.remove("open");
    document.body.style.overflow = "";
  }

  function init() {
    var galleries = document.querySelectorAll(".photos");
    galleries.forEach(function (gallery) {
      var imgs = Array.prototype.slice.call(gallery.querySelectorAll("img"));
      if (!imgs.length) return;
      imgs.forEach(function (img, idx) {
        img.addEventListener("click", function () {
          openLightbox(imgs, idx);
        });
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
