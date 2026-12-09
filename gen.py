#!/usr/bin/env python3
"""يحدّث شبكة الفيديوهات في index.html من خلاصة RSS بتاعة القناة.

الاستخدام: python3 gen.py [index.html]
محتاج بس بايثون 3 ومفيش أي مفاتيح أو توكنات.
"""
import html
import re
import sys
import urllib.error
import urllib.request

# ==== إعدادات الموقع ====
CHANNEL_ID = "UC5jwVQtFB7_aHgdDWfbC1pg"
TITLED = True
LIMIT = 15
# ========================

CARD = ('<a class="card" href="{url}"><img loading="lazy" '
        'src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt=""><span>\u25b6</span></a>')

TITLED_CARD = ('<div class="card"><a href="{url}"><img loading="lazy" '
               'src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" '
               'style="width:100%;border-radius:8px"></a><h3><a href="{url}">{title}</a></h3></div>')

_VERTICAL = {}


def is_vertical(vid):
    """الشورتس ليها صورة رأسية oar2، الطويلة لأ."""
    if vid in _VERTICAL:
        return _VERTICAL[vid]
    url = "https://i.ytimg.com/vi/%s/oar2.jpg" % vid
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            ok = r.status == 200
    except urllib.error.HTTPError as e:
        ok = e.code != 404
    except Exception:
        ok = True
    _VERTICAL[vid] = ok
    return ok


def feed():
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL_ID
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    body = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    out = []
    for entry in re.findall(r"<entry>.*?</entry>", body, re.S)[:LIMIT]:
        vid = re.search(r"<yt:videoId>(.*?)</yt:videoId>", entry).group(1)
        title = html.unescape(re.search(r"<title>(.*?)</title>", entry, re.S).group(1))
        out.append((vid, title))
    return out


def grid_bounds(page):
    """يرجّع (بداية المحتوى، نهايته) جوه أول div class="grid"."""
    m = re.search(r'<div class="grid"[^>]*>', page)
    if not m:
        raise SystemExit("مفيش div class=\"grid\" في الصفحة")
    i = m.end()
    depth = 1
    pos = i
    tag = re.compile(r"</?div\b", re.I)
    while True:
        t = tag.search(page, pos)
        if not t:
            raise SystemExit("الـdiv مش مقفول")
        depth += -1 if page.startswith("</", t.start()) else 1
        pos = t.end()
        if depth == 0:
            return i, t.start()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
    page = open(path, encoding="utf-8").read()
    items = feed()
    if not items:
        print("الخلاصة فاضية، مفيش تغيير")
        return
    cards = []
    for vid, title in items:
        if is_vertical(vid):
            url = "https://www.youtube.com/shorts/" + vid
        else:
            url = "https://www.youtube.com/watch?v=" + vid
        if TITLED:
            cards.append(TITLED_CARD.format(url=url, vid=vid, title=html.escape(title)))
        else:
            cards.append(CARD.format(url=url, vid=vid))
    start, end = grid_bounds(page)
    new = page[:start] + "".join(cards) + page[end:]
    if new == page:
        print("مفيش تغيير")
        return
    open(path, "w", encoding="utf-8").write(new)
    print("اتحدّث: %d فيديو" % len(items))


if __name__ == "__main__":
    main()
