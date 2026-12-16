/**
 * crew.rubisupply.com 크루 공동구매 신청 접수 (Google Apps Script 웹 앱).
 *
 * 페이지의 신청서가 이 웹 앱으로 신청 내용을 보내면
 *   1. 제품별 단계 가격으로 금액을 다시 계산하고 (페이지에서 넘어온 금액은 쓰지 않음)
 *   2. 이 스프레드시트의 '신청' 시트에 한 줄을 쌓고
 *   3. 채널톡 팀챗 그룹에 알림을 보냅니다.
 *
 * 가격표(Prices.gs)는 저장소의 tools/build.py 가 data/programs/*.json 으로 만듭니다. 가격을 바꾸면 Prices.gs 도 다시 붙여 넣으세요.
 *
 * 스크립트 속성 (프로젝트 설정 > 스크립트 속성)
 *   CHANNEL_ACCESS_KEY     채널톡 Open API Access Key
 *   CHANNEL_ACCESS_SECRET  채널톡 Open API Access Secret
 *   CHANNEL_GROUP          알림을 받을 팀챗 그룹 이름 (예: 크루공동구매) 또는 그룹 ID 숫자
 *   CHANNEL_BOT_NAME       알림을 보내는 봇 이름 (비우면 '크루 서포트')
 *
 * 설치 순서는 README 의 '신청 접수와 채널톡 알림' 을 보세요. 배포 뒤 testNotify() 를 한 번 실행하면 팀챗에 시험 메시지가 갑니다.
 */

var SHEET_NAME = '신청';
var HEADERS = ['접수번호', '접수 일시', '프로그램', '상태', '크루 이름', '크루 인원', '신청자', '연락처', '받으실 주소',
  '입금자명', '증빙', '증빙 정보', '요청사항', '주문 내역', '합계(원)', '개인정보 동의', '채널톡 알림', '페이지', '루비서플라이 아이디'];
var TZ = 'Asia/Seoul';
var MAX_PER_HOUR = 30;   // 한 시간에 받을 수 있는 신청 수 (스팸 방지)
var MIN_SECONDS = 4;     // 페이지를 연 뒤 이보다 빨리 온 신청은 자동 입력으로 보고 버림

function doGet() {
  return HtmlService.createHtmlOutput('<p>루비서플라이 크루 서포트 신청 접수 주소입니다.</p>');
}

function doPost(e) {
  var p = (e && e.parameter) || {};
  var js = p.via === 'js';
  try {
    // 스팸: 숨긴 입력칸(website)에 값이 있거나 너무 빨리 보낸 신청은 접수한 척하고 버림
    var elapsed = (Date.now() - Number(p.t || 0)) / 1000;
    if (p.website || (p.t && elapsed < MIN_SECONDS)) return reply_(js, true, { id: '-' });
    if (!underLimit_()) return reply_(js, false, { error: '지금 신청이 많아 잠시 뒤에 다시 보내 주세요.' });

    var prog = PROGRAMS[p.program];
    if (!prog) return reply_(js, false, { error: '프로그램을 찾을 수 없습니다.' });

    var f = {
      crew: clip_(p.crew, 60), people: clip_(p.people, 6), name: clip_(p.name, 40), phone: clip_(p.phone, 30),
      address: clip_(p.address, 200), payer: clip_(p.payer, 40), receipt: clip_(p.receipt, 20),
      receiptInfo: clip_(p.receipt_info, 120), memo: clip_(p.memo, 500), member: clip_(p.member, 60), agree: p.agree === 'yes', page: clip_(p.page, 200)
    };
    var missing = [];
    if (!f.member) missing.push('루비서플라이 아이디');
    if (!f.crew) missing.push('크루 이름');
    if (!f.name) missing.push('신청자 이름');
    if (!f.phone) missing.push('연락처');
    if (!f.address) missing.push('받으실 주소');
    if (missing.length) return reply_(js, false, { error: missing.join(', ') + '을(를) 적어 주세요.' });
    if (!f.agree) return reply_(js, false, { error: '개인정보 수집과 이용에 동의해 주세요.' });

    var order = price_(prog, p);
    if (!order.lines.length) return reply_(js, false, { error: '제품 수량을 넣어 주세요.' });
    if (!order.ok) return reply_(js, false, { error: '한 제품 이상 최소 수량(' + prog.mins + ')을 채워 주세요.' });

    var lock = LockService.getScriptLock();
    lock.waitLock(15000);
    var sh, id, row;
    try {
      sh = sheet_();
      id = nextId_(sh, prog);
      var now = Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd HH:mm');
      sh.appendRow([id, now, prog.title, '접수', f.crew, f.people, f.name, "'" + f.phone, f.address, f.payer, f.receipt,
        f.receiptInfo, f.memo, order.text, order.total, '동의', '보내는 중', f.page, f.member]);
      row = sh.getLastRow();
    } finally {
      lock.releaseLock();
    }

    var sent = notify_(prog, id, f, order);
    sh.getRange(row, HEADERS.indexOf('채널톡 알림') + 1).setValue(sent);
    return reply_(js, true, { id: id, total: order.total });
  } catch (err) {
    console.error(err);
    return reply_(js, false, { error: '접수 중 문제가 생겼습니다. 카카오톡 채널로 신청해 주세요.' });
  }
}

