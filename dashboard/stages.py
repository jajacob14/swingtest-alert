"""Dell calls, the KEY SIGNALS box and whale alerts (every market, crypto + commodities).

ONE call per 15-min window (user 2026-12-18: "the calls don't need to come immediately ... I really don't like when it
switches back and forth"). Until the call the page shows WAITING with no side. The call is made the first time, from 9 min
left down to 3 min left, that the forecast holds the same side at >= 85% for 2 minute-readings in a row (research_onecall.py:
right 93.5% crypto / 92.4% commodities on unseen days, a call in ~64% of windows, ~6.4 min left, the forecast later swung
against it in 3-4% of windows; the old opening/check-in/final readings switched sides in 40% of windows). The call is
recorded once, never edited, graded at the close; windows where it never fires show NO CALL.
(Older rows from the 3-stage version, OPENING / CHECKIN / FINAL, stay in the history.)
The forecast is a logistic blend fitted in research_stages.py (Kalshi's price + spot vs target + Kalshi momentum and flow +
whale flow), per stage and per market group; until those numbers arrive it is Kalshi's price alone. Every reading is graded
at the close and kept in stage_calls.json, so the page shows the Dell's own record per stage and confidence band.
The feed adds a line every 2 minutes (and on each stage / whale); whales over the alert size go to a global alert list."""
import json, math, os, re, threading, time
from collections import deque

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "stage_calls.json")
STAGES = (("OPENING", 13.0, 11.5), ("CHECKIN", 10.0, 8.5), ("FINAL", 5.0, 3.5))    # (name, take at tl <=, too late below)
LABEL = {"OPENING": "OPENING", "CHECKIN": "CHECK-IN", "FINAL": "FINAL", "CALL": "CALL"}
ONE = dict(E=9, C=0.85, k=1, last=3)          # earliest min left · confidence needed · k+1 minute-readings in a row · no call below this
BUCKETS = ((11, 14), (8, 10), (5, 7), (3, 4))
FEED_EVERY = 2.0                                                                  # minutes
fee = lambda a: math.ceil(round(7 * min(max(a, .01), .99) * (1 - min(max(a, .01), .99)), 6)) / 100
lgt = lambda p: math.log(min(max(p, 1e-3), 1 - 1e-3) / (1 - min(max(p, 1e-3), 1 - 1e-3)))


def band(conf):
    return "HIGH" if conf >= 0.80 else "MEDIUM" if conf >= 0.65 else "LEAN"


def grade_of(pw):
    """Call grade from the forecast's chance the called side wins, at the moment of the call (the blend is calibrated like
    Kalshi's price: said 85% → right ~85% in research_stages.py)."""
    return "A" if pw >= 0.85 else "B" if pw >= 0.75 else "C" if pw >= 0.65 else "D"


DATA_N, DATA_GAP = 20, 0.03      # a market's stage goes DATA ONLY when its last 20-30 graded readings fall 3+ pts under the tested average


