"""トップの「YouTube 最新動画」を、チャンネルの最新動画（ショートを除く）に書き換える。

GitHub Actions（.github/workflows/youtube.yml）が毎日動かす。手元でも
  python3 tools/youtube.py
で動く。YouTube の RSS（APIキー不要）を読み、index.html の
<!-- youtube -->…<!-- /youtube --> のあいだを書き換え、サムネイルを
assets/img/youtube/ に保存する（古いサムネイルは消す）。
読めなかったときは何も変えずに終わる。
"""
import html
import pathlib
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

CHANNEL_ID = "UC1RA7qoUDi4mh6AIpVaS3tA"
COUNT = 6
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
THUMBS = ROOT / "assets/img/youtube"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
UA = {"User-Agent": "Mozilla/5.0 (site updater)"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def is_short(video_id):
    """/shorts/ID がそのまま開ければショート。普通の動画は /watch へ転送される。"""
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(f"https://www.youtube.com/shorts/{video_id}", headers=UA, method="HEAD")
    try:
        return opener.open(req, timeout=20).status == 200
    except urllib.error.HTTPError:
        return False  # 3xx（転送）は普通の動画
    except Exception:
        return False


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def main():
    try:
        root = ET.fromstring(fetch(FEED))
    except Exception as e:
        print("RSS を読めなかったので、何も変えない:", e)
        return 0
    videos = []
    for entry in root.findall("a:entry", NS):
        vid = entry.findtext("yt:videoId", namespaces=NS)
        title = entry.findtext("a:title", namespaces=NS) or ""
        published = (entry.findtext("a:published", namespaces=NS) or "")[:10]
        if not vid or is_short(vid):
            continue
        videos.append((vid, title, published))
        if len(videos) == COUNT:
            break
    if not videos:
        print("動画が見つからなかったので、何も変えない")
        return 0

    THUMBS.mkdir(parents=True, exist_ok=True)
    keep = set()
    for vid, _, _ in videos:
        path = THUMBS / f"{vid}.jpg"
        keep.add(path.name)
        if not path.exists():
            try:
                path.write_bytes(fetch(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg"))
            except Exception as e:
                print("サムネイルを取れなかった:", vid, e)
    for old in THUMBS.glob("*.jpg"):
        if old.name not in keep:
            old.unlink()

    items = []
    for vid, title, published in videos:
        y, m, d = published.split("-") if published else ("", "", "")
        date = f"{int(y)}.{int(m)}.{int(d)}" if published else ""
        t = html.escape(title)
        items.append(
            f'<a class="yt-item" href="https://www.youtube.com/watch?v={vid}">'
            f'<img src="assets/img/youtube/{vid}.jpg" alt="" width="320" height="180" loading="lazy">'
            f'<span class="yt-title">{t}</span><span class="yt-date">{date}</span></a>'
        )
    block = "<!-- youtube -->\n<div class=\"yt-grid\">\n" + "\n".join(items) + "\n</div>\n<!-- /youtube -->"
    text = PAGE.read_text()
    new, n = re.subn(r"<!-- youtube -->.*?<!-- /youtube -->", lambda _: block, text, flags=re.S)
    if n != 1:
        print("index.html に <!-- youtube --> の目印が見つからない")
        return 1
    if new != text:
        PAGE.write_text(new)
        print("更新した:", ", ".join(v[0] for v in videos))
    else:
        print("変わりなし")
    return 0


if __name__ == "__main__":
    sys.exit(main())
