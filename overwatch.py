"""🛡 Overwatch — supervises the four bots every 20 min. It ONLY: restarts a bot whose run died (safe, reversible), and
tells you about everything (failures with the error, silent bots, restarts, holiday hours). It never edits code: code
errors are reported, and a fix is prepared for YOUR approval in Claude. You stay in charge:
  send "overwatch pause"  / "overwatch resume" / "overwatch status" to any of your bot topics (no title needed),
  or set "enabled"/"auto_restart" to false in overwatch.json."""
import json, os, re, subprocess, time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import requests
ET = ZoneInfo("America/New_York"); NOW = time.time(); R = os.environ["R"]
CFG = {"enabled": True, "auto_restart": True, "silence_min": 35}
try: CFG.update(json.load(open("overwatch.json")))
except Exception: pass
ST_F = "ow_state.json"
try: ST = json.load(open(ST_F))
except Exception: ST = {}
ST.setdefault("alerted", {}); ST.setdefault("paused", False)
SRV = "https://ntfy.sh"
TOPICS = {k: os.getenv(k) for k in ("KC_NTFY_TOPIC", "KW_NTFY_TOPIC", "NTFY_TOPIC") if os.getenv(k)}
BOTS = [dict(w="kalshi-crypto.yml", name="Crypto (5 coins)", topic="KC_NTFY_TOPIC", hours="24/7"),
        dict(w="kalshi-crypto9.yml", name="Crypto (all 9)", topic="KC_NTFY_TOPIC", hours="24/7"),
        dict(w="kalshi-whale.yml", name="Commodity scanner", topic="KW_NTFY_TOPIC", hours="24/5"),
        dict(w="scan.yml", name="oilalerts", topic="NTFY_TOPIC", hours="24/5")]


