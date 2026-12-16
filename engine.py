"""Signal engine for the live terminal (2026-12-14), framed like the KALSHIX 15M terminal the user recorded — built fresh, not
the old bots' models. One snapshot of a 15-min window in, one decision out:

  SELECTION STACK  TREND › SCORER › LAG › RETEST › FALLBACK   (first branch that fires makes the call)
                   HOLD     the call is FINAL for the window: it never switches sides (user, 2026-12-14). If the other
                            side clearly takes over it is flagged "in trouble", but no new call is made.
  GATE ARRAY       EXECUTION · DATA FRESHNESS · PRESSURE VETO · REGIME 1H · MAJORITY SIGNS · SIGMA   (any 'bad' gate blocks)

Inputs are the same numbers the dashboard shows: the window's σ distance (z = ln(price / target) / (σ·√(min left − 0.5)),
σ = 30 one-minute returns), Kalshi's bid/ask, price moves in σ (1/5/15/60 min), the 1h and 4h trends, taker pressure and
data age. Everything is per side: s = +1 for UP, −1 for DOWN. research_engine.py backtests it (older/newer halves) and
writes the fitted settings to engine.json; the dashboard reads them."""
import json, math, os

Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
HERE = os.path.dirname(os.path.abspath(__file__))

DEFAULT = dict(
    win=(3.0, 7.0),          # call window in minutes LEFT (user: calls a few minutes later, not flips at the 10-7 mark)
    cap=0.95,                # never buy a side above this
    floor=0.55,              # ... or below this (a coin flip isn't a call)
    max_spread=0.04,
    trend_z=0.5, trend_k=0.60,
    score_t=0.90, score_w=0.5,          # SCORER: w·fair(z) + (1−w)·Kalshi ≥ score_t
    lag=0.10, lag_sides=("DOWN",),      # LAG: fair − ask ≥ lag (research_lag: only DOWN paid in both halves)
    lag_src="price",                    # "model": fair = the bot's model % (from its pushes; the tested ⏱ lag); "price": σ distance
    lag_win=(4.0, 8.0), lag_floor=0.30, lag_cap=0.80,   # model LAG: its own call window (min left) and price range
    retest_touch=0.30, retest_z=1.0, retest_k=0.60,
    fb_tl=5.0, fb_z=2.0, fb_k=0.85,     # FALLBACK late in the window
    flip_z=1.5, flip_k=0.80,
    regime_r60=1.0, majority=4, press=0.70, max_age=10.0,
    branches=("TREND", "SCORER", "FALLBACK"),    # backtest: LAG and RETEST flipped more and lost more (engine.json)
)


def special(p):
    """LAG/BOOK-only engines: rules tested on their own, so only a missing/wide book or stale data can block them."""
    return p.get("lag_src") == "model" and set(p["branches"]) <= {"LAG", "BOOK"}


def book_side(x, side):
    """The order-book model's chance for `side` (book_p is P(UP) from Kalshi price + spot + Coinbase depth), or None."""
    pb = x.get("book_p")
    return None if pb is None else (pb if side == "UP" else 1 - pb)


def load(group="crypto", j=None):
    """Settings for a market group from engine.json (or from an already-loaded copy j, e.g. fetched from GitHub)."""
    p = dict(DEFAULT)
    try: p.update(((j if j is not None else json.load(open(os.path.join(HERE, "engine.json")))).get(group) or {}).get("params") or {})
    except Exception: pass
    p["win"] = tuple(p["win"]); p["lag_win"] = tuple(p["lag_win"]); p["branches"] = tuple(p["branches"]); p["lag_sides"] = tuple(p["lag_sides"])
    p["book_win"] = tuple(p.get("book_win") or (4, 8))
    return p


def _sides(x):
    """Per-side numbers: fair (from z), Kalshi (mid), ask to buy it."""
    out = {}
    for s, nm in ((1, "UP"), (-1, "DOWN")):
        z = x.get("z"); k = x.get("kmid")
        ask = (x.get("ya") if s > 0 else (1 - x["yb"] if x.get("yb") is not None else None))
        out[nm] = dict(s=s, z=None if z is None else z * s, fair=None if z is None else Phi(z * s),
                       k=None if k is None else (k if s > 0 else 1 - k), ask=ask)
    return out


