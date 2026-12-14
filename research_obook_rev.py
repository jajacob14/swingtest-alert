"""research_obook.py with the halves swapped: fit on the newer days, judged on the older days."""
import os, runpy
os.environ["OB_REV"] = "1"
runpy.run_path("research_obook.py", run_name="__main__")