class Stages:
    def __init__(self):
        self.lk = threading.Lock(); self.rows = []; self.coef = {}; self.tested = {}; self.one_coef = {}; self.one = dict(ONE); self.trk = {}
        self.feed = {}; self.whales = deque(maxlen=300); self.wseen = set(); self.cur = {}; self.sig = {}; self.dofl = {}; self.flipst = {}
        self.alert_topic = ""; self.push_t = {}; self.push_day = [None, 0]
        try:
            j = json.load(open(PATH)); self.rows = j.get("rows", [])[-6000:]; self.alert_topic = j.get("alert_topic", ""); self.dofl = j.get("dofl", {})
        except Exception: pass
        self.saved = time.time(); self.on_screen = lambda c: True

    def save(self, force=False):
        if not force and time.time() - self.saved < 30: return
        self.saved = time.time()
        try:
            tmp = PATH + ".tmp"; json.dump(dict(rows=self.rows[-6000:], alert_topic=self.alert_topic, dofl=self.dofl), open(tmp, "w")); os.replace(tmp, PATH)
        except Exception as e: print(f"  stages save: {e}", flush=True)

    def settings(self, j):
        st = (j or {}).get("stages") or {}
        if st.get("coef"): self.coef = st["coef"]
        if st.get("tested"): self.tested = st["tested"]
        if st.get("one_coef"): self.one_coef = st["one_coef"]
        if st.get("one"): self.one = dict(ONE, **{k: v for k, v in st["one"].items() if k in ONE})
        wh = (j or {}).get("whales")
        if wh:
            self.WH = dict(self.WH, **{k: v for k, v in wh.items() if k != "kalshi"})
            for g_, v in (wh.get("kalshi") or {}).items(): self.WH["kalshi"][g_] = dict(self.WH["kalshi"].get(g_, {}), **v)

    # ---------- forecast ----------
    def forecast(self, g, stage, x):
        """x: lmid, z, dmid1, dmid5, ofi3, whale (missing → 0). Returns P(UP)."""
        cf = (self.coef.get(g) or {}).get(stage)
        if not cf: return 1 / (1 + math.exp(-x["lmid"]))
        w = cf["w"]; v = w[0] + sum(wi * float(x.get(n) or 0.0) for wi, n in zip(w[1:], cf["names"]))
        return 1 / (1 + math.exp(-max(min(v, 30), -30)))

    def forecast_one(self, g, tl, x):
        """The per-minute forecast the one-call rule was tested on (fit per time bucket); falls back to the stage blends."""
        m = int(round(tl)); cb = self.one_coef.get(g) or {}
        for lo, hi in BUCKETS:
            if lo <= m <= hi and cb.get(f"{lo}-{hi}"):
                cf = cb[f"{lo}-{hi}"]; w = cf["w"]; v = w[0] + sum(wi * float(x.get(n) or 0.0) for wi, n in zip(w[1:], cf["names"]))
                return 1 / (1 + math.exp(-max(min(v, 30), -30)))
        return self.forecast(g, "OPENING" if tl > 10 else "CHECKIN" if tl > 5 else "FINAL", x)

    def one_call(self, c, g, tk, t1, tl, now, p, km, kb, mine):
        """Feed this second's forecast to the per-minute tracker; returns (the new CALL row or None, status for the page)."""
        O = self.one; key = (c, tk); m = int(round(tl))
        for k in [k for k in self.trk if k[0] == c and k[1] != tk]: self.trk.pop(k, None)
        T = self.trk.setdefault(key, dict(m=None, p=None, side=None, n=0))
        done = next((r for r in mine if r["stage"] == "CALL"), None); row = None
        if T["m"] is not None and m != T["m"] and T["p"] is not None and not done:
            pm, pp = T["m"], T["p"]; sd = pp >= 0.5; cf = max(pp, 1 - pp)            # the minute-reading that just closed
            if cf >= O["C"]: T["n"] = T["n"] + 1 if T["side"] == sd else 1; T["side"] = sd
            else: T["side"], T["n"] = None, 0
            if O["last"] <= pm <= O["E"] and T["n"] >= O["k"] + 1 and tl >= O["last"] - 0.6:
                side = "UP" if sd else "DOWN"
                a_ = kb.get("ya") if side == "UP" else (1 - kb["yb"]) if kb.get("yb") is not None else None
                row = dict(c=c, g=g, tk=tk, t1=int(t1), stage="CALL", t=int(now), tl=round(tl, 2), side=side, p=round(pp, 4), band=band(cf), grade=grade_of(cf),
                           data_only=self.dofl.get(f"{c}|CALL"), ask=round(a_, 2) if a_ is not None else None, kmid=round(km, 3), verdict=None, result=None,
                           value=bool(a_ is not None and cf - a_ - fee(a_) >= 0.03), held=T["n"])
                done = row
        T["m"], T["p"] = m, p
        cf = max(p, 1 - p)
        if done: st = "CALLED"
        elif tl < O["last"] - 0.5: st = "NO CALL"
        else: st = "WAITING"
        return row, dict(state=st, conf=round(cf, 3), need=O["C"], held=T["n"] if T["side"] is not None else 0, of=O["k"] + 1,
                         E=O["E"], last=O["last"], opens_in=round(max(0.0, tl - (O["E"] + 0.5)), 1))

    # ---------- the per-market step (called for every market every few seconds) ----------
    def step(self, c, g, out, now, kh, extra):
        tk, tl, t1 = out.get("tk"), out.get("tl"), out.get("t1")
        if not tk or tl is None or "kmid" not in out: return None
        km = min(max(out["kmid"], 0.005), 0.995); kb = out.get("kbook") or {}
        hist = [(t, mid) for t, tk_, mid in kh if tk_ == tk]
        def ago(sec):
            old = [mid for t, mid in hist if t <= now - sec]
            return km - old[-1] if old else 0.0
        kf = out.get("kflow") or {}; yu, nu = kf.get("yes_usd") or 0.0, kf.get("no_usd") or 0.0
        wsum = sum((w["usd"] if w["side"] == "UP" else -w["usd"]) for w in (out.get("kwhales") or []) if w["t"] >= t1 - 900)
        x = dict(lmid=lgt(km), z=max(min(out["z"], 6), -6) if out.get("z") is not None and g == "crypto" else 0.0,
                 dmid1=ago(60), dmid5=ago(300), ofi3=(yu - nu) / (yu + nu + 1), whale=math.copysign(math.log1p(abs(wsum)), wsum) / 5 if wsum else 0.0)
        cur_stage = "CALL"
        p = self.forecast_one(g, tl, x); side = "UP" if p >= 0.5 else "DOWN"; conf = max(p, 1 - p)
        ask = (kb.get("ya") if side == "UP" else (1 - kb["yb"]) if kb.get("yb") is not None else None)
        key = (c, tk); mine = [r for r in self.rows[-400:] if r["c"] == c and r["tk"] == tk]
        new = []
        with self.lk:
            row, one = self.one_call(c, g, tk, t1, tl, now, p, km, kb, mine)
            if row: self.rows.append(row); mine.append(row); new.append(row)
        if new: self.save(force=True)
        # ---- key signals for the next few minutes (bullish / bearish events + whales; no routine lines) ----
        try: self.signals(c, out, now, extra, x, km)
        except Exception: pass
        act = self.active(c, tk, mine, p, now, extra.get("eng"))
        return dict(p=p, conf=conf, band=band(conf), stage_now=cur_stage, x={k: round(v, 3) for k, v in x.items()}, one=one,
                    rows=[dict(r) for r in mine if r["stage"] == "CALL"], feed=self.top5(key, now), record=self.record(c), tested=self.tested.get(g), active=act,
                    data_only={"CALL": self.dofl.get(f"{c}|CALL")} if self.dofl.get(f"{c}|CALL") else {})

    def brief(self, out, extra, p, last):
        side = "UP" if p >= 0.5 else "DOWN"; parts = [f"min {int(extra.get('minute') or 0)}"]
        if out.get("dist") is not None and out.get("px"):
            d = out["dist"]; parts.append(f"{'▲' if d >= 0 else '▼'} {extra['fnum'](abs(d), out['px'])} {'above' if d >= 0 else 'below'} target" + (f" ({out['z']:+.1f}σ)" if out.get("z") is not None else ""))
        dp = (p - last["p"]) * 100 if last else None
        parts.append(f"Dell {side} {max(p, 1 - p) * 100:.0f}%" + (f" ({'+' if (dp if side == 'UP' else -dp) >= 0 else '−'}{abs(dp):.0f} pts)" if dp is not None and abs(dp) >= 1 else ""))
        if out.get("kmid") is not None: parts.append(f"Kalshi UP {out['kmid'] * 100:.0f}¢")
        rt = out.get("ret") or {}
        tr = " ".join(f"{k[1:]}m{'▲' if (rt.get(k) or 0) > 0.3 else '▼' if (rt.get(k) or 0) < -0.3 else '·'}" for k in ("r1", "r5", "r15") if rt.get(k) is not None)
        if tr: parts.append("trend " + tr)
        tv = (out.get("tv") or {}).get("tf") or {}
        if tv.get("5"): parts.append(f"TV 5m {tv['5'].get('lab', '')}")
        lv = out.get("lvl") or {}
        for nm, k in (("support", "S"), ("resistance", "R")):
            L = lv.get(k)
            if L and L.get("brk") is not None:
                parts.append(f"{nm} {extra['fnum'](L['px'], out.get('px'))} {'BREAKS' if L['brk'] >= 0.5 else 'holds'} {max(L['brk'], 1 - L['brk']) * 100:.0f}%"); break
        pj = out.get("proj")
        if pj and pj.get("mid"): parts.append(f"projected {extra['fnum'](pj['mid'], out.get('px'))}")
        fl = (out.get("flow5") or {}).get("share")
        if fl is not None: parts.append(f"buyers {fl * 100:.0f}%")
        return " · ".join(parts)

    SIG_COOL = 120                                                                # same kind of signal at most every 2 min per market

    def signals(self, c, out, now, extra, x, km):
        """Only events that matter for the next few minutes: price crossing the target, sharp 1-min moves, Kalshi swings,
        support/resistance likely to break, TradingView turning STRONG BUY/SELL, one-sided buying, new 5m gaps,
        wick rejections and 3-candle runs as a 5m candle closes. Each is tagged ▲ BULLISH or ▼ BEARISH."""
        tk = out["tk"]; st = self.sig.setdefault((c, tk), {}); fn = extra["fnum"]; px = out.get("px") or out.get("px_est")
        for k in [k for k in self.sig if k[0] == c and k[1] != tk]: self.sig.pop(k, None)
        ev = []
        d = out.get("dist")
        if d is not None and out.get("strike"):
            sg = 1 if d >= 0 else -1
            if st.get("side") is not None and sg != st["side"]:
                ev.append(("cross", sg, f"price crossed {'above' if sg > 0 else 'below'} the target {fn(out['strike'], px)}"))
            st["side"] = sg
        r1 = (out.get("ret") or {}).get("r1")
        if r1 is not None and abs(r1) >= 1.5:
            ev.append(("move", 1 if r1 > 0 else -1, f"sharp {'rise' if r1 > 0 else 'drop'} of {abs(r1):.1f}σ in the last minute"))
        dm = x.get("dmid1") or 0.0
        if abs(dm) >= 0.08:
            ev.append(("kswing", 1 if dm > 0 else -1, f"Kalshi UP {'jumped' if dm > 0 else 'fell'} {abs(dm) * 100:.0f}¢ in a minute (now {km * 100:.0f}¢)"))
        lv = out.get("lvl") or {}
        for k, nm, tone in (("S", "support", -1), ("R", "resistance", 1)):
            L = lv.get(k); on = bool(L and L.get("brk") is not None and L["brk"] >= 0.65)
            if on and not st.get("lv" + k): ev.append(("lv" + k, tone, f"{nm} {fn(L['px'], px)} likely to break before the close ({L['brk'] * 100:.0f}%)"))
            st["lv" + k] = on
        tv = (out.get("tv") or {}).get("tf") or {}
        for tf in ("1", "5"):
            lab = str((tv.get(tf) or {}).get("lab", "")).upper()
            strong = "STRONG BUY" if "STRONG BUY" in lab else "STRONG SELL" if "STRONG SELL" in lab else ""
            if strong and st.get("tv" + tf) != strong: ev.append(("tv" + tf, 1 if "BUY" in strong else -1, f"TradingView {tf}m turned {strong}"))
            st["tv" + tf] = strong
        f1 = out.get("flow1") or {}; sh = f1.get("share")
        if sh is not None and (f1.get("n") or 0) >= 20:
            lv_ = 1 if sh >= 0.70 else -1 if sh <= 0.30 else 0
            if lv_ and st.get("pr") != lv_: ev.append(("pr", lv_, f"{'buyers' if lv_ > 0 else 'sellers'} took {max(sh, 1 - sh) * 100:.0f}% of the last minute's volume"))
            st["pr"] = lv_
        r5 = (out.get("live") or {}).get("5m") or {}
        gp = r5.get("gap"); gk = (gp["dir"], round(gp["lo"], 10), round(gp["hi"], 10)) if gp else None
        if gp and st.get("gap") is not None and st["gap"] != gk:
            ev.append(("gap", 1 if gp["dir"] > 0 else -1, f"new 5m {'bullish' if gp['dir'] > 0 else 'bearish'} fair value gap {fn(gp['lo'], px)}–{fn(gp['hi'], px)}"))
        st["gap"] = gk if gp else st.get("gap", 0)
        if r5 and r5.get("left") is not None and r5["left"] <= 40:           # judge the 5m candle as it closes
            cid = int(now // 300)
            if st.get("c5") != cid:
                st["c5"] = cid
                if r5.get("wick"): ev.append(("wick", 1 if r5["wick"] > 0 else -1, f"5m candle closing with {'a lower' if r5['wick'] > 0 else 'an upper'}-wick rejection"))
                if r5.get("run"): ev.append(("run", 1 if r5["run"] > 0 else -1, f"3 {'green' if r5['run'] > 0 else 'red'} 5m candles in a row"))
        ORDER = ["cross", "lvS", "lvR", "kswing", "move", "tv1", "tv5", "pr", "gap", "wick", "run"]
        ev = [e for e in ev if e[0] == "cross" or now - st.get("t_" + e[0], 0) >= self.SIG_COOL]
        ev.sort(key=lambda e: ORDER.index(e[0]))
        for kind, tone, txt in ev[:2]:                                    # at most 2 new lines per update: the most important first
            st["t_" + kind] = now
            self.add_feed(c, tk, now, f"{'▲ BULLISH' if tone > 0 else '▼ BEARISH'} · {txt}", "bull" if tone > 0 else "bear")

    def active(self, c, tk, mine, p, now, eng=None):
        """The call on the card (the ⏱ LAG buy if there is one, else the latest stage call that isn't data only), its grade at the
        moment it was made, and the live FLIP RISK: the forecast's chance right now that the window ends on the other side."""
        key = (c, tk); st = self.flipst.setdefault(key, {})
        for k in [k for k in self.flipst if k[0] == c and k[1] != tk]: self.flipst.pop(k, None)
        if eng and eng.get("side"):
            if "lag_p" not in st: st["lag_p"] = p if eng["side"] == "UP" else 1 - p     # first moment the Dell sees the LAG call
            side, src, pc = eng["side"], "LAG BUY", st["lag_p"]
        else:
            r = next((r for r in reversed(mine) if r["stage"] == "CALL" and not r.get("data_only")), None)
            if not r: return None
            side, src, pc = r["side"], LABEL[r["stage"]], max(r["p"], 1 - r["p"])
        pw = p if side == "UP" else 1 - p; flip = 1 - pw
        hi = flip >= 0.5
        if hi and not st.get("hi"):
            self.add_feed(c, tk, now, f"⚠ FLIP RISK {flip * 100:.0f}% · the market now leans {'DOWN' if side == 'UP' else 'UP'} against the {side} call ({src})", "flip")
        elif not hi and st.get("hi") and flip < 0.4:
            self.add_feed(c, tk, now, f"✓ flip risk back down to {flip * 100:.0f}% · the market leans {side} again ({src})", "bull" if side == "UP" else "bear")
        if hi or flip < 0.4: st["hi"] = hi
        st.setdefault("max", flip); st["max"] = max(st["max"], flip)
        return dict(side=side, src=src, grade=grade_of(pc), p_call=round(pc, 4), flip=round(flip, 3), flip_call=round(1 - pc, 3), flip_max=round(st["max"], 3),
                    level="HIGH" if flip >= 0.5 else "RISING" if flip >= 0.35 else "LOW")

    def review_data_only(self, c, g):
        """Stages whose own recent record fell below their tested average go DATA ONLY for this market (still read and graded,
        so they come back on their own once the record is back at the average)."""
        T = self.tested.get(g) or {}; ch = []
        for nm in ("CALL",):
            avg = (T.get(nm) or {}).get("right")
            if not avg: continue
            X = [r for r in self.rows if r["c"] == c and r["stage"] == nm and r.get("result") and r["t"] >= time.time() - 14 * 86400][-30:]
            if len(X) < DATA_N: continue
            acc = sum(r["result"] == "WIN" for r in X) / len(X); k = f"{c}|{nm}"
            if not self.dofl.get(k) and acc < avg - DATA_GAP:
                self.dofl[k] = f"last {len(X)} {LABEL[nm].lower()} calls {acc * 100:.0f}% right, under the tested {avg * 100:.0f}%"; ch.append(k)
            elif self.dofl.get(k) and acc >= avg:
                self.dofl.pop(k, None); ch.append(k)
        return ch

    def top5(self, key, now):
        """The 5 lines shown: whales from the last 5 min always stay in; the rest are the newest signals."""
        allf = list(self.feed.get(key, []))
        keep = [f for f in allf if f["kind"].startswith("whale") and now - f["t"] <= 300][-5:]
        rest = [f for f in allf if f not in keep]
        return sorted(keep + rest[-(5 - len(keep)):] if len(keep) < 5 else keep, key=lambda f: f["t"], reverse=True)

    def add_feed(self, c, tk, now, txt, kind):
        q = self.feed.setdefault((c, tk), deque(maxlen=20)); q.append(dict(t=int(now), txt=txt, kind=kind))
        for k in [k for k in self.feed if k[0] == c and k[1] != tk]:
            if len(self.feed) > 60: self.feed.pop(k, None)

    # ---------- whales (tiers from research_whales.py, 2026-12-16) ----------
    WH = dict(spot_R=2.0, spot_floor=25000.0,
              kalshi=dict(crypto=dict(alert_fav=5000.0, feed_fav=2000.0, feed_against=1000.0),
                          commodity=dict(alert_against=5000.0, feed_fav=5000.0, feed_against=1000.0)),
              big=10000.0)                                # Kalshi whale alerts: $5K minimum, $10K+ = BIG WHALE

    def whale_scan(self, c, g, out, now, mv, fnum, trades=None):
        """Classify whales: 🐋 banner only for the kinds that moved the market in testing, the rest as feed lines.
        mv = this market's typical $ per minute (median of the last hour) for spot/perp orders."""
        tk = out.get("tk"); tl = out.get("tl"); got = []; W = self.WH; kw = W["kalshi"][g]
        in_win = tl is not None and 2 <= tl <= 13
        for w in out.get("kwhales") or []:
            if now - w["t"] > 300: continue
            usd, px = w["usd"], w.get("px") or 0.5; fav = px >= 0.5; base = f"{c}: ${usd:,.0f} Kalshi order for {w['side']} at {px * 100:.0f}¢"
            alert, note = False, None
            if g == "crypto":
                if fav and usd >= kw["alert_fav"] and in_win and px <= 0.95:
                    alert, note = True, "WITH the favourite · tested 4 days: whales this size with the favourite won 98%, Kalshi rose ~6¢, and following at the ask a minute later made +6.5% per $ (positive every day)"
                elif fav and usd >= kw["feed_fav"]: note = "with the favourite (such orders won 94% in testing)"
                elif not fav and usd >= kw["feed_against"]: note = "AGAINST the favourite · crypto whales against the favourite won only ~30% in testing"
            else:
                if not fav and usd >= kw["alert_against"] and in_win:
                    alert, note = True, "POSITION-ALTERING · against the favourite: orders $5K+ moved Kalshi ~31¢ toward them within a minute (100 days)"
                elif fav and usd >= kw["feed_fav"]: note = "with the favourite (moves Kalshi only ~3¢)"
                elif not fav and usd >= kw["feed_against"]: note = "against the favourite (moved Kalshi ~13¢ in testing)"
            if note: got.append(dict(c=c, g=g, src="Kalshi", side=w["side"], usd=usd, px=px, t=w["t"], alert=alert, kind="kalshi", big=usd >= W.get("big", 10000.0),
                                     txt=f"🐋 {base} · {note}" if alert else f"{base} · {note}"))
        if mv and mv > 0:
            merged, cur = [], None                                  # one order ≈ fills on one side within 1 s (not chained)
            for t, px, q, sd in sorted(trades or [], key=lambda x: x[0]):
                if now - t > 300: continue
                side = "BUY" if sd > 0 else "SELL"
                if cur and cur["side"] == side and t - cur["t"] <= 1.0: cur["usd"] += px * q; cur["n"] += 1; cur["px"] = px; continue
                if cur: merged.append(cur)
                cur = dict(t=t, side=side, usd=px * q, n=1, px=px)
            if cur: merged.append(cur)
            venue = "Hyperliquid" if g == "commodity" else "Coinbase"
            for b in merged:
                R = b["usd"] / mv
                if R < W["spot_R"] or b["usd"] < W["spot_floor"]: continue
                note = (f"{R:.1f}× a typical minute's volume in one order · in testing orders ≥2× moved price ~1σ their way within a minute and Kalshi ~12¢ (about 1 in 5 reversed by 5 min)"
                        if g == "crypto" else f"{R:.1f}× a typical minute's volume in one order (not backtested on commodities)")
                got.append(dict(c=c, g=g, src=venue, side=b["side"], usd=b["usd"], px=b["px"], t=b["t"], alert=g == "crypto", kind="spot", R=R,
                                txt=f"🐋 {c}: ${b['usd']:,.0f} {venue} {b['side']} at {fnum(b['px'], b['px'])} · {note}"))
        for w in got:
            wid = f"{w['c']}|{w['src']}|{w['side']}|{int(w['t'])}"
            if wid in self.wseen: continue
            self.wseen.add(wid); w["id"] = wid
            if w["alert"]:
                self.whales.append(w); self.push(w)
                if not tk: continue
                bull = w["side"] in ("UP", "BUY"); big = " BIG" if w.get("big") else ""
                u = w["usd"]; us = f"${u / 1000:,.1f}K" if u < 1e5 else f"${u / 1000:,.0f}K" if u < 1e6 else f"${u / 1e6:,.1f}M"
                if w["kind"] == "spot":
                    short = f"{us} {w['src']} {w['side']} · {w['R']:.1f}× a normal minute in one order" + (" (moved price ~1σ in testing)" if w["g"] == "crypto" else "")
                elif w["g"] == "crypto":
                    short = f"{us} Kalshi {w['side']} at {w['px'] * 100:.0f}¢ · with the favourite (won 98% in testing)"
                else:
                    short = f"{us} Kalshi {w['side']} at {w['px'] * 100:.0f}¢ · against the favourite (moved Kalshi ~31¢ in testing)"
                self.add_feed(w["c"], tk, now, f"🐋{big} WHALE {'▲' if bull else '▼'} {short}", "whale" + (" bull" if bull else " bear"))
        if len(self.wseen) > 5000: self.wseen = {w["id"] for w in self.whales}

    def recent_whales(self, now, sec=900):
        return [w for w in list(self.whales)[::-1] if now - w["t"] <= sec][:20]

    # ---------- optional phone push of whale alerts (the Dell's own ntfy topic) ----------
    def set_topic(self, t):
        t = (t or "").strip()
        if t and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", t): raise ValueError("topic: letters, digits, - and _ only")
        self.alert_topic = t; self.save(force=True)

    def push(self, w):
        if not self.alert_topic or not self.on_screen(w["c"]): return
        now = time.time(); day = time.strftime("%Y-%m-%d")
        if self.push_day[0] != day: self.push_day = [day, 0]
        if self.push_day[1] >= 150 or now - self.push_t.get(w["c"], 0) < 120: return
        self.push_t[w["c"]] = now; self.push_day[1] += 1
        def go():
            try: requests.post(f"https://ntfy.sh/{self.alert_topic}", data=w["txt"].encode(), headers={"Title": f"Dell whale alert: {w['c']}", "Priority": "high", "Tags": "whale"}, timeout=8)
            except Exception as e: print(f"  alert push: {e}", flush=True)
        threading.Thread(target=go, daemon=True).start()

    # ---------- grading ----------
    def grade(self, c, settled):
        by = {r["tk"]: r for r in settled if r.get("tk")}; ch = False
        for r in self.rows:
            if r["c"] != c or r.get("result"): continue
            s = by.get(r["tk"])
            if s: r["result"] = "WIN" if s["up"] == (r["side"] == "UP") else "LOSS"; ch = True
        if ch:
            g = next((r["g"] for r in self.rows if r["c"] == c), None)
            if g: self.review_data_only(c, g)
            self.save()

    def record(self, c=None, days=14):
        cut = time.time() - days * 86400; R = [r for r in self.rows if r.get("result") and r["t"] >= cut and (c is None or r["c"] == c)]
        out = {}
        for nm in ("CALL",):
            X = [r for r in R if r["stage"] == nm]
            if not X: continue
            d = dict(n=len(X), w=sum(r["result"] == "WIN" for r in X))
            for b in ("HIGH", "MEDIUM", "LEAN"):
                Y = [r for r in X if r["band"] == b]
                if Y: d[b] = dict(n=len(Y), w=sum(r["result"] == "WIN" for r in Y))
            if nm != "OPENING":
                for v in ("AFFIRMS", "CHANGES"):
                    Y = [r for r in X if r.get("verdict") == v]
                    if Y: d[v] = dict(n=len(Y), w=sum(r["result"] == "WIN" for r in Y))
            out[nm] = d
        return out

    def log(self, c, g, now, hours=12):
        """The Dell's one-call rows for the call log (this market) plus 12-h records for it and its whole group."""
        cut = now - hours * 3600
        R = [r for r in self.rows if r["stage"] == "CALL" and r["t"] >= cut]
        mine = [r for r in R if r["c"] == c]
        rows = [dict(t1=r["t1"], side=r["side"], branch=f"CALL · grade {r.get('grade') or grade_of(max(r['p'], 1 - r['p']))} · {max(r['p'], 1 - r['p']) * 100:.0f}%"
                     + (" · DATA ONLY" if r.get("data_only") else ""), ask=r.get("ask"), peak=None, minute=round(15 - r["tl"], 1), result=r.get("result"))
                for r in mine][::-1][:30]
        rc = lambda X: dict(w=sum(r.get("result") == "WIN" for r in X), l=sum(r.get("result") == "LOSS" for r in X))
        return dict(rows=rows, rec=rc(mine), all=rc([r for r in R if r["g"] == g]))



def _tab(self, c, tk):
    """Tab badge: the latest recorded stage of this window (or the live lean before the opening)."""
    if not tk: return None
    mine = [r for r in self.rows[-600:] if r["c"] == c and r["tk"] == tk and r["stage"] == "CALL" and not r.get("data_only")]
    if mine:
        r = mine[-1]; return dict(stage="CALL", side=r["side"], conf=max(r["p"], 1 - r["p"]), band=r["band"], final=True, grade=r.get("grade"))
    return None


Stages.tab = _tab