/** 제품별 합산 수량으로 단계 가격을 정하고 금액을 계산합니다. 최소 수량에 못 미친 제품은 1단계 가격. */
function price_(prog, p) {
  var totals = {}, qty = {};
  Object.keys(p).forEach(function (k) {
    if (k.indexOf('q:') !== 0) return;
    var sku = prog.skus[k.slice(2)];
    var n = Math.floor(Number(p[k]));
    if (!sku || !(n > 0) || n > 10000) return;
    qty[k.slice(2)] = n;
    totals[sku.product] = (totals[sku.product] || 0) + n;
  });
  var lines = [], sum = 0, ok = false, tierText = [];
  prog.products.forEach(function (x) {
    var q = totals[x.slug] || 0;
    if (!q) return;
    var i = 0;
    x.tiers.forEach(function (t, n) { if (q >= t[0]) i = n; });
    var reached = q >= x.tiers[0][0];
    if (reached) ok = true;
    var price = x.tiers[i][1];
    sum += q * price;
    Object.keys(qty).forEach(function (s) {
      if (prog.skus[s].product === x.slug) lines.push(prog.skus[s].name + ' ' + qty[s] + x.unit);
    });
    tierText.push(x.ko + ' ' + q + x.unit + ' × ' + won_(price) + (reached ? ' (' + (i + 1) + '단계)' : ' (1단계 가격)'));
  });
  return { ok: ok, lines: lines, tiers: tierText, total: sum, text: lines.concat(['', '단가'], tierText).join('\n') };
}

