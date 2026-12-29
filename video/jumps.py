"""Finds pictures that differ from the one before much more than their neighbours do: jumps.py clip.mp4 ...   (small grey pictures, mean and 99th percentile of the difference)"""
import sys,subprocess,numpy as np
for f in sys.argv[1:]:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,180,320).astype(np.int16);d=np.abs(np.diff(a,axis=0)).mean((1,2));lum=a.mean((1,2))
    med=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))]);bad=[(round((i+1)/60,2),round(float(d[i]),1),round(float(med[i]),1)) for i in range(len(d)) if d[i]>2.2*med[i]+1.2]
    print(f.split('/')[-1],len(a),'frames; mean step %.1f, largest %.1f at %.2fs; brightness %.0f..%.0f'%(d.mean(),d.max(),(d.argmax()+1)/60,lum.min(),lum.max()),'| jumps (s, step, usual):',bad[:12] or 'none')
