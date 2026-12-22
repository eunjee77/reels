import subprocess, numpy as np
W,H,FPS=1080,1920,30
V1='/mnt/user-data/uploads/1000072621.mp4'; V2='/mnt/user-data/uploads/fc8a85b6-1000072626.mp4'
segs=[(V1,3.2,6.2,1.5,1.18),(V1,6.2,10.7,1.5,1.18),(V1,10.7,13.7,1.0,1.0),(V1,14.0,17.0,1.0,1.0),(V1,17.2,21.2,4/3,1.0),(V2,0.0,2.8,1.0,1.0)]
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','montage.mp4'],stdin=subprocess.PIPE)
t=0;cuts=[]
for src,a,b,sp,z in segs:
    d=(b-a)/sp; n=int(round(d*FPS)); cuts.append(round(t,2)); t+=n/FPS
    vf=f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
    if z>1: vf+=f',crop=iw/{z}:ih/{z}:iw-ow:ih-oh,scale={W}:{H}'
    vf+=f',setpts=PTS/{sp},fps={FPS}'
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',src,'-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    for i in range(n): enc.stdin.write(fr[min(i,len(fr)-1)].tobytes())
enc.stdin.close(); enc.wait(); print(cuts, round(t,2))