def gates(x, side, p):
    """Gate array for buying `side` now: list of (name, status ok/warn/bad/idle, text)."""
    S = _sides(x)[side]; s = S["s"]; G = []
    ya, yb = x.get("ya"), x.get("yb"); spr = (ya - yb) if ya is not None and yb is not None else None; ask = S["ask"]
    if ask is None or spr is None: G.append(("EXECUTION", "bad", "no Kalshi book"))
    else:
        bad = spr > p["max_spread"] or not (p["floor"] <= ask <= p["cap"])
        G.append(("EXECUTION", "bad" if bad else "ok", f"ask {ask * 100:.0f}¢ (limits {p['floor'] * 100:.0f}-{p['cap'] * 100:.0f}¢) · spread {spr * 100:.0f}¢"))
    age = x.get("age")
    if age is not None: G.append(("DATA FRESHNESS", "bad" if age > p["max_age"] else "ok", f"{age:.1f}s old"))
    fl = x.get("flow")                                                    # taker buy share, last 60 s (live only)
    if fl is not None:
        against = (1 - fl) if s > 0 else fl
        G.append(("PRESSURE VETO", "bad" if against >= p["press"] else "ok", f"{fl * 100:.0f}% taker buy · {against * 100:.0f}% against {side}"))
    tr1, r60 = x.get("tr1"), x.get("r60")
    if tr1 is not None:
        against = tr1 == -s and r60 is not None and r60 * s <= -p["regime_r60"]
        G.append(("REGIME 1H", "bad" if against else "warn" if tr1 == -s else "ok",
                  f"1h {'bullish' if tr1 > 0 else 'bearish' if tr1 < 0 else 'mixed'}" + (f" · 1h move {r60:+.1f}σ" if r60 is not None else "")))
    sg = [v for v in (x.get("z"), None if x.get("kmid") is None else x["kmid"] - 0.5, x.get("r5"), x.get("r15"), x.get("tr1"), x.get("tr4")) if v is not None and v != 0]
    agree = sum(1 for v in sg if (v > 0) == (s > 0))
    need = min(p["majority"], max(len(sg) - 1, 1))
    G.append(("MAJORITY SIGNS", "ok" if agree >= need else "bad", f"{agree} of {len(sg)} signs point {side} (needs {need})"))
    vr = x.get("vr")
    if vr is not None: G.append(("SIGMA", "warn" if vr > 2.5 else "ok", f"recent volatility {vr:.1f}× normal"))
    return G


def model_lag(x, side, p):
    """The tested ⏱ lag: the bot's model % for `side` minus Kalshi's ask (None if the model isn't on this side or missing)."""
    m = x.get("model")
    if not m or m.get("side") != side: return None
    ask = _sides(x)[side]["ask"]
    return None if ask is None else m["p"] - ask


