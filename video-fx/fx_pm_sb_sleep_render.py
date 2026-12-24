import asyncio,base64,subprocess
from playwright.async_api import async_playwright
FPS=30;DUR=24.5;N=int(DUR*FPS)
async def m():
  ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','SB_수면부스터_곧출시_릴스.mp4'],stdin=subprocess.PIPE)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await b.new_page()
    await pg.goto('file:///home/claude/work31/sb.html');await pg.wait_for_function('window.__ready&&__ready()')
    for i in range(N):
      u=await pg.evaluate(f'(__draw({i/FPS}),document.getElementById("cv").toDataURL("image/jpeg",.93))');ff.stdin.write(base64.b64decode(u.split(',')[1]))
    await b.close()
  ff.stdin.close();ff.wait()
asyncio.run(m())
