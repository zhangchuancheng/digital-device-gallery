"""Milled sections for Centauri enclosures. Keep the deck, recessed switch
plate, perimeter light pipes, grille, assembly slots and USB channel separate."""
from mill import *
from centauri_caps import span
import mill,bmesh

def finish(p,n):
    if n==1:
        # The blue instrument bracket and rear badge differ from the satin
        # name strip. Keep the machined pink ramps visible through the truss.
        p.shell=material('CNC • cherry blossom','e9c4d0',.393,.175,coat=.152)
        p.ridge=material('CNC • brushed pink edges','d69eb4',.271,.352,coat=.173)
        p.lower=material('CNC • rose underside','d097ae',.392,.303,coat=.14)
        p.satin=material('CNC • silver signature strip','c7c5c4',.34,.464,coat=.179)
        p.bright=material('CNC • pale cut','edbacc',.241,.56,coat=.23)
        p.deck=material('Plate • FR4','c4a4af',.56,.032)
        p.screw=material('Fasteners • nickel','cac9c5',.267,.667,coat=.093)
        p.pad=material('Grip • violet silicone','434788',.513,.006)
        p.plate=material('Rear • blue titanium','373e87',.237,.52,coat=.12)
        p.pipe=material('RGB • PC • perimeter','ffbad4',.238,.063,brightness=1.054,coat=.322)
        p.guide=material('PC • edge','f595ba',.277,.072,coat=.241)
        p.diffuser=material('RGB • PC • rear grille','f9cddc',.318,.052,brightness=1.129)
        p.trim=material('CNC • violet carrier','343b7a',.348,.273,coat=.196)
        p.button=material('Action • anodised fuchsia','de2674',.294,.267,coat=.3)
        p.knob=material('Encoder • iris','41438b',.26,.386,coat=.204)
        return p
    p.shell=material('CNC • mineral white','f7f8f9',.39,.121,coat=.134)
    p.ridge=material('CNC • radial chamfer','e4e9ef',.274,.368,coat=.211)
    p.lower=material('CNC • underside','eef2f6',.421,.17,coat=.065)
    p.satin=material('CNC • bead-blasted satin','d5dbe2',.337,.394,coat=.106)
    p.bright=material('Milled return • clear anodise','edf1f4',.212,.72,coat=.14)
    p.deck=material('Plate • FR4','a6b2bb',.54,.031)
    p.screw=material('Screw • steel','9ea7b1',.273,.727,coat=.047)
    p.pad=material('Silicone • long grip','10bdd6',.6,.012)
    p.plate=material('Inlay • polished smoke','4d626b',.136,.713,coat=.22)
    p.pipe=material('RGB • PC • perimeter','c6edff',.227,.068,brightness=1.196,coat=.246)
    p.guide=material('Prismatic edge • terminator','9cd5e2',.254,.118,coat=.27)
    p.diffuser=material('RGB • PC • rear grille','c7f1ff',.341,.09,brightness=1.38)
    p.trim=material('CNC • dial carrier','e3e8ec',.309,.277,coat=.096)
    p.button=material('Action • scarlet anodise','cb2224',.303,.274,coat=.38)
    p.knob=material('CNC • cold silver','d7d7d5',.307,.5,coat=.127)
    return p

def printmat(name,metal=.127,rough=.391,normal=None,strength=.6,coat=.134):
    m=material('Engraving • '+name,'ffffff',rough,metal,.997,texture=name+'.png',coat=coat)
    nt=m.node_tree
    base=nt.nodes.get('Principled BSDF')
    if not base.inputs['Alpha'].is_linked:
        color_node=base.inputs['Base Color'].links[0].from_node
        nt.links.new(color_node.outputs['Alpha'],base.inputs['Alpha'])
    if normal and not m.node_tree.nodes.get('Etch'):
        nt=m.node_tree
        node=nt.nodes.new('ShaderNodeTexImage')
        node.location=(-610,-343)
        node.image=bpy.data.images.load(str(mill.B.path/'textures'/(normal+'.png')),check_existing=True)
        node.image.colorspace_settings.name='Non-Color'
        node.extension='EXTEND'
        bump=nt.nodes.new('ShaderNodeNormalMap')
        bump.name='Etch';bump.location=(-252,-173)
        bump.inputs['Strength'].default_value=strength
        nt.links.new(node.outputs['Color'],bump.inputs['Color'])
        nt.links.new(bump.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])
    return m

