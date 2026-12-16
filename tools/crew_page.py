# -*- coding: utf-8 -*-
"""Page templates for crew.rubisupply.com (루비서플라이 크루 서포트).

자전거 크루와 동호회가 루비서플라이에 직접 신청하는 크루 서포트 프로그램 사이트입니다.
첫 프로그램은 요헤미티 크루 공동구매(/yohemite/)입니다.

- 모양과 서체는 promo.rubisupply.com, bike.rubiworkshop.com 의 assets/site.css, site.js 를 그대로 쓰고,
  크루 서포트에만 필요한 모양은 assets/crew.css, 신청서 계산은 assets/crew.js 에 있습니다.
- 프로그램마다 data/programs/<slug>.json 하나가 원본입니다. 첫 화면(index.html)의 프로그램 카드는
  그 JSON 들에서 자동으로 만듭니다.
- 공동구매 페이지의 신청 방법, 유의사항, 자주 묻는 질문 문구는 이 파일의 GB_STEPS, GB_TERMS, GB_FAQ 에 있습니다.
"""
import hashlib
import html
import json
import pathlib

SITE = "https://crew.rubisupply.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent

TEL = "02-516-8465"
KAKAO = "https://pf.kakao.com/_NFnBj/chat"
EMAIL = "help@rubi.kr"  # 개별 배송 문의 (유의사항, FAQ, 신청서 안내)
HELP = "help@rubi.kr"  # 문의 섹션, 푸터
JOIN = "https://rubisupply.com/site_join_pattern_choice"  # 루비서플라이 회원 가입 (공동구매는 회원만 신청)
SUPPLY = "https://rubisupply.com/"
INSTA = "https://www.instagram.com/rubi.supply/"

ORG = {
    "@type": "Organization", "@id": "https://rubisupply.com/#org", "name": "루비서플라이", "alternateName": "Rubi Supply",
    "url": SUPPLY, "telephone": TEL, "slogan": "Your Business Peloton",
    "parentOrganization": {"@type": "Organization", "name": "루비컴퍼니", "alternateName": "Rubi Company"},
    "sameAs": [INSTA],
}


# ---------------------------------------------------------------- helpers (promo tools/promo_page.py 와 같음)

def a(s):
    return html.escape(str(s), quote=True)


def absu(src):
    return SITE + src if src.startswith("/") else src


def img(i, lazy=True):
    if not i:
        return ""
    wh = f' width="{i["w"]}" height="{i["h"]}"' if i.get("w") and i.get("h") else ""
    style = f' style="object-position:{a(i["pos"])}"' if i.get("pos") else ""
    load = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    ref = ' referrerpolicy="no-referrer"' if i["src"].startswith("http") else ""
    return f'<img src="{a(i["src"])}" alt="{a(i.get("alt", ""))}"{wh}{style}{load}{ref}>'


def plate(i, cls="plate", lazy=True):
    return f'<figure class="{cls}">{img(i, lazy)}</figure>'


def ext(href):
    return ' target="_blank" rel="noopener"' if str(href).startswith("http") else ""


def btn(label, href, solid=False, consult=False, extra=""):
    cls = "btn solid" if solid else "btn"
    dc = " data-consult" if consult else ""
    return f'<a class="{cls}" href="{a(href)}"{dc}{ext(href)}{extra}>{label}</a>'


def asset(path):
    """Shared asset URL with a content hash, so a changed file is not served stale from cache."""
    return f"{path}?v={hashlib.sha1((ROOT / path.lstrip('/')).read_bytes()).hexdigest()[:8]}"


def won(n):
    return f"{n:,}원"


def man(n):
    return f"{n // 10000:,}만원" if n % 10000 == 0 else won(n)


def indexable(p):
    """Search engines see a program only when it is open, not a sample, and not a secret (link-only) program."""
    return bool(p.get("active")) and not p.get("sample") and not p.get("secret")


def url(p):
    return f"{SITE}/{p['slug']}/"


# ---------------------------------------------------------------- shared chrome

