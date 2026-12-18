"""The Dell model learning from its own results (saved in dashboard/learn.json, kept across restarts).

1. Settings sync: engine.json (rules, call markets, tested numbers, level correction) re-read from GitHub every 30 min, so a
   daily-review update reaches the Dell without a ZIP download. Also notices when a newer dashboard version is on GitHub.
2. Skipped calls are graded too: every time a gate blocks a call the rule would otherwise make, the Dell logs it ("shadow")
   and grades it at the close. A gate whose skipped calls keep WINNING (last 20+, > +5%/$) is turned off; it comes back on
   when the calls it would have blocked lose again (< 0).
3. Coin record (user, 2026-12-18: "data only for anything that drops below our normal"): a coin whose own last 12 graded
   Dell calls are losing money (below break-even, the LAG rule's normal is clearly positive) goes DATA ONLY; its would-be
   calls are still graded as shadows, and it comes back once the last 12 (calls + would-be calls) make ≥ +5%/$.
4. Break forecast: every minute the Dell logs its support/resistance forecast and checks it 6 minutes later; once it has
   400+ of its own checks, the correction is re-fitted hourly (pulled toward the research fit, so it moves gradually)."""
import json, math, os, re, threading, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FILE = os.path.join(HERE, "learn.json")
RAW = "https://raw.githubusercontent.com/jajacob14/swingtest-alert/main/"
GATES = ("TV 1M", "SUPPORT IN WAY", "5M BEAR GAP")


def fee(a): a = min(max(a, 0.01), 0.99); return math.ceil(round(7 * a * (1 - a), 6)) / 100


def roi(rows):
    co = sum(r["ask"] + fee(r["ask"]) for r in rows); w = sum(r["result"] == "WIN" for r in rows)
    return (w - co) / co if co else 0.0


