/* crew.rubisupply.com 공동구매 신청서.
   [data-order] 안의 수량을 합산해 합계, 정상가 대비 차액, 최소 주문 금액 충족 여부를 보여주고
   카카오톡 채널에 붙여 넣을 신청 문구를 만듭니다. 자바스크립트가 없으면 빈 신청 양식 문구가 그대로 보입니다.
   구성 예의 a[data-kit] 를 누르면 그 수량이 신청서에 담깁니다 (맛이 여러 개인 품목은 고르게 나눔). */
(function(){
  var form = document.querySelector('[data-order]');
  if (!form) return;
  var min = +form.dataset.min || 0;
  var title = form.dataset.title || '크루 공동구매 신청';
  var rows = [].slice.call(form.querySelectorAll('tr[data-sku]'));
  var out = function(k){ return form.querySelector('[data-o="' + k + '"]'); };
  var ta = form.querySelector('textarea');
  var state = form.querySelector('.ob-state');
  var copied = form.querySelector('.ob-copied');
  function won(n){ return n.toLocaleString('ko-KR') + '원'; }
  function field(name){ var el = form.querySelector('[name="' + name + '"]'); return el ? el.value.trim() : ''; }
  function qty(r){ var v = parseInt(r.querySelector('input').value, 10); return isNaN(v) || v < 0 ? 0 : v; }

  function update(){
    var sum = 0, list = 0, n = 0, lines = [];
    rows.forEach(function(r){
      var q = qty(r), p = +r.dataset.price, l = +r.dataset.list;
      var sub = q * p;
      r.querySelector('td.s').textContent = q ? won(sub) : '';
      if (!q) return;
      sum += sub; list += q * l; n += q;
      lines.push('· ' + r.dataset.name + ' ' + q + r.dataset.unit + ' (' + won(sub) + ')');
    });
    out('sum').textContent = won(sum);
    out('list').textContent = won(list);
    out('save').textContent = list > sum ? '− ' + won(list - sum) : '0원';
    out('count').textContent = n ? n + '개' : '0개';
    if (!n) { state.textContent = '수량을 넣으면 합계가 계산됩니다. 크루 합산 ' + won(min) + ' 이상부터 신청하실 수 있습니다.'; state.className = 'ob-state'; }
    else if (sum < min) { state.textContent = '최소 주문 금액까지 ' + won(min - sum) + ' 남았습니다.'; state.className = 'ob-state'; }
    else { state.textContent = '최소 주문 금액(' + won(min) + ')을 넘었습니다. 아래 문구를 카카오톡 채널로 보내 주세요.'; state.className = 'ob-state ok'; }
    var crew = field('crew'), people = field('people');
    ta.value = [
      '[' + title + ']',
      '크루 이름: ' + crew,
      '크루 인원: ' + (people ? people + '명' : ''),
      '신청자 이름, 연락처: ',
      '받으실 주소: ',
      '',
      '주문 품목',
      lines.length ? lines.join('\n') : '· (품목과 수량)',
      '',
      '합계(공동구매가): ' + won(sum)
    ].join('\n');
  }

  function copy(){
    var text = ta.value;
    function done(ok){
      copied.textContent = ok ? '신청 문구를 복사했습니다. 카카오톡 채널 대화창에 붙여 넣어 주세요.' : '복사가 되지 않으면 문구를 길게 눌러 직접 복사해 주세요.';
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function(){ done(true); }, function(){ done(false); });
    } else {
      ta.select();
      try { done(document.execCommand('copy')); } catch (e) { done(false); }
    }
  }

  form.addEventListener('input', update);
  form.addEventListener('submit', function(e){ e.preventDefault(); });
  var cb = form.querySelector('[data-copy]');
  if (cb) cb.addEventListener('click', copy);
  var kk = form.querySelector('[data-kakao]');
  if (kk) kk.addEventListener('click', copy);

  /* 구성 예 담기 */
  document.querySelectorAll('a[data-kit]').forEach(function(a){
    a.addEventListener('click', function(){
      var kit; try { kit = JSON.parse(a.dataset.kit); } catch (e) { return; }
      rows.forEach(function(r){ r.querySelector('input').value = ''; });
      Object.keys(kit).forEach(function(slug){
        var rs = rows.filter(function(r){ return r.dataset.product === slug; });
        var total = kit[slug], k = rs.length;
        rs.forEach(function(r, i){ r.querySelector('input').value = Math.floor(total / k) + (i < total % k ? 1 : 0) || ''; });
      });
      var ppl = form.querySelector('[name="people"]');
      if (ppl && a.dataset.people) ppl.value = a.dataset.people;
      update();
      if (window.GA_ID && typeof gtag === 'function') gtag('event', 'kit_select', { kit: a.dataset.kitName || '' });
    });
  });

  update();
})();
