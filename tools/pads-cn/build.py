"""Steam Blender --background --factory-startup --python build.py -- <id>"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
for id in sys.argv[sys.argv.index('--')+1:]:
    gen=id.split('-')[0]
    if gen=='apex4':from fly import ApexIV as Maker
    elif gen=='apex5':from five import ApexV as Maker
    elif gen=='vader4pro':from vader import Vader as Maker
    elif gen=='g7pro':from g7 import G7 as Maker
    elif gen=='ultimate2':from ultimate import Ultimate as Maker
    else:raise ValueError(id)
    Maker(id).build()
