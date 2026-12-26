"""Unit 02 uses a 16-unit single switch pocket and a bent, pierced side
brace. Stations are in millimetres from the middle of the overall envelope.
Rear view looks towards -Y. The reference underside is viewed with USB up."""
from centauri_cnc import *
from math import atan2,hypot
import mill

W,D,CY,CH=351.,123.56,-1.22,17.876
WING,FRONT=17.263,7.232
REAR=43.328
SHELF=10.264
PITCH=atan(.140541)

def palette02(p):
    p.shell=material('Anodised • Asuka red','b82732',.382,.374,coat=.174)
    p.ridge=material('CNC • red reveal','921628',.323,.449,coat=.187)
    p.lower=material('Anodised • dark return','a91526',.407,.33,coat=.151)
    p.glint=material('Polished • scarlet','e03538',.267,.502,coat=.239)
    p.front=material('CNC • red front facet','ce2a36',.37,.291,coat=.157)
    p.satin=material('CNC • champagne alloy','dccabb',.34,.42,coat=.141)
    p.bright=material('CNC • diamond cut','ffebd6',.224,.741,coat=.163)
    p.deck=material('Plate • white FR4','ffffff',.572,.023,texture='FR4.png')
    p.screw=material('Black hex • oxidised','30292c',.308,.507,coat=.116)
    p.pad=material('Grip • tangerine silicone','ed8739',.542,.019)
    p.rib=material('Grip • fine striations','e47b28',.533,.018)
    p.plate=material('ID plaque • dark nickel','373237',.256,.526,coat=.18)
    p.pipe=material('RGB • PC • rim fibre','ff9c44',.23,.053,brightness=2.247,coat=.331)
    p.guide=material('RGB • PC • return','ff6330',.293,.049,brightness=.857,coat=.287)
    p.diffuser=material('RGB • PC • rear amber','ff962d',.296,.064,brightness=1.859)
    p.trim=material('CNC • rose gold bracket','e5d3ca',.355,.336,coat=.195)
    p.button=material('Action • tangerine','f58a35',.334,.192,coat=.215)
    p.knob=material('Encoder • satin champagne','f2dfd1',.313,.291,coat=.236)
    p.latch=material('Anodised • red release','b22a3c',.328,.26,coat=.198)
    from types import SimpleNamespace
    p.recess=SimpleNamespace(void=p.void,bright=p.plate,ridge=p.screw,screw=p.screw,satin=p.satin)
    return p

def surface(p):
    # Independent tangent-space abrasion on metal. Faces are projected locally
    # at a uniform physical pitch. Preserve the label UVs and all normals.
    coats={p.shell:.217,p.ridge:.176,p.lower:.226,p.front:.24,p.satin:.112,p.knob:.142,
           p.trim:.133,p.glint:.08,p.button:.152,p.plate:.07,p.latch:.208}
    tex=bpy.data.images.load(str(mill.B.path/'textures'/'Anodised.png'),check_existing=True)
    tex.colorspace_settings.name='Non-Color'
    for material0,k in coats.items():
        nt=material0.node_tree
        src=nt.nodes.new('ShaderNodeTexImage');src.image=tex;src.location=(-694,-244)
        src.extension='REPEAT'
        bump=nt.nodes.new('ShaderNodeNormalMap');bump.name='Bead blasting'
        bump.inputs['Strength'].default_value=k;bump.location=(-294,-246)
        nt.links.new(src.outputs['Color'],bump.inputs['Color'])
        nt.links.new(bump.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        mesh=o.data
        chosen={i for i,m in enumerate(mesh.materials) if m in coats}
        if not chosen:continue
        uv=mesh.uv_layers.active or mesh.uv_layers.new(name='Physical finish')
        for poly in mesh.polygons:
            if poly.material_index not in chosen:continue
            normal=poly.normal
            n=max(range(3),key=lambda i:abs(normal[i]))
            s=1 if normal[n]>0 else -1
            for edge in poly.loop_indices:
                a=mesh.vertices[mesh.loops[edge].vertex_index].co
                uv.data[edge].uv=(s*a[(n+1)%3]/.0416,a[(n+2)%3]/.0416)
        mesh.update()

def rounded_contour(verts,r=.8,n=5):
    # Round each turn of a nonconvex profile without altering its straight
    # segments. Also used for the inside corners of the truss and key well.
    pts=[]
    for j,P in enumerate(verts):
        b=Vector(P);a=Vector(verts[j-1]);c=Vector(verts[(j+1)%len(verts)])
        t=min((a-b).length*.403,(c-b).length*.403,r)
        u=b+(a-b).normalized()*t;v=b+(c-b).normalized()*t
        for i in range(n+1):
            f=i/n;pts.append(tuple(u*((1-f)**2)+b*(2*f*(1-f))+v*(f*f)))
    return pts

def blank(q,coords,z0,z1,m):
    pts=coords if sum(x*coords[(i+1)%len(coords)][1]-y*coords[(i+1)%len(coords)][0] for i,(x,y) in enumerate(coords))>0 else coords[::-1]
    q.sweep([[(x,y,z) for x,y in pts] for z in [z0,z1]],m,smooth=False)

def edge_round(o,amount,angle=.61):
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
    edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>angle]
    if edges:bmesh.ops.bevel(bm,geom=edges,offset=amount*S,segments=3,affect='EDGES',clamp_overlap=True)
    bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()

