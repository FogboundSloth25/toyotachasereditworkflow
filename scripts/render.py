from mesh import *
from visuals import *
from sound import mix
from PIL import Image,ImageFont,ImageDraw
import moderngl as gl,cv2,os,subprocess
from math import tan,exp
os.makedirs('build',exist_ok=True);cv2.setNumThreads(2)
w,h,fps=1080,1920,30
ctx=gl.create_standalone_context(backend='egl',libegl='libEGL.so.1',libgl='libGL.so.1',require=330)
print(ctx.info['GL_RENDERER'],flush=True)
fb=ctx.simple_framebuffer((w,h),components=3);fb.use()
prog=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
sky=ctx.program(vertex_shader=SKYVERT,fragment_shader=SKY);bg=ctx.vertex_array(sky,[])
def mesh(m):return ctx.vertex_array(prog,[(ctx.buffer(m.array()),'3f 3f 1f','p','color','material')])
models=[mesh(body(i)) for i in range(3)];wheel=mesh(rim())
s=Mesh()
for k in (-1,1):
 s.box(k*6.17,0,.342,.81,206,.684,0x35304b);s.box(k*5.77,0,.584,.1,206,.059,0xff174a if k>0 else 0x26caff,7)
 for j in range(-11,12):
  y=j*9
  s.box(k*5.742,y,.29,.04,1.42,.118,0xffb34a,7);s.box(k*6,y,3.2,.119,.154,5.3,T)
  s.tube((k*6,y,5.7),(k*4.46,y,6.92),.081,T);s.box(k*3.19,y,6.925,2.68,.2,.112,I if k<0 else 0xff6589,7)
road=mesh(s)
def trans(x=0,y=0,z=0):
 a=np.eye(4);a[:3,3]=x,y,z;return a
def rot(theta,i=2):
 a=np.eye(4);j=(i+1)%3;k=(i+2)%3;a[j,j]=a[k,k]=cos(theta);a[k,j]=sin(theta);a[j,k]=-sin(theta);return a
def unit(x):return x/np.linalg.norm(x)
def camera(e,target,fov,roll):
 f=unit(np.subtract(target,e));r=unit(np.cross(f,[0,0,1]));u=np.cross(r,f);a=np.eye(4);a[:3,:3]=[r,u,-f];F=1/tan(fov*pi/360)
 return np.array([[F*h/w,0,0,0],[0,F,0,0],[0,0,-1.0005,-.08002],[0,0,-1,0]])@rot(roll)@a@trans(*-np.array(e))
def mat(p,k,v):p[k].write(v.T.astype('f4').tobytes())
def draw(m,M,cut=0):
 mat(prog,'model',M);prog['cut'].value=float(cut);m.render()
def car(i,M,travel=0,cut=0):
 draw(models[i],M,cut)
 for x in (-.754,.754):
  for y in (-1.365,1.365):
   if y*cut>=0:draw(wheel,M@trans(x,y,.326)@rot(-travel/.321,0))
def clamp(x):return min(1,max(0,x))
def ease(x):return .5-.5*cos(pi*clamp(x))
def shot(t):
 if t<.95:return (1.13-t*.45,3.85-.23*t,.81),(.47,2.37,.621),58,-.061
 if t<2.22:
  a=t-.95;return (1.98-a*.97,5.66+a*.82,1.37-a*.51),(0,.8,.75),59,.043-.05*a
 if t<3.71:
  a=t-2.22;return (-1.55-a*.88,-4.64-a*.97,.42+a*.32),(0,-1.45+.68*a,.667),63,-.052
 if t<5.19:
  a=t-3.71;return (3.74+.85*a,-1.6+3.1*a,.53+.32*a),(.4,.15+a*.65,.53),67,.084-.095*a
 if t<6.69:
  a=t-5.19;return (-2.56+1.7*a,-6.6,2.28+1.5*a),(0,2.3,.35),65,-.05+.03*a
 if t<9.45:
  a=t-7.74;return (1.26-1.4*a,-5.36+1.95*a,9.6-1.89*a),(0,1.83-a*1.85,.38),64,.054*a
 if t<10.51:
  a=t-9.45;return (-2.75+a*1.57,6.34,.85+.16*a),(0,1,.78),62,-.068
 if t<11.48:
  a=t-10.51;return (-.9+a*.84,-6.54,2.3+2.44*a),(0,3.12,.62),64,.031
 if t<13.9:
  a=t-11.99;return (-3.48+a*2.16,10.72-a*1.4,5.15-a*2.24),(0,1.67-1.23*a,.61),59,-.072+.057*a
 if t<14.75:
  a=t-13.9;return (2.78+a*2.46,3.98-a*3.26,.62),(.52,1.42,.53),58,.082
 if t<16.27:
  a=t-14.75;return (3.05-a*1.68,-7.44,1.48-.36*a),(0,-.77,.69),57,-.041
 a=ease((t-16.27)/3.08);return (-3.44+2.6*a,7.3-.94*a,1.66-.86*a),(0,.63,.81),58,-.04+.04*a

def layer(text,size,spacing):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size);a=Image.new('L',(w,round(size*1.5)));d=ImageDraw.Draw(a);x=(w-sum(f.getlength(c)+spacing for c in text)+spacing)/2
 for c in text:d.text((x,0),c,font=f,fill=255);x+=f.getlength(c)+spacing
 return np.asarray(a)
