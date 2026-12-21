/* Born Juicy guide pages: menu, frosted bar, phone order bar, reveal, Motion switch. Our own code, no library. */
(function (d, w) {
  var R = d.documentElement, KEY = 'bj4-calm';
  /* reveal: transform/opacity only */
  var rvs = [].slice.call(d.querySelectorAll('.rv'));
  if ('IntersectionObserver' in w) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -6% 0px' });
    rvs.forEach(function (e) { io.observe(e); });
  } else { rvs.forEach(function (e) { e.classList.add('in'); }); }
  /* menu sheet (phones) */
  var btn = d.getElementById('menuBtn'), sheet = d.getElementById('sheet');
  function setMenu(open) { sheet.classList.toggle('open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  if (btn && sheet) {
    btn.addEventListener('click', function () { setMenu(!sheet.classList.contains('open')); });
    sheet.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
  }
  /* menu turns solid once the page moves; the order bar shows after the first screen */
  var nav = d.getElementById('nav'), bar = d.getElementById('bar'), hero = d.querySelector('.phero'), q = 0;
  function onScroll() {
    q = 0;
    var y = w.scrollY || w.pageYOffset || 0;
    if (nav) nav.classList.toggle('solid', y > 24);
    if (bar && hero) {
      var on = hero.getBoundingClientRect().bottom < (w.innerHeight || 0) * 0.5;
      if (on !== bar.classList.contains('show')) { bar.classList.toggle('show', on); bar.setAttribute('aria-hidden', on ? 'false' : 'true'); [].forEach.call(bar.querySelectorAll('a'), function (a) { a.tabIndex = on ? 0 : -1; }); }
    }
  }
  w.addEventListener('scroll', function () { if (!q) q = requestAnimationFrame(onScroll); }, { passive: true });
  onScroll();
  /* Motion switch: the same choice as on the homepage (stored on this device) */
  var mot = d.getElementById('mot');
  function paint() { var calm = R.classList.contains('calm'); if (mot) { mot.setAttribute('aria-pressed', calm ? 'false' : 'true'); mot.textContent = 'Motion: ' + (calm ? 'off' : 'on'); } if (calm) rvs.forEach(function (e) { e.classList.add('in'); }); }
  if (mot) mot.addEventListener('click', function () { var calm = !R.classList.contains('calm'); R.classList.toggle('calm', calm); try { localStorage.setItem(KEY, calm ? '1' : '0'); } catch (e) {} paint(); });
  paint();
  /* shop closure: the same dates as the homepage. The notice leaves, and the usual hours come back, at midnight of 28 Dec in Singapore, even on a page left open */
  (function () {
    var END = Date.parse('2026-12-28T00:00:00+08:00'), days = [].slice.call(d.querySelectorAll('[data-days]'));
    function paintClosed() {
      var now = new Date(), t = now.getTime(), sg = new Date(t + now.getTimezoneOffset() * 60000 + 8 * 3600000);
      var re = t >= END; if (R.classList.contains('reopened') !== re) R.classList.toggle('reopened', re);
      var shut = t >= Date.parse('2026-12-09T00:00:00+08:00') && !re;
      var n = shut && sg.getFullYear() === 2026 && sg.getMonth() === 11 ? 28 - sg.getDate() : 0, dt = n > 1 ? ', in ' + n + ' days' : n === 1 ? ', tomorrow' : '';
      days.forEach(function (e) { if (e.textContent !== dt) e.textContent = dt; });
    }
    paintClosed(); setInterval(paintClosed, 60000);
    var left = END - Date.now(); if (left > 0 && left < 2e9) setTimeout(paintClosed, left + 40);
    d.addEventListener('visibilitychange', function () { if (!d.hidden) paintClosed(); });
  })();
})(document, window);