def upper(p):
    # 351 mm across the red wings. The front edge is 18.7 mm high at
    # the start of the chamfer, independent of the rear carrying clasp.
    def ring(w,d,ch,z):
        return [(x,y,deck(y)+z) for x,y in octagon(w,d,ch,CY)]
    rim=W-2*WING;lip=D-2*FRONT
    q=Mill()
    q.sweep([ring(W-1.11,D-.55,CH-.19,-8.219),ring(W,D,CH,-7.886),
        ring(W,D,CH,-7.645),ring(rim,lip,1.01,5.764),
        ring(rim-.49,lip-.518,.924,6.04)],[p.ridge,p.glint,p.shell,p.glint],smooth=False)
    q.idx[-1]=q.mat.index(p.shell)
    q.mat.append(p.front)
    for i,f in enumerate(q.f):
        if q.mat[q.idx[i]]==p.shell and all(q.v[j][1]<-.055 for j in f):q.idx[i]=len(q.mat)-1
    stock=q.finish('Unit 02 • eight facets and plate lip')
    keys,U,V=switches(mill.B)
    def centre(l):return span(mill.B,next(k for k in keys if k.label==l),U,V)
    xr,yt=centre('Home');_,yn=centre('Del');xu,_=centre('Up');_,yb=centre('Right')
    x=xr+9.946;a=xu+9.963;rear=yt+10.116;north=yn-9.775;south=yb+9.989;front=yb-9.946
    pocket=rounded_contour([(x,rear),(-x,rear),(-x,front),(x,front),(x,south),(a,south),(a,north),(x,north)],1.172)
    die=Mill()
    die.sweep([[(u,v,deck(v)+t) for u,v in pocket] for t in (.066,7.32)],p.deck,smooth=False)
    # The socket for the outboard brace is sunk into the right sloping wing.
    station=[(156.45,6.93),(158.45,9.361),(172.34,11.239),(172.34,-33.84),(158.481,-32.774),(156.45,-30.786)]
    station=rounded_contour(station[::-1],.64,4)
    die.sweep([[(u,v,deck(v)+4.821-(u-158.24)*.7768+z) for u,v in station] for z in (0,7.25)],p.lower,smooth=False)
    cut(stock,die.finish('Unit 02 • bay and truss dies'))
    edge_round(stock,.127)
    q=Mill()
    q.face(q.loop([(u,v,deck(v)+.156) for u,v in pocket],[(.5+u/(U*mill.B.column),.5+(v-mill.B.offset)/(V*mill.B.row)) for u,v in pocket]),p.deck)
    # Rivet stations in the open staggered gaps. At Z this is visible on
    # the exposed slider photograph. Keep the shank below the cap skirt.
    for label in ('Z','X'):
        x,y=centre(label)
        q.turned((x,y+9.526,deck(y+9.526)+.139),[(0,1.953),(.125,1.89),(.215,1.35),(.269,.911)],p.screw,segments=24)
    q.finish('FR4 • white bed and fixing collars','01 • Switches')
    # Only the exposed side pipes and their cut returns emit. The straight
    # front rail has a dark reveal below the partner transfer.
    q=Mill()
    q.sweep([ring(W-3.27,D-2.01,CH-1.5,-10.116),ring(W-1.641,D-1.23,CH-.64,-9.934),
        ring(W-1.101,D-1.02,CH-.432,-9.622),ring(W-1.187,D-.981,CH-.463,-8.68),
        ring(W-1.58,D-1.168,CH-.711,-8.331),ring(W-1.878,D-1.296,CH-.842,-8.198)],
        [p.guide,p.guide,p.pipe,p.pipe,p.guide],smooth=False)
    q.mat.append(p.ridge)
    for i,f in enumerate(q.f):
        if len(f)>4 or (all(q.v[j][1]<-.061 for j in f) or all(q.v[j][1]>.059 for j in f)):
            q.idx[i]=len(q.mat)-1
    q.finish('RGB • twin wing light pipes and unlit returns')
    def label(q,w,h,proj,m):
        pts=outline(w,h,.114,3)
        q.face(q.loop([proj(u,v) for u,v in pts],[(.5+u/w,.5+v/h) for u,v in pts]),m)
    def side(u,v):
        x=-W/2+6.574+v;y=-17.724-u
        return x,y,deck(y)-7.645+(x+W/2)/WING*13.409+.026
    def fore(u,v):
        x=134.456+u;y=-63+FRONT*.524+v
        return x,y,deck(y)-7.645+(y+63)/FRONT*13.409+.031
    q=Mill()
    label(q,53.44,4.43*cos(atan(13.409/WING)),side,printmat('Sidewall',.251,.304,'SideEtch',.408,.126))
    label(q,37.14,3.901*cos(atan(13.409/FRONT+mill.B.rise)),fore,printmat('Partner',.233,.294))
    q.finish('EVA-02 • wing and front silk screens')