def head(title, desc, canonical, og_title, og_desc, og_img, robots, ld, css_extra=True):
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<!-- 이 파일은 tools/build.py 가 data/programs/*.json 으로 만듭니다. 직접 고치지 말고 JSON을 고친 뒤 빌드하세요. -->
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{a(title)}</title>
<meta name="description" content="{a(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#fafaf9">
<!-- 네이버 서치어드바이저, 구글 서치 콘솔 소유 확인 메타 태그는 이 자리에 붙여 넣습니다 (tools/crew_page.py head) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="루비서플라이 크루 서포트">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{a(og_title)}">
<meta property="og:description" content="{a(og_desc)}">
<meta property="og:image" content="{a(absu(og_img["src"]))}">
<meta property="og:image:width" content="{og_img["w"]}">
<meta property="og:image:height" content="{og_img["h"]}">
<meta property="og:image:alt" content="{a(og_img["alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(og_title)}">
<meta name="twitter:description" content="{a(og_desc)}">
<meta name="twitter:image" content="{a(absu(og_img["src"]))}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="{asset("/assets/site.css")}">
<link rel="stylesheet" href="{asset("/assets/crew.css")}">
</head>"""


def topbar(current):
    here = ' aria-current="page"'
    return f"""<a class="skip" href="#main">본문으로 건너뛰기</a>

<header class="top">
  <div class="wrap">
    <a class="logo" href="/" aria-label="루비서플라이 크루 서포트">
      <span class="logo-word">Rubi Supply</span>
      <span class="logo-sub">Crew Support</span>
    </a>
    <nav class="gnav-top" aria-label="사이트">
      <a href="/"{here if current == "home" else ""}>크루 서포트</a>
      <a href="/yohemite/"{here if current == "yohemite" else ""}>요헤미티 공동구매</a>
      <a href="{KAKAO}" class="opt" target="_blank" rel="noopener">카카오톡 문의</a>
    </nav>
  </div>
</header>"""


def footer():
    return f"""<footer>
  <div class="wrap">
    <div><p class="eyebrow">루비서플라이 크루 서포트</p><p>Your Business Peloton</p><p class="muted" style="font-size:13px;margin-top:6px">함께 가면 더 멀리, 더 오래 갑니다.</p></div>
    <div><p class="eyebrow">문의</p><p style="user-select:all">{TEL}</p><p><a href="mailto:{HELP}">{HELP}</a></p><p><a href="{KAKAO}" target="_blank" rel="noopener">카카오톡 채널</a></p></div>
    <div><p class="eyebrow">Rubi Supply</p><p><a href="{SUPPLY}" target="_blank" rel="noopener">rubisupply.com</a></p><p><a href="{INSTA}" target="_blank" rel="noopener">@rubi.supply</a></p></div>
    <div class="copy">Rubi Supply · Rubi Company</div>
  </div>
</footer>"""


def sample_band(text):
    return f"""<div class="band" style="background:#b0303f">
    <div class="wrap">
      <p>{text}</p>
    </div>
  </div>"""


def contact_sec(sub, desc):
    return f"""<section id="contact" class="tint">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">Contact</p>
        <h2 class="title">Ride with Us<span class="sub">{sub}</span></h2>
        <p class="desc">{desc}</p>
      </div>
      <div class="contact">
        <div><p class="eyebrow">KakaoTalk</p><h3>카카오톡 채널</h3><p>루비서플라이 카카오톡 채널에서 신청과 문의를 함께 받습니다.</p><a class="link" href="{KAKAO}" target="_blank" rel="noopener" data-consult>카카오톡 채널 열기</a></div>
        <div><p class="eyebrow">Call</p><h3>전화 {TEL}</h3><p>평일 업무 시간에 담당자가 받습니다.</p><a class="link" href="tel:{TEL.replace("-", "")}">전화 걸기</a></div>
        <div><p class="eyebrow">Email</p><h3>{HELP}</h3><p>개별 배송 주소처럼 정리해서 보내실 내용은 이메일로 보내 주세요.</p><a class="link" href="mailto:{HELP}">이메일 보내기</a></div>
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- group order (공동구매) fixed copy

GB_STEPS = [
    ("루비서플라이 회원 가입", "공동구매는 루비서플라이 회원만 신청하실 수 있습니다. 신청하시는 크루 대표가 먼저 <a href=\"{join}\" target=\"_blank\" rel=\"noopener\">rubisupply.com</a>에 가입해 주세요. 이미 회원이면 아이디만 확인해 두시면 됩니다."),
    ("수량 담기", "아래 신청서에 크루 이름과 제품별 수량을 넣습니다. 구성 예를 눌러 시작하셔도 됩니다. 제품마다 수량에 맞는 단계 가격과 합계가 바로 계산됩니다."),
    ("카카오톡으로 보내기", "신청 문구를 복사해 루비서플라이 카카오톡 채널로 보내 주세요. 루비서플라이 아이디, 신청자 이름, 연락처, 받으실 주소를 함께 적어 주시면 됩니다."),
    ("확인, 입금 안내", "담당자가 재고와 금액을 확인하고 입금 계좌를 안내해 드립니다. 결제는 {pay}로만 받으며, 크루 대표 한 분이 한 번에 입금해 주세요."),
    ("일괄 출고", "입금이 확인되면 강남 물류센터에서 검수한 뒤 한 곳으로 모아 보내 드립니다. {lead}."),
    ("크루에 나누기", "받으신 제품은 크루 안에서 나눠 주세요. 제품과 맛별로 나눠 담아 보내 드립니다."),
]

GB_TERMS = [
    "자전거 크루와 동호회가 구성원이 함께 쓰기 위해 모아 주문하는 공동구매입니다. 한 제품 이상이 최소 수량({mins})을 채우면 신청하실 수 있습니다.",
    "공동구매는 루비서플라이(rubisupply.com) 회원만 신청하실 수 있습니다. 신청하시는 크루 대표가 먼저 회원 가입을 마치고 신청서에 루비서플라이 아이디를 적어 주세요. 회원 정보를 확인한 뒤 접수합니다.",
    "공동구매가는 제품마다 그 제품의 합산 수량으로 정해집니다. 워터와 단백질 쉐이크는 맛을 섞어도 같은 제품으로 합산합니다.",
    "최소 수량을 채운 제품과 함께 담는 다른 제품은 최소 수량에 못 미쳐도 1단계 공동구매가로 계산합니다.",
    "표시된 가격은 부가세 포함 금액입니다. 주문 한 건은 한 곳(크루 대표 또는 지정한 주소)으로 일괄 배송합니다({ship}).",
    "개별 배송을 원하시면 신청 전에 이메일({email})이나 카카오톡 채널로 먼저 문의해 주세요. 개별 배송은 택배비 3,500원이 받으시는 주소 수만큼 추가됩니다.",
    "결제는 {pay}로만 받습니다. 카드 결제는 받지 않으며, 입금이 확인된 주문부터 출고합니다.",
    "세금계산서와 현금영수증을 발행해 드립니다. 필요한 증빙을 신청 문구에 적어 주시면 입금 확인 뒤 발행합니다.",
    "공동구매로 받으신 제품은 크루 구성원이 직접 쓰기 위한 것으로, 다시 판매하실 수 없습니다. 매장을 운영하시는 사업자는 루비서플라이 거래처 조건으로 안내해 드립니다.",
    "재고 상황에 따라 맛과 수량이 조정될 수 있으며, 이 경우 출고 전에 먼저 연락드립니다.",
    "식품이라 포장을 뜯었거나 일부를 드신 제품은 교환과 반품이 어렵습니다. 받으신 날 수량과 파손 여부를 확인해 주세요.",
    "공동구매가는 다른 할인, 적립금, 프로모션과 함께 적용되지 않습니다. 가격과 조건은 바뀔 수 있으며, 바뀌는 경우 이 페이지에 먼저 알려 드립니다.",
]

GB_FAQ = [
    ("몇 명부터 신청할 수 있나요?",
     "인원 제한은 없습니다. 한 제품 이상이 최소 수량({mins})을 채우면 신청하실 수 있습니다."),
    ("맛을 섞어서 주문해도 되나요?",
     "됩니다. 워터 네 가지 맛, 단백질 쉐이크 두 가지 맛은 섞어 담아도 같은 제품으로 합산해 단계 가격을 정합니다. 에너지젤과 카페인110은 서로 다른 제품이라 따로 계산합니다."),
    ("최소 수량을 채운 제품 말고 다른 제품도 함께 담을 수 있나요?",
     "됩니다. 예를 들어 에너지젤 30팩에 워터 20통을 더하시면 워터는 최소 수량(50통)에 못 미쳐도 1단계 공동구매가로 계산합니다."),
    ("어디로 배송되나요?",
     "기본은 크루 대표나 지정한 주소 한 곳으로 일괄 배송합니다({ship})."),
    ("크루원마다 나눠 받을 수 있나요?",
     "됩니다. 신청 전에 이메일({email})이나 카카오톡 채널로 먼저 문의해 주세요. 개별 배송은 택배비 3,500원이 받으시는 주소 수만큼 추가됩니다."),
]


def by_slug(p):
    return {x["slug"]: x for x in p["products"]}


def tier_price(x, q):
    """Unit price for a total quantity q of one product. Below the first tier the first-tier price applies."""
    price = x["tiers"][0][1]
    for mn, pr, _ in x["tiers"]:
        if q >= mn:
            price = pr
    return price


def mins_text(p):
    groups = {}
    for x in p["products"]:
        key = f'{x["tiers"][0][0]}{x["unit"]}'
        groups.setdefault(key, []).append(x["short"])
    return ", ".join(f'{"·".join(v)} {k} 이상' for k, v in groups.items())


def gb_fill(s, p):
    return (s.replace("{mins}", mins_text(p)).replace("{ship}", p["shipping"]).replace("{lead}", p["leadDays"])
            .replace("{period}", p["period"]).replace("{pay}", p["payment"])
            .replace("{email}", EMAIL).replace("{join}", JOIN))


def gb_faq(p):
    return [(q, gb_fill(ans, p)) for q, ans in GB_FAQ]


def kit_total(p, kit):
    ps = by_slug(p)
    return sum(tier_price(ps[s], n) * n for s, n in kit["items"])


def kit_ok(p, kit):
    ps = by_slug(p)
    return any(n >= ps[s]["tiers"][0][0] for s, n in kit["items"])


def people(kit):
    import re
    m = re.search(r"(\d+)명", kit["t"])
    return m.group(1) if m else ""


def max_pct(p):
    return max(t[2] for x in p["products"] for t in x["tiers"])


def lowest(x):
    return min(t[1] for t in x["tiers"])


def n_options(p):
    return sum(max(1, len(x["options"])) for x in p["products"])


# ---------------------------------------------------------------- group order sections

GB_TABS = [("overview", "개요"), ("products", "제품"), ("prices", "공동구매가"),
           ("kits", "구성 예"), ("order", "신청하기"), ("terms", "유의사항"), ("faq", "자주 묻는 질문")]


def gb_hero(p):
    h = p["hero"]
    mosaic = "\n        ".join(plate(i, lazy=(n > 1)) for n, i in enumerate(h["imgs"]))
    mins = sorted({(x["tiers"][0][0], x["unit"]) for x in p["products"]})
    stat_min = " ".join(f'{n}<span class="cur" style="margin-left:4px">{u}</span>' for n, u in mins)
    return f"""<section id="overview" class="crew-hero">
    <div class="wrap">
      <div>
        <p class="eyebrow badge">{h["eyebrow"]} <b>{p["brand"]}</b></p>
        <h1>{p["title"]}<span class="sub">{p["titleKo"]}</span></h1>
        <p class="price">더 열심히 시즌을 준비하는 라이더들을 위한 서포트<small>루비서플라이 회원 전용 · {p["period"]} · 수량에 따라 3단계 · 부가세 포함, {p["shipping"]} · {p["receipt"]}</small></p>
        <p class="desc">{h["desc"]}</p>
        <div class="acts">
          {btn("공동구매 신청하기", "#order", solid=True)}
          {btn("공동구매가 보기", "#prices")}
        </div>
        <div class="stats">
          <div class="stat"><div class="v">{stat_min}</div><div class="k">한 제품 이상 최소 수량</div></div>
          <div class="stat"><div class="v">{max_pct(p)}<span class="cur" style="margin-left:4px">%</span></div><div class="k">3단계 최대 할인율</div></div>
          <div class="stat"><div class="v">1<span class="cur" style="margin-left:4px">곳</span></div><div class="k">한 곳으로 일괄 배송, {p["shipping"]}</div></div>
        </div>
      </div>
      <div class="mosaic">
        {mosaic}
      </div>
    </div>
  </section>"""


def gb_band(p):
    return f"""<div class="band">
    <div class="wrap">
      <p>크루가 함께 쓰는 보급은 크루 단위로 한 번에. {p["brandKo"]} 국내 총판 루비서플라이가 크루에 직접 공급합니다.</p>
      <a class="link" href="#kits">크루 구성 예 보기</a>
    </div>
  </div>"""


def gb_card(x):
    opts = f'<p class="opts">{", ".join(x["options"])}</p>' if x["options"] else ""
    tags = "".join(f"<span>{t}</span>" for t in x.get("tags", []))
    href = x.get("href")
    tag, attrs = ("a", f' href="{a(href)}"{ext(href)} data-ga="product-{a(x["slug"])}"') if href else ("div", "")
    go = '\n        <span class="go">제품 자세히 보기</span>' if href else ""
    t0 = x["tiers"][0]
    return f"""<{tag} class="card"{attrs}>
        {plate(x["img"], "plate sq")}
        <p class="eyebrow">{x["when"]}</p>
        <h3>{x["ko"]}<span class="sub" style="font-size:14px;line-height:20px;letter-spacing:-0.3px">{x["name"]}</span></h3>
        <p class="pk">{x["pack"]} · {t0[0]}{x["unit"]} 이상부터</p>{opts}
        <p>{x["desc"]}</p>
        <div class="tags">{tags}</div>
        <p class="cp"><span>1{x["unit"]} 공동구매가</span><span><b>{won(lowest(x))}</b><s style="text-decoration:none;margin:0 0 0 6px">부터, 최대 {x["tiers"][-1][2]}%</s></span></p>{go}
      </{tag}>"""


def gb_products(p):
    cards = "\n      ".join(gb_card(x) for x in p["products"])
    return f"""<section id="products" class="wrap sec">
    <div class="hd">
      <p class="eyebrow">Products</p>
      <h2 class="title">Before, During, After<span class="sub">출발 전부터 라이딩 뒤까지, {len(p["products"])}가지 제품</span></h2>
      <p class="desc">요헤미티 라인업은 라이딩의 흐름을 따라 짜여 있습니다. 출발 전부터 수분은 워터, 라이딩 중의 에너지는 에너지젤, 후반 집중력은 카페인110, 라이딩 뒤 회복은 단백질 쉐이크가 맡습니다.</p>
    </div>
    <div class="cards four">
      {cards}
    </div>
  </section>"""


def gb_rows(p):
    rows = []
    for x in p["products"]:
        name = f'<a href="{a(x["href"])}"{ext(x["href"])}>{x["ko"]}</a>' if x.get("href") else x["ko"]
        sub = f'{x["pack"]}' + (f' · {", ".join(x["options"])}' if x["options"] else "")
        cells = "".join(
            f'<td class="c"><span class="mn">{mn}{x["unit"]} 이상</span>{won(pr)}<span class="off">{off}% · {x["perUnit"]}당 {won(round(pr / x["per"]))}</span></td>'
            for mn, pr, off in x["tiers"])
        rows.append(f'<tr><th scope="row">{name}<span class="ko">{sub}</span></th>{cells}</tr>')
    return "\n          ".join(rows)


def gb_prices(p):
    return f"""<section id="prices" class="tint">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">Crew Price</p>
        <h2 class="title">Crew Price<span class="sub">요헤미티 시크릿 공구 혜택</span></h2>
        <p class="desc">제품마다 합산 수량에 따라 세 단계의 공동구매가가 적용됩니다. 한 제품 이상이 최소 수량을 채우면 신청하실 수 있고, 함께 담는 다른 제품은 1단계 가격으로 계산합니다.</p>
      </div>
      <div class="geo promo-table price-table tiers">
        <table>
          <thead><tr><th scope="col">제품</th><th scope="col">1단계</th><th scope="col">2단계</th><th scope="col">3단계</th></tr></thead>
          <tbody>
          {gb_rows(p)}
          </tbody>
        </table>
      </div>
      <p class="gnote">가격은 1{p["products"][0]["unit"]}(워터는 1통) 기준, 부가세 포함 금액입니다. 할인율은 소비자가 대비입니다. {p["shipping"]}, 결제는 {p["payment"]}로만 받고, 세금계산서와 현금영수증을 발행해 드립니다. 워터와 단백질 쉐이크는 맛을 섞어도 합산합니다.</p>
    </div>
  </section>"""


def gb_kits(p):
    ps = by_slug(p)
    out = []
    for k in p["kits"]:
        total = kit_total(p, k)
        lis = "".join(f'<li>{ps[s]["ko"]}<span>{n}{ps[s]["unit"]} × {won(tier_price(ps[s], n))}</span></li>' for s, n in k["items"])
        data = a(json.dumps({s: n for s, n in k["items"]}, ensure_ascii=False))
        per = people(k)
        each = f'<p class="kit-save">한 사람당 약 {won(int(round(total / int(per), -2)))}</p>' if per else ""
        out.append(f"""<div class="pkg"><p class="eyebrow">{k["eyebrow"]}</p><h3>{k["t"]}</h3><p>{k["p"]}</p>
          <ul class="kit-items">{lis}</ul>
          <p class="kit-sum"><span>공동구매가 합계</span>{won(total)}</p>
          {each}
          <a class="link" href="#order" data-kit="{data}" data-people="{per}" data-kit-name="{a(k["eyebrow"])}">이 구성으로 신청서 채우기</a></div>""")
    items = "\n        ".join(out)
    return f"""<section id="kits">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">Crew Kits</p>
        <h2 class="title">Crew Kits<span class="sub">크루 구성 예</span></h2>
        <p class="desc">어디서부터 담을지 고민되면 아래 구성에서 시작해 보세요. 누르면 신청서에 수량이 채워지고, 맛은 고르게 나눠 담깁니다. 인원과 라이딩 횟수에 맞춰 고치시면 됩니다.</p>
      </div>
      <div class="pkgs three">
        {items}
      </div>
    </div>
  </section>"""


def gb_form_rows(p):
    rows = []
    for x in p["products"]:
        for o in (x["options"] or [""]):
            name = f'{x["ko"]} {o}'.strip()
            sku = f'{x["slug"]}-{o}' if o else x["slug"]
            label = f'{name} 수량({x["unit"]})'
            rows.append(f'<tr data-sku="{a(sku)}" data-product="{a(x["slug"])}" data-name="{a(name)}" data-unit="{a(x["unit"])}">'
                        f'<th scope="row">{x["ko"]}<span class="ko">{o or x["pack"]}</span></th><td class="p">{won(x["tiers"][0][1])}</td>'
                        f'<td class="q"><input type="number" name="q:{a(sku)}" inputmode="numeric" min="0" max="10000" step="1" placeholder="0" aria-label="{a(label)}"></td><td class="s"></td></tr>')
    return "\n              ".join(rows)


def gb_template(p):
    lines = []
    for x in p["products"]:
        for o in (x["options"] or [""]):
            lines.append(f'· {x["ko"]} {o}'.replace("  ", " ").rstrip() + f' ({x["unit"]}): ')
    return "\n".join([f'[{p["titleKo"]} 신청]', "루비서플라이 아이디: ", "크루 이름: ", "크루 인원: ", "신청자 이름, 연락처: ", "받으실 주소: ", "입금자명: ",
                      "증빙(세금계산서 / 현금영수증 / 필요 없음): ", "", "주문 제품"] + lines)


def gb_config(p):
    return a(json.dumps([{"slug": x["slug"], "ko": x["ko"], "short": x["short"], "unit": x["unit"], "tiers": x["tiers"]}
                         for x in p["products"]], ensure_ascii=False))


PRIVACY = [
    ("수집 항목", "루비서플라이 아이디, 크루 이름, 크루 인원, 신청자 이름, 연락처, 받으실 주소, 입금자명, 증빙 정보(사업자등록번호, 이메일, 휴대폰 번호), 요청사항"),
    ("이용 목적", "공동구매 접수와 안내, 입금 확인, 배송, 세금계산서와 현금영수증 발행"),
    ("보관 기간", "거래 기록은 전자상거래법에 따라 5년 동안 보관한 뒤 파기합니다. 취소된 신청은 바로 파기합니다."),
    ("저장 위치", "루비서플라이 내부 업무 도구(구글 스프레드시트, 채널톡)에 저장되며 접수 담당자만 열람합니다."),
    ("동의 거부", "동의하지 않으셔도 되며, 이 경우 신청서 대신 카카오톡 채널로 신청하실 수 있습니다."),
]


def gb_steps(p):
    if p.get("endpoint"):
        second = ("신청서 보내기", "루비서플라이 아이디, 신청자 이름, 연락처, 받으실 주소를 넣고 개인정보 수집에 동의한 뒤 신청서를 보내 주세요. 접수되면 바로 담당자에게 알림이 가고 화면에 접수번호가 나옵니다.")
    else:
        second = GB_STEPS[2]
    return GB_STEPS[:2] + [second] + GB_STEPS[3:]


def gb_fields(p):
    req = " required" if p.get("endpoint") else ""
    star = ' <em aria-hidden="true">*</em>' if p.get("endpoint") else ""
    return f"""<div class="ob-fields">
          <label class="full"><span>루비서플라이 아이디{star}</span><input name="member" autocomplete="username" maxlength="60" placeholder="rubisupply.com 회원 아이디"{req} aria-describedby="ob-member-hint"><small class="hint" id="ob-member-hint">공동구매는 루비서플라이 회원만 신청하실 수 있습니다. 아직 회원이 아니면 <a href="{JOIN}" target="_blank" rel="noopener">rubisupply.com 회원 가입</a>을 먼저 해 주세요.</small></label>
          <label><span>크루 이름{star}</span><input name="crew" autocomplete="organization" maxlength="60" placeholder="예: 루비 철인 클럽"{req}></label>
          <label><span>크루 인원</span><input name="people" type="number" inputmode="numeric" min="1" max="9999" placeholder="예: 30"></label>
          <label><span>신청자 이름{star}</span><input name="name" autocomplete="name" maxlength="40"{req}></label>
          <label><span>연락처{star}</span><input name="phone" type="tel" autocomplete="tel" maxlength="30" placeholder="010-0000-0000"{req}></label>
          <label class="full"><span>받으실 주소{star}</span><input name="address" autocomplete="street-address" maxlength="200" placeholder="일괄 배송 받으실 주소"{req} aria-describedby="ob-address-hint"><small class="hint" id="ob-address-hint">일괄 배송을 받을 주소를 적어 주세요. 개별 배송을 원하시면 신청 전에 이메일({EMAIL})이나 카카오톡 채널로 먼저 문의해 주세요. 개별 배송은 택배비가 추가됩니다.</small></label>
          <label><span>입금자명</span><input name="payer" maxlength="40" placeholder="비우면 신청자 이름"></label>
          <label><span>증빙</span><select name="receipt"><option>필요 없음</option><option>세금계산서</option><option>현금영수증</option></select></label>
          <label class="full"><span>증빙 정보</span><input name="receipt_info" maxlength="120" placeholder="세금계산서: 사업자등록번호, 이메일 / 현금영수증: 휴대폰 번호"></label>
          <label class="full"><span>요청사항</span><textarea name="memo" rows="3" maxlength="500" placeholder="받으실 날짜, 맛 구성 등"></textarea></label>
        </div>"""


def gb_kakao_block(p, hidden=False):
    return f"""<div class="ob-kakao"{" hidden" if hidden else ""}>
          <label class="eyebrow" style="display:block;margin-top:20px" for="ob-msg">카카오톡으로 보낼 신청 문구</label>
          <textarea id="ob-msg" readonly style="margin-top:8px">{a(gb_template(p))}</textarea>
          <div class="acts">
            <button type="button" class="btn" data-copy>신청 문구 복사</button>
            {btn("카카오톡으로 신청", KAKAO, solid=not p.get("endpoint"), consult=True, extra=" data-kakao")}
          </div>
          <p class="ob-copied" aria-live="polite"></p>
        </div>"""


def gb_submit_block(p):
    privacy = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in PRIVACY)
    return f"""<div class="ob-send">
          <label class="agree"><input type="checkbox" name="agree" value="yes" required> 개인정보 수집과 이용에 동의합니다 <em aria-hidden="true">*</em></label>
          <details class="privacy"><summary>자세히 보기</summary><dl>{privacy}</dl></details>
          <div class="acts">
            <button type="submit" class="btn solid" data-submit>신청서 보내기</button>
          </div>
          <p class="ob-result" role="status" aria-live="polite"></p>
        </div>"""


def gb_order(p):
    ep = p.get("endpoint", "")
    steps = "\n        ".join(f'<li><p class="n">{i:02d}</p><h3>{t}</h3><p>{gb_fill(d, p)}</p></li>' for i, (t, d) in enumerate(gb_steps(p), 1))
    desc = ("아래 신청서에 수량과 신청자 정보를 넣고 보내 주시면 바로 접수됩니다. 담당자가 확인해 입금 계좌를 안내해 드립니다."
            if ep else "신청은 루비서플라이 카카오톡 채널로 받습니다. 아래 신청서에서 수량을 담고 문구를 복사해 보내 주시면 담당자가 확인해 연락드립니다.")
    desc += f' 신청 전에 크루 대표가 먼저 <a href="{JOIN}" target="_blank" rel="noopener">루비서플라이 회원 가입</a>을 진행해 주세요. 회원만 신청하실 수 있습니다.'
    form_attrs = f' action="{a(ep)}" method="post"' if ep else ""
    side_end = (gb_submit_block(p) + "\n        " + gb_kakao_block(p, hidden=True)) if ep else gb_kakao_block(p)
    note = (f'부가세 포함, {p["shipping"]}, 결제는 {p["payment"]}로만 받고, 세금계산서와 현금영수증을 발행해 드립니다. '
            + ("보내 주신 신청서는 루비서플라이 담당자에게 바로 전달됩니다. 문의는 " + f'<a href="{KAKAO}" target="_blank" rel="noopener">카카오톡 채널</a>로 해 주세요.'
               if ep else "이 페이지에 넣은 내용은 어디에도 저장되거나 전송되지 않습니다. 복사한 문구를 카카오톡 채널 대화창에 붙여 넣어 보내 주세요."))
    return f"""<section id="order" class="tint">
    <div class="wrap sec">
    <div class="hd">
      <p class="eyebrow">How to Order</p>
      <h2 class="title">How to Order<span class="sub">공동구매 신청 방법</span></h2>
      <p class="desc">{desc}</p>
    </div>
    <ol class="olist three">
        {steps}
    </ol>
    <form class="ob"{form_attrs} data-order data-endpoint="{a(ep)}" data-products="{gb_config(p)}" data-title="{a(p["titleKo"])} 신청" aria-label="{a(p["titleKo"])} 신청서">
      <input type="hidden" name="program" value="{a(p["slug"])}">
      <input type="hidden" name="via" value="">
      <input type="hidden" name="t" value="">
      <input type="hidden" name="page" value="{a(url(p))}">
      <label class="hp" aria-hidden="true">홈페이지<input name="website" tabindex="-1" autocomplete="off"></label>
      <div>
        {gb_fields(p)}
        <table>
          <thead><tr><th scope="col">제품</th><th scope="col">단가</th><th scope="col">수량</th><th scope="col">금액</th></tr></thead>
          <tbody>
              {gb_form_rows(p)}
          </tbody>
        </table>
        <p class="ob-note">단가는 제품별 합산 수량에 맞춰 바뀝니다. 수량을 넣기 전에는 1단계 가격이 보입니다.</p>
      </div>
      <div class="ob-side" aria-live="polite">
        <p class="eyebrow">신청 내용</p>
        <ul class="ob-tiers" data-o="tiers"></ul>
        <dl>
          <div><dt>담은 수량</dt><dd data-o="count">0개</dd></div>
          <div class="sum"><dt>공동구매가 합계</dt><dd data-o="sum">0원</dd></div>
        </dl>
        <p class="ob-state">한 제품 이상 최소 수량({mins_text(p)})부터 신청하실 수 있습니다.</p>
        {side_end}
        <p class="ob-note">{note}</p>
      </div>
    </form>
    </div>
  </section>"""


def gb_terms(p):
    items = "\n      ".join(f"<li>{gb_fill(t, p)}</li>" for t in GB_TERMS)
    return f"""<section id="terms">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">Terms</p>
        <h2 class="title">Terms<span class="sub">유의사항</span></h2>
      </div>
      <ol class="terms">
      {items}
      </ol>
    </div>
  </section>"""


def gb_faq_sec(p):
    items = "\n      ".join(f'<details><summary>{q}</summary><div class="body">{ans}</div></details>' for q, ans in gb_faq(p))
    return f"""<section id="faq" class="wrap sec" style="padding-top:0">
    <div class="hd">
      <p class="eyebrow">Before you ask</p>
      <h2 class="title">FAQ<span class="sub">자주 묻는 질문</span></h2>
    </div>
    <div class="acc">
      {items}
    </div>
  </section>"""


def gb_ld(p):
    u = url(p)
    products = [{
        "@type": "Product", "name": x["ko"], "alternateName": x["name"], "description": x["desc"],
        "image": absu(x["img"]["src"]), "brand": {"@type": "Brand", "name": p["brand"], "alternateName": p["brandKo"]},
        "offers": {"@type": "AggregateOffer", "lowPrice": lowest(x), "highPrice": x["tiers"][0][1], "offerCount": len(x["tiers"]),
                   "priceCurrency": "KRW", "url": u + "#prices", "availability": "https://schema.org/InStock",
                   "seller": {"@id": ORG["@id"]}},
    } for x in p["products"]]
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": u + "#webpage", "url": u, "name": p["seo"]["title"], "description": p["seo"]["description"],
         "inLanguage": "ko-KR", "breadcrumb": {"@id": u + "#breadcrumb"}, "publisher": {"@id": ORG["@id"]},
         "primaryImageOfPage": {"@type": "ImageObject", "url": absu(p["hero"]["og"]["src"])}},
        {"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rubi Supply", "item": SUPPLY},
            {"@type": "ListItem", "position": 2, "name": "Crew Support", "item": SITE + "/"},
            {"@type": "ListItem", "position": 3, "name": p["titleKo"], "item": u}]},
        {"@type": "ItemList", "@id": u + "#products", "name": p["titleKo"] + " 제품",
         "itemListElement": [{"@type": "ListItem", "position": i, "item": pr} for i, pr in enumerate(products, 1)]},
        {"@type": "FAQPage", "@id": u + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in gb_faq(p)]},
        ORG,
    ]}


def render_group_order(p):
    seo = p["seo"]
    robots = "index,follow,max-image-preview:large" if indexable(p) else "noindex,follow"
    tabs = "\n      ".join(f'<a href="#{sid}"{" class=\"on\"" if sid == "overview" else ""}>{label}</a>' for sid, label in GB_TABS)
    sample = sample_band("지금 보이는 공동구매가와 조건은 화면 구성을 보여드리기 위한 예시입니다. 실제 조건이 아닙니다.") if p.get("sample") else ""
    closed = "" if p.get("active") else sample_band("지금은 공동구매 신청을 받지 않습니다. 다음 일정은 카카오톡 채널과 인스타그램으로 알려 드립니다.")
    body = "\n\n  ".join([gb_hero(p), gb_band(p), gb_products(p), gb_prices(p), gb_kits(p), gb_order(p),
                          gb_terms(p), gb_faq_sec(p),
                          contact_sec(f'{p["titleKo"]} 문의', "신청 전에 궁금한 점이 있으면 편하게 물어 보세요. 크루 인원과 라이딩 일정에 맞춰 제품과 수량을 함께 정해 드립니다.")])
    lead = "\n  ".join(x for x in [sample, closed] if x)
    return f"""{head(seo["title"], seo["description"], url(p), seo["ogTitle"], seo["og"], p["hero"]["og"], robots, gb_ld(p))}
<body data-model="{a(p["slug"])}" style="--accent:{a(p.get("accent", "#5b5d63"))}">
{topbar(p["slug"])}

<nav class="modelbar" aria-label="{a(p["titleKo"])}">
  <div class="wrap">
    <span class="name">{p["titleKo"]}</span>
    <div class="tabs">
      {tabs}
    </div>
    {btn("신청하기", "#order")}
  </div>
</nav>

<main id="main">
  {lead}{chr(10) + "  " if lead else ""}{body}
</main>

{footer()}

<script src="{asset("/assets/site.js")}" defer></script>
<script src="{asset("/assets/crew.js")}" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- hub (/)

HUB = {
    "title": "루비서플라이 크루 서포트 | 자전거 크루, 동호회 공동구매",
    "description": "루비서플라이 크루 서포트는 함께 달리는 자전거 크루와 동호회를 위한 프로그램입니다. 루비서플라이가 공식 유통하는 브랜드를 크루 단위로 모아 공동구매가로 공급합니다. 첫 프로그램은 요헤미티 크루 공동구매입니다.",
    "ogTitle": "루비서플라이 크루 서포트",
    "og": "함께 가면 더 멀리, 더 오래. 자전거 크루와 동호회를 위한 루비서플라이의 공동구매 프로그램입니다.",
}

HUB_STEPS = [
    ("프로그램 고르기", "지금 열려 있는 크루 서포트 프로그램을 고릅니다. 프로그램마다 대상 제품과 공동구매가, 최소 수량이 정해져 있습니다."),
    ("크루 단위로 모으기", "크루 안에서 필요한 수량을 모아 한 번에 신청합니다. 신청은 카카오톡 채널로 받습니다."),
    ("한 곳으로 받기", "입금이 확인되면 강남 물류센터에서 검수해 크루가 정한 한 곳으로 모아 보내 드립니다."),
]


def hub_card(p):
    c = p["card"]
    state = '<span class="state live">접수 중</span>' if p.get("active") else '<span class="state">접수 마감</span>'
    return f"""<a class="card prog" href="/{a(p["slug"])}/" data-ga="program-{a(p["slug"])}">
        {plate(c["img"])}
        <div>
        <p class="eyebrow">{p["brand"]} · {c["eyebrow"]}</p>
        <h3>{p["titleKo"]}{state}</h3>
        <p>{c["desc"]}</p>
        <p class="pk" style="margin-top:12px;font-size:13px;color:var(--muted)">{p["period"]} · {mins_text(p)} · 최대 {max_pct(p)}%</p>
        <span class="go">프로그램 보기</span>
        </div>
      </a>"""


def hub_ld(programs):
    u = SITE + "/"
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": u + "#webpage", "url": u, "name": HUB["title"], "description": HUB["description"],
         "inLanguage": "ko-KR", "breadcrumb": {"@id": u + "#breadcrumb"}, "publisher": {"@id": ORG["@id"]}},
        {"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rubi Supply", "item": SUPPLY},
            {"@type": "ListItem", "position": 2, "name": "Crew Support", "item": u}]},
        {"@type": "ItemList", "@id": u + "#programs", "name": "크루 서포트 프로그램", "itemListElement": [
            {"@type": "ListItem", "position": i, "url": url(p), "name": p["titleKo"]} for i, p in enumerate(programs, 1)]},
        ORG,
    ]}


def hub_indexable(programs):
    return any(indexable(p) for p in programs)


def render_hub(programs):
    robots = "index,follow,max-image-preview:large" if hub_indexable(programs) else "noindex,follow"
    first = programs[0]
    mosaic = "\n        ".join(plate(i, lazy=(n > 1)) for n, i in enumerate(first["hero"]["imgs"][:4]))
    cards = "\n      ".join(hub_card(p) for p in programs)
    list_cls = "cards prog-list solo" if len(programs) == 1 else "cards prog-list"
    steps = "\n        ".join(f'<li><p class="n">{i:02d}</p><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(HUB_STEPS, 1))
    live = [p for p in programs if p.get("active")]
    sample = sample_band("크루 서포트 사이트를 준비하고 있습니다. 지금 보이는 프로그램의 가격과 조건은 화면 구성을 보여드리기 위한 예시입니다.") if all(p.get("sample") for p in programs) else ""
    return f"""{head(HUB["title"], HUB["description"], SITE + "/", HUB["ogTitle"], HUB["og"], first["hero"]["og"], robots, hub_ld(programs))}
<body data-model="crew" style="--accent:#5b5d63">
{topbar("home")}

<main id="main">
  {sample}{chr(10) + "  " if sample else ""}<section id="overview" class="crew-hero">
    <div class="wrap">
      <div>
        <p class="eyebrow badge">Rubi Supply <b>Crew Support</b></p>
        <h1>Crew Support<span class="sub">루비서플라이 크루 서포트</span></h1>
        <p class="desc">루비와 함께 시즌을 준비하는 라이더들을 위한 프로그램입니다. 루비서플라이가 공식 유통하는 브랜드를 크루 단위로 모아 공동구매가로 공급하고, 크루가 정한 한 곳으로 보내 드립니다.</p>
        <div class="acts">
          {btn(first["titleKo"], "/" + first["slug"] + "/", solid=True)}
          {btn("카카오톡 문의", KAKAO, consult=True)}
        </div>
        <div class="stats">
          <div class="stat"><div class="v">{len(live)}<span class="cur" style="margin-left:4px">개</span></div><div class="k">지금 접수 중인 프로그램</div></div>
          <div class="stat"><div class="v">1<span class="cur" style="margin-left:4px">곳</span></div><div class="k">크루가 정한 곳으로 일괄 배송</div></div>
          <div class="stat"><div class="v">1<span class="cur" style="margin-left:4px">회</span></div><div class="k">크루 대표가 한 번에 입금</div></div>
        </div>
      </div>
      <div class="mosaic">
        {mosaic}
      </div>
    </div>
  </section>

  <div class="band">
    <div class="wrap">
      <p>Your Business Peloton. 함께 가면 더 멀리, 더 오래 갑니다. 루비서플라이가 크루의 펠로톤이 되겠습니다.</p>
      <a class="link" href="#programs">프로그램 보기</a>
    </div>
  </div>

  <section id="programs" class="wrap sec">
    <div class="hd">
      <p class="eyebrow">Programs</p>
      <h2 class="title">Programs<span class="sub">크루 서포트 프로그램</span></h2>
      <p class="desc">크루가 함께 쓰는 보급과 용품을 크루 단위로 모아 신청하는 프로그램입니다. 새 프로그램은 이곳과 인스타그램에서 알려 드립니다.</p>
    </div>
    <div class="{list_cls}">
      {cards}
    </div>
  </section>

  <section id="how" class="tint">
    <div class="wrap sec">
      <div class="hd">
        <p class="eyebrow">How It Works</p>
        <h2 class="title">How It Works<span class="sub">크루 서포트는 이렇게 진행됩니다</span></h2>
      </div>
      <ol class="olist three">
        {steps}
      </ol>
      <p class="gnote" style="margin-top:24px">매장을 운영하시는 사업자는 크루 서포트 대신 <a href="{SUPPLY}" target="_blank" rel="noopener">루비서플라이 거래처</a> 조건으로 안내해 드립니다.</p>
    </div>
  </section>

  {contact_sec("크루 서포트 문의", "크루 인원과 라이딩 일정, 필요한 품목을 알려 주시면 맞는 프로그램과 수량을 함께 정해 드립니다.")}
</main>

{footer()}

<script src="{asset("/assets/site.js")}" defer></script>
</body>
</html>
"""


def render_404():
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>페이지를 찾을 수 없습니다 | 루비서플라이 크루 서포트</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="top"><div class="wrap"><a class="logo" href="/"><span class="logo-word">Rubi Supply</span><span class="logo-sub">Crew Support</span></a></div></header>
<main class="wrap sec">
  <div class="hd">
    <p class="eyebrow">404</p>
    <h1 class="title">페이지를 찾을 수 없습니다<span class="sub">주소가 바뀌었거나 마감된 프로그램입니다</span></h1>
    <p class="desc">지금 접수 중인 크루 서포트 프로그램은 첫 화면에서 보실 수 있습니다.</p>
  </div>
  <div class="acts">
    <a class="btn solid" href="/">크루 서포트</a>
    <a class="btn" href="{KAKAO}">카카오톡 문의</a>
  </div>
</main>
</body>
</html>
"""


RENDERERS = {"group-order": render_group_order}
