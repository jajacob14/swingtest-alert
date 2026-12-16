"""research_whales.py, part S only."""
import os, runpy
os.environ["WH_PART"] = "S"
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "research_whales.py"), run_name="__main__")