def lower(p):
    # The bevel on the underside narrows below the lamps. The slope at the
    # back leaves a shelf for the silver name beam and the ventilation grille.
    def ring(w,y0,y1,r,h,return_y=None):
        a=octagon(w,y1-y0,r,(y1+y0)*.5)
        if return_y is not None:
            # Maintain the large chamfer at the nose, but keep a full-width
            # shoulder behind the grille until it meets the wing at Y = 43.
            a[:3]=[(151.27,y1),(-151.27,y1),(-w/2,return_y)]
            a[-1]=(w/2,return_y)
        return [(x,y,h(y) if callable(h) else h) for x,y in a]
    q=Mill()
    q.sweep([ring(310.46,-59.742,42.473,2.637,1.818,40.363),
        ring(311.42,-60.01,42.812,2.708,lambda y:2.127 if y>0 else 1.782,40.866),
        ring(313.43,-60.583,REAR,3.814,lambda y:2.842 if y>0 else 1.774,41.719),
        ring(344.18,-61.412,REAR,15.14,lambda y:deck(y)-SHELF,42.716),
        ring(347.364,-61.888,59.437,16.602,lambda y:deck(y)-10.019)],
        [p.ridge,p.lower,p.lower,p.glint],smooth=False)
    q.mat.append(p.shell)
    for j,f in enumerate(q.f):
        if len(f)==4 and all(q.v[i][1]>REAR*S-.00001 for i in f) and max(q.v[i][1] for i in f)>.059:
            q.idx[j]=len(q.mat)-1
    q.idx[0]=q.mat.index(p.lower)
    body=q.finish('Anodised • tapered underside and port bore')
    # The rear bar steps down below the centre of the grille. Both sides
    # terminate before the two angled returns on the underside.
    beam=Mill()
    beam_outline=[(-155.42,2.294),(155.42,2.294),(156.252,3.17),(150.516,9.715),
          (80.823,9.715),(78.493,7.619),(-78.493,7.619),(-80.823,9.715),
          (-150.516,9.715),(-156.252,3.17)]
    # Reverse the projected loop because the local Y axis becomes world Z.
    beam.sweep([[(x,y,z) for x,z in beam_outline[::-1]] for y in [REAR-.942,REAR+.647]],p.satin,smooth=False)
    beamobj=beam.finish('Rear • stepped alloy flange')
    # The lower shell continues under the flange. Cut through both solids
    # before installing the female shell, internal contacts and plastic tongue.
    x,z=-100.76,5.978
    y=REAR+.647
    R=Matrix.Rotation(-pi/2,3,'X')
    for obj in (body,beamobj):
        die=Mill();die.block((x,y-2.093,z),(11.141,5.317,10.175),p.void,2.24,0,10,rot=R)
        cut(obj,die.finish('Receptacle cutter'))
    edge_round(beamobj,.113)
    # The underside ends in two solid triangular facets beside the grille.
    # Their profile is visible in rail.webp and the left and right elevations.
    q=Mill()
    for sign in (-1,1):
        cheek=[[(151.19,43.18,2.612),(151.19,59.387,18.792),(151.19,42.923,16.541)],
               [(156.585,41.707,2.83),(157.084,59.386,18.804),(172.394,42.352,16.417)]]
        q.sweep([[(u*sign,v,h) for u,v,h in side] for side in cheek[::sign]],p.lower,smooth=False)
    obj=q.finish('Rear • triangular red returns under the light pipe')
    edge_round(obj,.072)
    # The opening is recessed into the upright flange, under the wing.
    q=Mill()
    q.block((0,REAR-.336,2.259),(309.93,1.682,.484),p.ridge,.324,.119,3)
    q.finish('Rear • rim reveal')
    q=Mill();port(q,p,x,y,z)
    q.finish('USB-C • stepped recess, contacts and gold traces')
    q=Mill();grille(q,p,REAR+.172,12.801,300.59)
    q.v=[(u,v,12.801*S+(h-12.801*S)*.772) for u,v,h in q.v]
    q.finish('Backlight • perforated hexagon grille')
    q=Mill();x=115.876
    q.block((x,y+.117,5.999),(43.662,7.127,.483),p.bright,1.113,.187,5,rot=R)
    q.block((x,y+.621,5.999),(43.156,6.814,.974),p.plate,1.195,.317,5,rot=R)
    q.label((x,y+1.127,6.033),28.85,1.617,printmat('Tag',.4,.263,coat=.102),'Y')
    for s in [-1,1]:
        q.turned((x+s*16.947,y+1.096,5.957),[(-.114,1.665),(.881,1.712),(.969,1.606)],p.screw,'Y',32)
        fastener(q,p.recess,(x+s*16.947,y+2.083,5.957),1.51,'Y')
    q.finish('Rear • black nameplate with paired socket screws')

