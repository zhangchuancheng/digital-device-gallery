from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[2]
IDS=["elite2-core-white","elite2-core-red","elite2-core-blue","xbox-pulse-cipher","xbox-ghost-cipher","xbox-sky-cipher","xbox-doom","momentum4-white","momentum4-80","wh1000xm6-black","qc-ultra-plum"]
BOARDS=[SimpleNamespace(id=id,path=ROOT/'collections'/('controllers' if n<7 else 'headphones')/id,width=153 if n<7 else 194) for n,id in enumerate(IDS)]
WORK=ROOT/'.checks'/'pads-audio'
