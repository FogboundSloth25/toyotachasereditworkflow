import numpy as np
from math import sin,cos,pi,tau,sqrt
B=0x090d19; T=0x27334a; C=0xb9cadd; R=0xff163b; A=0xff6609; I=0xbafaff; W=0xecefff
class Mesh:
 def __init__(s):s.v=[]
 def tri(s,a,b,c,col,m=0):
  rgb=tuple(((col>>k)&255)/255 for k in (16,8,0))
  for p in (a,b,c):s.v.append((*p,*rgb,m))
 def quad(s,a,b,c,d,col,m=0):
  s.tri(a,b,c,col,m);s.tri(c,d,a,col,m)
 def bridge(s,a,b,col,m=0,closed=True):
  for i in range(0 if closed else 1,len(a)):s.quad(a[i-1],a[i],b[i],b[i-1],col,m)
 def cap(s,a,col,m=0):
  for i in range(2,len(a)):s.tri(a[0],a[i-1],a[i],col,m)
 def box(s,x,y,z,w,l,h,col,m=0,r=0):
  a=w/2;b=l/2;r=min(r,a,b)
  path=[(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)] if r else [(-a,-b),(a,-b),(a,b),(-a,b)]
  rings=[[(x+i,y+j,z+k*h/2) for i,j in path] for k in (-1,1)]
  s.bridge(*rings,col,m)
  for ring in rings:s.cap(ring,col,m)
 def tube(s,a,b,r,col,m=0,n=6):
  v=np.subtract(b,a);v=v/np.linalg.norm(v);q=np.cross(v,[0,0,1] if abs(v[2])<.95 else [0,1,0]);q=q/np.linalg.norm(q);u=np.cross(v,q)
  ring=[r*(q*cos(i*tau/n)+u*sin(i*tau/n)) for i in range(n)]
  p=[a+x for x in ring];f=[b+x for x in ring];s.bridge(p,f,col,m);s.cap(f,col,m);s.cap(p,col,m)
 def line(s,pts,r,col,m=0):
  for a,b in zip(pts,pts[1:]):s.tube(a,b,r,col,m)
 def lathe(s,profile,col,m=0,n=40):
  last=None
  for x,r in profile:
   ring=[(x,r*cos(i*tau/n),r*sin(i*tau/n)) for i in range(n)]
   if last:s.bridge(last,ring,col,m)
   last=ring
 def array(s):return np.array(s.v,'f4')

def rim():
 s=Mesh();s.lathe([(-.125,.228),(-.125,.292),(-.104,.314),(-.084,.321),(.084,.321),(.104,.314),(.125,.292),(.125,.228)],0x10111b)
 for k in (-1,1):
  s.lathe([(k*x,r) for x,r in [(.104,0),(.104,.214),(.128,.219),(.136,.23),(.132,.249),(.123,.25)]],C,1)
  s.lathe([(k*.11,0),(k*.11,.2)],T);s.lathe([(k*.112,.07),(k*.112,.175)],0x525563,1)
  s.lathe([(k*.12,0),(k*.12,.053),(k*.139,.049),(k*.139,0)],C,1);s.lathe([(k*.141,0),(k*.141,.028)],B)
  for j in range(6):
   def p(r,a,x=.13):return (k*x,r*cos(j*pi/3+a),r*sin(j*pi/3+a))
   s.quad(p(.04,-.49),p(.04,.49),p(.221,.12,.14),p(.221,-.11,.14),W,1)
   s.tube(p(.037,0,.139),p(.037,0,.144),.006,B)
 return s