class Learn:
    def __init__(self):
        self.lk = threading.Lock()
        try: d = json.load(open(FILE))
        except Exception: d = {}
        self.shadows = d.get("shadows", [])            # {c, t1, tk, side, ask, gates, t, result}
        self.off = set(d.get("off", []))               # gates turned off by the record
        self.paused = d.get("paused", {})              # coin -> reason
        self.cal = d.get("cal", {})                    # level correction fitted on the Dell's own checks
        self.lv = d.get("lv", [])                      # graded level checks: [raw, touch, brk]
        self.pend = d.get("pend", [])                  # level forecasts waiting to be checked
        self.notes = d.get("notes", [])                # what changed and why (newest last)
        self.remote = None; self.sync_t = 0; self.saved = 0; self.fit_t = d.get("fit_t", 0); self.prior = None; self.err = None

    def save(self, force=False):
        if not force and time.time() - self.saved < 120: return
        self.saved = time.time()
        with self.lk:
            d = dict(shadows=self.shadows[-4000:], off=sorted(self.off), paused=self.paused, cal=self.cal, lv=self.lv[-20000:],
                     pend=self.pend[-3000:], notes=self.notes[-60:], fit_t=self.fit_t)
        try:
            tmp = FILE + ".tmp"; json.dump(d, open(tmp, "w")); os.replace(tmp, FILE)
        except OSError: pass

    def note(self, txt):
        self.notes.append(dict(t=int(time.time()), txt=txt)); del self.notes[:-60]

    # ---------- 1. settings from GitHub ----------
    def sync(self, apply, version):
        """apply(engine_json) installs new settings; returns once per 30 min. Never raises."""
        if time.time() - self.sync_t < 1800: return
        self.sync_t = time.time()
        try:
            r = requests.get(RAW + "engine.json", timeout=20)
            if r.status_code == 200: apply(r.json()); self.err = None
        except Exception as e: self.err = f"settings sync: {type(e).__name__}"
        try:
            r = requests.get(RAW + "dashboard/live.py", timeout=20)
            m = re.search(r'^VERSION = "([^"·]+)', r.text, re.M) if r.status_code == 200 else None
            if m: self.remote = m.group(1).strip()
        except Exception: pass

    def update_available(self, version):
        loc = version.split(" · ")[0].strip()
        return self.remote if self.remote and self.remote > loc else None

    # ---------- 2/3. skipped calls, gates, coins ----------
    def shadow(self, c, t1, tk, side, ask, gates):
        with self.lk:
            if any(x["c"] == c and x["t1"] == t1 for x in self.shadows[-400:]): return
            self.shadows.append(dict(c=c, t1=int(t1), tk=tk, side=side, ask=ask, gates=list(gates), t=int(time.time()), result=None))

    def grade(self, c, settled):
        bytk = {r["tk"]: r for r in settled if r.get("tk")}; by1 = {int(r["t1"]): r for r in settled}
        for x in self.shadows:
            if x["c"] != c or x.get("result"): continue
            r = bytk.get(x.get("tk")) or by1.get(x["t1"])
            if r: x["result"] = "WIN" if r["up"] == (x["side"] == "UP") else "LOSS"

    def review(self, calls, now):
        """Re-decide gates and coin pauses from the graded record (calls = the Dell's own call log)."""
        changed = []
        G = [x for x in self.shadows if x.get("result") and x["t1"] > now - 14 * 86400]
        C_ = [x for x in calls if x.get("result") and x.get("ask") and x["t1"] > now - 14 * 86400]
        self.gate_rec = {}
        for g in GATES:
            rows = sorted([x for x in G if x["gates"] == [g]] + [x for x in C_ if g in (x.get("wb") or [])], key=lambda x: x["t1"])[-30:]
            if not rows: continue
            r = roi(rows); self.gate_rec[g] = dict(n=len(rows), w=sum(x["result"] == "WIN" for x in rows), roi=r)
            if g not in self.off and len(rows) >= 20 and r > 0.05:
                self.off.add(g); changed.append(f"turned OFF gate {g}: the {len(rows)} calls it blocked would have made {r * 100:+.0f}%/$")
            elif g in self.off and len(rows) >= 20 and r < 0:
                self.off.discard(g); changed.append(f"turned gate {g} back ON: the calls it would block are losing ({r * 100:+.0f}%/$, {len(rows)})")
        self.coin_rec = {}
        for c in {x["c"] for x in C_} | set(self.paused):
            rows = sorted([x for x in C_ if x["c"] == c] + [x for x in G if x["c"] == c and x["gates"] == ["COIN RECORD"]], key=lambda x: x["t1"])[-12:]
            if not rows: continue
            r = roi(rows); w = sum(x["result"] == "WIN" for x in rows); self.coin_rec[c] = dict(n=len(rows), w=w, roi=r)
            if c not in self.paused and len(rows) >= 12 and r < 0:
                self.paused[c] = f"last {len(rows)} calls went {w}-{len(rows) - w} ({r * 100:+.0f}%/$), below its normal: data only until they recover (would-be calls still graded)"
                changed.append(f"data only {c}: last {len(rows)} calls {w}-{len(rows) - w}, {r * 100:+.0f}%/$")
            elif c in self.paused and len(rows) >= 12 and r >= 0.05:
                self.paused.pop(c); changed.append(f"resumed {c}: last {len(rows)} (calls + would-be calls) back to {r * 100:+.0f}%/$")
        for t in changed: self.note(t)
        self.tags = {}
        for nm, f in (("📺 TradingView confirmed", lambda x: x.get("tvc")), ("📐 level confirmed", lambda x: x.get("lvc")),
                      ("no confirmation", lambda x: not x.get("tvc") and not x.get("lvc")), ("★ STRONG gap", lambda x: x.get("tier") == "STRONG")):
            rows = [x for x in C_ if f(x)]
            if rows: self.tags[nm] = dict(n=len(rows), w=sum(x["result"] == "WIN" for x in rows), roi=roi(rows))
        allr = C_; self.total = dict(n=len(allr), w=sum(x["result"] == "WIN" for x in allr), roi=roi(allr)) if allr else None
        return changed

    # ---------- 4. level forecasts ----------
    def lv_log(self, c, now, px, sg, S, R, H):
        if not px or not sg or H < 1: return
        with self.lk:
            if any(p[0] == c and now - p[1] < 55 for p in self.pend[-60:]): return
            self.pend.append([c, int(now), px, sg, S, R, H])

    def lv_grade(self, c, bars, now):
        """bars: 1-min candles (dicts time/open/high/low/close). Checks forecasts whose horizon has passed."""
        if not bars: return
        keep = []
        for p in self.pend:
            if p[0] != c: keep.append(p); continue
            _, t, px, sg, S, R, H = p; due = t + H * 60
            if now < due + 70: keep.append(p); continue
            seg = [b for b in bars if (t // 60 + 1) * 60 <= b["time"] < due]
            if len(seg) < max(1, H - 1): continue
            sT = sg * math.sqrt(H)
            for L, below in ((S, True), (R, False)):
                if not L: continue
                raw = min(1.0, 2 * (1 - 0.5 * (1 + math.erf(abs(math.log(L / px)) / sT / math.sqrt(2)))))
                touch = any(b["low"] <= L for b in seg) if below else any(b["high"] >= L for b in seg)
                brk = any(b["close"] < L for b in seg) if below else any(b["close"] > L for b in seg)
                self.lv.append([round(raw, 4), int(touch), int(brk)])
        self.pend = keep; del self.lv[:-20000]

    def lv_refit(self, prior):
        """Logistic fit of what happened on logit(raw forecast), pulled toward `prior` with 400 pseudo-checks."""
        self.prior = prior
        if time.time() - self.fit_t < 3600 or len(self.lv) < 400: return
        self.fit_t = time.time(); n0 = 400.0
        for j, kind in ((1, "touch"), (2, "brk")):
            a, b = prior[kind]["a"], prior[kind]["b"]; w = [a, b]
            X = [(math.log(min(max(r[0], 1e-4), 1 - 1e-4) / (1 - min(max(r[0], 1e-4), 1 - 1e-4))), r[j]) for r in self.lv]
            for _ in range(20):
                g0 = g1 = h00 = h01 = h11 = 0.0
                for x, y in X:
                    p = 1 / (1 + math.exp(-(w[0] + w[1] * x))); e = p - y; v = p * (1 - p)
                    g0 += e; g1 += e * x; h00 += v; h01 += v * x; h11 += v * x * x
                lam = n0 / 4; g0 += lam * (w[0] - a); g1 += lam * (w[1] - b); h00 += lam; h11 += lam
                det = h00 * h11 - h01 * h01
                if abs(det) < 1e-12: break
                w = [w[0] - (h11 * g0 - h01 * g1) / det, w[1] - (h00 * g1 - h01 * g0) / det]
            old = self.cal.get(kind) or prior[kind]
            self.cal[kind] = dict(a=round(w[0], 3), b=round(w[1], 3), n=len(X))
            if abs(old["a"] - w[0]) > 0.05 or abs(old["b"] - w[1]) > 0.05:
                self.note(f"re-fitted the {'break' if kind == 'brk' else 'touch'} forecast on {len(X):,} of its own checks: a {old['a']:+.2f}→{w[0]:+.2f}, b {old['b']:.2f}→{w[1]:.2f}")

    def lv_record(self):
        """How the (corrected) break forecast is doing on the Dell's own checks: said vs happened."""
        if len(self.lv) < 50: return None
        k = self.cal.get("brk") or (self.prior or {}).get("brk")
        if not k: return None
        ps = [1 / (1 + math.exp(-(k["a"] + k["b"] * math.log(min(max(r[0], 1e-4), 1 - 1e-4) / (1 - min(max(r[0], 1e-4), 1 - 1e-4)))))) for r in self.lv[-3000:]]
        ys = [r[2] for r in self.lv[-3000:]]
        return dict(n=len(ys), said=sum(ps) / len(ps), hap=sum(ys) / len(ys))
