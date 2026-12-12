import bpy as b, math, random, os
from math import sin,cos,pi,tau,exp,sqrt
from mathutils import Vector as V
random.seed(35)
R=random.uniform
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
def group(name):
 global C
 C=b.data.collections.new(name);S.collection.children.link(C)
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(h,rough=.55,grain=0,emit=0):
 m=b.data.materials.new(h);m.diffuse_color=rgb(h);m.use_nodes=True
 t=m.node_tree;n=t.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=rgb(h);p.inputs['Roughness'].default_value=rough
 if emit:p.inputs['Emission Color'].default_value=rgb(h);p.inputs['Emission Strength'].default_value=emit
 if grain:
  a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=grain;a.inputs['Detail'].default_value=3
  d=n.new('ShaderNodeBump');d.inputs['Strength'].default_value=.24;d.inputs['Distance'].default_value=.023
  t.links.new(a.outputs[0],d.inputs['Height']);t.links.new(d.outputs[0],p.inputs['Normal'])
 return m
def obj(name,data,pos,m=None):
 o=b.data.objects.new(name,data);C.objects.link(o);o.location=pos
 if m:data.materials.append(m)
 return o
def mesh(name,pos,v,f,m,smooth=True):
 d=b.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(f))
 return obj(name,d,pos,m)
def power(x,e):return math.copysign(abs(x)**e,x)
def rings(name,pos,vs,n,m):
 f=[tuple(reversed(range(n)))]
 for j in range(0,len(vs)-n,n):
  for i in range(n):
   a=j+i;k=j+(i+1)%n;f.append((a,k,k+n,a+n))
 f.append(tuple(range(len(vs)-n,len(vs))))
 return mesh(name,pos,vs,f,m)
