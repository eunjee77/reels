import subprocess, numpy as np, cv2
W,H,FPS=1080,1920,30
V='/mnt/user-data/uploads/cba19076-1000072426.mp4'; IMG=cv2.imread('/mnt/user-data/uploads/f8a94eb8-image.png')
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','montage.mp4'],stdin=subprocess.PIPE)
def clean(f):
    y0,y1,x0,x1=110,310,20,1060
    roi=f[y0:y1,x0:x1]; sm=cv2.resize(roi,None,fx=0.25,fy=0.25,interpolation=cv2.INTER_AREA)
    m=np.zeros(sm.shape[:2],np.uint8); m[6:-6,4:-4]=255
    sm=cv2.inpaint(sm,m,5,cv2.INPAINT_TELEA); sm=cv2.GaussianBlur(sm,(0,0),2)
    out=f.copy(); out[y0:y1,x0:x1]=cv2.resize(sm,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC); return out
def vid(a,d,cl=False):
    n=int(round(d*FPS))
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',V,'-t',str(d+0.2),'-vf',f'scale={W}:{H},fps={FPS}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    for i in range(n):
        f=fr[min(i,len(fr)-1)]
        enc.stdin.write((clean(f) if cl else f).tobytes())
def view(c0,c1,w0,w1,d):
    n=int(round(d*FPS))
    for i in range(n):
        p=i/max(1,n-1); p=p*p*(3-2*p)
        cx=c0[0]+(c1[0]-c0[0])*p; cy=c0[1]+(c1[1]-c0[1])*p; vw=w0+(w1-w0)*p; z=W/vw
        M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
        f=cv2.warpAffine(IMG,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(247,250,250))
        b=cv2.GaussianBlur(f,(0,0),2); f=cv2.addWeighted(f,1.5,b,-0.5,0)
        enc.stdin.write(f.tobytes())
vid(0,2.5,True); vid(2.5,3.5); vid(6.0,4.0)
view((734,560),(734,520),470,440,1.3)      # 측면 카드 (무릎 8°)
view((1140,470),(1140,450),300,290,1.1)    # 후면 왼쪽 (라운드 숄더 20°)
view((1140,450),(1300,470),290,340,1.2)    # 오른쪽으로 패닝 (척추 측만 36°)
vid(10.0,1.4)
enc.stdin.close(); enc.wait()
