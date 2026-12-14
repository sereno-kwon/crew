#!/usr/bin/env python3
"""crew.rubisupply.com builder.

data/programs/*.json (프로그램 하나에 파일 하나)를 원본으로 삼아 아래를 다시 씁니다.
  - index.html          크루 서포트 첫 화면 (프로그램 카드는 JSON 의 order 순서)
  - <slug>/index.html   프로그램 페이지 (type 별 템플릿, 지금은 group-order 공동구매)
  - sitemap.xml         공개(active true, sample false)인 페이지만 넣음
  - 404.html

사용법: python3 tools/build.py          # 다시 쓰기
        python3 tools/build.py --check  # 바뀔 내용이 있으면 실패 (CI 용)
"""
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import crew_page  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load():
    progs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data/programs").glob("*.json"))]
    for p in progs:
        check(p)
    return sorted(progs, key=lambda p: (p.get("order", 99), p["slug"]))


def check(p):
    """Catch data mistakes before they reach the page."""
    slugs = {x["slug"] for x in p["products"]}
    for x in p["products"]:
        if x["crew"] >= x["price"]:
            raise SystemExit(f'{p["slug"]}: {x["slug"]} 공동구매가({x["crew"]})가 정상가({x["price"]})보다 낮지 않습니다.')
    for k in p.get("kits", []):
        for s, _ in k["items"]:
            if s not in slugs:
                raise SystemExit(f'{p["slug"]}: 구성 예 "{k["t"]}" 의 품목 {s} 가 products 에 없습니다.')
        crew, _ = crew_page.kit_total(p, k)
        if crew < p["minOrder"]:
            print(f'주의: {p["slug"]} 구성 예 "{k["t"]}" 합계 {crew:,}원이 최소 주문 금액 {p["minOrder"]:,}원보다 적습니다.')


def sitemap(progs):
    day = datetime.date.today().isoformat()
    locs = []
    if crew_page.hub_indexable(progs):
        locs.append(crew_page.SITE + "/")
    locs += [crew_page.url(p) for p in progs if crew_page.indexable(p)]
    urls = "".join(f"""
  <url>
    <loc>{u}</loc>
    <lastmod>{day}</lastmod>
    <changefreq>weekly</changefreq>
  </url>""" for u in locs)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}
</urlset>
"""


def main():
    check_only = "--check" in sys.argv
    progs = load()
    out = {"index.html": crew_page.render_hub(progs), "404.html": crew_page.render_404()}
    for p in progs:
        out[f'{p["slug"]}/index.html'] = crew_page.RENDERERS[p["type"]](p)
    sm = ROOT / "sitemap.xml"
    old_sm = sm.read_text(encoding="utf-8") if sm.exists() else ""
    new_sm = sitemap(progs)
    strip = lambda s: "\n".join(l for l in s.splitlines() if "<lastmod>" not in l)  # 날짜만 바뀐 sitemap 은 쓰지 않음
    if strip(old_sm) != strip(new_sm):
        out["sitemap.xml"] = new_sm
    changed = []
    for name, text in out.items():
        f = ROOT / name
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            changed.append(name)
            if not check_only:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text, encoding="utf-8")
    if check_only and changed:
        print("다시 빌드가 필요합니다:", ", ".join(changed))
        sys.exit(1)
    print("바뀐 파일:", ", ".join(changed) if changed else "없음")


if __name__ == "__main__":
    main()
