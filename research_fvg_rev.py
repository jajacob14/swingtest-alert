"""research_fvg.py with the halves swapped: fit on the newer days, judged on the older days."""
import os, runpy
os.environ["FVG_REV"] = "1"
runpy.run_path("research_fvg.py", run_name="__main__")