def lag_gates(x, side, p, G):
    """The tested lag rule is only: DOWN, ≥10¢ under the model, its window and price range. The other gates are shown as
    information (they were not part of that test), so only a missing/wide book or stale data blocks it."""
    S0 = _sides(x)[side]; ya, yb = x.get("ya"), x.get("yb")
    out = [("EXECUTION", "bad" if ya is None or yb is None or ya - yb > p["max_spread"] else "ok",
            (f"ask {S0['ask'] * 100:.0f}¢ (lag range {p['lag_floor'] * 100:.0f}-{p['lag_cap'] * 100:.0f}¢)" if S0["ask"] is not None else "no book")
            + (f" · spread {(ya - yb) * 100:.0f}¢" if ya is not None and yb is not None else ""))]
    out += [(n, "bad" if n == "DATA FRESHNESS" and st_ == "bad" else ("warn" if st_ == "bad" else st_), t + (" · info only for LAG" if st_ == "bad" and n != "DATA FRESHNESS" else ""))
            for n, st_, t in G if n != "EXECUTION"]
    off = set(p.get("off_gates") or ())                                       # gates the Dell's own record turned off (learn.py)
    if x.get("coin_pause"): out.append(("COIN RECORD", "bad", x["coin_pause"]))
    if p.get("lvl_gate") and side == "DOWN" and "LAG" in p["branches"]:     # backtested: DOWN with support in the way lost
        lv = x.get("lvl") or {}
        if "SUPPORT IN WAY" in off: out.append(("SUPPORT IN WAY", "idle", "turned off: the calls it skipped kept winning (learn.py)"))
        elif lv.get("above") is None: out.append(("SUPPORT IN WAY", "idle", "no levels / target yet"))
        elif lv["above"] and lv.get("s_way"):
            sp = (lv.get("S") or {}).get("px"); pb = (lv.get("S") or {}).get("brk")
            out.append(("SUPPORT IN WAY", "bad", f"price is above the target with support at {sp:,.6g} in between" + (f" ({pb * 100:.0f}% chance it breaks)" if pb is not None else "")
                        + ": DOWN calls here won 44-46% in testing, so no call"))
        else: out.append(("SUPPORT IN WAY", "ok", "clear path down to the target" if lv["above"] else "price already below the target"))
    if p.get("gap_gate") and side == "DOWN" and "LAG" in p["branches"] and "5M BEAR GAP" not in off:     # backtested: LAG DOWN inside a 5-min bearish gap lost
        g5 = x.get("infvg5")
        out.append(("5M BEAR GAP", "idle" if g5 is None else "bad" if g5 == -1 else "ok",
                    "no 5-min candles yet" if g5 is None else "price is inside an unfilled 5-min bearish gap: LAG DOWN calls here won 43% (30) / 33% (15) in testing, so no call"
                    if g5 == -1 else "not inside a 5-min bearish gap"))
    if p.get("tv_gate") and side == "DOWN" and "LAG" in p["branches"] and "TV 1M" not in off:      # backtested: LAG DOWN vs TradingView 1-min STRONG BUY lost
        t1 = x.get("tv1")
        out.append(("TV 1M", "idle" if t1 is None else "bad" if t1 >= 0.5 else "ok",
                    "no TradingView rating yet" if t1 is None else f"TradingView 1m STRONG BUY ({t1:+.2f}): LAG DOWN calls here won 42% (48) / 48% (23) in testing, so no call"
                    if t1 >= 0.5 else f"TradingView 1m {t1:+.2f} (blocks only at STRONG BUY ≥ +0.50)"))
    d = model_lag(x, side, p)
    if d is not None: out.insert(0, ("LAG", "ok" if d >= p["lag"] - 1e-9 else "idle", f"{side} {d * 100:+.0f}¢ vs the bot's model {x['model']['p'] * 100:.0f}% (needs {p['lag'] * 100:.0f}¢)"))
    return out


def tv_confirms(x):
    """TradingView 1-min rating backs a DOWN call: STRONG SELL (≤ −0.5) or oscillators on the sell side (≤ −0.1)."""
    a, o = x.get("tv1"), x.get("tv1o")
    if a is not None and a <= -0.5: return f"STRONG SELL {a:+.2f}"
    if o is not None and o <= -0.1: return f"oscillators SELL {o:+.2f}"
    return ""


def lvl_confirms(x):
    """Level picture backs a DOWN call: price above the target with no support before it (won 58-74%), or the resistance
    overhead is unlikely to break (< 25%: won 69-73%)."""
    lv = x.get("lvl") or {}
    if lv.get("above") and not lv.get("s_way"): return "clear path down: no support between price and the target"
    r = lv.get("R") or {}
    if r.get("brk") is not None and r["brk"] < 0.25: return f"resistance {r['px']:,.6g} overhead likely to hold ({r['brk'] * 100:.0f}% break chance)"
    return ""


def window(p, b):
    if b == "BOOK": return p["book_win"]
    return p["lag_win"] if b == "LAG" and p.get("lag_src") == "model" else p["win"]