labels=[layer(*x) for x in [('TOYOTA',34,16),('CHASER',165,-8),('JZX100   /   TOURER V',33,6),('1JZ-GTE',77,-2),('HAVAL',45,7),('GEELY',45,7),('КАК НОВЫЙ.',105,-3)]]
def label(a,i,y,alpha,c=(249,244,253)):
 l=labels[i];b=a[y:y+len(l)];mask=(l*(clamp(alpha)/255.)).astype('f4')[:,:,None];shadow=cv2.GaussianBlur(cv2.dilate(l,np.ones((9,9),np.uint8)),(17,17),4)
 b[:]=b*(1-shadow[:,:,None]*(.82*clamp(alpha)/255.))*(1-mask)+mask*np.float32(c)

def project(vp,P):
 p=vp@[*P,1.];return (int(w*.5*(1+p[0]/p[3])),int(h*.5*(1-p[1]/p[3]))) if p[3]>.1 else (-4000,-4000)
rng=np.random.default_rng(251);debris=[(rng.choice([-1,1])*rng.uniform(1,7),rng.uniform(-5,4),rng.uniform(1,8),rng.random()*.09,rng.uniform(.4,1.4)) for _ in range(190)]

def frame(t):
 e,aim,fov,roll=shot(t);a=t-(7.74 if t<9.7 else 11.99);kind=1 if t<9.7 else 2
 shake=exp(-max(0,a)*6) if a>=0 else 0
 vp=camera(e,aim,fov-5*shake,roll+.048*shake*sin(81*a));light=clamp((t-.945)*35)
 speedtime=max(0,t-2.22);travel=11*min(speedtime,1)**2+22*max(0,speedtime-1)
 for hit in [7.74,11.99]:
  v=t-hit;travel-=16*max(0,min(v+.48,1.58))
 # Slow motion for the impact. Keep both halves in view before they fall behind.
 dy=3.315-a*6 if -.48<=a<=1.1 else (6.195-22*(a+.48) if a<0 else -3.285-22*(a-1.1))
 dx=min(2.8,max(0,-a)*1.32)*(1 if kind==1 else -1)
 fb.clear();ctx.disable(gl.DEPTH_TEST);mat(sky,'inv',np.linalg.inv(vp));mat(prog,'vp',vp)
 for p in [prog,sky]:p['eye'].value=tuple(e);p['travel'].value=travel;p['lights'].value=light
 sky['rival'].value=(dx,dy);bg.render(vertices=3);ctx.enable(gl.DEPTH_TEST);draw(road,trans(0,-(travel%9)))
 car(0,trans(0,0,.005*sin(61*t)*light)@rot(.005*sin(28*t)*light,0),travel)
 if -2.7<a<1.85:
  for k in (-1,1):
   u=max(0,a);angle=(-pi/2 if kind==1 else pi/2);b=k*(1 if kind==1 else -1)
   M=trans(dx+b*(.14*(u>0)+u*3.35),dy+u*2.32,max(0,3.11*u-2.06*u*u))@rot(angle+b*.52*u)@rot(k*u*1.21,0)@rot(b*1.38*u,1)
   car(kind,M,t*1.32,k)
 im=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape(h,w,3)[::-1].copy()
 if 0<a<1.5:
  for j,(x,y,z,delay,life) in enumerate(debris):
   u=a-delay
   if not 0<u<life:continue
   def particle(b):return project(vp,(x*b+.45*np.sign(x),dy-.8+y*b,.58+z*b-5.35*b*b))
   point=particle(u);tail=particle(u-.044)
   if j%4:cv2.line(im,point,tail,(255,176+j%80,73),2+j%4,cv2.LINE_AA)
   else:cv2.fillConvexPoly(im,np.array([point,tail,(point[0]+12,point[1]-9)],np.int32),[(252,68,31),(17,19,34),(233,242,253)][j%3])
 if e[1]>2.41 and light and (a<-.95 or a>1.06):
  for k in (-1,1):
   x,y=project(vp,(k*.58,2.411,.622));cv2.ellipse(im,(x,y),(67,4),0,0,360,(197,238,255),-1,cv2.LINE_AA)
 small=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);br=cv2.subtract(small,(148,148,148,0));glow=cv2.GaussianBlur(br,(0,0),5)
 im=cv2.addWeighted(im,1,cv2.resize(glow,(w,h)),.79,0)
 flash=max(shake**5,exp(-abs(t-.97)*24)*.54);im=cv2.convertScaleAbs(im,alpha=1-.63*flash,beta=200*flash)
 if t<.95:label(im,3,264,clamp(t*12)*clamp((.95-t)*9))
 if .95<=t<2.22:
  alpha=min((t-.95)*12,(2.22-t)*10);label(im,0,309,alpha);label(im,1,344,alpha);label(im,2,562,alpha)
 if -.94<a<-.04:label(im,3+kind,318,min((a+.94)*11,(-.04-a)*11))
 if t>16.27:
  alpha=(t-16.27)*4;label(im,6,371,alpha);label(im,2,533,alpha)
 if t>18.98:im=cv2.convertScaleAbs(im,alpha=clamp((19.37-t)/.39))
 return im

mix();n=int(19.3745*fps+.99)
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r',str(fps),'-i','-','-i','build/mix.wav','-c:v','libx264','-preset','fast','-crf','19','-maxrate','13M','-bufsize','23M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','build/Chaser100.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE);thumbs=[]
for i in range(n):
 im=frame(i/fps);p.stdin.write(im.tobytes())
 if i in (10,49,88,133,193,222,238,246,264,302,348,367,377,397,455,530):thumbs.append(cv2.resize(im,(288,512),interpolation=cv2.INTER_AREA))
 if i%60==0:print(i,'/',n,flush=True)
p.stdin.close();assert p.wait()==0
Image.fromarray(np.vstack([np.hstack(thumbs[i:i+4]) for i in range(0,16,4)])).save('build/check.jpg',quality=94)