def egg(name,pos,size,m,e=1,turn=0,w=0,n=32):
 vs=[];x,y,z=size
 for j in range(n//2+1):
  a=(pi-.0001)*(j*2/n-.5);r=power(cos(a),e);h=power(sin(a),e)
  for i in range(n):
   t=tau*i/n;q=r*(1+w*(.65*sin(3*t+2*a)+.35*cos(5*t-a)))
   vs.append((x*q*power(cos(t),e),y*q*power(sin(t),e),z*h+w*z*r*sin(2*t+a)))
 o=rings(name,pos,vs,n,m);o.rotation_euler.z=turn;return o
def tube(name,pts,r,m,radii=None):
 d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
 s=d.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for i,(a,p) in enumerate(zip(s.bezier_points,pts)):
  a.co=p;a.handle_left_type=a.handle_right_type='AUTO';a.radius=radii[i] if radii else 1
 return obj(name,d,(0,0,0),m)
def box(name,p,size,m,r=.04,turn=0):
 x,y,z=[i/2 for i in size]
 o=mesh(name,p,[(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,False)
 mod=o.modifiers.new('Soft edges','BEVEL');mod.width=r;mod.segments=4;mod.harden_normals=True;o.rotation_euler.z=turn;return o
def light(p,h,power,size,target=None):
 l=b.data.lights.new('Light','AREA' if target else 'POINT');l.energy=power;l.color=rgb(h)[:3]
 o=obj('Light',l,p)
 if target:l.shape='DISK';l.size=size;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
 else:l.shadow_soft_size=size
snow=mat('f3faff',.72,48);wood=mat('955439',.5,16);dark=mat('502f2b');gold=mat('d99454');ink=mat('2e181b');leaf=mat('63952f');pine=mat('215658');fruit=mat('ffae09',.39,35)
group('01  •  Capybara')
fur=mat('bd713b',.77,95);coat=mat('ca8045',.74,110);brown=mat('80442d',.7,66);blush=mat('e68161')
for m in [coat,fur,brown]:m.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.12
A=-.36
def P(x,y,z):return (x*cos(A)-y*sin(A)-.12,y*cos(A)+x*sin(A)-.29,z)
def cap(n,p,s,m,e=1,t=0):return egg(n,P(*p),s,m,e,A+t,n=64)
cap('Back',(0,.67,.91),(1.09,1.35,.83),fur,.87)
cap('Head',(0,0,1.82),(.98,.94,.93),coat,.79)
cap('Muzzle',(0,-.856,1.67),(.594,.26,.47),brown,.78)
for i in [-1,1]:
 cap('Ear',(i*.765,.14,2.55),(.193,.125,.237),brown,.86,i*.32).rotation_euler.y=i*.46
 cap('Inner ear',(i*.79,.04,2.57),(.113,.058,.145),dark,.92,i*.32).rotation_euler.y=i*.46
 cap('Nostril',(i*.187,-1.113,1.838),(.085,.032,.051),ink).rotation_euler.y=i*.42
 tube('Smile',[P(0,-1.122,1.628),P(i*.114,-1.112,1.574),P(i*.221,-1.096,1.626)],.023,ink,[1,1,.32])
 tube('Closed eye',[P(i*x,y,z) for x,y,z in [(.46,-.871,2.072),(.60,-.802,2.019),(.737,-.697,2.074)]],.035,ink,[.44,1,.52])
 cap('Blush',(i*.751,-.692,1.88),(.141,.03,.061),blush,1,i*.77)
 for j in range(3):cap('Freckle',(i*(.322+j*.056),-1.087+j*.014,1.71-.05*(j%2)),(.016,.016,.016),dark)
 cap('Paw',(i*.72,-.735,1.075),(.202,.325,.145),fur,.85,i*.21)
 for j in [-1,0,1]:cap('Toe',(i*.776+j*.083,-1.012+.016*abs(j),1.088),(.045,.064,.05),brown)
tube('Mouth',[P(0,-1.123,1.743),P(0,-1.123,1.62)],.019,ink)
def yuzu(p,r,a):
 x,y,z=p
 egg('Yuzu',p,(r,r,.88*r),fruit,.92,w=.027,n=48)
 tube('Stem',[(x,y,z+.8*r),(x-.07*r,y,z+1.11*r)],.063*r,dark)
 o=egg('Leaf',(x+.48*r*cos(a),y+.48*r*sin(a),z+1.074*r),(.62*r,.285*r,.085*r),leaf,1,a)
 o.rotation_euler.y=-.33;o.rotation_euler.x=.38
yuzu((-.10,-.285,3.019),.342,.18)
group('02  •  Snow and stone')
stone=[mat(h,.68,22) for h in ('575666','766b70','514f5b','827773','5c606a')]
egg('Island',(0,.37,.31),(3.95,3.46,.46),stone[0],.69,w=.026,n=96)
egg('Snowdrift',(0,.37,.51),(4.06,3.51,.387),snow,.68,w=.033,n=96)
egg('Basin',(0,0,.744),(3.29,2.64,.272),stone[2],.85,n=96)
for j in range(22):
 a=tau*j/22;x=3.12*cos(a);y=2.49*sin(a);s=R(.46,.61);h=R(.31,.49)+.18*sin(a)
 egg('Boulder',(x,y,.901),(s,.51,h),random.choice(stone),.69,a+pi/2,.115)
 if j not in [14,16,17,20]:
  egg('Snow cap',(x*1.043,y*1.053,.91+h*.86),(s*.92,.458,.119),snow,.73,a+pi/2,.105)
group('03  •  Mineral water')
water=mat('45b8ba',.17);foam=mat('bbffff',.24,emit=.13)
egg('Pool',(0,0,.973),(3.095,2.466,.107),water,.82,n=144)
def ripple(x,y,rx,ry,a=0,length=tau,r=.014):
 tube('Ripple',[(x+rx*cos(a+length*j/26),y+ry*sin(a+length*j/26),1.083+.004*sin(j)) for j in range(27)],r,foam,[.06]+[1]*25+[.06])
for a,l in [(.1,1.8),(2.56,1.21),(4,1.83)]:ripple(.08,.133,1.17,1.488,a,l)
for x,y,r,a in [(1.62,-.92,.23,2.3),(2,.16,.179,.3),(-1.48,-1.15,.184,2.7)]:
 yuzu((x,y,1.115),r,a);ripple(x,y,r*1.34,r*1.22,.6,5)
group('04  •  Winter garden')
for j in range(16):
 x=-1.9+j*.284;y=3.04-.128*x*x;h=2.18+.06*cos(j)
 box('Cedar slat',(x,y,h/2+.44),(.274,.128,h-.88),wood,.026,-.2*x)
for z in [1.47,2.16,2.265]:
 tube('Fence rail',[(x,2.967-.128*x*x,z) for x in [-2,-1,0,1,2,2.5]],.093 if z<2.2 else .115,dark if z<2.2 else snow)
for x in [-1.85,.85,2.31]:
 y=2.88-.128*x*x
 box('Post',(x,y,1.56),(.253,.24,1.85),dark)
 egg('Snow',(x,y,2.5),(.198,.18,.099),snow,.71)
def tree(x,y,h):
 tube('Trunk',[(x,y,.54),(x,y,.8+h*.74)],.148,wood)
 for j in range(3):
  r=h*(.268-.05*j);z=.8+h*(.18+j*.216)
  for k,m in enumerate([pine,snow]):
   v=[]
   for dz,rr in [(-.03,.72),(0,.96),(.045,1),(.112,.93),(.28,.45),(.418,.14),(.429,.001)]:
    for l in range(48):
     t=l*tau/48;u=r*rr*(1+.06*cos(t*7+j))*(1-.019*k)
     v.append((u*cos(t),u*sin(t),h*(dz+.052*k+.024*rr*cos(t*7+j))))
   o=rings('Fir',(x,y,z),v,48,m);o.modifiers.new('Round','SUBSURF').levels=2
tree(-2.11,2.02,3.24);tree(-3.049,1.51,1.96);tree(1.96,2.59,2.29)
group('05  •  Lantern')
glow=mat('ffad42',emit=4)
x,y=2.82,1.04
for z,w,h,m in [(1.35,.53,.87,stone[2]),(1.79,.91,.16,dark),(2.196,.62,.749,glow),(2.622,1.12,.15,dark)]:
 box('Andon',(x,y,z),(w,w,h),m,.047)
for i in [-1,1]:
 for j in [-1,1]:box('Frame',(x+i*.31,y+j*.31,2.2),(.08,.08,.808),dark,.012)
for z in [1.987,2.409]:
 box('Lattice',(x,y,z),(.665,.665,.038),wood,.011)
egg('Snow roof',(x,y,2.737),(.638,.641,.186),snow,.54,w=.04)
light((x-.26,y-.52,2.18),'ff902a',65,.49)
group('06  •  Spring')
box('Support',(-3,.09,1.42),(.45,.54,1.39),wood)
box('Trough',(-2.72,.09,2.01),(1.424,.56,.118),gold)
for i in [-1,1]:
 box('Side',(-2.72,.09+i*.251,2.15),(1.435,.09,.285),wood)
 egg('Snow',(-2.99,.09+i*.251,2.31),(.485,.098,.065),snow,.63,w=.09)
box('Flow',(-2.71,.09,2.124),(1.42,.423,.092),water)
for j in range(-3,4):
 tube('Cascade',[(-2.27+.543*t,.09+j*.05,2.13-.995*max(0,(t-.4)/.6)**2) for t in [0,.4,.6,.8,1]],.056,water)
for j in range(17):egg('Splash',(-1.73+R(-.15,.15),R(-.155,.335),1.093),( .061,.056,R(.04,.156)),foam,n=16)
for r in [.33,.49]:ripple(-1.73,.09,r,r*.905)
group('08  •  Nandina')
berry=mat('cc2932',.32);green=mat('287067')
for x,y,z,d in [(2.975,-.991,1.19,1),(-3.02,-1.11,1.14,-1),(1.333,2.28,1.39,1)]:
 for j in range(7):
  a=j*2.4
  o=egg('Evergreen',(x+.235*cos(a),y+.188*sin(a),z+.1+.053*j),(.316,.108,.052),green if j%2 else pine,1,a)
  o.rotation_euler.y=-.25-j*.086
 for j in range(8):
  a=j*2.4
  egg('Nandina',(x+.158*cos(a),y-.09+.135*sin(a),z+.322+.041*j),(.084,)*3,berry,n=20)
 egg('Powder',(x-.05,y-.055,z+.656),(.149,.143,.065),snow,.88,w=.1)
group('09  •  Snowfall')
flake=mat('e7f6ff',emit=.65)
for j in range(117):
 x=R(-4.31,4.31);y=R(-2.48,3.22);z=R(1.29,5.37)
 if abs(x)<1.41 and z+.47*y<3.96 or z+.47*y>4.93:continue
 r=R(.014,.052)
 egg('Flake',(x,y,z),(r,)*3,flake,n=12)
group('10  •  Steam')
def vapor(h,opacity):
 m=mat(h,emit=.46);t=m.node_tree;n=t.nodes
 mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=opacity
 t.links.new(n.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]);t.links.new(n.get('Principled BSDF').outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],n.get('Material Output').inputs[0]);return m
mist=vapor('e5ffff',.104)
for x,y,h,phase in [(-1.55,.65,1.42,0),(1.426,.48,1.53,1),(1.864,.7,1.11,1.3),(-1.99,-.82,.89,1),(1.125,-1.25,.75,0)]:
 for k in range(4):
  pts=[];rs=[]
  for j in range(13):
   t=j/12;pts.append((x+.113*sin(t*7+phase)+.118*t,y+.103*cos(t*6),1.099+t*h));rs.append(.008+sin(pi*t)**.79*(.55+.69*t))
  tube('Steam',pts,(.035+k*.024)*h,mist,rs).visible_shadow=False
group('07  •  Studio')
box('Ground',(0,0,-.244),(200,200,.2),mat('808eb3'))
S.world=b.data.worlds.new('Blue hour');S.world.color=(.34,.42,.642)
light((-4,-5,8),'ffdfb8',1050,5,(0,0,1))
light((3,4,6),'bddfff',1240,4,(0,0,1))
light((4,-4,5),'fff0e2',290,4,(0,0,1))
cam=obj('Portrait',b.data.cameras.new('Portrait'),(0,-16,9.31));S.camera=cam;cam.rotation_euler=(V((0,.25,1.66))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=9.47
S.render.engine='CYCLES';S.cycles.samples=6;S.cycles.use_denoising=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.resolution_x=840;S.render.resolution_y=700;S.render.resolution_percentage=100
S.render.resolution_x=1920
S.render.resolution_y=1600
S.cycles.samples=48
S.cycles.transparent_max_bounces=20
S.render.filepath='//Yukimi.png'
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=9;a.overlay.show_overlays=False;a.shading.color_type='MATERIAL';a.shading.show_cavity=True
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Yukimi.blend'),compress=True)
b.ops.render.render(write_still=True)
