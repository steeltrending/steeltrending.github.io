#!/usr/bin/env python3
"""首頁影片：從鋼鐵潮流 YouTube 頻道的「鋼鐵潮流」「鋼鐵週報」兩個播放清單，找出最新的一支影片，存成 data/youtube.json。

由 .github/workflows/youtube.yml 每隔數小時執行；頻道上傳新片並加入播放清單後，首頁就會自動換成最新影片。
做法：讀頻道「播放清單」頁找出兩個清單的 ID（清單改名或新增時自動跟上），再讀各清單的 RSS 取影片與發布時間。
抓取失敗時保留既有檔案。
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "youtube.json")
CHANNEL = "https://www.youtube.com/@steeltrending"
WANT = ["鋼鐵潮流", "鋼鐵週報"]          # 播放清單名稱（包含這些字即可）
TPE = dt.timezone(dt.timedelta(hours=8))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "zh-TW,zh;q=0.9", "Cookie": "CONSENT=YES+cb; SOCS=CAI"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "media": "http://search.yahoo.com/mrss/"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")


def playlists():
    """回傳 {清單名稱: 清單ID}（頻道播放清單頁的 ytInitialData）。"""
    html = get(CHANNEL + "/playlists?hl=zh-TW")
    found = {}
    if os.environ.get("YT_DEBUG"):
        print("  頁面長度 %d" % len(html))
        print("  channelId：", sorted(set(re.findall(r'"(?:channelId|externalId|browseId)":"(UC[\w-]{22})"', html)))[:3])
        print("  lockupViewModel %d、gridPlaylistRenderer %d、playlistId %d" % (html.count("lockupViewModel"), html.count("gridPlaylistRenderer"), html.count('"playlistId"')))
        for w in WANT + ["週報"]:
            for m in list(re.finditer(w, html))[:2]:
                print("  [%s] 片段：" % w, html[max(0, m.start() - 600):m.start() + 200])
    # 新版 lockupViewModel：每個區塊內各有一個標題與 contentId（順序不固定）
    for seg in html.split('"lockupViewModel":')[1:]:
        t = re.search(r'"lockupMetadataViewModel":\{"title":\{"content":"([^"]+)"', seg)
        c = re.search(r'"contentId":"((?:PL|OL)[\w-]+)"', seg)
        if t and c:
            found.setdefault(json.loads('"%s"' % t.group(1)), c.group(1))
    # 舊版 gridPlaylistRenderer
    for m in re.finditer(r'"playlistId":"(PL[\w-]+)","thumbnail".{0,3000}?"title":\{"runs":\[\{"text":"([^"]+)"', html):
        found.setdefault(json.loads('"%s"' % m.group(2)), m.group(1))
    return found


def feed(pid):
    root = ET.fromstring(get("https://www.youtube.com/feeds/videos.xml?playlist_id=" + pid))
    out = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS)
        if vid:
            out.append({"id": vid, "title": e.findtext("a:title", namespaces=NS), "published": e.findtext("a:published", namespaces=NS)})
    return root.findtext("a:title", namespaces=NS), out


def main():
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        old = {}
    try:
        pls = playlists()
    except Exception as e:  # noqa: BLE001
        print("讀取播放清單頁失敗：", e); pls = {}
    print("頻道播放清單：", json.dumps(pls, ensure_ascii=False))
    picked = []
    for w in WANT:
        hit = [(t, i) for t, i in pls.items() if w in t]
        if hit:
            picked.append(min(hit, key=lambda x: len(x[0])))       # 名稱最接近者
    if not picked:                                                 # 頁面讀不到時沿用上次的清單 ID
        picked = [(p["title"], p["id"]) for p in old.get("playlists", [])]
    vids = []
    for title, pid in picked:
        try:
            ft, items = feed(pid)
            for v in items:
                v["playlist"] = title
            vids += items
            print("  %s（%s）：%d 支" % (title, pid, len(items)))
        except Exception as e:  # noqa: BLE001
            print("  %s 讀取失敗：%s" % (title, e))
    if not vids:
        print("沒有取得任何影片，保留既有檔案"); sys.exit(0 if old else 1)
    seen, uniq = set(), []
    for v in sorted(vids, key=lambda v: v["published"] or "", reverse=True):
        if v["id"] not in seen:
            seen.add(v["id"]); uniq.append(v)
    data = {"channel": CHANNEL, "playlists": [{"title": t, "id": i} for t, i in picked],
            "latest": uniq[0], "items": uniq[:8]}
    if {k: v for k, v in old.items() if k != "updated"} == data:
        print("沒有新影片"); return
    data["updated"] = dt.datetime.now(TPE).replace(microsecond=0).isoformat()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1); f.write("\n")
    print("最新影片：", uniq[0])


if __name__ == "__main__":
    main()
