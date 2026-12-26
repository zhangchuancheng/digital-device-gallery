from fly import *

class ApexV(Fly):
    def __init__(self,id):
        super().__init__(id,'a5')
        red=self.red=id.endswith('asuka')
        self.fascia=self.mat('Trim · ruby','611b1e' if red else '831418',.305,.15)
        self.outer=self.mat('Skirt · smoke','662220' if red else '16161b',.35)
        self.trigger=self.mat('Trigger · enamel','d87c50' if red else 'b46257',.265,.12)
        self.bumper=self.mat('Bumpers · vermilion','bc3523' if red else 'bf372e',.377,.09)
        self.trim=self.bumper
        self.aux=True
        self.dpad=self.mat('Directional · satin','202026',.39)
        self.sel=self.mat('System keys','ebaf56' if red else '49484c',.42,.11)
        self.key=self.mat('Keys · resin','ebaf56' if red else '454346',.306,.12)
        self.paddles=self.bumper
        self.gate=self.mat('Bezel · top','d49c46' if red else '1d1c21',.32,.34)
        self.led=self.mat('RGB · waist','ff222a' if red else 'ff331d',.39,.04,glow=1.04)
        self.shaft=self.mat('Ball · red anodized','ae261c' if red else '732121',.274,.51)
        self.sticks=[(-42,30),(21,55)]
        self.cross=(-21,55);self.letters=(42,30,10.91);self.keyR=5.26
        self.rstick=11.77
        self.grain.extend([self.dpad,self.stick,self.bumper])
    def directional(self):
        x,y=self.cross
        z=self.Z(x,y)+.35
        a=pi/4
        p=self.switch('方向键',x,y,z,move(0,0,-.73))
        self.extrude('Directional · skirt',transformed(loop(25.8,25.8,6.95,14),x,y,a),z-2.6,z+.11,self.black,bev=.3)
        rows=[]
        for k,h in [(1,-1.17),(1,1.89),(.99,2.31),(.958,2.52),(.88,2.57),(.78,2.39),(.71,2.18),(.64,2.04),(.48,1.82),(.29,1.79),(.23,1.77)]:
            row=[]
            for u,v in transformed(loop(24.29*k,24.29*k,6.9*k,15),0,0,a):
                relief=.96*ease(6,13,max(abs(u),abs(v)))*ease(5.29,3.28,min(abs(u),abs(v))) if h>0 else 0
                row.append((x+u,y+v,z+h+relief))
            rows.append(row)
        self.rings('Directional · dished pad',rows,self.dpad,parent=p,sharp=62)
    def deck(self):
        self.layer('02 · Display / optically bonded wing')
        p=catloop(pair([(0,4.77),(21,4.77),(30.2,5.06),(33.1,6.43),(32.75,9.2),(26.3,17.3),(9,37.2),(6.65,39),(0,39.34)]),8)
        self.insert('Wing · display',p,self.fascia,.317)
        self.insignia(0,13.04,self.Z(0,13.04)+.519,14.58,12.22)
        for s in [-1,1]:
            self.pill('视图' if s<0 else '菜单',s*20.91,13.53,11.62,4.45,-s*.862,self.sel,int(s>0),z=self.Z(s*20.91,13.53)+.53)
        self.lcd(0,26.61,self.Z(0,26.61)+.43,19.76,8.79)
        for s in (-1,1):
            self.screw(s*21.49 if s<0 else 39.7,30 if s<0 else 55,1.62,1,pi*.5)
            self.pill('功能' if s<0 else 'HOME',s*4.2,80.06,6.94,2.45,0,self.polymer,z=-3.9,d=1.17)
    def decoration(self):
        self.layer('08 · Edge lighting')
        half=[(0,76.35),(17,76.39),(27.3,76.53),(32.1,77.2),(37.5,80.05),(44.6,86.71),(51.96,94.06)]
        for s in (-1,1):
            pts=mirror(polyline(half,12),s)
            self.trace('Duct · outer wall',pts,self.black,.018,2.43,closed=False)
            self.trace('RGB · diffuser',pts,self.led,2.12,.702,closed=False)
            nose=mirror(polyline([(52,94),(55,98),(58,101.7)],5),s)
            self.trace('Duct · return',nose,self.black,.045,2.28,closed=False)
    def rear_panel(self):
        self.layer('07 · Rear / quick switches')
        self.hatch(0,21.51,36.3,21.4)
        self.contacts(0,73.1)
        z=self.B(0,62.71)
        self.extrude('Power track',loop(6.85,4.49,1.11,10,0,62.71),z+1,z-.35,self.black,bev=.17)
        p=self.switch('电源开关',-1.4,62.71,z,'0.00272,0,0')
        self.extrude('Power catch',loop(3.04,4.31,1.11,9,-1.4,62.71),z+.5,z-1.43,self.polymer,parent=p,bev=.26)
        for s in (-1,1):
            a=catloop([(26,61),(26.25,57.7),(29,55.76),(35.4,53.7),(38.7,54.12),(43,61.43),(42.34,64.66),(38,67.1),(31,64.05),(26.32,63.51)],5)
            self.rearbutton('M1' if s<0 else 'M2',mirror(a,s),self.paddles,3.16)
            b=catloop([(19.1,70.28),(21.4,69.55),(27.41,69.84),(33.21,72.1),(38.1,75.43),(41.82,80.2),(40.49,82.79),(37.74,82.06),(31.15,77.1),(26.32,76.2),(20.55,76.42),(19.1,75.7)],6)
            self.rearbutton('M3' if s<0 else 'M4',mirror(b,s),self.paddles,5.34)
    def build(self):
        self.hull();self.deck();self.sticks_and_keys();self.shoulders();self.grips();self.rear_panel();self.decoration();self.done()
