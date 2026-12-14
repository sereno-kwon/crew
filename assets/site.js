/* crew.rubisupply.com behaviour (promo.rubisupply.com, bike.rubiworkshop.com assets/site.js 그대로). Every page works without this file;
   it only adds hotspots, the part zoom viewer, gallery arrows, the active model-bar tab and GA4 events. */
(function(){
  /* Hotspots: .hot[data-f][data-x][data-y] inside a plate, paired with .flist button[data-f] */
  document.querySelectorAll('[data-hotspots]').forEach(function(root){
    var hots = root.querySelectorAll('.hot'), btns = root.querySelectorAll('.flist button');
    hots.forEach(function(h){ h.style.left = h.dataset.x + '%'; h.style.top = h.dataset.y + '%'; });
    function set(i){
      hots.forEach(function(h){ h.classList.toggle('on', +h.dataset.f === i); });
      btns.forEach(function(b){ var on = +b.dataset.f === i; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
    }
    hots.forEach(function(h){ h.addEventListener('click', function(){ set(+h.dataset.f); }); });
    btns.forEach(function(b){ b.addEventListener('click', function(){ set(+b.dataset.f); }); });
  });

  /* Galleries: [data-gallery] with .gallery, [data-prev], [data-next], .gcount */
  document.querySelectorAll('[data-gallery]').forEach(function(root){
    var g = root.querySelector('.gallery'), c = root.querySelector('.gcount');
    if (!g) return;
    function step(){ var p = g.querySelector('.plate'); return p ? p.getBoundingClientRect().width + 16 : 300; }
    var prev = root.querySelector('[data-prev]'), next = root.querySelector('[data-next]');
    if (prev) prev.addEventListener('click', function(){ g.scrollBy({ left: -step(), behavior: 'smooth' }); });
    if (next) next.addEventListener('click', function(){ g.scrollBy({ left: step(), behavior: 'smooth' }); });
    if (c) g.addEventListener('scroll', function(){
      var n = g.children.length, i = Math.min(n, Math.round(g.scrollLeft / step()) + 1);
      c.textContent = i + ' / ' + n;
    }, { passive: true });
  });

  /* Zoom viewer: [data-zoom] roots holding a[data-z] links (numbered hotspots and part lists).
     Without JS the links simply open the detail photo. */
  var zroots = document.querySelectorAll('[data-zoom]');
  if (zroots.length) {
    var zv = document.createElement('div');
    zv.className = 'zv'; zv.setAttribute('role', 'dialog'); zv.setAttribute('aria-modal', 'true'); zv.setAttribute('aria-label', '부품 확대 보기');
    zv.innerHTML = '<button type="button" class="x" aria-label="닫기">&times;</button><div class="stage"><img alt=""></div>' +
      '<div class="bar"><button type="button" class="pv" aria-label="이전 부품">&larr;</button><div class="cap"><span class="n"></span><span class="t"></span><span class="s"></span><span class="h">사진을 누르면 더 크게 볼 수 있습니다</span></div><button type="button" class="nx" aria-label="다음 부품">&rarr;</button></div>';
    document.body.appendChild(zv);
    var zimg = zv.querySelector('img'), zst = zv.querySelector('.stage'), zcap = zv.querySelector('.cap');
    var zitems = [], zi = 0, zlast = null;
    function pad(n){ return (n < 10 ? '0' : '') + n; }
    function collect(root){
      var seen = {}, out = [];
      root.querySelectorAll('a[data-z]').forEach(function(a){
        var k = a.dataset.z; if (seen[k]) return; seen[k] = 1;
        out.push({ z: +k, src: a.getAttribute('href'), t: a.dataset.zt || '', s: a.dataset.zs || '', alt: a.dataset.zalt || '' });
      });
      return out.sort(function(x, y){ return x.z - y.z; });
    }
    function show(k){
      zi = (k + zitems.length) % zitems.length;
      var it = zitems[zi];
      zv.classList.remove('zoomed'); zimg.style.transformOrigin = '50% 50%';
      zimg.src = it.src; zimg.alt = it.alt;
      zcap.querySelector('.n').textContent = pad(it.z) + ' / ' + pad(zitems.length);
      zcap.querySelector('.t').textContent = it.t;
      zcap.querySelector('.s').textContent = it.s;
    }
    function zclose(){
      zv.classList.remove('open', 'zoomed'); document.documentElement.style.overflow = '';
      zimg.removeAttribute('src'); if (zlast) zlast.focus();
    }
    zroots.forEach(function(root){
      root.addEventListener('click', function(e){
        var a = e.target.closest && e.target.closest('a[data-z]');
        if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        zitems = collect(root); zlast = a;
        var k = 0; zitems.forEach(function(it, n){ if (it.z === +a.dataset.z) k = n; });
        show(k); zv.classList.add('open'); document.documentElement.style.overflow = 'hidden';
        zv.querySelector('.x').focus();
        if (window.GA_ID && typeof gtag === 'function') gtag('event', 'image_view', { gallery: root.id || 'zoom', part: a.dataset.zt || '' });
      });
    });
    function origin(e){
      var r = zimg.getBoundingClientRect();
      zimg.style.transformOrigin = ((e.clientX - r.left) / r.width * 100) + '% ' + ((e.clientY - r.top) / r.height * 100) + '%';
    }
    zst.addEventListener('click', function(e){ origin(e); zv.classList.toggle('zoomed'); });
    zst.addEventListener('mousemove', function(e){ if (zv.classList.contains('zoomed')) origin(e); });
    zv.querySelector('.x').addEventListener('click', zclose);
    zv.querySelector('.pv').addEventListener('click', function(){ show(zi - 1); });
    zv.querySelector('.nx').addEventListener('click', function(){ show(zi + 1); });
    document.addEventListener('keydown', function(e){
      if (!zv.classList.contains('open')) return;
      if (e.key === 'Escape') zclose();
      else if (e.key === 'ArrowLeft') show(zi - 1);
      else if (e.key === 'ArrowRight') show(zi + 1);
    });
  }

  /* Model bar: highlight the tab of the section in view */
  var links = document.querySelectorAll('.tabs a[href^="#"]');
  if (links.length && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){
        if (!e.isIntersecting) return;
        links.forEach(function(a){
          var on = a.getAttribute('href') === '#' + e.target.id;
          a.classList.toggle('on', on);
          if (on && a.parentNode.scrollWidth > a.parentNode.clientWidth) a.parentNode.scrollTo({ left: a.offsetLeft - 16, behavior: 'smooth' });
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    links.forEach(function(a){ var s = document.getElementById(a.getAttribute('href').slice(1)); if (s) io.observe(s); });
  }
})();

/* GA4 events (shared across Rubi Company brand sites). Sends nothing while GA_ID is empty.
   section_view, consulting_click, model_click, dealer_click, social_click, image_view */
(function(){
  function track(name, params){ if (window.GA_ID && typeof gtag === 'function') gtag('event', name, params || {}); }
  function where(a){
    if (a.getAttribute('data-ga')) return a.getAttribute('data-ga');
    if (a.closest('header')) return 'header';
    if (a.closest('.modelbar')) return 'modelbar';
    if (a.closest('footer')) return 'footer';
    var s = a.closest('section[id], [data-sec][id]');
    return s ? s.id : 'other';
  }
  if ('IntersectionObserver' in window) {
    var seen = {};
    var io = new IntersectionObserver(function(es){ es.forEach(function(e){
      var id = e.target.id;
      if (!e.isIntersecting || seen[id] || !window.GA_ID) return;
      seen[id] = 1; track('section_view', { section_name: id });
    }); }, { rootMargin: '-40% 0px -55% 0px' });
    document.querySelectorAll('section[id], [data-sec][id]').forEach(function(s){ io.observe(s); });
  }
  document.addEventListener('click', function(e){
    var t = e.target, a = t.closest && t.closest('a');
    if (a) {
      var href = a.getAttribute('href') || '';
      if (a.hasAttribute('data-consult') || /rubiworkshop\.com\/models/.test(href)) return track('consulting_click', { link_location: where(a), model: document.body.getAttribute('data-model') || '' });
      if (a.closest('.models')) return track('model_click', { model: a.getAttribute('data-model') || href });
      if (/rubisupply\.com/.test(href)) return track('dealer_click', { link_location: where(a) });
      var m = href.match(/instagram|kakao|youtube/);
      if (m) track('social_click', { network: m[0], link_location: where(a) });
      return;
    }
    var g = t.closest && t.closest('[data-gallery]');
    if (g && t.closest('figure')) track('image_view', { gallery: g.getAttribute('data-gallery') || 'gallery' });
  }, true);
})();
