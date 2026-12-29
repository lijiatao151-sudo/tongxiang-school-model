import bpy, math, random, os, sys
random.seed(55)
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT='/home/hatch/workspace/school-model/v55'; os.makedirs(OUT,exist_ok=True)
ASSETS='/home/hatch/workspace/proactivity/school-v30-assets-20261224'
PREVIEW='--preview' in sys.argv

# ---------- materials: CC0 PBR (ambientCG) box-projected + plain ----------
def M(name,rgb,rough=.92,noise=0.0,nscale=6.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=rough
    if noise>0:
        tex=nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=nscale; tex.inputs['Detail'].default_value=6; tex.inputs['Roughness'].default_value=.8
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        c1=tuple(max(0,c*(1-noise)) for c in rgb); c2=tuple(min(1,c*(1+noise)+.04) for c in rgb)
        ramp.color_ramp.elements[0].color=(*c1,1); ramp.color_ramp.elements[1].color=(*c2,1)
        bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.3; bump.inputs['Distance'].default_value=.12
        coord=nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(coord.outputs['Object'],tex.inputs['Vector']); nt.links.new(tex.outputs['Fac'],ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color']); nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    else: bs.inputs['Base Color'].default_value=(*rgb,1)
    return m

def PBR(name,asset,scale,tint=(1,1,1,1),rough_mul=1.0):
    # world-scale box projection so tiling is consistent across scaled boxes
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value=(scale,scale,scale); nt.links.new(tc.outputs['Position'],mp.inputs['Vector'])
    d=os.path.join(ASSETS,'ambientcg',f'{asset}_1K-JPG')
    def texnode(suf,cs):
        t=nt.nodes.new('ShaderNodeTexImage'); t.projection='BOX'; t.projection_blend=.25
        t.image=bpy.data.images.load(os.path.join(d,f'{asset}_1K-JPG_{suf}.jpg')); t.image.colorspace_settings.name=cs
        nt.links.new(mp.outputs['Vector'],t.inputs['Vector']); return t
    col=texnode('Color','sRGB')
    # large-scale tonal variation to break tiling / dirt
    noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.012; noise.inputs['Detail'].default_value=5
    nt.links.new(tc.outputs['Position'],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(.82,.82,.80,1); ramp.color_ramp.elements[1].color=(1.05,1.05,1.02,1)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs['Fac'].default_value=1
    nt.links.new(col.outputs['Color'],mix.inputs[1]); nt.links.new(ramp.outputs['Color'],mix.inputs[2])
    tintn=nt.nodes.new('ShaderNodeMixRGB'); tintn.blend_type='MULTIPLY'; tintn.inputs['Fac'].default_value=1; tintn.inputs[2].default_value=tint
    nt.links.new(mix.outputs['Color'],tintn.inputs[1]); nt.links.new(tintn.outputs['Color'],bs.inputs['Base Color'])
    rgh=texnode('Roughness','Non-Color'); nt.links.new(rgh.outputs['Color'],bs.inputs['Roughness'])
    nrm=texnode('NormalGL','Non-Color'); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.55
    nt.links.new(nrm.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    return m

grass=M('GrassDry',(.065,.135,.032),noise=.6,nscale=55); grass2=M('GrassDry2',(.095,.17,.042),noise=.6,nscale=55)
asphalt=PBR('Asphalt','Asphalt014',.14,(.82,.84,.88,1)); plaza=PBR('Plaza','Plaster001',.30,(.40,.40,.38,1))
beige=PBR('Beige','Plaster001',.45,(.94,.87,.75,1)); beige2=PBR('Beige2','Plaster001',.45,(.80,.73,.63,1))
white=PBR('White','Plaster001',.45,(.93,.91,.86,1)); stone=PBR('StoneWall','Plaster001',.5,(.82,.80,.74,1))
grey=M('Grey',(.42,.44,.47)); darkgrey=M('DarkGrey',(.16,.17,.19))
glass=M('Glass',(.025,.05,.075),.22); glass2=M('Glass2',(.07,.12,.16),.18)
greenroof=M('GreenRoof',(.05,.13,.10),noise=.3,nscale=7)
roofdeck=M('RoofDeck',(.36,.37,.34),noise=.35,nscale=8)   # v34 video aerial: light grey deck inside green roof edge
darkroof=M('DarkRoof',(.13,.15,.18),noise=.3,nscale=6)
leaf=M('Leaf',(.016,.068,.011),noise=.75,nscale=18); leaf2=M('Leaf2',(.030,.098,.019),noise=.75,nscale=18)
leaf3=M('Leaf3',(.052,.138,.026),noise=.7,nscale=17); leaf4=M('LeafLight',(.088,.172,.036),noise=.65,nscale=16)
trunkm=M('Trunk',(.24,.16,.10),noise=.5,nscale=12)
yellow=M('ShrubYellow',(.38,.36,.05),noise=.4,nscale=11); yellow2=M('ShrubYellow2',(.24,.25,.04),noise=.4,nscale=11)
maroon=M('HedgeMaroon',(.055,.010,.022),noise=.4,nscale=11); pink=M('Blossom',(.72,.52,.58),noise=.4,nscale=9)
red=M('BannerRed',(.72,.04,.04)); blue=M('NameBlue',(.07,.30,.70)); gold=M('Gold',(.62,.45,.14),.45)
track=M('Track',(.50,.12,.045),noise=.3,nscale=.12); court=M('Court',(.04,.20,.11),noise=.25,nscale=7)
line=M('LineWhite',(.62,.62,.60)); water=M('Water',(.10,.25,.30),.15)
pinkwall=PBR('GymWall','Plaster001',.4,(1.0,.92,.86,1))

# ---------- geometry helpers (shared templates) ----------
_tpl={}
def _template(kind):
    if kind in _tpl: return _tpl[kind]
    if kind=='cube': bpy.ops.mesh.primitive_cube_add()
    elif kind=='ico': bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
    elif kind=='cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=1,depth=1)
    else: bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=1,radius2=.5,depth=1)
    o=bpy.context.object; me=o.data
    if kind=='ico':
        for v in me.vertices:
            v.co.x*=1+random.uniform(-.28,.28); v.co.y*=1+random.uniform(-.28,.28); v.co.z*=1+random.uniform(-.22,.22)
        for pol in me.polygons: pol.use_smooth=False
    bpy.data.objects.remove(o); _tpl[kind]=me; return me
_mesh_cache={}
def _obj(name,me,loc,scale,mat,rot=(0,0,0)):
    # v55: share one mesh per (template,material) instead of copying per object
    # (identical geometry; cuts memory/blend size, enables Cycles instancing)
    key=(me.name,mat.name if mat else '')
    if key not in _mesh_cache:
        cm=me.copy()
        if mat: cm.materials.append(mat)
        _mesh_cache[key]=cm
    o=bpy.data.objects.new(name,_mesh_cache[key]); o.location=loc; o.scale=scale; o.rotation_euler=rot
    bpy.context.collection.objects.link(o)
    return o
def box(name,loc,dims,mat,rot=0,rotx=0):
    return _obj(name,_template('cube'),loc,(dims[0]/2,dims[1]/2,dims[2]/2),mat,(rotx,0,rot))
def cyl(name,loc,r,depth,mat,rot=(0,0,0)):
    return _obj(name,_template('cyl'),loc,(r,r,depth),mat,rot)
def blob(x,y,z,r,mat,name='Blob',flat=.72):
    return _obj(name,_template('ico'),(x,y,z),(r*random.uniform(.85,1.2),r*random.uniform(.85,1.15),r*flat*random.uniform(.85,1.1)),mat,(random.random(),random.random(),random.random()))
def shrub(x,y,z,r,mat): return blob(x,y,z,r,mat,'Shrub',flat=.62)
def text_obj(body,loc,size,mat,rot=(math.radians(90),0,0)):
    bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object; o.data.body=body; o.data.size=size
    o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.extrude=.05
    for p in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc']:
        if os.path.exists(p):
            try: o.data.font=bpy.data.fonts.load(p)
            except: pass
            break
    o.data.materials.append(mat); return o

# ---------- real CC0 trees: island crown grafted on straight trunk + tree_small ----------
def load_tree(folder,name,ratio,cut_z=None):
    with bpy.data.libraries.load(os.path.join(ASSETS,folder,f'{name}_1k.blend')) as (src,dst):
        dst.objects=[f'{name}_LOD1']
    o=bpy.data.objects[f'{name}_LOD1']; bpy.context.scene.collection.objects.link(o)
    if cut_z is not None:
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data)
        faces=[f for f in bm.faces if f.calc_center_median().z<cut_z]
        bmesh.ops.delete(bm,geom=faces,context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    mod=o.modifiers.new('dec','DECIMATE'); mod.ratio=ratio; mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=mod.name); o.select_set(False)
    o.hide_render=True; o.hide_viewport=True
    print('TREE',name,'polys',len(o.data.polygons))
    return o
island_crown=load_tree('island_tree_01','island_tree_01',.13,cut_z=1.65)  # crown only, trunk cut off
small_tree=load_tree('tree_small_02','tree_small_02',.13)
for img in bpy.data.images:
    if max(img.size)>512: img.scale(512,512)

def real_tree(x,y,s=1.0,variant=None):
    v=variant if variant is not None else random.randrange(3)
    if v==1:
        o=small_tree.copy(); o.hide_render=False; o.hide_viewport=False
        sc=1.75*s; o.scale=(sc,sc,sc*random.uniform(.95,1.08)); o.location=(x,y,0)
        o.rotation_euler=(0,0,random.uniform(0,6.28)); bpy.context.scene.collection.objects.link(o); return
    # grafted: straight trunk + branches + island crown
    _obj('Trunk',_template('cone'),(x,y,1.9*s),(.20*s,.20*s,3.8*s),trunkm)
    for i in range(5):
        a=i/5*math.tau+random.uniform(-.3,.3)
        cyl('Branch',(x+math.cos(a)*.8*s,y+math.sin(a)*.8*s,4.1*s),.05*s,2.0*s,trunkm,rot=(math.sin(a)*.75,-math.cos(a)*.75,0))
    o=island_crown.copy(); o.hide_render=False; o.hide_viewport=False
    sc=(1.45 if v==0 else 1.65)*s; o.scale=(sc,sc,sc*random.uniform(.92,1.05))
    o.location=(x,y,3.4*s-1.65*sc); o.rotation_euler=(0,0,random.uniform(0,6.28))
    bpy.context.scene.collection.objects.link(o)
def blob_tree(x,y,s=1.0,blossom=False):
    _obj('Trunk',_template('cone'),(x,y,1.7*s),(.20*s,.20*s,3.4*s),trunkm)
    mats=[pink,leaf3,leaf4] if blossom else [leaf,leaf2,leaf3,leaf4]
    for i in range(52):
        a=random.random()*math.tau; rr=math.sqrt(random.random())*2.65*s
        blob(x+math.cos(a)*rr,y+math.sin(a)*rr*.88,random.gauss(5.0,.95)*s,random.uniform(.27,.50)*s,random.choice(mats),'Crown',flat=.88)
    blob(x,y,5.3*s,1.22*s,random.choice(mats),'CrownCore',flat=.88)
    blob(x+1.1*s,y-.6*s,4.4*s,.8*s,random.choice(mats),'CrownCore2',flat=.9)
    blob(x-1.1*s,y+.6*s,4.6*s,.78*s,random.choice(mats),'CrownCore3',flat=.9)


def disc(name,cx,cy,z,rx,ry,mat):
    import math as _m
    verts=[(cx,cy,z)]+[(cx+rx*_m.cos(i/64*_m.tau),cy+ry*_m.sin(i/64*_m.tau),z) for i in range(64)]
    faces=[(0,1+i,1+(i+1)%64) for i in range(64)]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o

# ================= LAYOUT v31: roads re-traced from plan + video frames =================
# KEY CORRECTIONS vs v30 (user: two roads misjudged):
# 1) Centre is TWO parallel N-S roads, not one avenue: west service road by the
#    basketball courts (x=-19) + main avenue by teaching buildings (x=+8),
#    separated by a wide landscaped median (f1/015, verify/01). v30 merged them.
# 2) The white E-W band on the plan is a CANAL with 4 named bridges
#    (夏清/秋实/春华/冬温), not a cross road (verify/14,15,18 arched bridges,
#    f3 canal). v30 built asphalt CrossRoad + pond there. Canal turns south
#    along the east boundary inside 新民北路.
# 3) E-W cross road at y=64 north of gym/training-centre (f1/015 bottom,
#    crosswalks where both N-S roads meet it) was missing in v30.
box('Ground',(0,204,-.08),(372,548,.12),grass)  # v52 campus-only slab x-186..186 y-70..478
urban=M('UrbanGround',(.30,.30,.27),noise=.45,nscale=26); urban2=M('UrbanGround2',(.26,.27,.24),noise=.45,nscale=26)
for gi,(gx,gy,gw,gd) in enumerate([]):  # v52 removed urban ground
    box('UrbanGround',(gx,gy,-.03+gi*.006),(gw,gd,.1),random.choice([urban,urban2]))
# perimeter roads: south widest, west diagonal (文华路 slants), east narrow
pass # v52 removed perimeter road SouthRoad
pass # v52 removed perimeter road SouthMedian
pass # v52 removed perimeter road WestRoad
pass # v52 removed perimeter road EastRoad
pass # v52 removed perimeter road NorthRoad
pass # v52 removed south road dashes
# entrance parking plaza south of name wall (verify/01,02)
box('EntrancePlaza',(0,-30,.045),(92,56,.08),PBR('PlazaAsphalt','Asphalt014',.12,(.92,.90,.86,1)))
# --- two central N-S roads + median ---
box('WestServiceRoad',(-19,142,.02),(8,292,.08),asphalt)   # by courts, y -4..288
box('MainAvenue',(8,142,.02),(11,292,.08),asphalt)         # by teaching, y -4..288
median=M('MedianLawn',(.07,.13,.04),noise=.55,nscale=30)
box('Median',(-6,142,.05),(14,292,.09),median)             # wide tan lawn strip
box('AvenueWalkE',(15.2,142,.05),(3.4,292,.09),plaza)      # east sidewalk
box('CourtWalkW',(-25.5,142,.05),(4,292,.09),plaza)        # west sidewalk by courts
for i in range(38): box('AveDash',(8,14+i*7.5,.09),(.22,3.2,.03),line)
for i in range(36): box('WestDash',(-19,10+i*7.8,.09),(.2,3,.03),line)
# median planting pattern: shrub swirls + small pavilion at south end (f1/015)
for y in range(24,284,16):
    for dx in (-4.5,0,4.5):
        shrub(-6+dx,y+((dx*7)%5),.55,random.uniform(.5,.85),random.choice([leaf2,leaf3,leaf3,yellow2]))
box('MedianPavilion',(-6,52,1.5),(6,6,3),beige2)
box('MedianPavilionRoof',(-6,52,3.3),(7.4,7.4,.35),darkroof)
# --- E-W cross road north of gym/training centre, y=64 ---
box('SouthCrossRoad',(0,64,.025),(330,11,.08),asphalt)
for i in range(32): box('CrossDash',(-155+i*10,64,.09),(4,.22,.03),line)
def crosswalk(cx,cy,along_y=True):
    for i in range(6):
        if along_y: box('Crosswalk',(cx-4.2+i*1.7,cy,.095),(.95,8,.03),line)
        else: box('Crosswalk',(cx,cy-4.2+i*1.7,.095),(8,.95,.03),line)
crosswalk(8,56); crosswalk(8,72); crosswalk(-19,56); crosswalk(-19,72)
crosswalk(8,280)
# --- canal E-W at y=292 + south turn along east boundary ---
canal=M('CanalWater',(.05,.13,.12),.12)
box('Canal',( -4,292,.03),(344,15,.07),canal)
box('CanalEast',(170,128,.03),(11,330,.07),canal)          # turns south to 中山西路
for sx in (-1,1):
    box('CanalBank',( -4,292+sx*8.6,.10),(344,2.4,.18),stone)
box('CanalBankE',(163.6,128,.10),(2,330,.18),stone)
box('RiversideRoad',(0,304,.02),(330,6,.08),asphalt)       # path/road north bank
# 4 arched bridges 夏清/秋实/春华/冬温 (verify/14,15,18)
def bridge(cx,name):
    for i in range(9):
        t=(i-4)/4; y=292+t*10; z=.55+(1-t*t)*1.15
        box(name,(cx,y,z),(6.5,2.9,.45),stone,rotx=math.atan2(-2.3*t,10))
    for sx in (-1,1):
        for i in range(9):
            t=(i-4)/4; y=292+t*10; z=1.25+(1-t*t)*1.15
            box(name+'Rail',(cx+sx*3.1,y,z),(.28,2.9,.75),stone,rotx=math.atan2(-2.3*t,10))
bridge(-105,'BridgeXiaqing'); bridge(-19,'BridgeQiushi')
bridge(8,'BridgeChunhua'); bridge(118,'BridgeDongwen')
# roads north of canal: avenue continues to arc building / dorms
box('NorthAvenue',(8,330,.02),(11,52,.08),asphalt)
box('NorthWestRoad',(-19,330,.02),(8,52,.08),asphalt)
# inner perimeter roads
box('EastInnerRoad',(158,174,.02),(7,220,.08),asphalt)     # teaching east, to 教工食堂
box('WestInnerRoad',(-158,142,.02),(7,292,.08),asphalt)    # west of track
box('GarageRamp',(150,60,.04),(16,7,.08),darkgrey)         # 地下车库出入口 SE
pass # plaza open, no parking rows (f1/001-004)
# ground层次 on the two roads / median edges
for i in range(160):
    x=random.choice([random.uniform(-165,-28),random.uniform(20,155)]); y=random.uniform(-6,455)
    if 282<y<302: continue
    box('LawnPatch',(x,y,.06+random.random()*.03),(random.uniform(5,14),random.uniform(4,10),.04),random.choice([grass,grass2]))
for i in range(40):
    x=random.choice([random.uniform(4,12),random.uniform(-22,-16)]); y=random.uniform(-40,280)
    cyl('Manhole',(x,y,.085),.55,.03,darkgrey)
for y in range(16,284,14):
    box('Drain',(13.2,y,.09),(.7,1.6,.03),darkgrey)
    box('Drain',(-23.2,y+5,.09),(.7,1.6,.03),darkgrey)
for i in range(200):
    x=random.choice([random.uniform(-13,1),random.uniform(13,17)]); y=random.uniform(4,280)
    cyl('LeafLitter',(x,y,.10+random.random()*.03),random.uniform(.7,1.6),.025,random.choice([leaf,leaf2,yellow]))

# ---------- entrance: flowerbed oval, name wall, gates ----------
cyl('BedCurb',(0,-20,.35),1,.7,stone).scale=(8.2,4.9,.55)
disc('BedMaroonBase',0,-20,.62,7.9,4.6,maroon)
disc('BedYellowBase',0,-20,1.02,6.2,3.5,yellow)
for zz,rr_ in ((.45,1.0),(.80,.98),(1.15,.95),(1.42,.90)):
    for i in range(700):
        a=i/700*math.tau; shrub(math.cos(a)*7.4*rr_+random.uniform(-.2,.2),-20+math.sin(a)*4.2*rr_+random.uniform(-.2,.2),zz,random.uniform(.34,.46),maroon)
for i in range(220):
    a=random.random()*math.tau; rr=math.sqrt(random.random())
    shrub(math.cos(a)*(5.6+rr*1.3),-20+math.sin(a)*(3.1+rr*.8),1.14,random.uniform(.18,.30),random.choice([yellow,yellow2]))
disc('BedGreen',0,-20,1.24,5.8,3.2,M('BedGreenM',(.12,.28,.04),noise=.3,nscale=22))
for i in range(650):
    a=random.random()*math.tau; rr=math.sqrt(random.random())
    shrub(math.cos(a)*rr*4.9,-20+math.sin(a)*rr*2.7,1.30,random.uniform(.14,.24),random.choice([leaf2,leaf3,leaf4]))
for x in (-12.5,12.5):
    cyl('EndPlanter',(x,-20,.3),2.2,.6,stone)
    for i in range(70): shrub(x+random.uniform(-1.5,1.5),-20+random.uniform(-1.5,1.5),.8,random.uniform(.45,.75),leaf2)
box('NameWall',(0,-4,1.05),(30,.9,2.1),stone)
for i in range(15): box('WallJoint',(-14+i*2,-4.5,.95),(.06,.06,1.9),grey)
box('WallCap',(0,-4,2.2),(30.5,1.1,.22),plaza)
text_obj('浙 江 桐 乡 技 师 学 院',(0,-4.62,1.15),2.2,blue)
pass # v45 banner removed
pass
for sx in (-1,1):
    box('GatePost',(sx*28,-4,1.7),(1.1,1.1,3.4),white)
    box('Fence',(sx*40,-4,1.05),(22,.15,1.7),grey)
    for i in range(20): box('FenceBar',(sx*(30+i),-4,1.05),(.08,.08,1.8),darkroof)
box('GuardHouse',(33,-1,1.7),(6,5,3.4),white); box('GuardRoof',(33,-1,3.6),(7,6,.35),darkroof)
box('GuardGlass',(33,-3.6,1.9),(4.8,.12,1.7),glass)
pass # v45 barrier removed
for i in range(0): box('BarrierStripe',(-19+i*2.2,-34.12,1.15),(1.1,.05,.22),white)
# v35 foreground: parking bays both sides of flowerbed + dense bike rows (verify01/02)
for sx in (-1,1):
    for i in range(7):
        y=-48+i*6.4
        box('ParkLine',(sx*30,y,.12),(15,.10,.03),grey)
    box('ParkLineV',(sx*22.5,-29,.12),(.10,40,.03),grey); box('ParkLineV',(sx*37.5,-29,.12),(.10,40,.03),grey)
    for row in (42.5,44.8):
        for i in range(80):
            y=-50+i*1.15; x=sx*row+random.uniform(-.5,.5)
            box('Bike',(x,y,.34),(.24,1.35,.68),random.choice([darkgrey,darkgrey,M('BikeBlack',(.05,.05,.06)),M('BikeBlue',(.06,.10,.20))]))
    for i in ():  # parked cars removed v45, sparse like verify01
        cy=-44+i*6.4; cm=random.choice([darkgrey,darkgrey,M('CarDark',(.08,.09,.11))])
        box('CarBody',(sx*29,cy,.55),(4.4,1.85,.7),cm); box('CarCabin',(sx*28.8,cy,1.05),(2.2,1.6,.55),glass); box('CarRoof',(sx*28.8,cy,1.36),(2.0,1.5,.08),cm)
        for wx in (-1.5,1.5):
            for wy in (-.85,.85): cyl('CarWheel',(sx*29+wx,cy+wy,.32),.32,.18,darkgrey)
    for i in range(0):  # yellow-black lane divider removed v45 blocks, south lane only
        box('LaneBlock',(sx*17,-54+i*2.6,.22),(1.4,.45,.42),yellow if i%2 else darkgrey)
    for i in range(46):
        y=-48+i*2.0; blob_tree(sx*52,y,random.uniform(1.2,1.55))
# billboard west of avenue + blue tents east (photos 01/02)
box('Billboard',(-6,40,4.6),(11,.4,5.2),darkgrey); box('BillFace',(-6,39.75,4.6),(10,.08,4.5),glass2)
cyl('BillPost',(-10,40,1.1),.25,2.2,grey); cyl('BillPost',(-2,40,1.1),.25,2.2,grey)
for i in range(9):
    y=26+i*8
    box('TentTop',(17,y,2.8),(4,5.4,.22),M('TentBlue',(.05,.15,.38)),rotx=math.radians(8))
    for px in (-2.2,2.2):
        for py in (-2.8,2.8): cyl('TentPost',(17+px,y+py,1.35),.07,2.7,grey)

# ---------- teaching bar: white/beige, green roof, balcony south face, stair tower+pergola ----------
def bar(cx,cy,w,d=15,floors=5,mat=white,detail=True,tower=None):
    h=floors*3.3
    box('Bar',(cx,cy,h/2),(w,d,h),mat)
    box('Parapet',(cx,cy,h+.3),(w+.6,d+.6,.6),mat)
    box('GreenRoof',(cx,cy,h+.68),(w-.4,d-.4,.16),greenroof)
    box('RoofDeck',(cx,cy,h+.80),(w-1.2,d-1.2,.10),roofdeck)
    for i in range(max(2,int(w//18))): box('RoofBox',(cx-w/3+i*w/3.2,cy+random.uniform(-d/5,d/5),h+1.05),(3,2.2,.7),plaza)
    if not detail: return h
    fh=h/floors; bays=max(4,int(w//3.6))
    for f in range(floors):
        z=f*fh
        box('FloorBand',(cx,cy-d/2-.5,z+fh-.16),(w,.8,.32),white)
        box('BalconyShadow',(cx,cy-d/2-.18,z+fh*.42),(w-1,.1,fh*.72),M('Recess',(.30,.32,.33)) if f==0 else grey)
        box('BalconySlab',(cx,cy-d/2-.95,z+.26),(w-1,1.9,.22),beige2)
        box('RailTop',(cx,cy-d/2-1.85,z+1.25),(w-1,.09,.09),grey)
        for i in range(bays+1):
            x=cx-w/2+1+i*(w-2)/bays; box('Pier',(x,cy-d/2-.32,z+fh/2),(.5,.65,fh),mat)
        for i in range(bays):
            x=cx-w/2+1+(i+.5)*(w-2)/bays
            box('Window',(x,cy-d/2-.07,z+fh*.62),(2.2,.13,1.6),glass)
            box('WinMullV',(x,cy-d/2-.15,z+fh*.62),(.08,.05,1.6),white)
            box('AC',(x+.8,cy-d/2-.45,z+fh*.24),(.85,.42,.55),white)
            box('WindowN',(x,cy+d/2+.07,z+fh*.62),(2.1,.13,1.5),glass2)
    if tower:  # open stair tower at one end with pergola canopy (photos 02/04)
        tx=cx+tower*(w/2-2.4)
        box('StairTower',(tx,cy-d/2-1.4,(h+1.5)/2),(3.6,2.8,h+1.5),beige2)
        for f in range(floors):
            box('StairWin',(tx,cy-d/2-2.85,f*fh+fh*.6),(1.6,.13,1.5),glass)
            box('StairBand',(tx,cy-d/2-2.82,f*fh+.2),(3.6,.09,.28),white)
        for px in (-2.8,2.8):
            for py in (-2.6,1.4): cyl('PergolaPost',(tx+px,cy-d/2-1.4+py,h+3.4),.15,3.6,grey)
        box('PergolaSlab',(tx,cy-d/2-2.0,h+5.35),(7,6,.3),grey)
        for i in range(7): box('PergolaBeam',(tx-3+i,cy-d/2-2.0,h+5.05),(.18,5.8,.3),darkroof)
    return h
def connector(cx,cy,d,floors=5,mat=white):
    h=floors*3.3; box('Connector',(cx,cy,h/2),(11,d,h),mat)
    box('GreenRoof',(cx,cy,h+.86),(10.6,d-.4,.16),greenroof)
    box('RoofDeck',(cx,cy,h+.98),(9.6,d-1.2,.10),roofdeck)
    for f in range(floors):
        for i in range(max(2,int(d//7))):
            box('ConnWin',(cx-5.6,cy-d/2+4+i*7,f*3.3+2.0),(.13,2.4,1.6),glass)

# EAST teaching clusters per plan: pairs of E-W bars + connectors (1-10)
# 现代服务学院 1/2 (SE cluster)
bar(110,88,74,floors=5,tower=-1); bar(110,118,74,floors=5)
connector(72,103,34); connector(144,103,34)
# 时尚设计 7/8 (west) + 数字经济 3/4 (east)
bar(46,160,56,floors=5,tower=-1); bar(46,190,56,floors=5); connector(21,175,34)
bar(114,160,76,floors=5); bar(114,190,76,floors=5,tower=1); connector(150,175,34)
# 公共基础 9/10 (west) + 智能制造 5/6 (east)
bar(46,232,56,floors=5,tower=-1); bar(46,262,56,floors=5); connector(21,247,34)
bar(114,232,76,floors=5); bar(114,262,76,floors=5,tower=1); connector(150,247,34)
# 综合楼: courtyard block west of 1/2, beige, SW pergola tower (photo 04)
bar(42,86,50,d=14,floors=5,mat=beige,tower=-1); bar(42,120,50,d=14,floors=5,mat=beige)
box('ZongheW',(19,103,8.25),(13,26,16.5),beige); box('ZongheWRoof',(19,103,17.5),(12.6,25.6,.16),greenroof)
box('ZongheE',(69,103,8.25),(13,26,16.5),beige); box('ZongheERoof',(69,103,17.5),(12.6,25.6,.16),greenroof)
for f in range(5):
    for i in range(4): box('ZongheWin',(12.4,94+i*6,f*3.3+2.0),(.13,2.6,1.6),glass)
text_obj('综\n合\n楼',(15.5,78.2,10),2.6,gold)

# ---------- SE 实训中心大楼 + 报告厅 (white courtyard, dark glass, photo 01/16/17) ----------
bar(100,14,92,d=17,floors=6,mat=white,detail=False)
bar(100,48,92,d=17,floors=6,mat=white,detail=False)
box('TCRoofGrey',(100,14,20.75),(92,17,.18),M('TCRoofM',(.22,.25,.27))); box('TCRoofGrey2',(100,48,20.75),(92,17,.18),M('TCRoofM2',(.22,.25,.27)))
box('TrainCenterW',(58,31,9.9),(13,24,19.8),white); box('TCWRoof',(58,31,20.5),(12.6,23.6,.16),darkroof)
box('ReportHall',(152,31,8),(20,50,16),darkgrey); box('ReportRoof',(152,31,16.4),(20.6,50.6,.7),darkroof)
for f in range(6):
    for i in range(10):
        box('TCGlass',(64+i*8.4,5.35,f*3.3+2.1),(5.2,.16,1.5),glass)
        box('TCPier',(60.2+i*8.4,5.3,f*3.3+1.65),(.9,.22,3.3),white)
for i in range(22): box('TCFin',(56+i*4.1,5.05,10),(.55,.7,19.5),white)
box('TCCanopy',(100,2.5,4.2),(20,6,.35),darkroof)
for i in range(4): box('TCStep',(100,-1-i*1.1,.22),(16-i*1.2,1.2,.44),plaza)
text_obj('实\n训\n中\n心\n大\n楼',(58,4.9,12),2.2,gold)

# ---------- SW 体育馆 (pinkish wall, dark sloped roof, south entrance, photo 10) ----------
box('Gym',(-98,30,6.5),(74,46,13),pinkwall)
box('GymRoof',(-98,30,14.2),(75,47,.7),M('GymRoofM',(.07,.13,.23)),rotx=math.radians(4))
box('GymRoofTop',(-98,38,15.9),(75,23,.6),M('GymRoofTopM',(.10,.18,.30)),rotx=math.radians(-4))
for i in range(6):
    box('GymWin',(-128+i*12,6.85,5.2),(8,.16,6.4),glass2)
    box('GymPier',(-134+i*12,6.7,6.5),(1.6,.5,13),white)
    box('GymLouver',(-128+i*12,6.85,11.4),(8,.14,2.2),grey)
box('GymCanopy',(-104,3.2,5.6),(30,7,.3),glass2)
for i in range(5): box('GymStep',(-104,-1.5-i*1.2,.25),(24-i,1.3,.5),plaza)
text_obj('体 育 馆',(-116,6.7,9.6),3.0,gold)

# ---------- WEST sports: N-S oval track, field, stands, basketball courts ----------
def stadium(name,cx,cy,z,half_w,half_straight,mat):
    pts=[]
    for i in range(25):
        a=math.pi*i/24; pts.append((cx+half_w*math.cos(a),cy+half_straight+half_w*math.sin(a),z))
    for i in range(25):
        a=math.pi+math.pi*i/24; pts.append((cx+half_w*math.cos(a),cy-half_straight+half_w*math.sin(a),z))
    verts=[(cx,cy,z)]+pts; faces=[(0,1+i,1+(i+1)%len(pts)) for i in range(len(pts))]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o
# video: track = two straights + semicircular ends, dry yellow-green infield
stadium('TrackOuter',-98,172,.10,44,42,track)
for i,off in enumerate((2.2,4.4,6.6)):
    stadium('LaneLine',-98,172,.14+i*.02,44-off,42,line)
    stadium('LaneCover',-98,172,.15+i*.02,44-off-.28,42,track)
stadium('FieldTop',-98,172,.22,35,42,M('FieldGrass3',(.29,.33,.085),noise=.6,nscale=.07))
box('FieldLine',(-98,172,.26),(.3,120,.03),line)
disc('CenterCircle',-98,172,.25,9,9,line); disc('CenterCover',-98,172,.27,8.6,8.6,M('FieldGrass2',(.30,.33,.08),noise=.5,nscale=2))
# colourful stands NW of field (photos 01/20/21)
for i,col in enumerate([yellow,blue,red,leaf3,blue,yellow]):
    for r in range(6): box('StandSeat',(-146-r*2.0,194+i*7.6,.8+r*.75),(2.0,7.4,.9+r*.65),col)
box('StandRoof',(-152,214,6.4),(8,48,.35),grey,rotx=0)
for i in range(6): cyl('StandPost',(-154,196+i*8,3),.16,6,grey)
# basketball courts east of track (2 cols) + south row (plan + sheet)
def basketball(cx,cy,rot=0):
    box('Court',(cx,cy,.09),(17,27,.12),court,rot=rot)
    box('CourtKey',(cx,cy-9,.13),(6,8,.05),track,rot=rot); box('CourtKey2',(cx,cy+9,.13),(6,8,.05),track,rot=rot)
    box('CourtLine',(cx,cy,.14),(16,.16,.03),line,rot=rot)
    cyl('CourtCircle',(cx,cy,.13),2.6,.03,line); cyl('CourtCircleIn',(cx,cy,.15),2.3,.03,court)
    for sy in (-1,1):
        cyl('HoopPost',(cx,cy+sy*12.6,1.9),.09,3.8,grey)
        box('Backboard',(cx,cy+sy*11.9,3.6),(1.9,.1,1.2),white)
for i in range(6): basketball(-38,96+i*30)
for i in range(4): basketball(-128+i*21,62)
box('CourtStrip',(-38,172,.05),(22,196,.06),grass2)

# ---------- NORTH: 实训大楼 arc + pond/bridge, dorms 1#-8#, 食堂, 超市 ----------
for i in range(9):
    x=-76+i*19; y=338-abs(x)*.20; ang=math.atan2(-.20 if x>0 else .20,1)
    bar(x,y,18.4,d=17,floors=5,mat=white,detail=(i in (3,4,5)))
# canal + arched bridges built in roads section (was pond+flat bridge in v30)
text_obj('实 训 大 楼',(0,328.5,13.5),3.0,gold)
# dorms (tan bars, green roofs in video)
dorms=[(136,346,62),(136,378,54),(136,408,50),(104,438,62),(34,438,56),(-24,410,46),(58,410,52),(20,380,104)]
for (x,y,w) in dorms: bar(x,y,w,d=15,floors=6,mat=beige2,detail=False)
for (x,y,w) in dorms:
    for f in range(6):
        for i in range(int(w//4.4)): box('DormWin',(x-w/2+3+i*4.4,y-7.6,f*3.3+2.0),(2.2,.13,1.5),glass2)
# 食堂 NW + NW 实训大楼 + 超市 diamond
bar(-98,412,58,d=34,floors=3,mat=white,detail=False)
for i in range(9): box('CanteenWin',(-120+i*5.5,394.8,4.5),(3.6,.16,4.5),glass)
bar(-150,412,34,d=20,floors=5,mat=white,detail=False)
box('Supermarket',(18,412,4),(24,24,8),beige,rot=math.radians(45))
box('SuperRoof',(18,412,8.4),(25,25,.6),greenroof,rot=math.radians(45))
# north inner roads
box('NorthInnerRoad',(-35,360,.02),(250,9,.08),asphalt)   # south of 5#/dorms, north of arc
box('DormRoad',(90,400,.02),(9,110,.08),asphalt)
for i in range(7):  # curved loop around east dorms 1#-4# (plan)
    a=math.radians(-70+i*22); x=118+math.cos(a)*52; y=392+math.sin(a)*58
    box('DormLoop',(x,y,.02),(26,8,.08),asphalt,rot=a+math.pi/2)

for (x,y,w,d) in [(90,175,150,215),(100,31,120,62),(-98,30,86,58),(44,103,72,52)]:
    box('Apron',(x,y,.035),(w,d,.05),plaza)
# ---------- trees ----------
for y in range(14,284,9):
    if abs(y-64)<10: continue
    real_tree(-11,y+random.uniform(-1,1),random.uniform(1.12,1.32))   # median west row
    real_tree(-1,y+4.5+random.uniform(-1,1),random.uniform(1.12,1.32))  # median east row
    blob_tree(17.5,y+2,random.uniform(1.0,1.25))                    # avenue east side
    blob_tree(-26,y+6,random.uniform(1.0,1.25))                     # courts road west side
for x in range(-160,165,10):
    if abs(x)>40: real_tree(x+random.uniform(-1,1),-50,random.uniform(1.0,1.3))
for sx in (-1,1):
    for y in range(-44,4,12): real_tree(sx*48,y,random.uniform(.95,1.25))
real_tree(24,24,1.15,variant=0); blob_tree(28,36,1.2,blossom=True)
for i in range(430):  # campus scatter trees
    x=random.choice([random.uniform(-168,-20),random.uniform(20,168)]); y=random.uniform(6,455)
    if -150<x<-46 and 80<y<264: continue          # track
    if 14<x<160 and 70<y<282: continue           # teaching east (sparse inside)
    if -28<x<20: continue
    if 280<y<306: continue
    if x>160: continue
    blob_tree(x,y,random.uniform(1.05,1.65))
for i in range(170):  # teaching courtyards / lawns sparse
    x=random.uniform(18,158); y=random.uniform(66,282)
    if random.random()<.55: blob_tree(x,y,random.uniform(.8,1.2))
for y in range(16,284,6):
    if abs(y-64)<8: continue
    shrub(-13.5,y,.7,random.uniform(.55,.9),leaf2); shrub(14.8,y+3,.7,random.uniform(.55,.9),leaf3)
for i in range(500):
    x=random.choice([random.uniform(-168,-16),random.uniform(16,168)]); y=random.uniform(0,455)
    if -152<x<-44 and 78<y<266: continue
    if -52<x<-24 and 78<y<266: continue
    if y<2 and abs(x)<52: continue
    blob(x,y,.3,random.uniform(.25,.55),random.choice([leaf2,leaf3,leaf4]),'Tuft',flat=.55)
# willows by pond
for x in range(-150,155,18):
    if min(abs(x-b) for b in (-105,-19,8,118))<9: continue
    for by in (282.5,301.5):
        _obj('Trunk',_template('cone'),(x,by,2.2),(.3,.3,4.4),trunkm)
        for i in range(14): blob(x+random.uniform(-2.6,2.6),by+random.uniform(-2,2),random.uniform(3.4,6.4),random.uniform(.7,1.2),leaf3,'Willow',flat=1.25)
# lamps along avenue
for y in range(20,284,24):
    cyl('LampPost',(14.5,y,3.4),.1,6.8,grey)
    box('LampArm',(13.5,y,6.85),(2,.13,.13),grey); box('LampHead',(12.6,y,6.75),(.8,.4,.2),white)
    cyl('LampPost',(-24,y+12,3.4),.1,6.8,grey)
    box('LampArm',(-23,y+12,6.85),(2,.13,.13),grey); box('LampHead',(-22.1,y+12,6.75),(.8,.4,.2),white)
# distant city (low, far north/west/east) + houses
city1=M('City1',(.19,.23,.29),noise=.3,nscale=18); city2=M('City2',(.23,.27,.33),noise=.3,nscale=18); city3=M('City3',(.28,.25,.21),noise=.3,nscale=18)
for i in range(0):  # v52 removed distant city
    side=random.random()
    if side<.5: x=random.uniform(-560,560); y=random.uniform(760,980)
    elif side<.78: x=random.choice([random.uniform(-620,-360),random.uniform(360,620)]); y=random.uniform(-40,480)
    else: x=random.uniform(-420,420); y=random.uniform(-420,-300)
    h=random.uniform(8,19)
    box('CityTower',(x,y,h/2),(random.uniform(14,30),random.uniform(14,26),h),random.choice([city1,city2,city3]))
roofred=M('RoofRed',(.20,.10,.08),noise=.35,nscale=6)
for i in range(0):  # v52 removed surrounding houses
    x=random.choice([random.uniform(-520,-245),random.uniform(245,520),random.uniform(-520,520)]); y=random.uniform(-60,500) if abs(x)>245 else random.uniform(560,820); h=random.uniform(5,12)
    box('Houses',(x,y,h/2),(random.uniform(11,20),random.uniform(9,16),h),random.choice([city3,beige,beige2]))
    box('HouseRoof',(x,y,h+.9),(random.uniform(11,20),random.uniform(9,16),1.5),random.choice([roofred,roofred,darkroof,city3]))

# v38 distant highrise skyline (ref1 horizon NW/NE towers)
for i in range(0):  # v52 removed skyline
    x=random.choice([random.uniform(-580,-340),random.uniform(-580,-340),random.uniform(-180,60),random.uniform(300,560)])
    y=random.uniform(1150,1500); h=random.uniform(28,46) if x<-300 else random.uniform(18,34)
    box('SkylineTower',(x,y,h/2),(random.uniform(16,34),random.uniform(16,30),h),random.choice([city1,city2]))

# ---------- v41 foreground/detail vs verify01 ----------
# yellow hatched no-park grids flanking flowerbed (verify01 foreground)
hatch=M('HatchYellow',(.30,.27,.06))
for sx in (-1,1):
    for i in range(6):
        box('Hatch',(sx*24,-12-i*2.2,.13),(13,.15,.03),hatch)
        box('HatchV',(sx*(18.5+i*2.2),-17.5,.13),(.15,11,.03),hatch)
    # denser bike/scooter rows at plaza far edges (verify01 sides)
    for row in (43.5,45.5,47.5):
        for i in range(70):
            y=-52+i*1.25
            box('BikeDense',(sx*row+random.uniform(-.4,.4),y,.30),(.22,1.25,.58),random.choice([darkgrey,M('BikeBlack2',(.05,.05,.06)),M('BikeRed',(.22,.05,.05))]))
    # blue canopy tents by gate (verify01 right/left of wall)
    box('GateTent',(sx*34,-8,2.6),(5,7,.25),M('GateTentBlue',(.05,.10,.26)),rotx=math.radians(6))
# training centre west glass face + sloped entrance apron (verify01 right foreground)
for f in range(6):
    for i in range(3):
        box('TCWestGlass',(51.2,18+i*9,f*3.3+2.1),(.16,6.5,1.6),glass)
box('TCSlope',(72,-6,.5),(34,12,1.0),plaza,rotx=math.radians(-5))
for i in range(6): box('TCSlopeStep',(58+i*4.5,-11,.35),(3.6,2.2,.7),stone)
for f in range(6):
    box('TCSouthBand',(100,4.92,f*3.3+2.15),(88,.14,1.7),glass)
    box('TCSouthSlab',(100,4.88,f*3.3+.35),(88,.2,.3),white)
box('TCWestSlant',(52,8,10),(1.2,14,20),white,rot=math.radians(18))
# gym roof ridge highlight
box('GymRidge',(-98,38,16.6),(76,1.2,.5),M('GymRidgeM',(.16,.22,.30)))
# cherry/blossom + broadleaf foreground clusters framing entrance (verify01)
blob_tree(30,10,1.4); blob_tree(-34,8,1.6); blob_tree(44,-18,1.7); blob_tree(-46,-16,1.7)
# ---------- v43 vs verify01: foreground framing trees, people, plaza wear ----------
for sx in (-1,1):
    for i in range(26):
        pass # v52 removed off-campus foreground trees
    for i in range(14):
        blob_tree(sx*random.uniform(52,86),random.uniform(-30,2),random.uniform(1.1,1.6))
# avenue canopy fill (verify01 continuous green corridor, not sparse lollipops)
for y in range(18,284,14):
    if abs(y-64)<9: continue
    blob_tree(-6+random.uniform(-3,3),y+random.uniform(-2,2),random.uniform(.68,.85))
# tiny people near gate / TC apron / avenue (verify01 figures)
peoplem=[M('PeopleDark',(.10,.10,.12)),M('PeopleWhite',(.55,.55,.52)),M('PeopleBlue',(.16,.22,.38)),M('PeopleRed',(.40,.14,.14))]
for i in range(60):
    zone=random.random()
    if zone<.4: x,y=random.uniform(-34,34),random.uniform(-16,10)
    elif zone<.7: x,y=random.uniform(52,96),random.uniform(-14,6)
    else: x,y=random.choice([random.uniform(-20,-14),random.uniform(13,18)]),random.uniform(10,150)
    cyl('Person',(x,y,.8),.16,1.6,random.choice(peoplem))
    blob(x,y,1.72,.17,peoplem[0],'Head',flat=.9)
# plaza wear patches + faint parking bay lines toned down
wear=M('PlazaWear',(.30,.31,.32),noise=.4,nscale=20)
for i in range(0):
    box('PlazaPatch',(random.uniform(-52,52),random.uniform(-56,-6),.115),(random.uniform(3,9),random.uniform(2,6),.02),wear)
pass # v52 removed far ground

# ---------- v47: haze, camera, plaza tone, smaller avenue crowns ----------
# plaza expansion joints (subtle grid, verify01 concrete slabs)
joint=M('PlazaJoint',(.40,.41,.42))
for gx in range(-48,49,12): box('PlazaJoint',(gx,-32,.125),(.05,52,.015),joint)
for gy in range(-56,-7,12): box('PlazaJointH',(0,gy,.125),(104,.05,.015),joint)
# foreground corner canopy cropping frame like verify01 bottom corners
for sx in (-1,1):
    for i in range(10):
        pass # v52 removed off-campus foreground trees
# specific distant tower clusters on horizon (verify01: tall pair far west, centre pair, east skyline)
tower_m=M('TowerHaze',(.13,.19,.28),noise=.25,nscale=22)
for tx,ty,th,tw in []:  # v52 removed horizon towers
    box('HorizonTower',(tx,ty,th/2),(tw,tw*.85,th),tower_m)
    box('HorizonTowerTop',(tx,ty,th+1.5),(tw*.7,tw*.6,3),city2)
# roof clutter / parapet shadow on teaching bars area + TC roof units (aerial realism)
for i in range(36):
    x=random.uniform(24,152); y=random.choice([88,118,160,190,232,262])+random.uniform(-5,5)
    box('RoofUnit',(x,y,18.6),(random.uniform(1.5,3.5),random.uniform(1.2,2.4),random.uniform(.5,1.0)),grey)
for i in range(26):
    box('TCRoofUnit',(random.uniform(58,142),random.choice([14,48])+random.uniform(-5,5),21.4),(random.uniform(2,4),random.uniform(1.5,3),.8),grey)
# track infield wear + court surround trees already; worn patches
wear2=M('FieldWear',(.34,.32,.10),noise=.5,nscale=4)
for i in range(0):
    disc('FieldWear',-98+random.uniform(-24,24),172+random.uniform(-52,52),.245,random.uniform(2,6),random.uniform(1.5,4),wear2)

# v46: yellow-black curb lines flanking central plaza lane (verify01 foreground)
curb_y=M('CurbYellow',(.45,.36,.05)); curb_b=M('CurbBlack',(.08,.08,.09))
for sx in (-1,1):
    for i in range(14):
        box('LaneCurb',(sx*16.5,-54+i*2.1,.14),(.42,2.0,.18),curb_y if i%2 else curb_b)
    for i in range(0):
        box('GateStripe',(sx*(20+i*3.2),-9.5,.13),(1.6,4.5,.03),line)

# ---------- v48: foreground framing, dense bikes, plaza life ----------
for sx in (-1,1):
    for i in range(16):
        pass # v52 removed off-campus foreground trees
    for row in (39.5,41.2,46.5):
        for i in range(70):
            y=-56+i*1.05; x=sx*row+random.uniform(-.45,.45)
            box('BikeV48',(x,y,.26),(.20,1.15,.52),random.choice([darkgrey,darkgrey,M('BikeBlk48',(.04,.04,.05))]))
    # low hedge strips along plaza edges
    for i in range(24):
        shrub(sx*48.5,-54+i*2.2,.55,random.uniform(.55,.8),random.choice([leaf2,leaf3]))
# people clusters on plaza
for i in range(12):
    x,y=random.uniform(-30,30),random.uniform(-52,-10)
    cyl('Person48',(x,y,.8),.16,1.6,random.choice(peoplem)); blob(x,y,1.72,.17,peoplem[0],'Head48',flat=.9)

# ---------- v49: foreground compression aids, plaza texture, skyline variation ----------
# big foreground corner canopies cropping frame (verify01 bottom corners)
for sx in (-1,1):
    for i in range(12):
        pass # v52 removed off-campus foreground trees
    # plaza edge tree line denser toward camera
    for i in range(10):
        blob_tree(sx*random.uniform(50,58),-84+i*7.5,random.uniform(1.25,1.55))
# plaza asphalt tonal patches + tyre tracks (break flat pale slab)
patchm=[M('PatchA',(.34,.35,.36)),M('PatchB',(.38,.38,.37)),M('PatchC',(.31,.32,.33))]
for i in range(0):
    box('PlazaPatch49',(random.uniform(-50,50),random.uniform(-58,-8),.145),(random.uniform(3,11),random.uniform(2,7),.018),random.choice(patchm))
for sx in (-1,1):
    for i in range(26):
        box('TyreTrack',(sx*random.uniform(8,20),-56+i*2.0,.122),(.55,1.7,.015),patchm[2])
# skyline: taller NW pair + varied heights (verify01 left towers)
# flowerbed rim highlight + two round shrubs flanking wall (verify02)
for sx in (-1,1):
    for i in range(46):
        shrub(sx*17+random.uniform(-1.3,1.3),-13.5+random.uniform(-1.3,1.3),1.05,random.uniform(.55,.85),leaf3)


# ---------- v51: spring leaf/sky, calmer plaza, TC foreground detail ----------
# dark sloped ramp + lawn terraces in front of TC (verify01 right foreground)
box('TCRamp50',(86,-8,.45),(30,9,.9),darkgrey,rotx=math.radians(-4))
for i in range(5): box('TCTerrace50',(64+i*11,-14,.3),(9,4,.6),grass2)
for i in range(28): shrub(random.uniform(52,118),random.uniform(-16,-10),.7,random.uniform(.4,.8),random.choice([leaf3,leaf4,yellow2]))
# blossom tree near crossroads (verify01 pink tree)
blob_tree(30,52,1.15,blossom=True)
# worn light patches on central avenue (break flat black road)
roadpatch=M('RoadPatch50',(.30,.31,.32))
for i in range(20): box('AvePatch50',(random.choice([-19,8])+random.uniform(-3,3),random.uniform(0,300),.105),(random.uniform(2,5),random.uniform(3,8),.015),roadpatch)

# ---------- v51: lower wider camera aids, west dense city, foreground crop ----------
citym=[M('CityRoofA51',(.30,.22,.18),noise=.3,nscale=10),M('CityRoofB51',(.36,.34,.32),noise=.3,nscale=10),M('CityWall51',(.48,.44,.40),noise=.3,nscale=12)]
for i in range(0):  # v52 removed west city
    x=random.uniform(-760,-230); y=random.uniform(340,820); h=random.uniform(6,15)
    box('WestCity51',(x,y,h/2),(random.uniform(14,34),random.uniform(12,28),h),random.choice(citym))
    box('WestRoof51',(x,y,h+.6),(random.uniform(12,30),random.uniform(10,24),1.2),random.choice(citym[:2]))
for i in range(0):  # v52 removed east city
    x=random.uniform(240,760); y=random.uniform(420,860); h=random.uniform(7,17)
    box('EastCity51',(x,y,h/2),(random.uniform(14,32),random.uniform(12,26),h),random.choice(citym))
for sx in (-1,1):
    for i in range(14):
        pass # v52 removed off-campus foreground trees
# plaza yellow grid emphasis sides (verify01)
gridy=M('GridYellow52',(.28,.24,.05))
for sx in (-1,1):
    for i in range(4): box('Grid52',(sx*24,-26+i*3.4,.135),(13,.12,.02),gridy)
    for i in range(4): box('Grid52v',(sx*(18.5+i*3.6),-21,.135),(.12,11,.02),gridy)


# ---------- v52: west old-town roofs, parked cars, billboard colour, gate cones ----------
oldroof=[M('OldRoofA52',(.16,.09,.07),noise=.35,nscale=8),M('OldRoofB52',(.22,.13,.09),noise=.35,nscale=8),M('OldWall52',(.42,.38,.33),noise=.3,nscale=12)]
for i in range(0):  # v52 removed old town
    x=random.uniform(-430,-205); y=random.uniform(180,560); h=random.uniform(5,11)
    box('OldTown52',(x,y,h/2),(random.uniform(11,22),random.uniform(9,17),h),oldroof[2])
    box('OldRoof52',(x,y,h+.8),(random.uniform(11,22),random.uniform(9,17),1.6),random.choice(oldroof[:2]))
carm=[M('CarWhite52',(.50,.51,.52),.35),M('CarBlack52',(.05,.05,.07),.35),M('CarSilver52',(.40,.42,.45),.35)]
pass # v53 toy cars removed
for i,col in enumerate([]):
    box('BillPanel52',(-9.6+i*2.4,39.68,4.6),(2.3,.06,4.3),M(f'BillCol52_{i}',col))
conem=M('Cone52',(.55,.54,.50))
pass # v53 cones removed


# ---------- v53: TC angled SW wing/stair ramp (verify01 right foreground), campus edge hedge ----------
box('TCAngledWing53',(50,8,9.5),(16,26,19),white,rot=math.radians(-18))
box('TCAngledRoof53',(50,8,19.4),(16.6,26.6,.7),darkroof,rot=math.radians(-18))
for f in range(5):
    for i in range(4):
        box('TCAngledGlass53',(43.5+i*1.2,-3.5+i*3.4,f*3.6+2.2),(.18,2.2,2.4),glass,rot=math.radians(-18))
for i in range(9):
    box('TCRamp53',(44-i*1.7,-6-i*1.15,.35+i*.42),(7,1.5,.35),plaza,rot=math.radians(24))

for f in range(5):
    for i in range(5):
        box('TCWingWin53',(43.2+i*3.1,-4.6,f*3.6+2.2),(2.2,.18,2.3),glass)
        box('TCWingFin53',(41.8+i*3.1,-4.75,f*3.6+1.8),(.45,.25,3.6),white)
text_obj('实\n训\n中\n心',(41.6,-4.9,11),1.9,gold)
hedge=M('EdgeHedge53',(.04,.11,.025),noise=.5,nscale=14)
for x in range(-180,181,4):
    if abs(x)>24: shrub(x,-66,1.0,1.5,hedge)
for y in range(-60,471,4):
    shrub(-182,y,1.0,1.5,hedge); shrub(182,y,1.0,1.5,hedge)
for x in range(-180,181,4): shrub(x,474,1.0,1.5,hedge)
box('CampusBase53',(0,204,-1.6),(374,550,3.0),M('BaseSide53',(.23,.24,.22),noise=.3,nscale=20))


# ---------- v54 structural/texture fixes vs plan+verify01 ----------
# 报告厅 dark slab east of TC (plan SE grey block)
box('ReportHall54',(158,31,10),(22,52,20),M('Report54',(.18,.19,.20),noise=.25,nscale=8))
box('ReportRoof54',(158,31,20.4),(22.6,52.6,.7),darkroof)
for f in range(5): box('ReportGlass54',(146.8,31,f*3.6+2.2),(.18,44,1.8),glass)
# 教工食堂 east strip (plan)
box('StaffCanteen54',(172,120,4.5),(12,70,9),beige2); box('StaffRoof54',(172,120,9.3),(12.6,70.6,.6),darkroof)
# basketball courts: cover orange keys, proper green/white
for cx,cy in [(-38,96+i*30) for i in range(6)]+[(-128+i*21,62) for i in range(4)]:
    box('CourtTop54',(cx,cy,.17),(16.6,26.6,.04),M('CourtGreen54',(.05,.22,.12),noise=.3,nscale=10))
    box('CourtLine54',(cx,cy,.20),(16,.18,.02),line); box('CourtLine54b',(cx,cy-13,.20),(16,.18,.02),line); box('CourtLine54c',(cx,cy+13,.20),(16,.18,.02),line)
# lawn variation patches (break flat green)
lawnm=[M('LawnA54',(.09,.20,.04),noise=.5,nscale=30),M('LawnB54',(.13,.24,.05),noise=.5,nscale=30),M('LawnC54',(.07,.16,.035),noise=.5,nscale=30)]
for i in range(260):
    x=random.uniform(-175,175); y=random.uniform(0,465)
    if abs(x)<28 and y<300: continue
    box('LawnPatch54',(x,y,.06),(random.uniform(6,22),random.uniform(5,16),.05),random.choice(lawnm))
# roof seams/parapet shadow strips on teaching roofs
for y in (88,118,160,190,232,262):
    for x in range(34,150,8): box('RoofSeam54',(x,y,17.46),(.16,13,.08),grey)
# facade floor shadow bands south teaching
# darken bike walls: overlay hedge in front
for sx in (-1,1):
    for i in range(36): shrub(sx*37.8,-56+i*1.9,.75,random.uniform(.7,1.0),random.choice([leaf,leaf2]))

# ---------- v55: canopy walls / facade+roof variation / ground transitions ----------
# (1) TREES: v54 = separated light-green lollipops, lawn showing through.
# Ref = continuous dark canopy masses, irregular skyline, trunks hidden.
# Layered irregular clusters: dark wide base, mid tier, offset light top.
canopy_dark=[M('CanD1',(.011,.052,.009),noise=.85,nscale=7),M('CanD2',(.019,.072,.013),noise=.85,nscale=7)]
canopy_mid=[M('CanM1',(.033,.102,.019),noise=.8,nscale=8),M('CanM2',(.048,.128,.024),noise=.8,nscale=8)]
canopy_top=[M('CanT1',(.045,.112,.022),noise=.75,nscale=9),M('CanT2',(.068,.132,.028),noise=.75,nscale=9),
            M('CanDry',(.10,.105,.032),noise=.75,nscale=9)]
def canopy(x,y,s=1.0,trunk=False):
    if trunk: _obj('Trunk55',_template('cone'),(x,y,1.8*s),(.22*s,.22*s,3.6*s),trunkm)
    ex=random.uniform(.85,1.35); ey=random.uniform(.75,1.15)  # irregular ellipse, not round ball
    for i in range(6):  # dark base tier, wide
        a=random.random()*math.tau; rr=math.sqrt(random.random())
        blob(x+math.cos(a)*rr*2.0*s*ex,y+math.sin(a)*rr*1.7*s*ey,random.uniform(3.0,4.3)*s,
             random.uniform(1.05,1.65)*s,random.choice(canopy_dark),'Canopy55',flat=random.uniform(.58,.8))
    for i in range(6):  # mid tier
        a=random.random()*math.tau; rr=math.sqrt(random.random())
        blob(x+math.cos(a)*rr*1.55*s*ex,y+math.sin(a)*rr*1.3*s*ey,random.uniform(4.4,5.7)*s,
             random.uniform(.85,1.35)*s,random.choice(canopy_mid),'Canopy55',flat=random.uniform(.62,.88))
    ox,oy=random.uniform(-.7,.7)*s,random.uniform(-.6,.6)*s
    for i in range(4):  # offset light top, uneven skyline
        a=random.random()*math.tau; rr=math.sqrt(random.random())
        blob(x+ox+math.cos(a)*rr*.95*s*ex,y+oy+math.sin(a)*rr*.8*s*ey,random.uniform(5.8,7.1)*s,
             random.uniform(.65,1.05)*s,random.choice(canopy_top),'Canopy55',flat=random.uniform(.66,.95))
def canopy_row(x0,y0,x1,y1,step,smin,smax,skip=.12):
    import math as _m
    n=max(1,int(_m.hypot(x1-x0,y1-y0)/step))
    for i in range(n+1):
        if random.random()<skip: continue
        t=i/n
        canopy(x0+(x1-x0)*t+random.uniform(-1.4,1.4),y0+(y1-y0)*t+random.uniform(-1.4,1.4),
               random.uniform(smin,smax))
# median corridor: continuous canopy both rows (skip cross road y56-72)
canopy_row(-11,12,-11,52,6.0,.9,1.5,.10); canopy_row(-11,76,-11,282,6.5,.85,1.45,.12)
canopy_row(-1,16,-1,52,6.0,.9,1.5,.10);  canopy_row(-1,80,-1,282,6.5,.85,1.45,.12)
canopy_row(17.5,14,17.5,52,5.8,1.0,1.35,.06); canopy_row(17.5,76,17.5,282,6.2,.95,1.3,.08)
canopy_row(-26,14,-26,52,5.8,1.0,1.35,.06); canopy_row(-26,76,-26,282,6.2,.95,1.3,.08)
# plaza foreground canopy walls both sides (ref bottom corners / left wall)
for sx in (-1,1):
    canopy_row(sx*54,-54,sx*54,2,5.5,1.25,1.7,.05)
    canopy_row(sx*63,-50,sx*63,6,7.0,1.3,1.8,.08)
    canopy_row(sx*72,-44,sx*72,10,8.0,1.35,1.85,.12)
# gym east + south edges, track west/north edges
canopy_row(-57,8,-57,56,6.0,1.1,1.45,.08)
canopy_row(-132,1,-66,1,7.0,1.05,1.4,.1)
canopy_row(-147,92,-147,258,8.0,1.05,1.45,.1)
canopy_row(-140,266,-58,266,8.0,1.0,1.4,.12)
# TC south/west foreground canopy (ref bottom-right dense trees)
for i in range(26):
    canopy(random.uniform(52,120),random.uniform(-20,-4),random.uniform(1.0,1.55))
canopy_row(50,-16,50,44,6.5,1.05,1.4,.08)
# teaching south faces: trees break facade repetition + cast shadow
for cy in (88,118,160,190,232,262):
    canopy_row(26,cy-12,150,cy-12,9.0,.8,1.12,.34)
# canal banks infill
canopy_row(-160,281,160,281,9.0,.95,1.3,.18); canopy_row(-160,303,160,303,9.0,.95,1.3,.18)
# lawn scatter infill (avoid track / teaching block / roads / canal)
for i in range(130):
    x=random.choice([random.uniform(-172,-30),random.uniform(24,172)]); y=random.uniform(4,462)
    if -152<x<-44 and 78<y<266: continue
    if 16<x<162 and 68<y<284: continue
    if 278<y<308: continue
    canopy(x,y,random.uniform(.95,1.55),trunk=True)

# (2) FACADE + ROOF variation per bar: break identical grey slabs / beige rhythm
roof_tints=[M('RoofTintA55',(.30,.32,.29),noise=.4,nscale=9),M('RoofTintB55',(.26,.29,.27),noise=.4,nscale=9),
            M('RoofTintC55',(.34,.34,.30),noise=.4,nscale=9),M('RoofTintD55',(.23,.27,.25),noise=.4,nscale=9)]
glass_lit=M('GlassLit55',(.16,.24,.30),.16); glass_mid=M('GlassMid55',(.07,.13,.18),.2)
base_band=M('BaseBand55',(.20,.19,.17),noise=.35,nscale=14)
cornice=M('Cornice55',(.24,.25,.24))
bars55=[(110,88,74),(110,118,74),(46,160,56),(46,190,56),(114,160,76),(114,190,76),
        (46,232,56),(46,262,56),(114,232,76),(114,262,76),(42,86,50),(42,120,50)]
for bi,(cx,cy,w) in enumerate(bars55):
    # roof deck tint per building + green edge trim south/north
    box('RoofTint55',(cx,cy,17.42),(w-1.8,13.2,.07),roof_tints[bi%4])
    box('RoofTrim55',(cx,cy-7.15,17.30),(w-.4,.55,.22),greenroof)
    box('RoofTrim55',(cx,cy+7.15,17.30),(w-.4,.55,.22),greenroof)
    for i in range(random.randint(4,7)):  # varied roof units, not white boxes in a row
        box('RoofUnit55',(cx+random.uniform(-w/2+4,w/2-4),cy+random.uniform(-4.5,4.5),17.85),
            (random.uniform(1.6,3.6),random.uniform(1.2,2.6),random.uniform(.5,1.0)),
            random.choice([grey,darkgrey,beige2]))
    # ground-floor shaded base + cornice shadow line (south face)
    box('BaseBand55',(cx,cy-7.62,1.35),(w-1,.16,2.7),base_band)
    box('Cornice55',(cx,cy-7.66,16.15),(w,.18,.4),cornice)
    for px in range(int(-w/2)+7,int(w/2)-4,14):  # vertical pier shadows
        box('PierShadow55',(cx+px,cy-7.64,8.25),(.4,.12,16.5),cornice)
    if cy in (88,118,160,190):  # nearest bars: per-window glass variation
        bays=max(4,int(w//3.6))
        for f in range(5):
            for i in range(bays):
                if random.random()<.48:
                    x=cx-w/2+1+(i+.5)*(w-2)/bays
                    box('WinVar55',(x,cy-7.68,f*3.3+2.05),(2.2,.06,1.6),
                        random.choice([glass_lit,glass_mid,glass_mid,glass]))
# TC south facade: varied glass panes + slab shadows; roof tint
for f in range(6):
    for i in range(11):
        if random.random()<.55:
            box('TCWinVar55',(60+i*8.0,4.78,f*3.3+2.15),(5.4,.07,1.55),
                random.choice([glass_lit,glass_mid,glass]))
    box('TCSlabShadow55',(100,4.82,f*3.3+.12),(90,.14,.26),cornice)
box('TCRoofTint55',(100,14,20.90),(90,15.4,.07),roof_tints[1])
box('TCRoofTint55',(100,48,20.90),(90,15.4,.07),roof_tints[3])
box('GymBase55',(-98,6.72,1.1),(74,.16,2.2),base_band)
box('GymRoofTint55',(-98,24,15.05),(74,20,.08),M('GymRoofTintM55',(.06,.11,.19),noise=.35,nscale=7))

# (3) GROUND transitions: soil under tree rows, small tonal patches, worn plaza
soil=M('Soil55',(.075,.065,.035),noise=.55,nscale=26)
for (sx_,sy_,sw_,sd_) in [(-11,147,4.5,270),(-1,147,4.5,270),(17.5,147,3.6,270),(-26,147,3.6,270),
                          (-54,-26,5,58),(54,-26,5,58),(-63,-22,5,58),(63,-22,5,58)]:
    box('SoilStrip55',(sx_,sy_,.085),(sw_,sd_,.05),soil)
lawn55=[M('LawnDry55',(.095,.148,.04)),M('LawnDeep55',(.058,.122,.031)),
        M('LawnMid55',(.078,.14,.037)),M('LawnYellow55',(.11,.155,.045))]
for i in range(380):  # small patches, finer scale than v54 big slabs
    x=random.uniform(-176,176); y=random.uniform(-2,466)
    if abs(x)<21 and y<300: continue
    if -152<x<-44 and 78<y<266: continue
    if 278<y<308: continue
    if y<26 and abs(x)<62: continue
    disc('LawnPatch55',x,y,.08+random.random()*.012,random.uniform(1.8,4.6),random.uniform(1.3,3.2),random.choice(lawn55))
plaza55=[M('PlazaPatchA55',(.335,.345,.345)),M('PlazaPatchB55',(.355,.355,.345)),
         M('PlazaPatchC55',(.315,.325,.33))]
for i in range(42):  # worn asphalt tonal patches on entrance plaza
    x=random.uniform(-45,45); y=random.uniform(-56,-6)
    if abs(x)<15 and -27<y<-13: continue
    box('PlazaPatch55',(x,y,.118),(random.uniform(6,15),random.uniform(4,10),.018),random.choice(plaza55))
road55=[M('RoadPatchA55',(.20,.21,.22)),M('RoadPatchB55',(.23,.24,.25))]
for i in range(36):  # road wear patches, near-asphalt tones
    box('RoadPatch55',(random.choice([-19,8])+random.uniform(-3,3),random.uniform(0,296),.108),
        (random.uniform(2.5,5),random.uniform(4,9),.016),random.choice(road55))
field55=[M('FieldDry55',(.27,.305,.08)),M('FieldWorn55',(.305,.325,.088)),
         M('FieldDeep55',(.245,.285,.07))]
for i in range(46):  # track infield wear / dry patches
    disc('FieldPatch55',-98+random.uniform(-27,27),172+random.uniform(-58,58),.245+random.random()*.012,
         random.uniform(2,5.5),random.uniform(1.5,4),random.choice(field55))
for i in range(60):  # median shrub colour breaks
    shrub(random.uniform(-12,0),random.uniform(6,282),.65,random.uniform(.5,.9),
          random.choice([leaf2,leaf3,leaf3,canopy_mid[0]]))

# sky + sun
w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True
nt=w.node_tree; bg=nt.nodes['Background']; bg.inputs[1].default_value=1.05
coord=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.0; ramp.color_ramp.elements[0].color=(.10,.30,.78,1)
ramp.color_ramp.elements[1].position=.20; ramp.color_ramp.elements[1].color=(.55,.68,.92,1)
mid=ramp.color_ramp.elements.new(.045); mid.color=(.28,.50,.88,1)
nt.links.new(coord.outputs['Normal'],sep.inputs['Vector']); inv=nt.nodes.new('ShaderNodeMath'); inv.operation='MULTIPLY'; inv.inputs[1].default_value=-1; nt.links.new(sep.outputs['Z'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],bg.inputs[0]); bg.inputs[1].default_value=.85
bpy.ops.object.light_add(type='SUN',location=(120,-120,220)); sun=bpy.context.object; sun.data.energy=5.0; sun.data.angle=math.radians(1.2)
sun.rotation_euler=(math.radians(52),math.radians(10),math.radians(32))

def cam(name,loc,rot,lens):
    bpy.ops.object.camera_add(location=loc,rotation=tuple(math.radians(d) for d in rot)); o=bpy.context.object
    o.name=name; o.data.lens=lens; o.data.clip_end=14000; return o
cams=[cam('Cam_Aerial',(0,-132,48),(80.5,0,0),36),
      cam('Cam_Ref2',(0,-62,13),(82,0,0),27),
      cam('Cam_Ref3',(58,-70,7),(88,0,30),22),
      cam('Cam_Plan',(0,205,720),(0,0,0),35)]
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12 if PREVIEW else 20; sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'; sc.view_settings.look='Medium Contrast'; sc.view_settings.exposure=-.03
sc.render.resolution_x=1280 if PREVIEW else 1600; sc.render.resolution_y=720 if PREVIEW else 900
if not PREVIEW:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/school_v55.blend')
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/school_v55.glb',export_format='GLB')
    print('GLB MB',round(os.path.getsize(f'{OUT}/school_v55.glb')/1048576,1))
# v52 mist haze
bpy.context.view_layer.use_pass_mist=True
w.mist_settings.start=650; w.mist_settings.depth=2400; w.mist_settings.falloff='QUADRATIC'
sc.use_nodes=True; cnt=sc.node_tree; cnt.nodes.clear()
rl=cnt.nodes.new('CompositorNodeRLayers'); mixn=cnt.nodes.new('CompositorNodeMixRGB')
mixn.inputs[2].default_value=(.30,.48,.78,1)
rampn=cnt.nodes.new('CompositorNodeValToRGB')
rampn.color_ramp.elements[0].position=.18; rampn.color_ramp.elements[0].color=(0,0,0,1)
rampn.color_ramp.elements[1].position=.92; rampn.color_ramp.elements[1].color=(0,0,0,1)  # v52 mist off, campus only
comp=cnt.nodes.new('CompositorNodeComposite')
cnt.links.new(rl.outputs['Image'],mixn.inputs[1]); cnt.links.new(rl.outputs['Mist'],rampn.inputs[0])
cnt.links.new(rampn.outputs[0],mixn.inputs['Fac']); cnt.links.new(mixn.outputs['Image'],comp.inputs['Image'])
for c,out in zip(cams,['aerial','ref2','ref3','plan']):
    w.mist_settings.depth=20000 if out=='plan' else 2400
    if PREVIEW and out!='aerial': continue
    for o in bpy.data.objects:
        if o.name.startswith('Banner') or (o.type=='FONT' and '2019' in o.data.body):
            o.hide_render=(out!='ref3')
    sc.camera=c; sc.render.filepath=f'{OUT}/{out}.png'; bpy.ops.render.render(write_still=True)
    print('RENDERED',out)
for o in bpy.data.objects:
    if o not in (island_crown,small_tree): o.hide_render=False
print('V55 DONE objects',len(bpy.data.objects))
