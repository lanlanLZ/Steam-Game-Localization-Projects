/* Steam 游戏汉化工程库 · 展示页交互（无依赖） */
(function () {
  'use strict';

  /* 顶栏阴影 */
  var header = document.querySelector('.site-header');
  function updateHeader() {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
  }
  updateHeader();
  window.addEventListener('scroll', updateHeader, { passive: true });

  /* 移动端导航 */
  var navToggle = document.getElementById('nav-toggle');
  var nav = document.getElementById('site-nav');
  function closeNav() {
    if (!nav || !navToggle) return;
    nav.classList.remove('is-open');
    navToggle.setAttribute('aria-expanded', 'false');
    navToggle.setAttribute('aria-label', '打开导航菜单');
  }

  if (navToggle && nav) {
    navToggle.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      navToggle.setAttribute('aria-label', open ? '关闭导航菜单' : '打开导航菜单');
    });
    nav.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', closeNav);
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') closeNav();
    });
    document.addEventListener('click', function (event) {
      if (!nav.contains(event.target) && !navToggle.contains(event.target)) closeNav();
    });
  }

  /* 项目筛选与搜索 */
  var cards = Array.prototype.slice.call(document.querySelectorAll('.project-card'));
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll('.filter-btn'));
  var searchInput = document.getElementById('project-search');
  var resultLine = document.getElementById('result-line');
  var emptyState = document.getElementById('empty-state');
  var grid = document.getElementById('project-grid');
  var activeTier = 'all';

  function normalize(value) {
    var text = (value || '').toString();
    if (text.normalize) text = text.normalize('NFKC');
    return text.toLowerCase().trim();
  }

  function tierTotal(tier) {
    if (tier === 'all') return cards.length;
    return cards.filter(function (card) {
      return card.getAttribute('data-tier') === tier;
    }).length;
  }

  function applyFilter() {
    var query = normalize(searchInput ? searchInput.value : '');
    var terms = query.split(/\s+/).filter(Boolean);
    var visible = 0;
    var tierCount = tierTotal(activeTier);

    cards.forEach(function (card) {
      var tierOk = activeTier === 'all' || card.getAttribute('data-tier') === activeTier;
      var haystack = normalize(card.getAttribute('data-search'));
      var queryOk = terms.every(function (term) { return haystack.indexOf(term) !== -1; });
      var show = tierOk && queryOk;
      card.hidden = !show;
      if (show) visible += 1;
    });

    if (grid) grid.classList.toggle('is-empty', visible === 0);
    if (emptyState) emptyState.hidden = visible !== 0;
    if (resultLine) {
      var scope = activeTier === 'all' ? '全部档位' : activeTier + ' 档';
      if (terms.length > 0) {
        resultLine.textContent = '找到 ' + visible + ' 个工程（' + scope + '，匹配“' + (searchInput ? searchInput.value.trim() : '') + '”）';
      } else if (activeTier === 'all') {
        resultLine.textContent = '显示全部 ' + cards.length + ' 个工程';
      } else {
        resultLine.textContent = '只看 ' + activeTier + ' 档 · 共 ' + tierCount + ' 个工程';
      }
    }
  }

  filterButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      activeTier = button.getAttribute('data-filter') || 'all';
      filterButtons.forEach(function (item) {
        var selected = item === button;
        item.classList.toggle('is-active', selected);
        item.setAttribute('aria-pressed', selected ? 'true' : 'false');
      });
      applyFilter();
    });
  });

  if (searchInput) {
    searchInput.addEventListener('input', applyFilter);
    searchInput.addEventListener('search', applyFilter);
  }
  applyFilter();

  /* 进入视口时淡入；没有 JS、旧浏览器或用户要求减少动态时直接显示 */
  var revealItems = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if ('IntersectionObserver' in window && revealItems.length > 0 && !reduceMotion) {
    document.documentElement.classList.add('reveal-ready');
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -36px 0px' });
    revealItems.forEach(function (item) { observer.observe(item); });
  } else {
    revealItems.forEach(function (item) { item.classList.add('is-visible'); });
  }
})();
