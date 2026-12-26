"""Run from Steam Blender in background, passing a collection id after -- ."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='deathadder4-eva01':
    from deathadder import make
    mouse=make()
elif args[0] in ['viper3-eva02','viper4-pokemon','viper4-faker']:
    from symmetric import build
    mouse=build(args[0])
elif args[0]=='v2-white':
    from viper2 import build
    mouse=build(args[0])
elif args[0].startswith('gpw2-'):
    from superlight import build
    mouse=build(args[0])
elif args[0].startswith('horus-'):
    from horus import build
    mouse=build(args[0])
else:raise ValueError(args[0])