def underside(p):
    q=Mill()
    # The face ends at the first break of the large bevel. The inset below
    # it has two relieved corners, a narrow line and the two divider grooves.
    def sheet(coords,z0,z1,m,r=.49):
        blank(q,rounded_contour(coords,r,4),z0,z1,m)
    def plate(a,b,t,e):
        return [(a,t),(-a,t),(-a,b+e),(-a+e,b),(a-e,b),(a,b+e)]
    sheet(plate(144.967,-46.017,31.95,9.967),1.427,1.941,p.ridge)
    sheet(plate(144.463,-45.484,31.46,9.521),1.281,1.644,p.glint)
    sheet(plate(143.524,-44.874,31.398,9.226),1.195,1.626,p.lower)
    sheet(plate(141.854,-43.891,29.009,8.317),1.122,1.34,p.shell)
    q.block((0,3.489,1.056),(283.785,7.036,.316),p.ridge,.413,.105,3)
    q.block((0,-.598,1.016),(283.119,.664,.382),p.glint,.111,.059,2)
    q.block((0,-1.193,1.029),(283.178,.497,.325),p.ridge,.111,.041,2)
    q.block((0,-20.701,1.015),(167.381,38.619,.513),p.shell,.376,.102,3)
    for s in (-1,1):
        coords=[(84.202,-1.547),(141.13,-1.547),(141.13,-35.548),(133.761,-42.776),(87.417,-42.776),(84.202,-39.616)]
        sheet([(i*s,j) for i,j in coords],.76,1.163,p.shell,.319)
        q.block((s*83.847,-20.792,.921),(.434,38.101,.297),p.ridge,.086,.041,2)
        q.block((s*83.624,-20.792,.885),(.085,38.142,.289),p.glint,.021,.02,2)
        q.block((s*143.103,-3.354,1.187),(.418,63.226,.186),p.ridge,.105,.032,2)
        for j in (-1,1):
            x=s*134.917;y=-5.635+j*31.619
            z=.721 if j<0 else 1.073
            rot=Matrix.Rotation(s*j*.784,3,'Z')
            q.block((x,y,z),(3.083,1.148,.327),p.ridge,.384,.078,4,rot=rot)
            q.block((x,y,z-.144),(2.672,.732,.184),p.glint,.336,.073,3,rot=rot)
    # The complete plate uses one continuous UV system, with flag text
    # on each side of the outlined phrase, outside the hair line drawing.
    q.label((0,-20.646,.719),280.812,37.727,printmat('Panel',.096,.447,'PanelEtch',.596,.071),'-Z')
    q.label((0,-42.026,1.074),54.809,1.839,printmat('Cast',.249,.438,'CastEtch',.459,.114),'-Z')
    q.label((0,15.232,1.083),28.641,8.737,printmat('Maker',.31,.397,'MakerEtch',.573),'-Z')
    q.label((0,3.256,.863),12.653,3.615,printmat('Khara',.132,.439,coat=.071),'-Z')
    q.label((0,-52.113,1.789),7.864,7.138,printmat('Insignia',.172,.393,coat=.081),'-Z')
    q.finish('Underside • Asuka, quotation, specification blocks and NERV')
    # Stock has a wider run at the top and steps back just outside the two
    # small screws. The inscription is on this beam, not on the red panel.
    q=Mill()
    beam=[(156.601,42.981),(-156.601,42.981),(-156.601,30.47),(-121.417,30.47),(-116.672,26.175),(116.672,26.175),(121.417,30.47),(156.601,30.47)]
    sheet(beam,1.357,2.641,p.ridge,.914)
    sheet([(x*.998,y*.992+.272) for x,y in beam],.974,1.646,p.bright,.914)
    sheet([(x*.997,y*.978+.732) for x,y in beam],.897,1.245,p.satin,.914)
    q.label((0,34.541,.862),79.981,10.873,printmat('Signature',.337,.301,'SignEtch',.612,.086),'-Z')
    for s in (-1,1):
        fastener(q,p.recess,(s*115.273,30.192,.867),1.561,'-Z')
        # The screw axes are normal to the taper, not to the tabletop.
        for x in (54.87,147.379):
            y=50.781
            slope=.245/(59.437-REAR)
            z=deck(y)-SHELF+(y-REAR)*slope
            head=Mill()
            fastener(head,p.recess,(0,0,0),1.836,'-Z')
            fix=head.finish('Rear • recessed hex stud',at=(s*x,y,z-.033))
            fix.rotation_euler.x=atan(mill.B.rise+slope)
        for x,y,w,d,z in [(s*137.472,36.346,30.816,5.457,.911),(s*103.642,-55.608,94.917,5.864,1.859)]:
            q.block((x,y,z+.071),(w+.778,d+.652,.539),p.ridge,1.198,.133,4)
            q.block((x,y,z*.5),(w,d,z),p.pad,.835,.158,5)
            if w>50:
                q.label((x,y,-.014),31.64,2.31,printmat('Footprint',.01,.519,coat=.02),'-Z')
            for k in range(-3,4):
                if w>50:
                    for u in (-1,1):
                        q.block((x+u*31.028,y+k*.614,.028),(31.251,.103,.101),p.rib,.048,.019,2)
                else:q.block((x,y+k*.58,.023),(29.091,.116,.114),p.rib,.05,.019,2)
    q.finish('Underside • signature beam, orange silicone feet and milled sockets')

