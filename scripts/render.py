from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,os,subprocess
W,H,FPS,D=540,960,24,19.35
os.makedirs('build',exist_ok=True)
photo=Image.open('assets/chaser-reference.png').convert('RGB')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def ft(n):return ImageFont.truetype(font,n)
def cover(im,w,h):
 s=max(w/im.width,h/im.height);im=im.resize((int(im.width*s),int(im.height*s)),Image.Resampling.LANCZOS);return im.crop(((im.width-w)//2,(im.height-h)//2,(im.width+w)//2,(im.height+h)//2))
def title(d,y,s,n,col=(245,245,240)):
 f=ft(n);b=d.textbbox((0,0),s,font=f,stroke_width=2);d.text(((W-b[2]+b[0])//2,y),s,font=f,fill=col,stroke_width=2,stroke_fill=(0,0,0))
def frame(t):
 im=Image.new('RGBA',(W,H),(8,14,24,255));d=ImageDraw.Draw(im,'RGBA')
 for y in range(0,H,5):d.line((0,y,W,y),fill=(255,255,255,7))
 for i in range(7):
  y=(i*139+int(t*140))%H;d.line((0,y,W,y-130),fill=(40,220,230,25),width=2)
 d.text((22,25),'TOURER V / JZX100',font=ft(13),fill=(155,205,210))
 if t<4.5:
  title(d,190,'JAPAN • 1990s',23,(75,230,237));title(d,285,'CHASER',64);title(d,365,'JZX100',45,(110,238,240));title(d,465,'THE LEGEND WAKES UP',19)
  for x in range(-600,1200,90):d.line((270,590,x,H),fill=(57,204,218,70))
  for y in range(610,H,30):d.line((0,y,W,y),fill=(57,204,218,45))
 elif t<8:
  title(d,120,'KEY IN',22,(89,233,238));title(d,170,'IGNITION',50)
  cx,cy=270,570;d.arc((cx-130,cy-130,cx+130,cy+130),190,350,fill=(64,226,233),width=8);a=math.radians(210+min(110,(t-4.5)*33));d.line((cx,cy,cx+110*math.cos(a),cy+110*math.sin(a)),fill=(255,70,88),width=7);title(d,745,'2JZ • READY',28)
 else:
  crop=cover(photo,480,285);card=Image.new('RGBA',(510,315),(25,220,231,255));card.alpha_composite(crop.convert('RGBA'),(15,15));skew=card.transform((510,315),Image.Transform.QUAD,(8,12,495,26,482,300,22,288),Image.Resampling.BICUBIC)
  glow=Image.new('RGBA',(W,H));ImageDraw.Draw(glow).polygon([(15,360),(520,375),(505,680),(30,660)],fill=(30,210,227,105));im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(28)));im.alpha_composite(skew,(15,330));d=ImageDraw.Draw(im,'RGBA')
  if t<11.6:title(d,105,'ONE START. TWO TONNES',36)
  elif t<15.8:
   title(d,70,'THEY FOLD.',48,(255,88,105));title(d,130,'IMPACT SIMULATION',18)
   for x,c in ((28,(226,67,75,220)),(385,(45,154,195,220))):
    y=720+int(8*math.sin(t*9));d.polygon([(x,y+20),(x+35,y),(x+115,y),(x+130,y+25),(x+112,y+53),(x+18,y+51)],fill=c);d.polygon([(x+47,y+5),(x+92,y+5),(x+106,y+21),(x+34,y+21)],fill=(125,220,230,200))
   for i in range(16):
    a=i*math.tau/16+t*4;r=30+90*((t*3+i*.13)%1);x=270+math.cos(a)*r;y=760+math.sin(a)*r;d.ellipse((x-3,y-3,x+3,y+3),fill=(255,207,103,210))
   title(d,830,'STUNT • CGI',16)
  else:title(d,90,'STILL RUNNING.',39,(89,232,239));title(d,145,'CHASER 100',34);title(d,730,'THE LEGEND STAYS INTACT',17)
 d.text((22,925),'TOKYO NIGHT RUN',font=ft(12),fill=(130,175,180))
 if any(abs(t-b)<.055 for b in (7.74,11.99)):im=Image.alpha_composite(im,Image.new('RGBA',(W,H),(255,255,255,105)))
 return im.convert('RGB')
for i in range(round(D*FPS)):
 frame(i/FPS).save(f'build/f-{i:04}.jpg',quality=88)
 if i%96==0:print('frames',i,flush=True)
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','warning','-framerate',str(FPS),'-i','build/f-%04d.jpg','-i','assets/track.m4a','-t',str(D),'-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','build/toyota-chaser-jzx100-tiktok.mp4'],check=True)
