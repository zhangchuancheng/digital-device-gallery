from fly import *

class Vader(Fly):
    def __init__(self,id):
        super().__init__(id,'v4')
        self.sticks=[(-43,31),(21,57)]
        self.cross=(-21,57);self.letters=(43,31,11)
        self.rstick=11.63
        self.rdir=13.67
        self.dial=True
        self.rear=self.outer=self.fascia=self.mat('Housing · bone','ded1ba',.48)
        self.grip=self.mat('Grip · bone','daccb3',.617)
        self.grain.extend([self.rear,self.grip,self.stick])
        self.trigger=self.bumper=self.paddles=self.sel=self.dpad=self.control=self.mat('Controls · ink','19181e',.417,.044)
        self.gate=self.trim=self.mat('Tension · oxblood','9c3220',.335,.56)
        self.key=self.mat('Face · vermilion','b53823',.284,.11)
        self.led=self.mat('RGB · indicators','f9d694',.411,glow=.82)
    def deck(self):
        p=catloop(pair([(0,4.4),(21,4.34),(30.1,4.73),(29.4,7.75),(6,26.7),(0,30.5)]),7)
        self.trace('V · gasket',polyline([(-21.7,14.8),(-11,23.81),(0,31.42),(11,23.81),(21.7,14.8)]),self.black,.21,1.12,closed=False)
        self.insert('V · island',p,self.fascia,.45)
        self.insignia(0,16.7,self.Z(0,16.7)+.58,14.04,13.1)
        for s in [-1,1]:
            self.pill('SELECT' if s<0 else 'START',s*21.2,21.9,12.1,4.68,-s*.709,self.sel,int(s>0),z=self.Z(s*21.2,21.9)+.44)
            self.pill('功能' if s<0 else 'HOME',s*5.35,73.9,9.13,3.96,0,self.sel,2+int(s>0))
        for j,(x,y) in enumerate([(49,59),(59,50)]):self.round_key('CZ'[j],x,y,4.98,self.sel,4+j,top=3.23)
        for y in [56.8,61]:
            self.extrude('Pilot · inset',loop(4.14,1.04,.51,8,0,y),self.Z(0,y)-.44,self.Z(0,y)+.19,self.black,bev=.083)
            self.extrude('RGB · pilot',loop(2.95,.55,.25,9,0,y),self.Z(0,y)+.08,self.Z(0,y)+.24,self.led,bev=.04)
        self.trace('Molding · bevel',polyline([(-11,48),(-5,43),(0,40),(5,43),(11,48)]),self.rear,.085,.36,closed=False)
    def rear_panel(self):
        super().rear_panel()
        for s in [-1,1]:
            for x,y in [(58.6,27.63),(62.5,99)]:self.screw(x*s,y,1.59,-1,.41)
            x=26.4*s;y=39
            t=catloop([(-1,4.2),(-1.4,0),(-.89,-4.2),(.49,-4.4),(1.47,-3),(1.18,3),(.42,4.3)],6)
            self.patch('Travel · track',transformed(t,x,y),self.black,.6,-1,step=.42)
            self.pill('左扳机行程锁' if s<0 else '右扳机行程锁',x,y+2.3,3.5,3.16,0,self.sel,side=-1,d=1.52)['move']='0,0.004,0'
    def build(self):
        self.hull();self.deck();self.sticks_and_keys();self.shoulders();self.grips();self.rear_panel();self.done()
