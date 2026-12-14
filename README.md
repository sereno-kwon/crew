# Rubi Supply Crew Support (crew.rubisupply.com)

루비서플라이 크루 서포트 사이트입니다. 자전거 크루와 동호회가 루비서플라이에 직접 신청하는 프로그램을 모아 둡니다. 첫 프로그램은 **요헤미티 크루 공동구매**(`/yohemite/`)입니다.

- 정적 사이트, 빌드 도구 없이 그대로 배포됩니다. 한국어 본문은 HTML에 들어 있어 자바스크립트 없이도 읽힙니다.
- 서체와 모양은 promo.rubisupply.com, bike.rubiworkshop.com 의 `assets/site.css`, `assets/site.js` 를 그대로 씁니다. 저쪽을 고치면 이쪽에도 복사합니다. 크루 서포트에만 필요한 모양은 `assets/crew.css`, 신청서 계산은 `assets/crew.js` 에 있습니다.

## 구조

```
index.html                  크루 서포트 첫 화면 (빌드 결과물, 직접 고치지 않음)
yohemite/index.html         요헤미티 크루 공동구매 (빌드 결과물)
data/programs/yohemite.json 요헤미티 공동구매 원본 (기간, 최소 주문 금액, 품목별 정상가·공동구매가, 보급 가이드, 구성 예)
tools/crew_page.py          페이지 템플릿 (신청 방법, 유의사항, FAQ, 첫 화면 문구 포함)
tools/build.py              위 데이터로 index.html, 프로그램 페이지, sitemap.xml, 404.html 을 다시 만듦
assets/site.css, site.js    promo, bike 사이트와 같은 공통 스타일·동작
assets/crew.css, crew.js    크루 서포트 전용 (모자이크 히어로, 공동구매가 표, 구성 예, 신청서)
CNAME, robots.txt, sitemap.xml, 404.html
```

## 요헤미티 공동구매 페이지 섹션

| 순서 | id | 내용 |
|---|---|---|
| 1 | `overview` | 제목, 최대 할인율, 기간·최소 주문 금액, 2 x 2 사진, 숫자 3개 |
| 2 | | 안내 띠 |
| 3 | `products` | 품목 카드 4개 (워터, 에너지젤, 카페인110, 단백질 쉐이크) |
| 4 | `prices` | 품목별 정상가, 공동구매가, 할인율, 1회분 가격 표 |
| 5 | `guide` | 크루 라이딩 보급 가이드 (출발 전, 라이딩 중, 업힐·후반, 라이딩 후) |
| 6 | `kits` | 크루 구성 예 3개, 합계 자동 계산, 누르면 신청서에 수량이 채워짐 |
| 7 | `order` | 신청 방법 5단계와 신청서 (수량 합산, 최소 주문 금액 확인, 카카오톡으로 보낼 문구 복사) |
| 8 | `terms` | 유의사항 |
| 9 | `faq` | 자주 묻는 질문 |
| 10 | `contact` | 카카오톡 채널, 전화(02-516-8465), 인스타그램 |

신청은 루비서플라이 카카오톡 채널로 받습니다. 신청서에 넣은 내용은 어디에도 저장되거나 전송되지 않고, 크루 리더가 문구를 복사해 카카오톡 채널에 붙여 넣는 방식입니다.

## 고치는 법

`data/programs/yohemite.json` 을 고치고 `python3 tools/build.py` 를 실행한 뒤 main에 올립니다. (`--check` 는 반영 여부만 확인)

- **가격**: 품목의 `price`(정상가, 요헤미티 공식 판매가)와 `crew`(공동구매가). 할인율, 1회분 가격, 구성 예 합계, 첫 화면의 '최대 몇 % 낮게'는 빌드할 때 계산합니다. 공동구매가가 정상가보다 낮지 않으면 빌드가 멈춥니다.
- **조건**: `minOrder`(크루 합산 최소 주문 금액, 원), `shipping`(배송비 문구), `leadDays`(출고 문구), `period`(접수 기간).
- **맛**: 품목의 `options`. 신청서에는 맛마다 한 줄씩 나옵니다.
- **구성 예**: `kits` 의 `items` 는 `[품목 slug, 수량]`. 제목의 'N명'이 신청서 크루 인원으로 들어갑니다. 합계가 최소 주문 금액보다 적으면 빌드 때 주의 문구가 나옵니다.
- **예시와 비공개**: `sample` 이 true 이면 맨 위에 빨간 예시 안내 띠가 나오고 검색 노출을 막습니다. 실제 조건을 넣은 뒤 false 로 바꿉니다. 접수를 멈출 때는 `active` 를 false 로 두면 안내 띠가 나오고 첫 화면 카드가 '접수 마감'으로 바뀌며 검색 노출이 멈춥니다.
- 신청 방법, 유의사항, FAQ 문구는 `tools/crew_page.py` 의 `GB_STEPS`, `GB_TERMS`, `GB_FAQ` 에 있습니다.

## 새 프로그램 추가

`data/programs/<slug>.json` 을 하나 더 만들면 `/<slug>/` 페이지와 첫 화면 카드가 생깁니다. 공동구매 형식이면 `"type": "group-order"` 로 요헤미티 JSON 을 복사해 고치면 되고, 다른 형식은 `tools/crew_page.py` 의 `RENDERERS` 에 템플릿을 추가합니다. 첫 화면 순서는 `order` 입니다. 머리의 메뉴 링크는 `topbar()` 에서 고칩니다.

## 지금 들어 있는 내용 (2026-12-14, 예시)

`sample: true` 상태입니다. 정상가는 요헤미티 공식 판매가(워터 9,000원, 에너지젤 21,000원, 카페인110 22,500원, 단백질 쉐이크 25,900원)이고, **공동구매가(7,500 / 17,500 / 18,900 / 21,900원), 최소 주문 금액 30만원, 배송비 무료, 출고 일정은 화면 구성을 위한 임의 숫자**입니다. 제품 설명과 사진은 rubisupply.com 요헤미티 상품 페이지 기준입니다.

## 검색 최적화

- 페이지마다 대표 주소(canonical), 설명, Open Graph와 트위터 카드, 구조화 데이터(WebPage, BreadcrumbList, ItemList, Product·Offer, FAQPage, Organization)가 들어 있습니다. 사진에는 모두 alt 가 있습니다.
- `sitemap.xml`, `robots.txt` 가 루트에 있습니다. 예시이거나 접수를 멈춘 페이지는 sitemap 에서 빠지고 noindex 가 됩니다. 공개된 프로그램이 하나도 없으면 첫 화면도 noindex 입니다.
- 네이버 서치어드바이저, 구글 서치 콘솔 소유 확인 메타 태그는 `tools/crew_page.py` 의 `head()` 안내 주석 자리에 붙인 뒤 빌드합니다.
- 구글 애널리틱스는 아직 넣지 않았습니다. `assets/site.js`, `crew.js` 의 이벤트는 `GA_ID` 가 없으면 아무것도 보내지 않습니다.

## 배포

GitHub Pages(main 루트) 또는 Cloudflare Pages에 이 저장소를 연결하고, 빌드 명령 없이 루트 폴더를 그대로 배포합니다. 도메인은 `crew.rubisupply.com`(`CNAME`), rubisupply.com DNS에 CNAME 레코드를 추가합니다.