def rounded(q,pts,base,top,mat):
    q.sweep([[(x,y,z) for x,y in pts] for z in [base,top]],mat,smooth=False)

def border(q,pos,dims,mat,axis='Z',n=4,seal=True):
    # Cross-section rows: width, height, radius and projection along face normal.
    x,y,z=pos
    points=[[(x+i,y+j,z+k) for i,j,k in (axes(u,v,a,axis) for u,v in outline(w,d,r,n))] for w,d,r,a in dims]
    if seal:points.append(points[0])
    q.sweep(points,mat,False,False)

def cut(solid,cutter):
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active=solid
    op=solid.modifiers.new('Machining','BOOLEAN')
    op.object=cutter;op.operation='DIFFERENCE';op.solver='EXACT'
    bpy.ops.object.modifier_apply(modifier=op.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    if len(solid.data.polygons)==0:raise ValueError('Empty milling on '+solid.name)

def octagon(w,d,bevel,cy=0):
    a=w*.5;c=d*.5;t=bevel
    return [(x,y+cy) for x,y in ((a-t,c),(-a+t,c),(-a,c-t),(-a,t-c),(t-a,-c),(a-t,-c),(a,t-c),(a,c-t))]

def fastener(q,p,at,r=1.54,axis='-Z',light=False):
    def pt(u,v,h):
        return tuple(a+b for a,b in zip(at,axes(u,v,h,axis)))
    mats=[p.ridge if light else p.void,p.bright,p.screw,p.satin if light else p.screw,p.ridge,p.screw,p.void]
    rings=[]
    # Turned annular head, six real flats and the dark base of the socket.
    for scale,h,sides in [(1.22,-.127,24),(1.2,.015,24),(.99,.047,24),(.981,.145,24),(.811,.263,24),(.54,.263,24),(.513,.23,6),(.498,.013,6)]:
        if sides==6:
            hexagon=disc(scale*r,6)
            pts=[(x+(hexagon[(j+1)%6][0]-x)*t*.25,y+(hexagon[(j+1)%6][1]-y)*t*.25) for j,(x,y) in enumerate(hexagon) for t in range(4)]
        else:pts=disc(scale*r,24)
        rings.append([pt(x,y,h) for x,y in pts])
    q.sweep(rings,mats,smooth=False)

def slot(q,p,at,r,axis='Z',rotation=.74):
    q.turned(at,[(-.18,r*1.095),(.11,r*1.043),(.28,r),(.308,r*.941),(.34,r*.84),(.34,.725*r)],
             [p.ridge,p.shell,p.bright,p.ridge,p.shell],axis,32)
    t=rotation if axis=='Z' else -rotation
    q.block((at[0],at[1],at[2]+(.355 if axis=='Z' else -.355)),(r*1.6,r*.164,.076),p.satin,r*.077,.021,3,rot=Matrix.Rotation(t,3,'Z'))

def port(q,p,x,y,z):
    border(q,(x,y,z),[(11.58,5.64,2.38,.15),(11.44,5.49,2.29,.32),(10.986,5.061,2.168,.378),
        (10.69,4.78,2.096,.187),(10.63,4.78,2.09,-3.2),(11.58,5.62,2.3,-3.21)],p.screw,'Y',7)
    border(q,(x,y,z),[(10.67,4.79,2.084,.171),(9.58,3.72,1.784,-.372),(9.48,3.63,1.72,-4.2),(10.68,4.81,2.09,-4.2)],p.void,'Y',6)
    border(q,(x,y,z),[(9.67,3.77,1.8,-.52),(9.55,3.663,1.765,-.462),(9.063,3.203,1.53,-.454),
        (8.96,3.12,1.501,-.58),(8.96,3.12,1.501,-4.112),(9.66,3.76,1.798,-4.14)],p.steel,'Y',7)
    R=Matrix.Rotation(-pi/2,3,'X')
    q.block((x,y-4.373,z),(11.3,5.71,.592),p.void,2.24,.068,5,rot=R)
    q.block((x,y-2.55,z),(6.79,.793,3.65),p.film,.35,.107,5,rot=R)
    for s in (-1,1):
        for i in range(12):
            q.block((x+(i-5.5)*.469,y-2.58,z+s*.397),(.229,2.94,.039),p.gold,.067,.01,1)

def grille(q,p,y,z,w):
    # The rear ID closeup resolves the two staggered rows of hexagon centres.
    # Set the white diffusing strip behind the metal, not in front of it.
    q.block((0,y-.36,z),(w,.596,6.536),p.void,.172,.103,2)
    q.block((0,y-.03,z),(w-.44,.26,6.29),p.diffuser,.117,.07,2)
    r=.791;dx=sqrt(3)*r
    for j in range(-2,3):
        for i in range(-int(w*.5/dx)+1,int(w*.5/dx)):
            x=(i+(j%2)*.5)*dx
            center=z+j*1.5*r
            rings=[]
            for rr,t in ((r,.204),(r*.803,.204),(r*.803,.112),(r,.112)):
                rings.append([(x+rr*sin(a*pi/3),y+t,center+rr*cos(a*pi/3)) for a in range(6)])
            q.sweep(rings+[rings[0]],p.film,False,False,smooth=False)
    for j in (-1,1):
        q.block((0,y+.134,z+j*3.339),(w+.638,.412,.761),p.plate,.179,.093,3)
        q.block((0,y+.181,z+j*3.767),(w+.675,.392,.286),p.bright,.1,.053,2)

def fixture80(p):
    b=mill.B
    keys,U,V=switches(b)
    areas=[]
    # Counterbore grouped function rows, the offset cursor stack, and every
    # alphanumeric row at its actual occupied width.
    for mask in ([0],list(range(1,5)),list(range(5,9)),list(range(9,13)),[13,14]):
        start,end=keys[mask[0]],keys[mask[-1]]
        x0,y=span(b,start,U,V);x1,_=span(b,end,U,V)
        areas.append(((x0+x1)*.5,y+.17,x1-x0+19.62,19.94))
    for r in (1,2,3,4,5):
        row=[k for k in keys if k.row==r and k.label not in ('Left','Right','Up','Down')]
        l=span(b,row[0],U,V)[0]-row[0].w*b.column*.5
        right=span(b,row[-1],U,V)[0]+row[-1].w*b.column*.5
        # Overlap centrelines in the main switch bay. Single concave contour
        # displaces the right-hand rail around the half-size bottom row.
        if r==1:yc=span(b,row[0],U,V)[1]+.156
        if r==4:yr=span(b,row[-1],U,V)[1]+.156;xr=right
        if r==5:yb=span(b,row[-1],U,V)[1]+.156;xb=right
    main=[(xr+.368,yc+10.01),(l-.363,yc+10.01),(l-.363,yb-10.03),
        (xb+.327,yb-10.03),(xb+.327,yb+9.784),(xr+.368,yb+9.784)]
    dirs=[k for k in keys if k.label in ('Left','Right','Up','Down')]
    x,y=span(b,dirs[0],U,V)
    arrows=[(x+9.896,y+10.08),(x-9.896,y+10.08),(x-9.896,y-9.405),(x-29.,y-9.405),
            (x-29.,yb-9.872),(x+29.,yb-9.872),(x+29.,y-9.405),(x+9.896,y-9.405)]
    return [[(u+x,v+y) for u,v in outline(w,d,1.56,5)] for x,y,w,d in areas]+[main,arrows]
