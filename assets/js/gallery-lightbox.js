// Mayab Private Drivers — lightbox for tour-page photo galleries ("Our Fleet"-style tap-to-enlarge)
// Phones: pinch to zoom in/out, drag to move a zoomed photo, double-tap to zoom, swipe to change photo.
// Desktop: arrows / keyboard, double-click or mouse wheel (trackpad pinch) to zoom, drag to move.
(function () {
  "use strict";

  var MAX_SCALE = 4;
  var DOUBLE_TAP_SCALE = 2.5;

  var overlay, imgWrap, imgEl, counterEl, prevBtn, nextBtn;
  var currentImgs = [];
  var currentIdx = 0;

  // Zoom state: transform = translate(tx, ty) scale(scale), origin at the image centre.
  var scale = 1, tx = 0, ty = 0;
  var base = null; // image box at scale 1: {cx, cy, w, h}
  var suppressClick = false;

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function isZoomed() {
    return scale > 1.01;
  }

  function measureBase() {
    var prev = imgEl.style.transform;
    imgEl.style.transform = "none";
    var r = imgEl.getBoundingClientRect();
    imgEl.style.transform = prev;
    base = { cx: r.left + r.width / 2, cy: r.top + r.height / 2, w: r.width, h: r.height };
  }

  // Keep a zoomed photo from being dragged off screen.
  function limitPan() {
    if (!base || scale <= 1) { tx = 0; ty = 0; return; }
    var vw = overlay.clientWidth, vh = overlay.clientHeight;
    var mx = Math.max(0, (base.w * scale - vw) / 2);
    var my = Math.max(0, (base.h * scale - vh) / 2);
    var offX = vw / 2 - base.cx, offY = vh / 2 - base.cy;
    tx = clamp(tx, offX - mx, offX + mx);
    ty = clamp(ty, offY - my, offY + my);
  }

  function apply(animate) {
    imgEl.style.transition = animate ? "transform .22s ease" : "none";
    imgEl.style.transform =
      scale === 1 && tx === 0 && ty === 0
        ? ""
        : "translate(" + tx + "px," + ty + "px) scale(" + scale + ")";
    overlay.classList.toggle("zoomed", isZoomed());
  }

  // Zoom to newScale keeping the screen point (px, py) still.
  function zoomAt(newScale, px, py, animate) {
    if (!base) measureBase();
    newScale = clamp(newScale, 1, MAX_SCALE);
    var qx = (px - base.cx - tx) / scale;
    var qy = (py - base.cy - ty) / scale;
    scale = newScale;
    tx = px - base.cx - scale * qx;
    ty = py - base.cy - scale * qy;
    limitPan();
    apply(animate);
  }

  function zoomOut(animate) {
    scale = 1; tx = 0; ty = 0;
    if (imgEl) apply(animate);
  }

  function resetZoom() {
    base = null;
    zoomOut(false);
  }

  function blockNextClick() {
    suppressClick = true;
    setTimeout(function () { suppressClick = false; }, 400);
  }

  function buildOverlay() {
    overlay = document.createElement("div");
    overlay.className = "lightbox-overlay";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.innerHTML =
      '<button type="button" class="lightbox-close" aria-label="Cerrar">&times;</button>' +
      '<button type="button" class="lightbox-prev" aria-label="Anterior">&#8249;</button>' +
      '<div class="lightbox-img-wrap"><img alt="" draggable="false"></div>' +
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
      if (suppressClick) { suppressClick = false; return; }
      if (isZoomed()) return; // a tap on a zoomed photo never closes it
      if (e.target === overlay || e.target === imgWrap) closeLightbox();
    });
    document.addEventListener("keydown", function (e) {
      if (!overlay.classList.contains("open")) return;
      if (e.key === "Escape") closeLightbox();
      else if (e.key === "ArrowLeft") showIndex(currentIdx - 1);
      else if (e.key === "ArrowRight") showIndex(currentIdx + 1);
    });
    window.addEventListener("resize", function () {
      if (overlay.classList.contains("open")) resetZoom();
    });

    setupTouch();
    setupMouse();
  }

  // ---------- Touch: pinch, pan, double-tap, swipe ----------
  function setupTouch() {
    var mode = null; // "pinch" | "pan" | "swipe"
    var startDist = 1, startScale = 1, anchor = null;
    var panStart = null, panT0 = null;
    var swipeStartX = 0, swipeStartY = 0, moved = false, hadMulti = false;
    var lastTap = 0, lastTapX = 0, lastTapY = 0;

    function dist(a, b) {
      var dx = a.clientX - b.clientX, dy = a.clientY - b.clientY;
      return Math.sqrt(dx * dx + dy * dy);
    }
    function mid(a, b) {
      return { x: (a.clientX + b.clientX) / 2, y: (a.clientY + b.clientY) / 2 };
    }
    function onButton(e) {
      var t = e.target;
      return t && t.closest && t.closest("button");
    }
    function startPinch(e) {
      var a = e.touches[0], b = e.touches[1];
      if (!base || !isZoomed()) measureBase();
      mode = "pinch";
      hadMulti = true;
      moved = true;
      startDist = dist(a, b) || 1;
      startScale = scale;
      var m = mid(a, b);
      // The photo point under the fingers follows them.
      anchor = { qx: (m.x - base.cx - tx) / scale, qy: (m.y - base.cy - ty) / scale };
    }
    function startPan(t) {
      mode = "pan";
      panStart = { x: t.clientX, y: t.clientY };
      panT0 = { x: tx, y: ty };
    }

    overlay.addEventListener(
      "touchstart",
      function (e) {
        if (onButton(e)) return;
        if (e.touches.length >= 2) {
          e.preventDefault();
          startPinch(e);
          return;
        }
        var t = e.touches[0];
        moved = false;
        hadMulti = false;
        if (isZoomed()) {
          startPan(t);
        } else {
          mode = "swipe";
          swipeStartX = t.clientX;
          swipeStartY = t.clientY;
        }
      },
      { passive: false }
    );

    overlay.addEventListener(
      "touchmove",
      function (e) {
        if (!mode) return;
        e.preventDefault(); // the page behind never scrolls or zooms
        if (mode === "pinch" && e.touches.length >= 2) {
          var a = e.touches[0], b = e.touches[1];
          var m = mid(a, b);
          scale = clamp(startScale * (dist(a, b) / startDist), 1, MAX_SCALE);
          tx = m.x - base.cx - scale * anchor.qx;
          ty = m.y - base.cy - scale * anchor.qy;
          if (scale <= 1) { tx = 0; ty = 0; }
          apply(false);
          return;
        }
        var t = e.touches[0];
        if (mode === "pan") {
          tx = panT0.x + (t.clientX - panStart.x);
          ty = panT0.y + (t.clientY - panStart.y);
          limitPan();
          apply(false);
          if (Math.abs(t.clientX - panStart.x) > 8 || Math.abs(t.clientY - panStart.y) > 8) moved = true;
        } else if (mode === "swipe") {
          if (Math.abs(t.clientX - swipeStartX) > 8 || Math.abs(t.clientY - swipeStartY) > 8) moved = true;
        }
      },
      { passive: false }
    );

    overlay.addEventListener(
      "touchend",
      function (e) {
        if (!mode) return;
        if (e.touches.length >= 2) {
          startPinch(e);
          return;
        }
        if (e.touches.length === 1) {
          // One finger lifted after a pinch: keep moving the photo with the other.
          if (isZoomed()) startPan(e.touches[0]);
          else mode = "pinch-end";
          return;
        }

        var ct = e.changedTouches[0];
        if (hadMulti) {
          if (scale < 1.05) zoomOut(true);
          else { limitPan(); apply(true); }
          blockNextClick();
        } else if (mode === "swipe" && moved) {
          var dx = ct.clientX - swipeStartX;
          var dy = ct.clientY - swipeStartY;
          if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) {
            if (dx < 0) showIndex(currentIdx + 1);
            else showIndex(currentIdx - 1);
          }
        } else if (mode === "pan" && moved) {
          blockNextClick();
        } else if (!moved) {
          // A tap: two quick taps toggle the zoom.
          var now = Date.now();
          if (
            now - lastTap < 320 &&
            Math.abs(ct.clientX - lastTapX) < 30 &&
            Math.abs(ct.clientY - lastTapY) < 30
          ) {
            e.preventDefault(); // no ghost click
            lastTap = 0;
            if (isZoomed()) {
              zoomOut(true);
            } else {
              measureBase();
              zoomAt(DOUBLE_TAP_SCALE, ct.clientX, ct.clientY, true);
            }
            blockNextClick();
          } else {
            lastTap = now;
            lastTapX = ct.clientX;
            lastTapY = ct.clientY;
          }
        }
        mode = null;
      },
      { passive: false }
    );

    overlay.addEventListener("touchcancel", function () {
      mode = null;
      if (scale < 1.05) zoomOut(false);
      else { limitPan(); apply(true); }
    });

    // iOS Safari: stop its own page zoom while the lightbox is open.
    ["gesturestart", "gesturechange", "gestureend"].forEach(function (name) {
      overlay.addEventListener(name, function (e) { e.preventDefault(); }, { passive: false });
    });
  }

  // ---------- Mouse: double-click, wheel, drag ----------
  function setupMouse() {
    var drag = null;

    imgEl.addEventListener("dblclick", function (e) {
      e.preventDefault();
      if (isZoomed()) {
        zoomOut(true);
      } else {
        measureBase();
        zoomAt(DOUBLE_TAP_SCALE, e.clientX, e.clientY, true);
      }
    });

    overlay.addEventListener(
      "wheel",
      function (e) {
        if (!overlay.classList.contains("open")) return;
        e.preventDefault();
        if (!isZoomed()) measureBase();
        var factor = Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.002));
        zoomAt(scale * factor, e.clientX, e.clientY, false);
        if (scale < 1.02) zoomOut(false);
      },
      { passive: false }
    );

    imgEl.addEventListener("mousedown", function (e) {
      if (e.button !== 0 || !isZoomed()) return;
      e.preventDefault();
      drag = { x: e.clientX, y: e.clientY, tx: tx, ty: ty, moved: false };
      overlay.classList.add("dragging");
    });
    window.addEventListener("mousemove", function (e) {
      if (!drag) return;
      tx = drag.tx + (e.clientX - drag.x);
      ty = drag.ty + (e.clientY - drag.y);
      if (Math.abs(e.clientX - drag.x) > 3 || Math.abs(e.clientY - drag.y) > 3) drag.moved = true;
      limitPan();
      apply(false);
    });
    window.addEventListener("mouseup", function () {
      if (!drag) return;
      drag = null;
      overlay.classList.remove("dragging");
    });
  }

  function showIndex(i) {
    var n = currentImgs.length;
    currentIdx = (i + n) % n;
    resetZoom();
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
    resetZoom();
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
