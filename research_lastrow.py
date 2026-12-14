"""When was each bot log last written? (checks the research job sees fresh data)"""
import os, time, pandas as pd, kalshi_whale as K
for fn in ("pred_log.csv.gz", "calls_log.csv.gz", "ticks.csv.gz"):
    p = f"{K.DATA}/{fn}"
    if not os.path.exists(p): print(fn, "missing"); continue
    d = K.read_gz(p)
    tc = "t1" if fn == "calls_log.csv.gz" else "t"
    t = pd.to_numeric(d[tc], errors="coerce").max() if tc in d else float("nan")
    print(f"{K.PROFILE} {fn}: {len(d)} rows · newest {time.strftime('%m-%d %H:%M', time.gmtime(t))} UTC · file mtime {time.strftime('%m-%d %H:%M', time.gmtime(os.path.getmtime(p)))} UTC")
print("LASTROW DONE")