def body(kind):
 s=Mesh();hero=kind==0;col=[W,0xff2832,0xffae0b][kind];belt=[.86,1.085,1.02][kind]
 def section(y):
  e=max(0,abs(y)-1.79);return .891-.17*e*e-.16*max(0,abs(y)-2.21),belt-(.073 if y>0 else .025)*e-.068*max(0,y-.87)
 ys=sorted(set([i*.1 for i in range(-23,24)]+[-2.35,2.35]+[k*(1.365+.359*cos(j*pi/24)) for k in (-1,1) for j in range(25)]+[k*(1.365+v*.364) for k in (-1,1) for v in (-1,1)]))
 last=None
 for y in ys:
  w,z=section(y);d=abs(abs(y)-1.365);lo=.315+sqrt(max(0,.359**2-d*d)) if d<=.35901 else .133
  L=[(w-.027,y,lo),(w,y,max(lo,.39)),(w,y,z-.084),(w-.031,y,z-.022),(w-.105,y,z+.008),(.52,y,z+.023),(0,y,z+.035)]
  ring=L[:-1]+[(-x,Y,b) for x,Y,b in L[::-1]]
  if last:s.bridge(last,ring,col,2,False)
  if y in (ys[0],ys[-1]):s.cap(ring,col,2)
  last=ring
 s.box(0,0,.392,1.44,4.63,.51,B,0,.1)
 for k in (-1,1):
  s.box(.84*k,0,.155,.14,2.014,.135,col,2,.029);s.box(.844*k,0,.092,.15,2.03,.026,T)
  for y in (-1.365,1.365):
   pts=[(k*(section(y+.36*cos(a))[0]-.014),y+.36*cos(a),.315+.36*sin(a)) for a in np.linspace(0,pi,24)];s.line(pts,.018,col,2)
  s.line([(k*(section(y)[0]+.003),y,section(y)[1]-.119) for y in (-2.26,-1.8,0,1.8,2.26)],.008,C,1)
  for y in (-.94,-.22,.917):s.line([(k*.895,y,belt-.11),(k*.894,y,.391),(k*.873,y-.025,.218)],.0055,T)
  for y in (-.802,-.09):
   s.box(k*.895,y,belt-.175,.013,.172,.042,T);s.box(k*.905,y,belt-.167,.018,.15,.024,C,1)
  s.line([(k*.657,y,section(y)[1]+.016) for y in (1.02,1.8,2.28)],.003,0x636585)
 z=belt+.49;outline=[(-1.7 if hero else -2.13,belt-.015,.84),(-1.04 if hero else -1.75,z-.06,.69),(-.86 if hero else -1.48,z,.677),(-.3,z+.028,.677),(.26,z+.009,.677),(.415,z-.038,.693),(1.155,belt-.019,.84)]
 for k in (-1,1):
  edge=[(k*w,y,b) for y,b,w in outline];bottom=[(k*.842,y,belt-.036) for y,b,w in outline]
  s.bridge(edge,bottom,0x102037,3,False);s.line(edge,.032,col,2);s.line(bottom,.014,C,1)
  s.quad(edge[0],edge[1],edge[2],(k*.852,outline[0][0]+.36,belt-.024),col,2)
  s.line([(k*.852,-.26,belt-.015),(k*.686,-.34,z+.017)],.035,B)
  s.tube((k*.826,.818,belt+.025),(k*1.002,.79,belt+.09),.034,B)
  s.box(k*.983,.785,belt+.105,.205,.147,.105,col,2,.052);s.box(k*.99,.708,belt+.103,.165,.015,.072,T,3)
 for i,(a,b) in enumerate(zip(outline,outline[1:])):
  y,v,w=a;Y,V,u=b;g=i in (0,5)
  s.quad((-w,y,v),(w,y,v),(u,Y,V),(-u,Y,V),0x142842 if g else col,3 if g else 2)
 for k in (-1,1):
  s.box(0,2.198*k,.326,1.72,.39,.462,col,2,.119);s.box(0,k*2.21,.13,1.75,.404,.095,col,2,.109)
  s.box(0,k*2.22,.082,1.763,.425,.028,B,1,.102);s.box(0,k*2.392,.37,1.48,.009,.014,T)
 s.box(0,2.408,.246,1.22,.034,.132,B)
 for b in [.215,.26,.3]:s.box(0,2.428,b,1.19,.012,.009,0x657489,1)
 if hero:
  for w,y,c in [(.729,2.36,C),(.683,2.372,B)]:s.quad((-w*.44,y,.533),(w*.44,y,.533),(w/2,y,.723),(-w/2,y,.723),c,1)
  for j in range(4):s.box(0,2.38,.55+j*.047,.602+.017*j,.01,.008,C,1)
  s.box(0,2.388,.63,.054,.021,.079,R,1)
 else:
  s.box(0,2.395,.53,1.27,.045,.46,B)
  for x in np.linspace(-.58,.58,24):s.box(x,2.423,.535,.012,.013,.396,C,1)
 for k in (-1,1):
  if hero:
   s.box(k*.59,2.354,.623,.462,.042,.189,B,0,.019);s.box(k*.565,2.38,.623,.377,.014,.149,0x46516a,1)
   for u in (.477,.655):
    for r,y,c,m in [(.073,2.39,C,1),(.061,2.397,0x27354c,1),(.047,2.401,I,4),(.029,2.405,0xffffff,4)]:s.tube((k*u,y-.007,.625),(k*u,y,.625),r,c,m,24)
   s.box(k*.789,2.36,.624,.098,.078,.158,A,5,.022)
   for a in range(4):s.box(k*.791,2.4,.568+.035*a,.084,.008,.006,0xffb31e,5)
  else:s.box(k*.535,2.367,belt-.205,.51,.054,.047,I,6)
  s.box(k*.711,2.387,.252,.154,.043,.091,T);s.box(k*.711,2.413,.254,.12,.012,.059,I,4)
  s.box(k*.552,-2.362,.673,.535,.05,.194,0x500c22,1,.021)
  for b in (.623,.711):s.box(k*.547,-2.391,b,.481,.016,.051,R,6)
  s.box(k*.33,-2.402,.664,.059,.012,.108,W,1);s.box(k*.826,-2.25,.665,.079,.216,.153,R,6,.031)
  if hero:s.box(k*.614,-2.12,belt+.08,.062,.175,.169,col,2,.023)
  y=k*2.438;s.box(0,y,.415,.388,.026,.178,W)
  for i,code in enumerate(('bc','abcdef','abcdef')):
   for letter,(x,v,w,h) in zip('abcdef',[(0,.043,.049,.01),(.024,.023,.011,.047),(.024,-.023,.011,.047),(0,-.043,.049,.01),(-.024,-.023,.011,.047),(-.024,.023,.011,.047)]):
    if letter in code:s.box(-k*((i-1)*.09+x),y+k*.016,.401+v,w,.009,h,B)
 if hero:
  s.box(0,-2.155,belt+.169,1.587,.24,.054,col,2,.052);s.box(0,-2.28,belt+.163,.601,.013,.02,R,6)
  for r,y,c in [(.077,-2.49,C),(.06,-2.496,B)]:s.tube((.581,-2.32,.169),(.581,y,.169),r,c,1,20)
 else:
  s.box(0,0,.77,1.71,.014,1.28,B);s.box(0,0,.44,1.61,.024,.069,C);s.box(0,0,1.4,1.39,.027,.04,C)
 return s
