/* Steam 游戏汉化工程库 · 轻量交互（无依赖） */
(function () {
  "use strict";

  var header = document.getElementById("siteHeader");
  var nav = document.getElementById("siteNav");
  var navToggle = document.getElementById("navToggle");

  /* 顶部导航：滚动后加一点阴影 */
  function onScroll() {
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 12);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* 移动端菜单 */
  function setMenu(open) {
    if (!nav || !navToggle) return;
    nav.classList.toggle("is-open", open);
    navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    navToggle.setAttribute("aria-label", open ? "关闭导航菜单" : "打开导航菜单");
  }
  if (nav && navToggle) {
    navToggle.addEventListener("click", function () {
      setMenu(!nav.classList.contains("is-open"));
    });
    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () { setMenu(false); });
    });
    document.addEventListener("click", function (event) {
      if (!nav.classList.contains("is-open")) return;
      if (nav.contains(event.target) || navToggle.contains(event.target)) return;
      setMenu(false);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") setMenu(false);
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 900) setMenu(false);
    });
  }

  /* 工程筛选：档位按钮 + 关键词搜索 */
  var grid = document.getElementById("projectsGrid");
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".project-card"));
  var buttons = Array.prototype.slice.call(document.querySelectorAll(".filter-btn"));
  var search = document.getElementById("projectSearch");
  var resultCount = document.getElementById("resultCount");
  var emptyState = document.getElementById("emptyState");
  var activeTier = "all";

  function normalize(text) {
    var value = String(text || "").toLowerCase();
    if (typeof value.normalize === "function") {
      try { value = value.normalize("NFKC"); } catch (err) { /* 旧浏览器忽略 */ }
    }
    return value.trim();
  }

  function applyFilters() {
    var query = normalize(search ? search.value : "");
    var terms = query ? query.split(/\s+/).filter(Boolean) : [];
    var visible = 0;

    cards.forEach(function (card) {
      var tierOk = activeTier === "all" || card.getAttribute("data-tier") === activeTier;
      var haystack = normalize((card.getAttribute("data-search") || "") + " " + card.textContent);
      var queryOk = terms.every(function (term) { return haystack.indexOf(term) !== -1; });
      var show = tierOk && queryOk;
      card.hidden = !show;
      if (show) visible += 1;
    });

    if (resultCount) {
      var text;
      if (!query && activeTier === "all") {
        text = "显示全部 " + visible + " 个工程";
      } else if (query && activeTier === "all") {
        text = "搜索「" + (search ? search.value.trim() : "") + "」 · 找到 " + visible + " 个工程";
      } else if (query) {
        text = "在 " + activeTier + " 档里搜索「" + (search ? search.value.trim() : "") + "」 · 找到 " + visible + " 个工程";
      } else {
        text = "只看 " + activeTier + " 档 · 共 " + visible + " 个工程";
      }
      resultCount.textContent = text;
    }
    if (emptyState) emptyState.hidden = visible !== 0;
  }

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      activeTier = button.getAttribute("data-tier") || "all";
      buttons.forEach(function (item) {
        var active = item === button;
        item.classList.toggle("is-active", active);
        item.setAttribute("aria-selected", active ? "true" : "false");
      });
      applyFilters();
    });
  });

  if (search) {
    search.addEventListener("input", applyFilters);
    search.addEventListener("search", applyFilters);
  }
  applyFilters();
})();
