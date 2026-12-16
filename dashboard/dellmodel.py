"""The Dell's own model %: runs the phone bots' exact model code (kalshi_whale.live_pred + the live correction) on this
computer once per minute for every crypto market, so Dell calls no longer wait for phone pushes.

  BTC ETH SOL XRP DOGE  -> the 5-coin bot's model (kcrypto/model.json), the same numbers the phone's crypto channel pushes
  BNB HYPE ZEC NEAR     -> the 9-coin bot's model (kcrypto9/model.json)
Model files and the live correction (pcal.json) are re-read from GitHub every 30 min (local copy as fallback), so the
Dell picks up each 6-hourly retrain without re-downloading the ZIP. Public data only (Kalshi + Coinbase), no keys.
"""
import importlib.util, json, os, threading, time
from datetime import datetime, timezone
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/jajacob14/swingtest-alert/main/"
PROFILES = {"crypto": ("kcrypto", ("BTC", "ETH", "SOL", "XRP", "DOGE")), "crypto9": ("kcrypto9", ("BNB", "HYPE", "ZEC", "NEAR"))}
OF = {c: p for p, (_, cs) in PROFILES.items() for c in cs}
MODS, R, PCAL, INFO = {}, {}, {}, {}
OUT = {}                      # coin -> dict(t, t1, p_up, raw, mid, tl, side, p, src)
_LK = threading.Lock()


def _load(prof):
    d, _ = PROFILES[prof]
    os.environ["KW_PROFILE"] = prof; os.environ["KW_DIR"] = os.path.join(ROOT, d)
    sp = importlib.util.spec_from_file_location("kw_" + prof, os.path.join(ROOT, "kalshi_whale.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def _json(rel):
    try:
        r = requests.get(RAW + rel, timeout=20)
        if r.status_code == 200: return r.json(), "github"
    except (requests.RequestException, ValueError): pass
    try: return json.load(open(os.path.join(ROOT, rel))), "local"
    except (OSError, ValueError): return None, None


def refresh():
    """(Re)load each profile's model.json and live correction. Keeps the last good copy if a fetch fails."""
    for prof, (d, _) in PROFILES.items():
        try:
            if prof not in MODS: MODS[prof] = _load(prof)
            m = MODS[prof]
            j, src = _json(f"{d}/model.json")
            if j and j.get("model") and j.get("kf") == list(m.KF): R[prof] = j; INFO[prof] = dict(src=src, trained=j.get("trained"), t=time.time())
            elif j: INFO[prof] = dict(INFO.get(prof) or {}, err="model.json features don't match this code: run update_dashboard")
            pc, _ = _json(f"{d}/pcal.json")
            if pc and isinstance(pc.get("pcal"), dict): PCAL[prof] = pc["pcal"]; m._LL["pcal"] = pc["pcal"]
        except Exception as e:
            INFO[prof] = dict(INFO.get(prof) or {}, err=f"{type(e).__name__}: {str(e)[:80]}")


def predict(c, mk):
    """One reading for coin c in the open window mk (dashboard market: tk, strike, t1) -> OUT[c]."""
    prof = OF.get(c)
    if not prof or prof not in R or not mk or not mk.get("tk"): return None
    m = MODS[prof]
    w = dict(ticker=mk["tk"], close_time=datetime.fromtimestamp(int(mk["t1"]), timezone.utc).isoformat().replace("+00:00", "Z"),
             floor_strike=mk.get("strike"))
    out = m.live_pred(R[prof], c, w)
    if not out: return None
    raw, mid, q = out
    p = m.live_cal(c, raw, mid)
    o = dict(t=time.time(), t1=int(mk["t1"]), p_up=p, raw=raw, mid=mid, tl=q["tl"], side="UP" if p >= 0.5 else "DOWN", p=max(p, 1 - p),
             src="dell", cal=bool((PCAL.get(prof) or {}).get(c)))
    with _LK: OUT[c] = o
    return o


def loop(markets, log=print):
    """Background thread: once per completed minute (from second 5), one reading per open crypto window."""
    refresh(); last_r = time.time(); done = {}
    while True:
        try:
            now = time.time()
            if now - last_r > 1800: refresh(); last_r = now
            minute = int(now // 60)
            if now % 60 >= 5:
                for c, mk in list(markets().items()):
                    if c not in OF or not mk or done.get(c) == (minute, mk.get("tk")): continue
                    if mk["t1"] - now < 0 or mk["t1"] - now > 900: continue
                    done[c] = (minute, mk.get("tk"))
                    try: predict(c, mk)
                    except Exception as e: log(f"model {c}: {type(e).__name__}: {str(e)[:100]}")
        except Exception as e: log(f"model loop: {e}")
        time.sleep(1)


def get(c, t1, now, max_age=150):
    """The Dell's own reading for this window if it is fresh enough."""
    o = OUT.get(c)
    if o and o["t1"] == int(t1) and now - o["t"] <= max_age: return o
    return None
