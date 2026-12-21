import subprocess, numpy as np, cv2
W,H,FPS=1080,1920,30
U='/mnt/user-data/uploads/'
V1,V2,V3=U+'e20a3e7a-1000072300.mp4',U+'4a5df5e1-1000072301.mp4',U+'49941bbf-1000072304.mp4'
P_BOT,P_PLAN,P_SELF=U+'e0f3fe3c-image.jpg',U+'1eeec6b1-image.jpg',U+'15a44483-image.jpg'
segs=[('v',V3,7.4,2.5),('v',V1,0.0,1.8),('v',V2,2.6,2.4),('i',P_BOT,(1.0,1.12,0.5,0.55),2.5),
      ('i',P_SELF,(1.05,1.0,0.5,0.45),2.5),('i',P_PLAN,(1.0,1.06,0.5,0.7),2.8),('v',V2,0.0,2.4)]
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','montage.mp4'],stdin=subprocess.PIPE)
cuts=[];t=0
for kind,src,a,d in segs:
    n=int(round(d*FPS)); cuts.append(round(t,3)); t+=n/FPS
    if kind=='v':
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',src,'-t',str(d),'-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
        fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
        for i in range(n): enc.stdin.write(fr[min(i,len(fr)-1)].tobytes())
    else:
        im=cv2.imread(src); h,w=im.shape[:2]
        z0,z1,fx,fy=a
        base=max(W/w,H/h)
        for i in range(n):
            p=i/(n-1); p=p*p*(3-2*p); z=base*(z0+(z1-z0)*p)
            cx,cy=fx*w,fy*h
            M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
            # keep inside
            M[0,2]=min(0,max(W-w*z,M[0,2])); M[1,2]=min(0,max(H-h*z,M[1,2]))
            enc.stdin.write(cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
enc.stdin.close(); enc.wait(); print(cuts, round(t,2))