def clasp(p):
    # The red plate is visible through the top cutout. A separate folding
    # of the silver stock returns to the shelf below the honeycomb strip.
    x=-135.013
    q=Mill()
    q.block((0,2.182,.806),(29.284,5.937,1.606),p.trim,.783,.19,5)
    for s in (-1,1):
        q.block((s*13.969,4.064,.806),(1.345,8.337,1.606),p.trim,.307,.129,4)
        q.block((s*10.978,4.57,.816),(6.693,2.466,1.606),p.trim,.441,.122,3)
        q.turned((s*11.389,2.521,1.55),[(-.29,2.076),(.212,2.012),(.865,1.796)],p.screw,segments=40)
        fastener(q,p.recess,(s*11.389,2.521,2.437),1.756,'Z')
    q.block((0,7.543,.807),(29.35,1.633,1.605),p.trim,.221,.186,3)
    q.block((0,6.046,.036),(26.487,5.38,1.079),p.lower,.664,.116,3)
    q.block((0,5.621,.643),(24.948,4.801,.786),p.shell,.506,.117,3)
    for s in (-1,1):
        q.block((s*10.522,5.944,1.122),(1.507,2.175,.674),p.ridge,.177,.146,3)
        q.block((s*10.492,5.921,1.443),(1.264,1.116,.189),p.glint,.144,.088,2)
    q.block((0,6.52,1.451),(16.916,5.876,1.32),p.ridge,2.383,.321,6)
    q.block((0,6.439,2.062),(15.76,5.117,.805),p.latch,2.111,.24,6)
    q.block((0,6.564,2.496),(10.313,1.805,.248),p.satin,.893,.087,6)
    q.label((0,1.94,1.627),10.774,1.557,printmat('Latch',.179,.381))
    top=q.finish('Warning • bridge over the red latch','00 • Chassis',(x,45.752,deck(45.752)+6.023))
    top.rotation_euler.x=PITCH
    q=Mill()
    # Two bends visible in profile. The spine follows the top bevel and
    # turns just outside the lamp. Reverse faces are visible through the gap.
    side=rounded_contour([(52.101,34.244),(60.248,23.017),(61.246,12.641),
            (62.922,12.153),(61.926,23.913),(53.725,35.642),(52.03,35.442)],.367)
    q.sweep([[(x+i,y,z) for y,z in side] for i in (-14.676,14.676)],p.satin,smooth=False)
    obj=q.finish('Clasp • folded upper spine')
    edge_round(obj,.09)
    # Slots run across the inclined lower return and can all be seen from
    # underneath. The threaded bosses on the bottom rail face rearwards.
    dy,dz=16.698,6.52
    R=Matrix.Rotation(atan2(dz,dy),3,'X')
    ctr=Vector((x,53.861,9.471))
    q=Mill();q.block(ctr,(29.209,sqrt(dy*dy+dz*dz),1.247),p.satin,.422,.155,5,rot=R)
    obj=q.finish('Clasp • three machined slots')
    die=Mill()
    for j in [-1,0,1]:
        die.block(ctr+R@Vector((0,j*5.096,0)),(25.899,3.594,3.188),p.satin,1.756,0,10,rot=R)
    cut(obj,die.finish('Three slot die'))
    edge_round(obj,.121)
    q=Mill()
    q.block((x,44.983,4.245),(29.372,2.173,5.097),p.trim,.412,.172,4)
    q.block((x,44.117,2.178),(29.451,3.117,1.217),p.trim,.965,.256,5)
    q.block((x,44.361,1.606),(17.807,3.113,.646),p.bright,.304,.131,3)
    for s in [-1,1]:
        q.turned((x+s*11.318,45.987,4.029),[(-.27,1.931),(1.685,1.841),(1.79,1.794)],p.screw,'Y',32)
        fastener(q,p.recess,(x+s*11.318,47.773,4.029),1.574,'Y')
    q.finish('Clasp • lower flange and socket mounts')

