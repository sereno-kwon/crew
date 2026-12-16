/* crew.rubisupply.com 공동구매 신청서.
   [data-order] 의 data-products(제품별 단계 가격)로 제품마다 합산 수량에 맞는 단가를 정하고,
   합계와 신청 가능 여부(한 제품 이상 최소 수량)를 보여줍니다.
   data-endpoint(Apps Script 웹 앱 주소)가 있으면 '신청서 보내기'로 바로 접수하고 접수번호를 보여줍니다.
   접수 주소가 없거나 보내기에 실패하면 카카오톡 채널에 붙여 넣을 신청 문구로 대신합니다.
   최소 수량에 못 미친 제품은 1단계 가격으로 계산합니다. 자바스크립트가 없으면 빈 신청 양식 문구가 그대로 보입니다.
   구성 예의 a[data-kit] 를 누르면 그 수량이 신청서에 담깁니다 (맛이 여러 개인 제품은 고르게 나눔). */
(function(){
  var form = document.querySelector('[data-order]');
  if (!form) return;
  var products; try { products = JSON.parse(form.dataset.products); } catch (e) { return; }
  var title = form.dataset.title || '크루 공동구매 신청';
  var rows = [].slice.call(form.querySelectorAll('tr[data-sku]'));
  var out = function(k){ return form.querySelector('[data-o="' + k + '"]'); };
  var ta = form.querySelector('#ob-msg');
  var state = form.querySelector('.ob-state');
  var copied = form.querySelector('.ob-copied');
  var steps = ['1단계', '2단계', '3단계', '4단계'];
  var endpoint = form.dataset.endpoint || '';
  var lastOk = false;
  var kakaoBox = form.querySelector('.ob-kakao');
  var result = form.querySelector('.ob-result');
  var tField = form.querySelector('[name="t"]');
  if (tField) tField.value = String(Date.now());
  function won(n){ return n.toLocaleString('ko-KR') + '원'; }
  function field(name){ var el = form.querySelector('[name="' + name + '"]'); return el ? el.value.trim() : ''; }
  function qty(r){ var v = parseInt(r.querySelector('input').value, 10); return isNaN(v) || v < 0 ? 0 : v; }
  function tier(p, q){ var i = 0; p.tiers.forEach(function(t, n){ if (q >= t[0]) i = n; }); return i; }
  function minsText(){
    return products.map(function(p){ return p.short + ' ' + p.tiers[0][0] + p.unit; }).join(', ');
  }

  function update(){
    var totals = {};
    rows.forEach(function(r){ totals[r.dataset.product] = (totals[r.dataset.product] || 0) + qty(r); });
    var sum = 0, n = 0, ok = false, tiersHtml = [], tierLines = [];
    products.forEach(function(p){
      var q = totals[p.slug] || 0, i = tier(p, q), price = p.tiers[i][1];
      if (q >= p.tiers[0][0]) ok = true;
      rows.filter(function(r){ return r.dataset.product === p.slug; }).forEach(function(r){
        var rq = qty(r);
        r.querySelector('td.p').textContent = won(price);
        r.querySelector('td.s').textContent = rq ? won(rq * price) : '';
      });
      if (!q) return;
      sum += q * price; n += q;
      var reached = q >= p.tiers[0][0];
      var label = reached ? steps[i] + ' ' + p.tiers[i][2] + '%' : '1단계 가격 적용';
      var next = p.tiers[reached ? i + 1 : 0];
      var hint = next ? (reached ? next[0] - q + p.unit + ' 더 담으면 ' + steps[i + 1] + ' ' + won(next[1]) : '최소 수량 ' + next[0] + p.unit + '까지 ' + (next[0] - q) + p.unit) : '가장 낮은 단계입니다';
      tiersHtml.push('<li><span class="t">' + p.ko + ' ' + q + p.unit + '</span><span class="v">' + won(price) + ' · ' + label + '</span><span class="h">' + hint + '</span></li>');
      tierLines.push(p.ko + ' 합계 ' + q + p.unit + ', 1' + p.unit + ' ' + won(price) + (reached ? ' (' + steps[i] + ')' : ' (1단계 가격)'));
    });
    out('tiers').innerHTML = tiersHtml.join('');
    out('sum').textContent = won(sum);
    out('count').textContent = n ? n + '개' : '0개';
    if (!n) { state.textContent = '한 제품 이상 최소 수량(' + minsText() + ')부터 신청하실 수 있습니다.'; state.className = 'ob-state'; }
    else if (!ok) { state.textContent = '아직 최소 수량을 채운 제품이 없습니다. ' + minsText() + ' 가운데 하나 이상을 채워 주세요.'; state.className = 'ob-state'; }
    else { state.textContent = endpoint ? '신청하실 수 있습니다. 신청자 정보를 넣고 신청서를 보내 주세요.' : '신청하실 수 있습니다. 아래 문구를 카카오톡 채널로 보내 주세요.'; state.className = 'ob-state ok'; }

    var lines = [];
    rows.forEach(function(r){
      var q = qty(r); if (!q) return;
      lines.push('· ' + r.dataset.name + ' ' + q + r.dataset.unit);
    });
    var receipt = field('receipt'), rinfo = field('receipt_info'), memo = field('memo');
    ta.value = [
      '[' + title + ']',
      '루비서플라이 아이디: ' + field('member'),
      '크루 이름: ' + field('crew'),
      '크루 인원: ' + (field('people') ? field('people') + '명' : ''),
      '신청자 이름, 연락처: ' + [field('name'), field('phone')].filter(Boolean).join(', '),
      '받으실 주소: ' + field('address'),
      '입금자명: ' + field('payer'),
      '증빙(세금계산서 / 현금영수증 / 필요 없음): ' + (receipt && receipt !== '필요 없음' ? receipt + (rinfo ? ', ' + rinfo : '') : receipt),
      memo ? '요청사항: ' + memo : '',
      '',
      '주문 제품',
      lines.length ? lines.join('\n') : '· (제품과 수량)',
      '',
      tierLines.join('\n'),
      '합계(공동구매가, 부가세 포함): ' + won(sum)
    ].filter(function(l, i, arr){ return !(l === '' && arr[i - 1] === ''); }).join('\n');
    lastOk = ok;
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

  function showKakao(msg){
    if (kakaoBox) kakaoBox.hidden = false;
    if (result) { result.textContent = msg; result.className = 'ob-result err'; }
  }

  function send(e){
    e.preventDefault();
    if (!endpoint) return;
    update();
    if (!lastOk) { state.scrollIntoView({ block: 'center', behavior: 'smooth' }); return; }
    if (!form.reportValidity()) return;
    var btn = form.querySelector('[data-submit]');
    btn.disabled = true; btn.textContent = '보내는 중';
    result.textContent = ''; result.className = 'ob-result';
    var body = new URLSearchParams(new FormData(form));
    body.set('via', 'js');
    fetch(endpoint, { method: 'POST', body: body })
      .then(function(r){ return r.json(); })
      .then(function(d){
        if (!d.ok) { btn.disabled = false; btn.textContent = '신청서 보내기'; result.textContent = d.error || '접수하지 못했습니다.'; result.className = 'ob-result err'; return; }
        var done = document.createElement('div');
        done.className = 'ob-done';
        done.innerHTML = '<p class="eyebrow">접수 완료</p><b></b><p class="ob-note" style="margin-top:0">신청이 접수되었습니다. 담당자가 재고와 금액을 확인해 입금 계좌를 안내해 드립니다. 접수번호를 남겨 두세요.</p>';
        done.querySelector('b').textContent = d.id;
        btn.closest('.ob-send').replaceWith(done);
        form.querySelectorAll('input, select, textarea, button').forEach(function(el){ if (!el.closest('.ob-kakao')) el.disabled = true; });
        if (window.GA_ID && typeof gtag === 'function') gtag('event', 'crew_order_submit', { program: form.dataset.title || '', value: d.total || 0 });
      })
      .catch(function(){
        btn.disabled = false; btn.textContent = '신청서 보내기';
        showKakao('신청서를 보내지 못했습니다. 아래 신청 문구를 복사해 카카오톡 채널로 보내 주세요.');
      });
  }

  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('submit', send);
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
