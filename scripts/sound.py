import numpy as np, subprocess, wave

def mix():
 rate=44100
 raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i','assets/track.m4a','-f','f32le','-ar',str(rate),'-ac','2','-'])
 music=np.frombuffer(raw,'<f4').reshape(-1,2);t=np.arange(len(music))/rate
 rng=np.random.default_rng(100);noise=rng.normal(size=len(t));pi=np.pi
 def env(at,decay):return np.where(t>=at,np.exp(-np.maximum(0,t-at)/decay),0)
 def low(n):return np.convolve(noise,np.ones(n)/np.sqrt(n),'same')
 rpm=np.interp(t,[0,.93,1.15,1.57,1.9,2.5,3.66,4,5.2,5.39,7.74,8.4,10.5,11.99,13,15.6,16.15,19.38],[0,180,1950,1100,900,4300,6400,4100,6900,4450,6600,3200,6400,6900,3800,6800,3100,900]);phase=np.cumsum(rpm/20*2*pi/rate)
 engine=sum(np.sin(phase*i+.15*np.sin(phase*.333))/(i**.97) for i in range(1,8))+.49*np.sin(phase*.5)+.26*low(14)
 s=engine*np.interp(t,[0,.92,1.07,1.82,2.3,3.55,6.45,15.44,17.5,19.36],[0,0,.22,.109,.16,.11,.06,.069,.092,0])
 s+=.105*env(.12,.05)*noise+((t>.21)&(t<.97))*(.035*noise+.09*np.sin(2*pi*185*t+3*np.sin(49*t)))*(.73+.27*np.cos(49*t))
 for at in [7.74,11.99]:
  x=t-at;s+=env(at,.25)*(.42*low(53)+.38*np.sin(2*pi*(80*x-45*x*x)))+.16*env(at,.097)*noise
  for j in range(32):s+=.045*env(at+rng.random()*.43,.117)*np.sin(rng.uniform(2800,18000)*x)
 for at in [2.22,3.71,5.19,7.74,10.51,11.99,14.75,16.27]:s+=.063*low(19)*np.exp(-((t-at+.031)/.114)**2)
 output=np.tanh(music*.91+s[:,None])*np.clip((t[-1]-t[:,None])/.13,0,1)
 with wave.open('build/mix.wav','wb') as f:
  f.setparams((2,2,rate,0,'NONE','NONE'));f.writeframes((output*32200).astype('<i2').tobytes())
