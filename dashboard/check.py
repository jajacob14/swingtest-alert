"""CI smoke test for the live dashboard: run the collectors ~60 s against the real public feeds, then print what the page
would show. Run by the kcrypto-research workflow (script=dashboard/check.py). Prints no topic names."""
import json, os, sys, threading, time, urllib.request, urllib.error
if not os.getenv("NTFY_TOPICS"): os.environ["NTFY_TOPICS"] = (os.getenv("KC_NTFY_TOPIC") or "") + "," + (os.getenv("KW_NTFY_TOPIC") or "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live
from http.server import ThreadingHTTPServer

SIDECHK = []                                        # Hyperliquid: does side "B" (taker buy) trade at/above the mid?
_orig_add = live.add_trade
def _wrap(c, t, p, q, sd, tid=None):
    if live.GROUP[c] == "commodity" and live.S[c]["hl_px"]: SIDECHK.append((c, sd, p, live.S[c]["hl_px"]))
    return _orig_add(c, t, p, q, sd, tid)
live.add_trade = _wrap
live.start()
FOC = ("BTC", "SOL", "GOLD", "WTI", "NATGAS")
def focus():
    while True:
        for c in FOC: live.FOCUS[c] = time.time()
        time.sleep(3)
threading.Thread(target=focus, daemon=True).start()
srv = ThreadingHTTPServer(("127.0.0.1", 8090), live.Handler); threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(int(os.getenv("CHECK_SECS", 200)))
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
print("\n==== LIVE FEED CHECK (every market) ====")
now = time.time()
for c in live.MARKETS:
    S = live.S[c]
    try: st = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8090/api/state?coin={c}").read())
    except urllib.error.HTTPError as e: print(c, "STATE ERROR", e.read()[:1500]); continue
    cd = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8090/api/candles?coin={c}").read())
    lv = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8090/api/live?coin={c}").read())
    f1, f5 = st.get("flow1") or {}, st.get("flow5") or {}; bars = st.get("bars") or []
    print(f"{c:9s} px {st.get('px')} src {st.get('px_src', 'coinbase')} age {round(now - S['px_t'], 1) if S['px_t'] else None}s | trades {len(S['trades'])} "
          f"flow1 n {f1.get('n')} share {f1.get('share') and round(f1['share'], 2)} | flow5 n {f5.get('n')} | bars$ {[round(x['b'] + x['s']) for x in bars[-4:]]} "
          f"| book {'yes' if st.get('book') else 'no'} | candles {len(cd)} last {cd[-1]['time'] if cd else None} age {round(now - cd[-1]['time']) if cd else None}s "
          f"bv/sv {[(round(k.get('bv', 0)), round(k.get('sv', 0))) for k in cd[-3:]]} | live candle {lv.get('candle')} | hl_live {st.get('hl_live')} hb {S.get('hb')} "
          f"px_k {st.get('px_k')}")
# stream completeness: base volume of the last 2 closed minutes, our tape vs Coinbase's own candle
for c in ("BTC", "ETH", "SOL", "DOGE", "HYPE"):
    try:
        m = int(now // 60 * 60) - 120
        ours = [sum(q for t, p, q, sd in list(live.S[c]["trades"]) if mm <= t < mm + 60) for mm in (m, m + 60)]
        j = live.get(f"{live.CB}/products/{c}-USD/candles", granularity=60, start=m, end=m + 120)
        cbv = {int(x[0]): x[5] for x in j}
        print(f"VOLCHECK {c}: ours {[round(x, 4) for x in ours]} coinbase {[round(cbv.get(mm, -1), 4) for mm in (m, m + 60)]}")
    except Exception as e: print("VOLCHECK", c, "ERR", e)
import collections
agg = collections.defaultdict(lambda: [0, 0, 0, 0])
for c, sd, p, mid in SIDECHK:
    a = agg[c]
    if sd > 0: a[0] += 1; a[1] += p >= mid
    else: a[2] += 1; a[3] += p <= mid
print("GAPS", {c: (live.S[c].get("last_tid"), live.S[c].get("bf_t") and round(time.time() - live.S[c]["bf_t"])) for c in live.COINS})
print("HL SIDECHECK (B trades at/above mid, A trades at/below mid):", {c: f"B {a[1]}/{a[0]} · A {a[3]}/{a[2]}" for c, a in agg.items()})
print("\nfeed", len(s.get("feed") or []), "pushes seen; last titles:", [x["title"][:60] for x in (s.get("feed") or [])[:3]])
print("DASHCHECK OK")
