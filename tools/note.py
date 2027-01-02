"""トップの「note 最新の記事」を、note（https://note.com/aizawa7oto）の最新の記事に書き換える。

GitHub Actions（.github/workflows/note.yml）が毎日動かす。手元でも
  python3 tools/note.py
で動く（試すときは python3 tools/note.py ファイル.xml で、RSS のファイルを読ませられる）。
note の RSS を読み、index.html の <!-- note -->…<!-- /note --> のあいだを書き換え、
見出し画像を assets/img/note/ に保存する（古いものは消す）。
記事が0本のうちは、欄ごと出さない。読めなかったときは何も変えずに終わる。
"""
import email.utils
import hashlib
import html
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

USER = "aizawa7oto"
COUNT = 3
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
THUMBS = ROOT / "assets/img/note"
PROFILE = f"https://note.com/{USER}"
FEED = f"{PROFILE}/rss"
MEDIA = "http://search.yahoo.com/mrss/"
UA = {"User-Agent": "Mozilla/5.0 (site updater)"}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def text_of(s):
    s = re.sub(r"<[^>]+>", "", html.unescape(s or ""))
    return re.sub(r"\s+", " ", s).strip()


def parse(xml):
    root = ET.fromstring(xml)
    posts = []
    for it in root.iter("item"):
        link = (it.findtext("link") or "").strip()
        title = text_of(it.findtext("title"))
        if not link.startswith("https://note.com/") or not title:
            continue
        date = ""
        try:
            d = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "")
            date = f"{d.year}.{d.month}.{d.day}"
        except Exception:
            pass
        thumb = ""
        t = it.find(f"{{{MEDIA}}}thumbnail")
        if t is not None:
            thumb = (t.get("url") or t.text or "").strip()
        posts.append({"link": link, "title": title, "date": date, "thumb": thumb,
                      "desc": text_of(it.findtext("description"))[:120]})
        if len(posts) == COUNT:
            break
    return posts


def render(posts):
    if not posts:
        return "<!-- note -->\n<!-- /note -->"
    THUMBS.mkdir(parents=True, exist_ok=True)
    keep, items = set(), []
    for p in posts:
        img = '<span class="note-noimg" aria-hidden="true">note</span>'
        if p["thumb"].startswith("https://"):
            name = hashlib.sha1(p["thumb"].encode()).hexdigest()[:16] + ".jpg"
            path = THUMBS / name
            try:
                if not path.exists():
                    path.write_bytes(fetch(p["thumb"]))
                keep.add(name)
                img = f'<img src="assets/img/note/{name}" alt="" width="400" height="210" loading="lazy">'
            except Exception as e:
                print("見出し画像を取れなかった:", p["link"], e)
        items.append(
            f'<a class="note-item" href="{html.escape(p["link"])}">{img}'
            f'<span class="note-title">{html.escape(p["title"])}</span>'
            f'<span class="note-desc">{html.escape(p["desc"])}</span>'
            f'<span class="note-date">{p["date"]}</span></a>'
        )
    for old in THUMBS.glob("*.jpg"):
        if old.name not in keep:
            old.unlink()
    return f"""<!-- note -->
<section class="section-sm bg-sand">
<div class="wrap stack-lg">
<div class="row" style="justify-content: space-between; align-items: flex-end; gap: 24px">
<div class="stack-sm measure">
<p class="eyebrow">NOTE</p>
<h2 class="title">note 最新の記事</h2>
<p class="muted">音楽のこと、日々のこと。</p>
</div>
<a class="btn btn-note" href="{PROFILE}">note をもっと読む →</a>
</div>
<div class="note-grid">
""" + "\n".join(items) + """
</div>
</div>
</section>
<!-- /note -->"""


def main():
    try:
        xml = pathlib.Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else fetch(FEED)
        posts = parse(xml)
    except Exception as e:
        print("RSS を読めなかったので、何も変えない:", e)
        return 0
    block = render(posts)
    text = PAGE.read_text()
    new, n = re.subn(r"<!-- note -->.*?<!-- /note -->", lambda _: block, text, flags=re.S)
    if n != 1:
        print("index.html に <!-- note --> の目印が見つからない")
        return 1
    if new != text:
        PAGE.write_text(new)
        print("更新した:", len(posts), "本")
    else:
        print("変わりなし")
    return 0


if __name__ == "__main__":
    sys.exit(main())
