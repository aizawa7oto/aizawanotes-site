#!/usr/bin/env python3
"""全ページのヘッダーとフッターを、このファイルの中身にそろえる。

メニューや下の帯を変えたら、このファイルを直して実行する:
    python3 tools/layout.py

各ページの <!-- header --> ... <!-- /header --> と
<!-- footer --> ... <!-- /footer --> の間が書き換わる。
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# (ファイル, メニューの名前)。トップからの相対パスで書く
NAV = [
    ("media/index.html", "メディア・制作"),
    ("performance/index.html", "演奏・レコーディング"),
    ("requests/index.html", "ご依頼について"),
    ("seminar/index.html", "セミナー"),
    ("lesson/index.html", "レッスン"),
    ("news/index.html", "お知らせ"),
    ("contact/index.html", "お問い合わせ"),
]
STORE = "https://aizawanotes.shop/"

# 下の段（ホーム合唱団）。会社にとってもいちばん大事な活動なので、直接飛べるようにする
CHOIRS = [
    ("choirs/aikon/index.html", "あい混声合唱団"),
    ("choirs/yumecan/index.html", "女声合唱団 ゆめの缶詰"),
]

FOOTER_LINKS = [
    ("contact/index.html#company", "会社概要"),
    ("profile-kit/index.html", "プロフィール資料（主催者の方へ）"),
    ("en/index.html", "English"),
    (STORE, "オフィシャルストア"),
    ("https://jcanet.or.jp/news/chorus_pr.htm", "#合唱すごいぜ（全日本合唱連盟）"),
    ("https://x.com/letschorus_jca", "#合唱やろうぜ（X）"),
    ("legal/tokushoho.html", "特定商取引法に基づく表記"),
    ("legal/privacy.html", "プライバシーポリシー"),
    ("legal/terms.html", "利用規約"),
]

BAG = ('<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" '
       'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
       '<path d="M5 8h14l-1.2 11.2a1 1 0 0 1-1 .8H7.2a1 1 0 0 1-1-.8L5 8z"></path>'
       '<path d="M9 8V6a3 3 0 0 1 6 0v2"></path></svg>')


def href(base, target):
    return target if target.startswith("http") else base + target


def header(base, current):
    items = []
    for path, name in NAV:
        cur = ' aria-current="page"' if path == current else ""
        items.append(f'<a href="{href(base, path)}"{cur}>{name}</a>')
    items.append(f'<a class="nav-store" href="{STORE}">{BAG}オフィシャルストア</a>')
    nav = "\n".join(items)
    choirs = []
    for path, name in CHOIRS:
        cur = ' aria-current="page"' if path == current else ""
        choirs.append(f'<a href="{href(base, path)}"{cur}>{name}</a>')
    choir_nav = "\n".join(choirs)
    return (f'<!-- header -->\n<header class="site-header">\n<div class="wrap header-main">\n'
            f'<a class="site-logo" href="{base}index.html"><img src="{base}assets/img/logo.png" alt="AizawaNotes アイザワノーツ" width="640" height="137"></a>\n'
            f'<nav class="site-nav" aria-label="メインメニュー">\n{nav}\n</nav>\n</div>\n'
            f'<nav class="choir-bar" aria-label="ホーム合唱団">\n<div class="wrap">\n<span class="choir-bar-label">ホーム合唱団</span>\n{choir_nav}\n</div>\n</nav>\n'
            f'</header>\n<!-- /header -->')


def footer(base):
    links = "\n".join(f'<a href="{href(base, p)}">{n}</a>' for p, n in FOOTER_LINKS)
    return (f'<!-- footer -->\n<footer class="site-footer">\n<div class="wrap">\n<div>\n'
            f'<img src="{base}assets/img/logo-white.png" alt="AizawaNotes" width="640" height="137">\n'
            f'<p>アイザワノーツ合同会社</p>\n<p>© AizawaNotes, LLC</p>\n</div>\n'
            f'<nav aria-label="会社の情報">\n{links}\n</nav>\n</div>\n</footer>\n<!-- /footer -->')


def main():
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "tools" not in p.parts)
    for page in pages:
        rel = page.relative_to(ROOT).as_posix()
        depth = rel.count("/")
        base = "../" * depth
        text = page.read_text(encoding="utf-8")
        new = re.sub(r"<!-- header -->.*?<!-- /header -->", lambda m: header(base, rel), text, flags=re.S)
        new = re.sub(r"<!-- footer -->.*?<!-- /footer -->", lambda m: footer(base), new, flags=re.S)
        if new != text:
            page.write_text(new, encoding="utf-8")
            print("updated", rel)


if __name__ == "__main__":
    main()