/** 채널톡 팀챗 그룹으로 알림. 결과를 시트 '채널톡 알림' 칸에 적을 문구로 돌려줍니다. */
function notify_(prog, id, f, order) {
  var props = PropertiesService.getScriptProperties();
  var key = props.getProperty('CHANNEL_ACCESS_KEY'), secret = props.getProperty('CHANNEL_ACCESS_SECRET');
  var group = props.getProperty('CHANNEL_GROUP');
  if (!key || !secret || !group) return '설정 없음';
  var bot = props.getProperty('CHANNEL_BOT_NAME') || '크루 서포트';
  var lines = [
    '<b>[' + esc_(prog.title) + ' 신청] ' + esc_(id) + '</b>',
    '크루: ' + esc_(f.crew) + (f.people ? ' (' + esc_(f.people) + '명)' : ''),
    '신청자: ' + esc_(f.name) + ' / ' + esc_(f.phone) + ' / 루비서플라이 아이디: ' + esc_(f.member),
    '받으실 주소: ' + esc_(f.address),
    '입금자명: ' + esc_(f.payer || f.name) + ' / 증빙: ' + esc_(f.receipt || '필요 없음') + (f.receiptInfo ? ' (' + esc_(f.receiptInfo) + ')' : ''),
    '주문: ' + order.lines.map(esc_).join(', '),
    '단가: ' + order.tiers.map(esc_).join(', '),
    '<b>합계(부가세 포함): ' + won_(order.total) + '</b>'
  ];
  if (f.memo) lines.push('요청사항: ' + esc_(f.memo));
  lines.push('<link type="url" value="' + SpreadsheetApp.getActiveSpreadsheet().getUrl() + '">신청 시트 열기</link>');
  var target = /^\d+$/.test(group) ? group : '@' + encodeURIComponent(group);
  var res = UrlFetchApp.fetch('https://api.channel.io/open/v5/groups/' + target + '/messages?botName=' + encodeURIComponent(bot), {
    method: 'post',
    contentType: 'application/json',
    headers: { 'x-access-key': key, 'x-access-secret': secret },
    payload: JSON.stringify({ blocks: lines.map(function (v) { return { type: 'text', value: v }; }) }),
    muteHttpExceptions: true
  });
  var code = res.getResponseCode();
  if (code >= 200 && code < 300) return '보냄';
  console.error('channel talk ' + code + ' ' + res.getContentText());
  return '실패 ' + code;
}

/** 설정 확인용: 실행하면 팀챗 그룹에 시험 메시지가 갑니다. */
function testNotify() {
  var prog = PROGRAMS[Object.keys(PROGRAMS)[0]];
  var r = notify_(prog, 'TEST', { crew: '시험 크루', people: '10', name: '홍길동', phone: '010-0000-0000', address: '서울시 서초구 신반포로 320',
    payer: '홍길동', member: 'test', receipt: '필요 없음', receiptInfo: '', memo: '설정 확인용 시험 메시지입니다.' },
    { lines: ['시험 제품 1개'], tiers: ['시험'], total: 0 });
  Logger.log(r);
}

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(SHEET_NAME);
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
    var status = sh.getRange(2, HEADERS.indexOf('상태') + 1, 1000, 1);
    status.setDataValidation(SpreadsheetApp.newDataValidation()
      .requireValueInList(['접수', '입금 안내', '입금 확인', '출고', '완료', '취소'], true).build());
  }
  return sh;
}

function nextId_(sh, prog) {
  var day = Utilities.formatDate(new Date(), TZ, 'yyyyMMdd');
  var prefix = prog.code + '-' + day + '-';
  var n = 0;
  if (sh.getLastRow() > 1) {
    sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues().forEach(function (r) {
      if (String(r[0]).indexOf(prefix) === 0) n++;
    });
  }
  return prefix + ('00' + (n + 1)).slice(-3);
}

function underLimit_() {
  var cache = CacheService.getScriptCache();
  var k = 'n' + Utilities.formatDate(new Date(), TZ, 'yyyyMMddHH');
  var n = Number(cache.get(k) || 0) + 1;
  cache.put(k, String(n), 3700);
  return n <= MAX_PER_HOUR;
}

function reply_(js, ok, data) {
  data.ok = ok;
  if (js) return ContentService.createTextOutput(JSON.stringify(data)).setMimeType(ContentService.MimeType.JSON);
  // 자바스크립트 없이 보낸 경우: 결과를 간단한 페이지로 보여줌
  var msg = ok ? '신청이 접수되었습니다. 접수번호 ' + esc_(data.id) + '. 담당자가 확인해 입금 계좌를 안내해 드립니다.'
               : esc_(data.error) + ' 뒤로 돌아가 다시 보내 주세요.';
  return HtmlService.createHtmlOutput('<meta name="viewport" content="width=device-width,initial-scale=1"><p style="font:16px/1.6 sans-serif;padding:24px">' + msg + '</p>');
}

function clip_(v, n) { return String(v == null ? '' : v).replace(/[\u0000-\u001f]+/g, ' ').trim().slice(0, n); }
function esc_(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function won_(n) { return String(Math.round(Number(n))).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '원'; }
