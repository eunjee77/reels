import subprocess, numpy as np, cv2
W,H,FPS=1080,1920,30
U='/mnt/user-data/uploads/'
V1,V2=U+'d7a12935-1000073165.mp4',U+'630bd3f0-1000073211.mp4'
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','montage.mp4'],stdin=subprocess.PIPE)
def vid(src,a,b,sp=1.0,blur=None):
    d=(b-a)/sp; n=int(round(d*FPS))
    vf=f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setpts=PTS/{sp},fps={FPS}'
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',src,'-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    for i in range(n):
        f=fr[min(i,len(fr)-1)]
        if blur:
            x0,y0,x1,y1=blur; f=f.copy(); r=f[y0:y1,x0:x1]
            sm=cv2.resize(r,None,fx=0.1,fy=0.1,interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),3)
            f[y0:y1,x0:x1]=cv2.resize(sm,(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR)
        enc.stdin.write(f.tobytes())
def img(path,d,z0,z1,fx,fy):
    im=cv2.imread(path); h,w=im.shape[:2]; n=int(round(d*FPS)); base=max(W/w,H/h)
    for i in range(n):
        p=i/max(1,n-1); p=p*p*(3-2*p); z=base*(z0+(z1-z0)*p)
        M=np.float32([[z,0,W/2-fx*w*z],[0,z,H/2-fy*h*z]])
        M[0,2]=min(0,max(W-w*z,M[0,2])); M[1,2]=min(0,max(H-h*z,M[1,2]))
        enc.stdin.write(cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
vid(V1,0.0,2.5); vid(V1,2.5,4.6,1.05)
img(U+'433a5712-image.jpg',2.0,1.0,1.1,0.5,0.55); img(U+'c4005282-image.jpg',1.5,1.08,1.0,0.5,0.55)
img('inbody_board.jpg',4.0,1.0,1.04,0.5,0.55)
vid(V2,9.0,16.0,1.75,(600,0,1080,980)); vid(V2,16.0,18.0,1.0,(600,0,1080,980))
enc.stdin.close(); enc.wait()
