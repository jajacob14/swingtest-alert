"""CI smoke test for the live dashboard: run the collectors ~60 s against the real public feeds, then print what the page
would show. Run by the kcrypto-research workflow (script=dashboard/check.py). Prints no topic names."""
import json, os, sys, threading, time, urllib.request
if not os.getenv("NTFY_TOPICS"): os.environ["NTFY_TOPICS"] = (os.getenv("KC_NTFY_TOPIC") or "") + "," + (os.getenv("KW_NTFY_TOPIC") or "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live
from http.server import ThreadingHTTPServer

live.start()
FOC = ("BTC", "SOL", "GOLD", "WTI", "NATGAS")
def focus():
    while True:
        for c in FOC: live.FOCUS[c] = time.time()
        time.sleep(3)
threading.Thread(target=focus, daemon=True).start()
srv = ThreadingHTTPServer(("127.0.0.1", 8090), live.Handler); threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(int(os.getenv("CHECK_SECS", 75)))
page = urllib.request.urlopen("http://127.0.0.1:8090/").read()
print("page bytes", len(page), "| topics set:", sorted(live.BOT["topics"]), "| ntfy ok", live.BOT["ok"], live.BOT["err"])
for c in live.MARKETS:
    if c not in FOC:
        x = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8090/api/state?coin={'BTC' if live.GROUP[c] == 'crypto' else 'GOLD'}").read())["tabs"]
        x = next(t for t in x if t["coin"] == c)
        print(f"\n== tab {c}: px {x.get('px')} strike {x.get('strike')} dist {x.get('dist')} pct {x.get('dist_pct')} z {x.get('z')} kmid {x.get('kmid')} bot {(x.get('bot') or {}).get('kind')}")
        continue
    s = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8090/api/state?coin={c}").read())
    cd = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8090/api/candles?coin={c}").read())
    b = s.get("book") or {}; kb = s.get("kbook") or {}
    print(f"\n== {c}: px {s.get('px')} tk {s.get('tk')} strike {s.get('strike')} tl {s.get('tl') and round(s['tl'], 2)} z {s.get('z') and round(s['z'], 2)}"
          f" p_fair {s.get('p_fair') and round(s['p_fair'], 3)} kmid {s.get('kmid')} candles {len(cd)} err {s.get('err')!r}")
    print("   proj", {k: round(v, 4) for k, v in (s.get("proj") or {}).items()}, "| lock", s.get("lock"))
    print("   kalshi book yb/ya", kb.get("yb"), kb.get("ya"), "levels", len(kb.get("yes") or []), len(kb.get("no") or []), "| kflow", s.get("kflow"))
    print("   cb book step", b.get("step"), "imb", b.get("imb") and round(b["imb"], 3), "bids", (b.get("bids") or [])[:2], "asks", (b.get("asks") or [])[:2],
          "fake", b.get("fake_buy"), b.get("fake_sell"))
    f1, f5 = s.get("flow1") or {}, s.get("flow5") or {}
    print("   flow1", f1.get("share") and round(f1["share"], 3), f1.get("n"), "flow5", f5.get("share") and round(f5["share"], 3), f5.get("n"),
          "big", len(s.get("big") or []), "| kraken", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in (s.get("kraken") or {}).items()})
    print("   chart", {k: v.get("trend") for k, v in (s.get("chart") or {}).items()}, "| levels", {k: v for k, v in (s.get("levels") or {}).items() if k != "boxes"},
          "boxes", len((s.get("levels") or {}).get("boxes") or []))
    print("   bot", s.get("bot"), "| consistency", s.get("consistency"))
    print("   verdict", s.get("verdict"), "| minute", s.get("minute") and round(s["minute"], 2), "tape", len(s.get("tape") or []), "hi/lo", s.get("sess_hi"), s.get("sess_lo"), "atr14", s.get("atr14"), "ret", s.get("ret"))
    print("   gates", [(g["name"], g["st"], g["txt"][:70]) for g in s.get("gates") or []])
    print("   events", [e["text"][:60] for e in s.get("events") or []], "| record", s.get("record"), s.get("record_all"))
    print("   story", [x["k"] + " " + x["t"][:150] for x in s.get("story") or []])
    print("   comm", {k: s.get(k) for k in ("group", "closed", "px_src", "px_est", "est_age", "basis", "z_fut", "p_fair", "paxg", "whale_min")}, "| kflow", s.get("kflow"), "| kwhales", (s.get("kwhales") or [])[:3], "| settled", len(s.get("settled") or []))
    print("   calls", [(x.get("tk"), x["side"], x["branch"], x.get("ask"), x.get("peak"), x["minute"], x.get("result")) for x in (s.get("calls") or [])[:8]])
    if c in ("BTC", "GOLD"): print(f"STATEJSON{c} " + json.dumps(dict(state=s, candles=cd[-90:]), default=float))
print("\nfeed", len(s.get("feed") or []), "pushes seen; last titles:", [x["title"][:60] for x in (s.get("feed") or [])[:3]])
print("DASHCHECK OK")
