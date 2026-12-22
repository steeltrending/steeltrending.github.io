#!/usr/bin/env python3
"""首頁影片：從鋼鐵潮流 YouTube 頻道的「鋼鐵週報」「產業新聞」「中鋼與台灣鋼鐵股｜財報・盤價・下游鋼廠」三個播放清單，找出最新的一支影片，存成 data/youtube.json。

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
WANT = ["鋼鐵週報", "產業新聞", "中鋼與台灣鋼鐵股"]          # 播放清單名稱（包含這些字即可）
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


def feed(url):
    """YouTube RSS（頻道或播放清單），回傳 [{id,title,published}]。"""
    root = ET.fromstring(get(url))
    out = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS)
        if vid:
            out.append({"id": vid, "title": e.findtext("a:title", namespaces=NS), "published": e.findtext("a:published", namespaces=NS)})
    return out


def rel_texts(html):
    """播放清單頁每支影片的相對上架時間文字（如「3 週前」），依清單順序。"""
    out = []
    for seg in re.split(r'"(?:playlistVideoRenderer|lockupViewModel)":', html)[1:]:
        v = re.search(r'"(?:videoId|contentId)":"([\w-]{11})"', seg)
        t = re.search(r'(\d+\s*(?:秒|分鐘|小時|天|週|個月|年)前)', seg[:6000])
        if v:
            out.append((v.group(1), t.group(1) if t else ""))
    return out


AGO = {"秒": 1 / 86400, "分鐘": 1 / 1440, "小時": 1 / 24, "天": 1, "週": 7, "個月": 30, "年": 365}


def _items_from(text, items):
    """播放清單頁（或續頁 JSON）中每支影片的 ID、標題、相對上架時間（例「5 天前」→ 5 天）。"""
    seen = {it["id"] for it in items}
    for seg in re.split(r'"(?:playlistVideoRenderer|lockupViewModel)":', text)[1:]:
        v = re.search(r'^\{"videoId":"([\w-]{11})"', seg) or re.search(r'"contentId":"([\w-]{11})"', seg) or re.search(r'"videoId":"([\w-]{11})"', seg)
        if not v or v.group(1) in seen:
            continue
        head = seg[:20000]
        t = re.search(r'"title":\{"runs":\[\{"text":"((?:[^"\\]|\\.)*)"', head) or re.search(r'"title":\{"content":"((?:[^"\\]|\\.)*)"', head)
        a = re.search(r'(\d+)\s*(秒|分鐘|小時|天|週|個月|年)前', head)
        try:
            title = json.loads('"%s"' % t.group(1)) if t else ""
        except Exception:  # noqa: BLE001
            title = t.group(1) if t else ""
        items.append({"id": v.group(1), "title": title, "ago": int(a.group(1)) * AGO[a.group(2)] if a else None})
        seen.add(v.group(1))


def _ids_from(text, ids):
    for m in re.finditer(r'"(?:playlistVideoRenderer|playlistPanelVideoRenderer)":\{"videoId":"([\w-]{11})"', text):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    for seg in text.split('"lockupViewModel":')[1:]:
        c = re.search(r'"contentId":"([\w-]{11})"', seg)
        if c and c.group(1) not in ids:
            ids.append(c.group(1))


PL_ITEMS = {}


def playlist_ids(pid):
    """播放清單全部影片 ID（依清單順序）。頁面一次只給 100 支，其餘以 continuation 逐頁讀取；
    兩個清單都是舊片在前，新片在最後，所以一定要讀完整份。"""
    html = get("https://www.youtube.com/playlist?list=%s&hl=zh-TW" % pid)
    ids = []
    _ids_from(html, ids)
    items = []
    _items_from(html, items)
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html)
    ver = re.search(r'"INNERTUBE_CONTEXT_CLIENT_VERSION":"([^"]+)"', html)
    tok = re.search(r'"continuationCommand":\{"token":"([^"]+)"', html)
    pages = 0
    while key and ver and tok and pages < 30:
        body = json.dumps({"context": {"client": {"clientName": "WEB", "clientVersion": ver.group(1), "hl": "zh-TW", "gl": "TW"}},
                           "continuation": tok.group(1)}).encode()
        req = urllib.request.Request("https://www.youtube.com/youtubei/v1/browse?key=" + key.group(1) + "&prettyPrint=false",
                                     data=body, headers=dict(UA, **{"Content-Type": "application/json"}))
        text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
        n = len(ids); _ids_from(text, ids); _items_from(text, items); pages += 1
        tok = re.search(r'"continuationCommand":\{"token":"([^"]+)"', text)
        if len(ids) == n:
            break
    if os.environ.get("YT_DEBUG"):
        print("  [%s] 共 %d 支（續頁 %d 次），最後 3 支：%s" % (pid, len(ids), pages, [(i["id"], i["title"][:20], i["ago"]) for i in items[-3:]]))
        if not items:
            i = html.find('"playlistVideoRenderer"'); j = html.find('"lockupViewModel"')
            k = i if i >= 0 else j
            print("  [樣本] pvr=%d lockup=%d：%s" % (html.count('"playlistVideoRenderer"'), html.count('"lockupViewModel"'), html[k:k + 2500] if k >= 0 else "無"))
    PL_ITEMS[pid] = items
    return ids


def video_info(vid):
    """影片頁的標題與發布時間（RSS 沒涵蓋的影片才用）。"""
    html = get("https://www.youtube.com/watch?v=%s&hl=zh-TW" % vid)
    d = re.search(r'"(?:publishDate|uploadDate)":"([^"]+)"', html) or re.search(r'itemprop="(?:datePublished|uploadDate)" content="([^"]+)"', html)
    t = re.search(r'<meta name="title" content="([^"]*)"', html) or re.search(r'"title":"([^"]+)","lengthSeconds"', html)
    return {"id": vid, "title": (t.group(1) if t else ""), "published": d.group(1) if d else ""}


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
    # 頻道最新 15 支上傳（含發布時間）＋ 兩個清單的影片 ID，交集中最新者即為首頁影片
    try:
        cid = re.search(r'channel_id=(UC[\w-]{22})', get(CHANNEL + "?hl=zh-TW")).group(1)
        uploads = {v["id"]: v for v in feed("https://www.youtube.com/feeds/videos.xml?channel_id=" + cid)}
        if os.environ.get("YT_DEBUG"):
            for v in list(uploads.values())[:15]:
                print("  上傳：", v["published"][:10], v["id"], v["title"][:40])
    except Exception as e:  # noqa: BLE001
        print("  頻道 RSS 讀取失敗：", e); uploads = {}
    vids = []
    for title, pid in picked:
        try:
            ids = playlist_ids(pid)
        except Exception as e:  # noqa: BLE001
            print("  %s 讀取失敗：%s" % (title, e)); continue
        hit = [dict(uploads[i], playlist=title) for i in ids if i in uploads]
        # 不在近 15 支上傳（每日 Shorts 會把週報擠出 RSS）：用清單頁的「N 天前」推算上架日期
        now = dt.datetime.now(dt.timezone.utc)
        have = {h["id"] for h in hit}
        for it in PL_ITEMS.get(pid, []):
            if it["id"] not in have and it["ago"] is not None and it["title"]:
                hit.append({"id": it["id"], "title": it["title"], "playlist": title, "approx": True,
                            "published": (now - dt.timedelta(days=it["ago"])).replace(microsecond=0).isoformat()})
        if not any(not h.get("approx") for h in hit) and not any(h.get("approx") for h in hit) and PL_ITEMS.get(pid):
            last = PL_ITEMS[pid][-1]      # 都查不到時間：清單是舊片在前，取最後一支
            hit.append({"id": last["id"], "title": last["title"], "playlist": title, "published": ""})
        if not hit and ids:   # 近 15 支上傳都不在清單內：查清單頭尾各幾支影片的發布時間
            for i in (ids if len(ids) <= 20 else list(dict.fromkeys(ids[:3] + ids[-3:]))):   # 小清單整份查
                try:
                    v = video_info(i)
                    if v["published"]:
                        hit.append(dict(v, playlist=title))
                except Exception as e:  # noqa: BLE001
                    print("  影片 %s 讀取失敗：%s" % (i, e))
        print("  %s（%s）：清單 %d 支，取得發布時間 %d 支" % (title, pid, len(ids), len(hit)))
        vids += hit
    if not vids:
        print("沒有取得任何影片，保留既有檔案"); sys.exit(0 if old else 1)
    seen, uniq = set(), []
    for v in sorted(vids, key=lambda v: v["published"] or "", reverse=True):
        if v["id"] not in seen:
            seen.add(v["id"]); uniq.append(v)
    # 首頁左側固定放「鋼鐵週報」最新一支；右側固定放「中鋼與台灣鋼鐵股」清單最新一支
    weekly = next((v for v in uniq if "鋼鐵週報" in (v.get("playlist") or "")), None)
    csc = [v for v in vids if "中鋼與台灣鋼鐵股" in (v.get("playlist") or "")]     # 從 vids 找：同一支在多個清單時，去重後清單名稱會不同
    latest = max(csc, key=lambda v: v["published"] or "") if csc else old.get("latest")   # 這次讀不到就沿用上次
    data = {"channel": CHANNEL, "playlists": [{"title": t, "id": i} for t, i in picked],
            "latest": latest, "weekly": weekly, "items": uniq[:8]}
    if {k: v for k, v in old.items() if k != "updated"} == data:
        print("沒有新影片"); return
    data["updated"] = dt.datetime.now(TPE).replace(microsecond=0).isoformat()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1); f.write("\n")
    print("最新影片：", uniq[0])


if __name__ == "__main__":
    main()