def spec_gates(x, side, p, G, b):
    """Gates for the separately-tested LAG / BOOK rules (see lag_gates), plus the BOOK model's own line."""
    out = lag_gates(x, side, p, G)
    q = book_side(x, side); a = _sides(x)[side]["ask"]
    if b == "BOOK" or "BOOK" in p["branches"]:
        out.insert(0, ("BOOK", "idle" if q is None or a is None else ("ok" if q - a >= p.get("book_edge", .03) and p.get("book_floor", .8) <= a <= p.get("book_cap", .96) else "idle"),
                       "no depth data yet" if q is None else f"{side} {q * 100:.0f}% (Kalshi price + spot + depth) vs ask {a * 100:.0f}¢ · needs ≥{p.get('book_edge', .03) * 100:.0f}¢ at {p.get('book_floor', .8) * 100:.0f}-{p.get('book_cap', .96) * 100:.0f}¢"))
    if "LAG" not in p["branches"]: out = [g for g in out if g[0] != "LAG"]
    return out


def branch(x, side, p, st):
    """Which branch (if any) fires for `side` right now. Branches are tried in the order of p["branches"]."""
    S = _sides(x)[side]; z, k, fair, ask = S["z"], S["k"], S["fair"], S["ask"]
    tl = x["tl"]
    for b in p["branches"]:
        if b == "BOOK":
            q = book_side(x, side)
            if q is not None and ask is not None and p.get("book_floor", .8) <= ask <= p.get("book_cap", .96) and q - ask >= p.get("book_edge", .03): return "BOOK"
            continue
        if b == "LAG" and p.get("lag_src") == "model":
            d = model_lag(x, side, p)
            if d is not None and side in p["lag_sides"] and d >= p["lag"] - 1e-9 and p["lag_floor"] - 1e-9 <= ask <= p["lag_cap"] + 1e-9: return "LAG"
            continue
        if z is None or k is None or ask is None: continue
        if b == "TREND" and x.get("tr4") == S["s"] and x.get("tr1") == S["s"] and z >= p["trend_z"] and k >= p["trend_k"]: return "TREND"
        if b == "SCORER" and p["score_w"] * fair + (1 - p["score_w"]) * k >= p["score_t"]: return "SCORER"
        if b == "LAG" and side in p["lag_sides"] and fair - ask >= p["lag"] and k >= 0.5: return "LAG"
        if b == "RETEST" and st.get("touch") and st.get("lead_before") == S["s"] and z >= p["retest_z"] and k >= p["retest_k"]: return "RETEST"
        if b == "FALLBACK" and tl <= p["fb_tl"] and z >= p["fb_z"] and k >= p["fb_k"]: return "FALLBACK"
    return None