def truss_screw(q,p,at,axis,r,roll):
    # The four black mounts on the rose-gold truss have a cross recess.
    # The hex sockets on the rear grille remain a separate profile.
    a,b=.523,.157
    shape=rounded_contour([(a,b),(b,b),(b,a),(-b,a),(-b,b),(-a,b),
                           (-a,-b),(-b,-b),(-b,-a),(b,-a),(b,-b),(a,-b)],.087,3)
    def project(u,v,h):
        co=axes(r*(u*cos(roll)-v*sin(roll)),r*(u*sin(roll)+v*cos(roll)),h,axis)
        return tuple(c+x for c,x in zip(at,co))
    ring=lambda t,h:[project(t*u,t*v,h) for u,v in disc(1,len(shape))]
    cross=lambda t,h:[project(t*u,t*v,h) for u,v in shape]
    # Align the circular rim to the recess in polar order.
    coords=[(u/hypot(u,v),v/hypot(u,v)) for u,v in shape]
    collar=lambda t,h:[project(t*u,t*v,h) for u,v in coords]
    q.sweep([ring(1.13,-.241),ring(1.13,.026),ring(1.104,.057),ring(1.012,.027),
             ring(.966,.046),ring(.929,.133),ring(.875,.156),ring(.839,.17)],
            [p.satin,p.bright,p.satin,p.void,p.screw,p.screw,p.screw],False,True)
    q.sweep([collar(.851,.167),cross(1.063,.182),cross(.939,.104),cross(.692,.022)],
            [p.screw,p.plate,p.void],True,False,False)

