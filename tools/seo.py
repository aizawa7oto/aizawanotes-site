#!/usr/bin/env python3
"""検索エンジンと SNS 向けの設定（見た目は変わらない）を、全ページにそろえる。

ページを足したり、タイトルや説明文を変えたりしたら実行する:
    python3 tools/seo.py

やること:
- 各ページの <head> の <!-- seo --> ... <!-- /seo --> の間を書き換える
  （正式なアドレス、SNS で共有したときのタイトル・説明・写真、検索エンジン向けの人物・団体の情報）
- sitemap.xml と robots.txt を作り直す

タイトルと説明文は、各ページの <title> と <meta name="description"> から取る。
"""
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent

# 公開するときのアドレス。変わったらここだけ直す
SITE = "https://www.aizawanotes.com/"
SITE_NAME = "アイザワノーツ｜相澤直人"

# 検索にも SNS にも出さないページ
SKIP = {"aikon/member/index.html", "404.html"}

# SNS で共有したときの写真（1200×630）。ここにないページは top.jpg
OG_IMAGE = {
    "aikon/index.html": "assets/img/og/aikon.jpg",
    "yumecan/index.html": "assets/img/og/yumecan.jpg",
}
OG_DEFAULT = "assets/img/og/top.jpg"

NAOTO_SNS = [
    "https://www.youtube.com/channel/UC1RA7qoUDi4mh6AIpVaS3tA",
    "https://x.com/aizawa7010",
    "https://www.instagram.com/aizawa7oto",
    "https://www.facebook.com/naotoaizawa",
    "https://note.com/aizawa7oto",
]

PERSON = {
    "@type": "Person",
    "@id": SITE + "#naoto",
    "name": "相澤直人",
    "alternateName": "Naoto Aizawa",
    "jobTitle": ["指揮者", "作曲家"],
    "description": "指揮者、作曲家。東京藝術大学および洗足学園音楽大学講師。アイザワノーツ合同会社代表。",
    "url": SITE,
    "worksFor": {"@id": SITE + "#company"},
    "sameAs": NAOTO_SNS,
}

COMPANY = {
    "@type": "Organization",
    "@id": SITE + "#company",
    "name": "アイザワノーツ合同会社",
    "alternateName": "AizawaNotes, LLC",
    "url": SITE,
    "logo": SITE + "assets/img/logo-square.png",
    "founder": {"@id": SITE + "#naoto"},
    "address": {"@type": "PostalAddress", "addressRegion": "東京都", "addressLocality": "杉並区", "addressCountry": "JP"},
}

WEBSITE = {
    "@type": "WebSite",
    "@id": SITE + "#website",
    "name": SITE_NAME,
    "url": SITE,
    "inLanguage": "ja",
    "publisher": {"@id": SITE + "#company"},
}


def choir(page, name, logo, sns):
    return {
        "@type": "MusicGroup",
        "name": name,
        "url": SITE + page,
        "logo": SITE + logo,
        "image": SITE + OG_IMAGE[page + "index.html"],
        "genre": "合唱",
        "sameAs": sns,
    }


LD = {
    "index.html": [WEBSITE, PERSON, COMPANY],
    "contact/index.html": [COMPANY],
    "en/index.html": [PERSON],
    "aikon/index.html": [choir("aikon/", "あい混声合唱団", "assets/img/aikon-logo.png",
                               ["https://x.com/ai_kon", "https://www.instagram.com/aikon_since2007/"])],
    "yumecan/index.html": [choir("yumecan/", "女声合唱団 ゆめの缶詰", "assets/img/yumecan-logo.png",
                                 ["https://x.com/yumecan_choir", "https://www.instagram.com/yumecan_choir/"])],
}


def page_url(rel):
    return SITE + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def block(rel, text):
    title = re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip()
    m = re.search(r'<meta name="description" content="(.*?)">', text)
    desc = m.group(1) if m else ""
    url = page_url(rel)
    img = SITE + OG_IMAGE.get(rel, OG_DEFAULT)
    lines = [
        "<!-- seo -->",
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:type" content="{"website" if rel == "index.html" else "article"}">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:locale" content="{"en_US" if rel.startswith("en/") else "ja_JP"}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if rel in LD:
        data = {"@context": "https://schema.org", "@graph": LD[rel]}
        lines.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>")
    lines.append("<!-- /seo -->")
    return "\n".join(lines)


def lastmod(page):
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(page)], cwd=ROOT,
                         capture_output=True, text=True).stdout.strip()
    return out


def main():
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "tools" not in p.parts)
    urls = []
    for page in pages:
        rel = page.relative_to(ROOT).as_posix()
        if rel in SKIP:
            continue
        text = page.read_text(encoding="utf-8")
        b = block(rel, text)
        if "<!-- seo -->" in text:
            new = re.sub(r"<!-- seo -->.*?<!-- /seo -->", lambda m: b, text, flags=re.S)
        else:
            new = text.replace('<link rel="icon"', b + '\n<link rel="icon"', 1)
        if new != text:
            page.write_text(new, encoding="utf-8")
            print("updated", rel)
        urls.append((page_url(rel), lastmod(page)))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        sm.append(f"<url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    main()