def step(x, p, st):
    """Advance one snapshot. st = per-window state dict (kept by the caller). Returns the decision dict.
    x: tl, z, kmid, yb, ya, r1, r5, r15, r60, tr1, tr4 (+1/−1/0), optional flow, age, vr."""
    tl = x["tl"]; z = x.get("z")
    # retest bookkeeping: remember which side led, and when price came back to the target
    if z is not None:
        hist = st.setdefault("zh", []); hist.append((tl, z)); del hist[:-12]
        if abs(z) >= 1.0: st["lead"] = 1 if z > 0 else -1
        if abs(z) <= p["retest_touch"] and st.get("lead"): st["touch"] = tl; st["lead_before"] = st["lead"]
        if st.get("touch") is not None and st["touch"] - tl > 3: st["touch"] = None
    out = dict(word="STAY OUT", side=None, branch=None, why="", gates=[], blocked=[], called=st.get("call"))
    c = st.get("call")
    if c:                                                                 # the call is final: it never switches sides
        other = "DOWN" if c["side"] == "UP" else "UP"; O = _sides(x)[other]
        if O["z"] is not None and O["k"] is not None and O["z"] >= p["flip_z"] and O["k"] >= p["flip_k"] and not c.get("flipped"):
            c["flipped"] = dict(tl=tl, side=other); out["flip"] = other            # flagged only; the call stays
        out.update(word=c["side"], side=c["side"], branch=c["branch"], why=f"called {c['side']} at {c['ask'] * 100:.0f}¢ via {c['branch']} with {c['tl']:.1f} min left · final, held to the close")
        G = gates(x, c["side"], p)
        out["gates"] = spec_gates(x, c["side"], p, G, c["branch"]) if special(p) else G; return out
    lo, hi = p["win"]
    if special(p): lo, hi = min(window(p, b)[0] for b in p["branches"]), max(window(p, b)[1] for b in p["branches"])
    cand = []
    for side in ("UP", "DOWN"):
        b = branch(x, side, p, st)
        if b: cand.append((side, b))
    if not cand:
        if special(p):
            sd = (x.get("model") or {}).get("side") or ("UP" if (x.get("kmid") or 0.5) >= 0.5 else "DOWN")
            out["gates"] = spec_gates(x, sd, p, gates(x, sd, p), None)
        elif x.get("kmid") is not None: out["gates"] = gates(x, "UP" if x["kmid"] >= 0.5 else "DOWN", p)
        out["why"] = "no branch fired" + ("" if lo <= tl <= hi else f" · calls open from {hi:g} to {lo:g} min left"); return out
    side, b = max(cand, key=lambda t: _sides(x)[t[0]]["k"] or 0)
    G = gates(x, side, p)
    if special(p): G = spec_gates(x, side, p, G, b)
    out["gates"] = G; bad = [g for g in G if g[1] == "bad"]
    lo, hi = window(p, b)
    if not lo <= tl <= hi:
        out.update(lean=side, branch=b, why=f"{b} points {side}, but calls open from {hi:g} to {lo:g} min left" if tl > hi else f"{b} points {side}, too late for a new call"); return out
    if bad:
        out.update(lean=side, branch=b, blocked=[f"{g[0]}: {g[2]}" for g in bad], why=f"{b} points {side} · blocked by " + ", ".join(g[0] for g in bad)); return out
    S = _sides(x)[side]
    st["call"] = dict(side=side, branch=b, tl=tl, ask=S["ask"], k=S["k"], fair=S["fair"])
    if b == "BOOK":
        q = book_side(x, side); st["call"]["tier"] = "CONFIDENT"
        why = (f"BOOK CONFIDENT: buy {side} at {S['ask'] * 100:.0f}¢ · Kalshi price + spot + order book say {q * 100:.0f}% "
               f"({(q - S['ask']) * 100:.0f}¢ over the ask)")
    elif b == "LAG" and p.get("lag_src") == "model":
        gap = x["model"]["p"] - S["ask"]
        st["call"]["tier"] = "STRONG" if gap >= p.get("lag_strong", 9) - 1e-9 else "STANDARD"   # STRONG = the original ≥10¢ rule
        why = (f"LAG {st['call']['tier']}: buy {side} at {S['ask'] * 100:.0f}¢, the bot's model says {x['model']['p'] * 100:.0f}% "
               f"({gap * 100:.0f}¢ cheap) · Kalshi hasn't caught up")
        if p.get("tv_gate") and side == "DOWN" and tv_confirms(x):                # TradingView 1m STRONG SELL / oscillators SELL: tested 83-100% right
            st["call"]["tvc"] = True; why += " · 📺 TradingView 1m confirms (" + tv_confirms(x) + ")"
        if p.get("lvl_gate") and side == "DOWN" and lvl_confirms(x):              # clear path down / resistance holding: tested 58-74% right
            st["call"]["lvc"] = lvl_confirms(x); why += " · 📐 " + lvl_confirms(x)
    else:
        why = f"{b}: {side} {S['k'] * 100:.0f}¢ on Kalshi, fair {S['fair'] * 100:.0f}%, {S['z']:+.1f}σ past the target"
    out.update(word=side, side=side, branch=b, why=why, new=True, called=st["call"])
    return out
