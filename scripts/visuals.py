VERT='''#version 330
uniform mat4 vp,model;
in vec3 p,color;in float material;
out vec3 pos,base;out float mat,localY;
void main(){pos=(model*vec4(p,1)).xyz;localY=p.y;base=color;mat=material;gl_Position=vp*vec4(pos,1);}
'''
FRAG='''#version 330
uniform vec3 eye;uniform float cut,lights,travel;
in vec3 pos,base;in float mat,localY;out vec4 outColor;
void main(){
 vec3 n=normalize(cross(dFdx(pos),dFdy(pos))),v=normalize(eye-pos);
 if(cut*localY<0.)discard;
 vec3 r=reflect(-v,n);float fres=pow(1.-clamp(dot(n,v),0.,1.),3.);
 float strip=pow(max(cos(pos.y*.85+travel*.85+2.5*r.y),0.),15.);
 vec3 blue=vec3(.14,.64,1.),pink=vec3(1.,.125,.24);
 vec3 env=mix(blue,pink,.5+.5*r.x)*(.14+.37*abs(r.x)+.28*strip);
 env+=vec3(.76,.89,1.)*smoothstep(.67,.68,r.z)*(.45+.45*strip);
 env+=pink*.77*exp(-55.*abs(r.z-.14));
 vec3 paint=base*(vec3(.48,.54,.69)+max(0.,n.z)*.205+max(0.,dot(n,normalize(vec3(-.6,.5,1.))))*.24);
 paint+=base*(blue*max(0.,-n.x)+pink*max(0.,n.x))*.52;
 vec3 c=paint*.73;
 if(mat>.5)c=env*.91+base*.31;
 if(mat>1.5)c=paint+env*(.135+fres*.58)+strip*.104;
 if(mat>2.5)c=base*.29+env*(.31+.41*fres)+strip*.063;
 if(mat>3.5)c=mix(base*.23,base*1.45,lights);
 if(mat>4.5)c=base*(.67+.56*lights);
 if(mat>5.5)c=base*1.27;
 if(mat>6.5)c=base;
 c=mix(c,vec3(.28,.18,.37),smoothstep(12.,90.,length(eye-pos))*.92);
 outColor=vec4(c,1.);}
'''
SKYVERT='''#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,.999999,1.);}
'''
SKY='''#version 330
in vec2 uv;out vec4 outColor;uniform mat4 inv;uniform vec3 eye;uniform float travel,lights;uniform vec2 rival;
float hash(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
vec3 skyline(vec3 d){
 float a=atan(d.x,abs(d.y)+.0001);float y=d.z;float horizon=exp(-max(y,0.)*4.);
 vec3 col=mix(vec3(.023,.016,.098),vec3(.81,.18,.34),horizon);
 float sun=length(vec2(sin(a+.046)*sqrt(1.-y*y),y-.218));
 col+=vec3(.95,.21,.059)*exp(-sun*8.);
 if(sun<.134 && (y>.215 || fract(y*78.)>.22))col=mix(vec3(1.,.22,.085),vec3(1.,.94,.69),smoothstep(.08,.355,y));
 for(int i=0;i<3;i++){
  float j=float(i),x=a*(23.-5.*j)+j*31.+.003*travel*sign(d.x);float seed=hash(vec2(floor(x),j));float top=.036+(.145-.032*j)*seed+.09*abs(sin(a*2.));
  if(y<top){col=vec3(.23,.087,.246)-j*vec3(.09,.025,.053)+y*.19;
   vec2 cell=vec2(x*7.,y*154.);float h=hash(floor(cell));
   if(h>.71 && fract(cell.y)<.38 && fract(cell.x)<.62)col+=mix(vec3(.16,.49,.68),vec3(.93,.45,.23),seed)*h;
   if(fract(x)>.957)col+=vec3(.19,.09,.18);
   if(seed>.72 && top-y<.002)col+=vec3(.99,.1,.26);
  }
 }
 return col;
}
void main(){vec4 q=inv*vec4(uv*2.-1.,1.,1.);vec3 d=normalize(q.xyz/q.w-eye);vec3 col;
 if(d.z>=-.0001)col=skyline(d);else{
  float dist=-eye.z/d.z;vec2 p=eye.xy+d.xy*dist;vec2 u=p+vec2(0,travel);
  float grit=hash(floor(u*vec2(95.,16.)));float glint=hash(floor(u*vec2(2.7,25.)));
  col=vec3(.049,.057,.116)+grit*.016+vec3(.078,.033,.063)*glint*max(0.,.95-abs(d.z));
  col+=vec3(.14,.064,.078)*exp(-abs(p.x)*.77)*(.56+glint);
  float side=abs(p.x);
  col+=mix(vec3(.08,.48,1.),vec3(1.,.046,.18),step(0.,p.x))*exp(-abs(side-5.3)*.63)*(.24+.42*glint);
  if((abs(side-1.88)<.064 && mod(u.y,6.)<2.7)||abs(side-5.27)<.082)col+=vec3(.44,.46,.51);
  if(abs(side-5.57)<.046)col+=vec3(1.,.36,.068);
  float ao=length(max(abs(p)-vec2(.77,2.09),vec2(0.)));
  col*=.16+.84*smoothstep(0.,.63,ao);
  float ro=length(max(abs(p-rival)-vec2(2.32,.83),vec2(0.)));col*=.34+.66*smoothstep(0.,.68,ro);
  col+=vec3(.33,.65,.88)*lights*exp(-abs(side-.63)*2.3-abs(p.y-3.25)*.55)*(.49+grit*.55)*smoothstep(2.22,2.63,p.y);
  col+=vec3(.69,.012,.052)*lights*exp(-abs(side-.61)*2.7-abs(p.y+2.85)*.83)*smoothstep(2.25,2.66,-p.y);
  col=mix(col,vec3(.15,.075,.23),smoothstep(21.,118.,dist));
 }outColor=vec4(col,1.);}
'''
