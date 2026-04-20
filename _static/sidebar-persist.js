/**
 * Persist sidebar <details> open/close state across page navigations.
 *
 * Strategy:
 * - Save: on every sidebar link click (before navigation starts).
 * - Restore: after window.load + setTimeout(0) to guarantee we run last.
 * - Key: link text content (stable across pages; hrefs are relative and differ).
 */
(function () {
  var KEY = "sps"; // sessionStorage key

  function eachDetail(fn) {
    var nav = document.querySelector(".bd-docs-nav");
    if (!nav) return;
    var items = nav.querySelectorAll("li.has-children");
    for (var i = 0; i < items.length; i++) {
      var a = items[i].querySelector(":scope > a");
      var d = items[i].querySelector(":scope > details");
      if (a && d) fn(a.textContent.trim(), d);
    }
  }

  function save() {
    var s = {};
    eachDetail(function (name, d) { s[name] = d.open ? 1 : 0; });
    try { sessionStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {}
  }

  function restore() {
    var raw;
    try { raw = sessionStorage.getItem(KEY); } catch (e) { return; }
    if (!raw) return;
    var s;
    try { s = JSON.parse(raw); } catch (e) { return; }
    eachDetail(function (name, d) {
      if (name in s) d.open = !!s[name];
    });
  }

  // --- Save: capture clicks on sidebar links BEFORE page unloads ---
  document.addEventListener("click", function (e) {
    var link = e.target.closest && e.target.closest(".bd-docs-nav a");
    if (link) save();
  }, true);

  // --- Restore: run as late as possible to override all theme JS ---
  window.addEventListener("load", function () {
    setTimeout(restore, 0);
  });
})();
