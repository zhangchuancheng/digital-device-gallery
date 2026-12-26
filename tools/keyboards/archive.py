from pathlib import Path
from dataclasses import dataclass

ROOT=Path(__file__).resolve().parents[2]
KEYBOARDS=ROOT/'collections'/'keyboards'
WORK=ROOT/'.checks'/'keyboards'/'png'
WORK.mkdir(parents=True,exist_ok=True)

@dataclass
class Board:
    id:str
    family:str
    width:float
    depth:float
    height:float
    front:float
    gap:float
    offset:float
    rise:float
    column:float
    row:float
    key_travel:float
    main:str
    frame:str
    accent:str
    glow:str
    @property
    def path(self):
        return KEYBOARDS/self.id

BOARDS=[
    Board('centauri80-rei','c80',375,150,45,12.62,4.5,-1.4,.1382,19.05,19.05,3.47,'f7f8f9','d4dce1','16bfda','b8eeff'),
    Board('centauri80-mari','c80',375,150,45,12.62,4.5,-1.4,.1382,19.05,19.05,3.47,'e9afc2','bf92a7','242557','ffb5dc'),
    Board('centauri60-asuka','c60',351,126,43,11.63,4.3,-2.96,.140541,19.05,19.05,3.47,'c41523','780b16','df6a26','ff8131'),
    Board('made68-eva01','made',319,117,40,16.73,3.5,-5.5,.088,19.05,19.05,3.34,'563f91','3c3a44','76b447','9543ff'),
    Board('made68-drg','made2',319,117,40,16.83,3.5,-5.5,.087,19.05,19.05,3.34,'bfd0dd','9eb5ce','1e61ae','6abfff'),
    Board('falchion-hfx','ace',315,115,35,16.49,3.5,-5.15,.048,19.05,19.05,3.28,'3a3a38','242422','44434d','55cbff'),
    Board('scope98-white','rx',377,131,40,19.3,3.55,.3,.062,19.05,19.05,3.48,'dddeda','b3b4b1','c7bda9','fcd470'),
    Board('ev63-shell-core','ev',300.9,126,40.8,18.6,3.5,-1.4,.073,19.05,19.05,3.42,'dce4e4','284947','4fcdb1','3cfde1'),
    Board('ace75-v2x-lava','lava',320,145,35,15.81,3.5,-5,.047,19.05,19.05,3.28,'d51a23','1e2026','da111e','eb454a'),
]

@dataclass(frozen=True)
class Key:
    label:str
    x:float
    y:float
    w:float
    h:float
    row:int
    index:int

def switches(b):
    typ=b.family
    cells=[]
    def row(y,x,spec,idx):
        for pair in spec.split():
            entry=pair.split(':')
            label=entry[0]
            w=float(entry[1]) if len(entry)>1 else 1
            h=float(entry[2]) if len(entry)>2 else 1
            if label!='_':
                cells.append(Key(label,x+w/2,y+h/2,w,h,idx,len(cells)))
            x+=w
    num='1 2 3 4 5 6 7 8 9 0 - ='
    line=r'Q W E R T Y U I O P [ ] Backslash:1.5'
    home="A S D F G H J K L ; '"
    last='Z X C V B N M , . /'
    tkl,rx,ev,c60,lava=[typ==m for m in ('c80','rx','ev','c60','lava')]
    y=1.27 if tkl else 1.25 if rx or lava else 0
    extra=not (tkl or rx or ev)
    if tkl:row(0,0,'Esc _:0.75 F1 F2 F3 F4 _:0.5 F5 F6 F7 F8 _:0.5 F9 F10 F11 F12 _:0.5 Ins Del',0)
    if rx:row(0,0,'Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 Ins Del PgUp PgDn',0)
    if lava:row(0,0,'Esc _:0.25 F1 F2 F3 F4 _:0.25 F5 F6 F7 F8 _:0.25 F9 F10 F11 F12 _:0.25 Home End',0)
    row(y,0,('~ ' if y else 'Esc ')+num+' Backspace:2'+((' Ins' if typ in ('ace','lava') else ' Home' if c60 else ' Del') if extra else ''),1)
    row(y+1,0,'Tab:1.5 '+line+((' Home' if typ in ('made','made2') else ' Del') if extra else ''),2)
    row(y+2,0,'Caps:1.75 '+home+' Enter:2.25'+(' PgUp' if extra and not c60 else ''),3)
    row(y+3,0,('Shift:2 ' if ev else 'Shift:2.25 ')+last+(' Super Up Del' if ev else ' Shift:2.75' if tkl else ' Shift:1.75')+(' Up PgDn' if extra and not c60 else ' Up' if c60 else ''),4)
    row(y+4,0,'Ctrl:1.25 Win:1.25 Alt:1.25 Space:6.25 '+('Alt Fn Left Down Right' if ev else 'Alt:1.25 Fn:1.25 Ctrl:1.25' if tkl else 'Alt Fn Ctrl'+('' if rx else ' Left Down Right')),5)
    if tkl:
        row(y+3,15.25,'Up',4);row(y+4,14.25,'Left Down Right',5)
    if rx:
        row(y+3.16,14.17,'Up',4)
        row(y+4.16,13.17,'Left Down Right',5)
        row(y,15.35,'Num / * Minus',1)
        row(y+1,15.35,'7 8 9 +:1:2',2)
        row(y+2,15.35,'4 5 6',3)
        row(y+3,15.35,'1 2 3 Ent:1:2',4)
        row(y+4,16.35,'0 .',5)
    return cells,max(k.x+k.w/2 for k in cells),max(k.y+k.h/2 for k in cells)