def gh(*a):
    r = subprocess.run(["gh", *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def push(topic_env, title, body, prio=4):
    t = TOPICS.get(topic_env)
    print(f"=== {title}\n{body}")
    if t:
        try: requests.post(SRV + "/", json={"topic": t, "title": "🛡 Overwatch · " + title, "message": body[:3500], "priority": prio}, timeout=15)
        except Exception as e: print("push failed", e)


def once(key, hours=1.0):
    """True the first time a key is seen within `hours` (stops repeat alerts)."""
    if NOW - ST["alerted"].get(key, 0) < hours * 3600: return False
    ST["alerted"][key] = NOW; return True


def market_open(hours):
    if hours == "24/7": return True
    e = datetime.now(ET); wd, h = e.weekday(), e.hour   # Sun 18:00 → Fri 17:00 ET, daily 17-18 break
    if wd == 5 or (wd == 4 and h >= 17) or (wd == 6 and h < 18): return False
    return not (h == 17)


def topic_msgs(env, since="3h"):
    t = TOPICS.get(env)
    if not t: return []
    try:
        r = requests.get(f"{SRV}/{t}/json", params={"poll": 1, "since": since}, timeout=20)
        return [m for m in (json.loads(l) for l in r.text.splitlines() if l.strip()) if m.get("event") == "message"]
    except Exception as e: print("poll failed", e); return []


# ---- your commands (latest wins) ----
cmds = sorted([(m["time"], (m.get("message") or "").strip().lower(), env) for env in TOPICS for m in topic_msgs(env, "24h")
               if not m.get("title") and (m.get("message") or "").strip().lower().startswith("overwatch")])
status_req = None
for t_, c, env in cmds:
    if t_ <= ST.get("last_cmd", 0): continue
    ST["last_cmd"] = t_
    if "pause" in c or "stop" in c: ST["paused"] = True; push(env, "paused", "I'll keep watching and reporting, but won't restart anything until you send 'overwatch resume'.")
    elif "resume" in c or "start" in c: ST["paused"] = False; push(env, "resumed", "Back on: dead bots get restarted again (and you're told each time).")
    elif "status" in c: status_req = env
if not CFG.get("enabled", True): print("overwatch disabled in overwatch.json"); ST["paused"] = True

# ---- per bot: failures, dead runs, silence ----
report = []
for b in BOTS:
    runs = json.loads(gh("api", f"repos/{R}/actions/workflows/{b['w']}/runs?per_page=12") or "{}").get("workflow_runs", [])
    active = [r for r in runs if r["status"] in ("in_progress", "queued", "pending", "waiting", "requested")]
    for r in runs:
        upd = datetime.fromisoformat(r["updated_at"].replace("Z", "+00:00")).timestamp()
        if r["status"] != "completed" or r["conclusion"] != "failure" or NOW - upd > 3 * 3600 or not once(f"fail{r['id']}", 999): continue
        jid = (json.loads(gh("api", f"repos/{R}/actions/runs/{r['id']}/jobs") or "{}").get("jobs") or [{}])[0].get("id")
        log = gh("api", f"repos/{R}/actions/jobs/{jid}/logs") if jid else ""
        lines = [re.sub(r"^\S+Z ", "", x) for x in log.splitlines()]
        tb = [i for i, x in enumerate(lines) if x.startswith("Traceback")]
        if tb:
            err = "\n".join(lines[tb[-1]:tb[-1] + 14][-8:])
            body = (f"Run failed at {datetime.fromtimestamp(upd, ET):%-I:%M %p} ET with a code error:\n{err}\n\n"
                    "👉 A fix will be prepared and tested for your OK in Claude — nothing changes until you approve.")
        else:
            body = (f"Run stopped at {datetime.fromtimestamp(upd, ET):%-I:%M %p} ET with no error in the bot (GitHub lost the machine or "
                    "the job timed out). Not a code problem.")
        push(b["topic"], f"{b['name']} run failed", body + f"\n{r['html_url']}", 4)
    up = market_open(b["hours"])
    if not active and up:
        if ST["paused"]:
            if once(f"down{b['w']}"): push(b["topic"], f"{b['name']} is DOWN", "Overwatch is paused, so I'm not restarting it. Send 'overwatch resume' (or restart it yourself).", 5)
        elif CFG.get("auto_restart", True):
            gh("workflow", "run", b["w"], "--repo", R, "--ref", "main", "-f", "cmd=live")
            if once(f"restart{b['w']}", 0.3): push(b["topic"], f"restarted {b['name']}", "It had no run going (the last one died without starting the next). Restarted it; it should push again within a few minutes.", 4)
    report.append(f"{'🟢' if active else '🔴' if up else '⚪'} {b['name']}: " + (f"running since {datetime.fromisoformat(active[-1]['created_at'].replace('Z', '+00:00')).astimezone(ET):%-I:%M %p}" if active else "not running" + ("" if up else " (market closed)")))

# silence: a topic with no bot push for a while during market hours (ignore our own and your messages)
for env, hours in (("KC_NTFY_TOPIC", "24/7"), ("KW_NTFY_TOPIC", "24/5"), ("NTFY_TOPIC", "24/5")):
    ms = [m for m in topic_msgs(env, "3h") if m.get("title") and not m["title"].startswith("🛡")]
    if not ms or not market_open(hours): continue
    last = max(m["time"] for m in ms); gap = (NOW - last) / 60
    closed = "market closed" in max(ms, key=lambda m: m["time"])["title"]
    if gap > CFG.get("silence_min", 35) and not closed and once(f"quiet{env}"):
        push(env, f"no pushes for {gap:.0f} min", "The bot is running but quiet. Usually Kalshi paused the markets; if it lasts, check the run (send 'overwatch status').", 4)

# holiday heads-up (a day ahead)
try:
    for w in json.load(open("holidays.json")).get("windows", []):
        st_ = datetime.strptime(w["start"], "%Y-%m-%d %H:%M").replace(tzinfo=ET).timestamp()
        if 0 < st_ - NOW < 86400 and once(f"hol{w['start']}", 999):
            for env in ("KW_NTFY_TOPIC", "NTFY_TOPIC"):
                push(env, "holiday hours tomorrow", f"🎄 {w['why']}: from {w['start']} to {w['end']} ET the commodity bots make no new ⭐ calls or ⏰ picks (futures closed or closing early). Crypto is unaffected.", 3)
except Exception as e: print("holidays", e)

if status_req:
    push(status_req, "status", "\n".join(report) + f"\n\nOverwatch: {'⏸ PAUSED' if ST['paused'] else '▶️ on'} · auto-restart {'on' if CFG.get('auto_restart', True) else 'off'}"
         "\nCommands: overwatch pause · overwatch resume · overwatch status", 3)
print("\n".join(report))
ST["alerted"] = {k: v for k, v in ST["alerted"].items() if NOW - v < 7 * 86400}
json.dump(ST, open(ST_F, "w"))
