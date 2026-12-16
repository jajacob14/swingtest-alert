"""CI check: the Dell's own model % (dellmodel.py) vs the phone bot's pushed model % for the same coin and minute.
Runs MODEL_CHECK_MIN minutes (default 10). Never prints the ntfy topic."""
import os, re, sys, time, json
import requests
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import dellmodel as DM
P = lambda *a: print(*a, flush=True)
t_start = time.time(); mins = float(os.getenv("MODEL_CHECK_MIN", "10"))
DM.refresh()
P("models:", {k: dict(v) for k, v in DM.INFO.items()})
for prof, m in DM.MODS.items():                    # live correction from the restored bot cache when pcal.json isn't in git yet
    if prof not in DM.PCAL:
        try: m.live_learn(force=True); DM.PCAL[prof] = m._LL.get("pcal") or {}; P(prof, "pcal from cache:", {c: (round(v['a'], 2), round(v['b'], 2)) for c, v in DM.PCAL[prof].items()})
        except Exception as e: P(prof, "pcal from cache failed:", e)
mk = {}
def markets():
    now = time.time()
    for c, prof in DM.OF.items():
        if c not in mk or mk[c]["t1"] <= now + 5:
            w = DM.MODS[prof].open_window(c)
            if w: mk[c] = dict(tk=w["ticker"], strike=float(w["floor_strike"]), t1=DM.MODS[prof].ts_of(w["close_time"]))
    return mk
reads = []; done = {}
while time.time() - t_start < mins * 60:
    now = time.time(); minute = int(now // 60)
    if now % 60 >= 6:
        for c, m in list(markets().items()):
            if done.get(c) == minute: continue
            done[c] = minute
            try:
                o = DM.predict(c, m)
                if o: reads.append(dict(o, c=c, minute=minute)); P(f"  {time.strftime('%H:%M:%S', time.gmtime(now))} {c:5s} Dell {o['side']:4s} {o['p']:.0%} (raw {max(o['raw'], 1 - o['raw']):.0%}, Kalshi {o['mid']:.0%} UP, {o['tl']:.1f}m left)")
                else: P(f"  {c}: no reading (window minute outside 3-14.6 min left?)")
            except Exception as e: P(f"  {c}: ERROR {type(e).__name__}: {e}")
    time.sleep(1)
# the phone bot's pushes over the same span
import live as L
topic = os.getenv("KC_NTFY_TOPIC") or ""
pushed = []
if topic:
    r = requests.get(f"https://ntfy.sh/{topic}/json", params=dict(poll=1, since=int(t_start) - 60), timeout=30)
    for raw in r.text.splitlines():
        try: j = json.loads(raw)
        except ValueError: continue
        if j.get("event") != "message": continue
        for ln in (j.get("message") or "").splitlines():
            g = L.LINE.match(ln.strip())
            if not g: continue
            em, c, rest = g.groups(); mm = re.search(r"model (\d+)%", rest)
            up, dn = bool(re.search(r"\bUP\b", rest)), bool(re.search(r"\bDOWN\b", rest))
            side = "UP" if up and not dn else "DOWN" if dn and not up else None
            if mm and side: pushed.append(dict(t=float(j["time"]), c=c, side=side, p=int(mm.group(1)) / 100))
P(f"\nphone pushes with model %: {len(pushed)}")
diffs = []
for x in pushed:
    cand = [r for r in reads if r["c"] == x["c"] and r["minute"] in (int(x["t"] // 60), int(x["t"] // 60) - 1) and r["t"] <= x["t"] + 50]
    if not cand: continue
    r = max(cand, key=lambda r: r["t"])
    pd_ = r["p"] if r["side"] == x["side"] else 1 - r["p"]
    diffs.append(abs(pd_ - x["p"]))
    P(f"  {x['c']:5s} {time.strftime('%H:%M', time.gmtime(x['t']))} phone {x['side']} {x['p']:.0%} · Dell {r['side']} {r['p']:.0%} · diff {abs(pd_ - x['p']) * 100:.0f} pts")
if diffs:
    import statistics
    P(f"MATCH: {len(diffs)} pairs · median diff {statistics.median(diffs) * 100:.1f} pts · max {max(diffs) * 100:.0f} pts · within 2 pts {sum(d <= .02 for d in diffs)}/{len(diffs)}")
P(f"readings: {len(reads)} across {len({r['c'] for r in reads})} coins")
P("MODEL CHECK DONE")
