"""The normal script, but writing to temp_renders/round2. python main_r2.py <repo> <variations> <names> [style]"""
import sys
from pathlib import Path
repo=Path(sys.argv[1]); sys.path.insert(0,str(repo/"tools")); sys.dont_write_bytecode=True
import generate_assets as G
G.OUT=repo/"temp_renders"/"round2"
sys.argv=["generate_assets.py","--only",sys.argv[3],"--variations",sys.argv[2],"--force"]+(["--style",sys.argv[4]] if len(sys.argv)>4 else [])
G.main()