def controls(p):
    # A rose-gold horizontal pad continuing into the sloping truss.
    # The button aperture has a single cut corner at its lower left.
    x=146.074;y=-11.431;z=deck(y)+6.026
    A,B=8.252,-8.364
    q=Mill()
    q.block((0,-.036,.682),(22.271,35.363,1.637),p.ridge,1.972,.279,5)
    q.block((0,-.036,1.342),(22.023,35.239,.667),p.shell,1.843,.169,5)
    q.turned((0,B,1.122),[(.261,5.687),(.544,5.736),(.762,5.344),(.818,5.107),(.826,4.897),(.743,4.38)],
        [p.ridge,p.shell,p.glint,p.ridge,p.void],segments=80)
    q.turned((0,A,3.643),[(-.41,7.288),(.107,7.167),(.191,6.882),(.229,6.601),(.18,6.367)],
        [p.satin,p.bright,p.screw,p.void],segments=80)
    for s in (-1,1):truss_screw(q,p,(-8.441,s*14.928,3.748),'Z',1.538,.031+s*.184)
    base=q.finish('Controller • cherry-red action cradle','03 • Controls',(x,y,z))
    base.rotation_euler.x=PITCH
    q=Mill()
    poly=[(-10.966,15.962),(-9.217,17.592),(9.536,17.592),(11.351,19.196),(12.118,19.196),
       (12.118,-18.489),(10.012,-17.891),(-9.711,-17.891),(-10.966,-16.614)]
    blank(q,rounded_contour(poly,.837),1.507,3.746,p.trim)
    lid=q.finish('Controller • rose alloy cap','03 • Controls')
    die=Mill()
    opening=[(-8.883,-.398),(-8.883,-11.742),(-4.616,-16.411),(6.355,-16.411),
             (8.218,-15.793),(8.881,-13.93),(8.881,-2.584),(8.116,-.911),(6.032,-.398)]
    blank(die,rounded_contour(opening,1.255),.09,5.018,p.trim)
    cut(lid,die.finish('Asymmetric button die'))
    edge_round(lid,.209);lid.parent=base
    q=Mill()
    q.label((7.878,A,3.769),5.656,13.891,printmat('Dial',.328,.344,coat=.062),uv=(.7177,.1531,1,.8465))
    q.finish('SETTING • curved laser legend','03 • Controls',parent=base)
    # Mill three triangular windows in a continuous slanted plate. Its
    # back wall has longitudinal ruby ribs and a dotted row on the outer ledge.
    q=Mill()
    slope=.787
    def tilt(u,v,h):return (11.633+u,v,3.735-u*slope+h)
    def shape(q,uv,t0,t1,r,m):
        pts=rounded_contour(uv,r,6)
        if sum(a*pts[(i+1)%len(pts)][1]-b*pts[(i+1)%len(pts)][0] for i,(a,b) in enumerate(pts))<0:pts=pts[::-1]
        q.sweep([[tilt(u,v,h) for u,v in pts] for h in (t0,t1)],m,smooth=False)
    shape(q,[(-.315,19.212),(-.315,-18.617),(9.516,-18.617),(10.016,-17.988),(10.016,18.69),(9.462,19.212)],-2.584,0,.307,p.trim)
    truss=q.finish('Truss • three apertures in the Unit 02 wing','03 • Controls')
    cutter=Mill()
    for tri in [[(.726,17.617),(.726,13.61),(8.844,1.954),(8.844,17.617)],
                [(.726,10.973),(.726,-10.211),(7.936,.316)],
                [(.726,-16.994),(.726,-12.912),(8.844,-1.297),(8.844,-16.994)]]:
        shape(cutter,tri,-3.45,.747,.867,p.trim)
    cut(truss,cutter.finish('Triangular window cutters'))
    edge_round(truss,.134);truss.parent=base
    q=Mill()
    Rt=Matrix.Rotation(atan(slope),3,'Y')
    for j in range(10):
        at=tilt(.576+.914*j,.319,-3.037)
        q.block(at,(1.062,35.311,.642),p.latch,.113,.093,2,rot=Rt)
        q.block((at[0]+.183,at[1],at[2]+.359),(.241,35.263,.27),p.glint,.081,.047,2,rot=Rt)
    # The thirteen polished dots sit normal to the bottom of the cut-out.
    # Compensate for both the wing angle and the inclination of the bed.
    pitch=cos(PITCH)
    x0=23.248
    plane=(4.821-(x+x0-158.24)*.7768-6.026)*pitch
    Rs=Matrix.Rotation(atan(.7768*pitch),3,'Y')
    for j in range(13):
        loc=Vector((x0,-17.356+j*2.968,plane))
        start=len(q.v)
        q.turned((0,0,0),[(-.263,.489),(.026,.481),(.119,.409),(.141,.291),(.148,.171)],
                [p.ridge,p.latch,p.glint,p.glint],segments=20)
        for v in range(start,len(q.v)):q.v[v]=tuple(loc*S+Rs@Vector(q.v[v]))
    for j in (-1,1):
        q.block((21.264,j*16.123,-5.708),(1.042,5.141,3.273),p.trim,.456,.208,3)
        truss_screw(q,p,(21.831,j*16.123,-5.581),'X',1.331,.237*j)
    q.finish('Truss • fins and end fixings','03 • Controls',parent=base)
    # Thin, tapered scallops leave a larger flat face on the encoder.
    q=Mill()
    coords=[(k+v)*pi/30 for k in range(60) for v in (0,.217,.614,.823)]
    def crown(r,h,t=0):
        return [((r-t*(i%4==0))*cos(u),(r-t*(i%4==0))*sin(u),h) for i,u in enumerate(coords)]
    q.sweep([crown(6.007,0),crown(6.537,.229),crown(6.599,.397,.132),crown(6.33,4.19,.153),
         crown(6.262,4.337),crown(6.004,4.553),crown(5.902,4.712),crown(5.807,4.817),crown(5.673,4.848)],
         [p.screw,p.bright,p.knob,p.bright,p.satin,p.bright,p.bright,p.knob],smooth=False)
    for h,t,mat in [(4.869,1.,p.screw),(4.889,.763,p.knob)]:
        q.face(q.loop([(u*t,v*t-3.428,h) for u,v in [(-1.622,.982),(0,-1.422),(1.622,.982)]]),mat)
    turn=q.finish('Rotary encoder • champagne knurl and pointer','03 • Controls',(0,A,4.074),base)
    action(turn,'dial','旋钮')
    q=Mill()
    q.turned((0,0,0),[(0,4.026),(.097,4.291),(1.433,4.32),(2.397,4.197),(2.578,4.114),(2.719,3.993),(2.767,3.841)],p.button,segments=88)
    tick=material('Action • three shallow notches','c66021',.421,.104)
    for j in range(3):
        t=j*2*pi/3
        q.block((3.097*sin(t),-3.097*cos(t),2.77),(.33,1.301,.034),tick,.144,.014,4,rot=Matrix.Rotation(t,3,'Z'))
    press=q.finish('Action • three strokes','03 • Controls',(0,B,3.292),base)
    action(press,'press','功能键',(0,-.00124,0))

def machine60(p):
    palette02(p)
    upper(p)
    lower(p)
    underside(p)
    clasp(p)
    controls(p)
    surface(p)
