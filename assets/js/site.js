(function () {
  "use strict";

  /* ---------- copy buttons ---------- */
  document.addEventListener("click", function (event) {
    var btn = event.target.closest("[data-copy]");
    if (!btn) return;
    var target = document.getElementById(btn.getAttribute("data-copy"));
    if (!target) return;
    var text = target.textContent.replace(/\s+$/, "");
    var done = function () {
      var original = btn.textContent;
      btn.textContent = "Đã copy";
      btn.classList.add("done");
      window.setTimeout(function () {
        btn.textContent = original;
        btn.classList.remove("done");
      }, 1500);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallback(text, done); });
    } else {
      fallback(text, done);
    }
  });

  function fallback(text, done) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    try { document.execCommand("copy"); done(); } catch (err) { /* noop */ }
    document.body.removeChild(area);
  }

  /* ---------- index filter ---------- */
  var list = document.getElementById("challenge-list");
  if (!list) return;

  var input = document.getElementById("filter-input");
  var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var cards = Array.prototype.slice.call(list.querySelectorAll("[data-card]"));
  var count = document.getElementById("result-count");
  var empty = document.getElementById("empty-state");
  var activeCat = "all";

  function apply() {
    var q = (input ? input.value : "").trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (card) {
      var cat = card.getAttribute("data-cat");
      var hay = card.getAttribute("data-search") || "";
      var okCat = activeCat === "all" || cat === activeCat;
      var okQ = !q || hay.indexOf(q) !== -1;
      var ok = okCat && okQ;
      card.hidden = !ok;
      if (ok) shown += 1;
    });
    if (empty) empty.hidden = shown !== 0;
    if (count) {
      count.textContent = shown === cards.length
        ? cards.length + " challenge"
        : shown + " / " + cards.length + " challenge";
    }
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      activeCat = chip.getAttribute("data-filter");
      chips.forEach(function (other) {
        other.setAttribute("aria-pressed", other === chip ? "true" : "false");
      });
      apply();
    });
  });

  if (input) {
    input.addEventListener("input", apply);
    document.addEventListener("keydown", function (event) {
      if (event.key === "/" && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {
        event.preventDefault();
        input.focus();
        input.select();
      }
      if (event.key === "Escape" && document.activeElement === input) {
        input.value = "";
        apply();
        input.blur();
      }
    });
  }

  apply();
})();
