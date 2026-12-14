"""research_lag.py, model part only (C): the bot's model % vs the live ask."""
import os
os.environ["LAG_PARTS"] = "C"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "research_lag.py")).read())
