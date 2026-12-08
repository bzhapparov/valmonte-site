(function () {
  var d = document; d.documentElement.classList.add('js');
  // меню на телефоне
  var b = d.querySelector('.burger'), m = d.getElementById('menu');
  if (b && m) b.addEventListener('click', function () {
    var open = b.getAttribute('aria-expanded') === 'true';
    b.setAttribute('aria-expanded', String(!open)); m.hidden = open;
  });
  // фильтр линий по материалу
  var chips = d.querySelectorAll('.chip'), grid = d.getElementById('lgrid');
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      var f = c.getAttribute('data-filter');
      chips.forEach(function (x) { x.setAttribute('aria-pressed', String(x === c)); });
      grid.querySelectorAll('.lcard').forEach(function (k) { k.hidden = !(f === 'all' || k.getAttribute('data-group') === f); });
    });
  });
  // появление секций
  var els = d.querySelectorAll('.sec, .band-in, .strow');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (e) { e.classList.add('rv'); io.observe(e); });
  }
})();
