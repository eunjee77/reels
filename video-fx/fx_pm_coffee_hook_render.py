import asyncio,base64,subprocess
from playwright.async_api import async_playwright
FPS=30;N=330;OUT='파워칵테일_커피대신한잔_이펙트.mp4'
async def m():
  ff=subprocess.Popen(['ffmpeg','-v','error','-y','-i','clean.mp4','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-i','/mnt/user-data/uploads/80be312b-1000073590.mp4',
   '-filter_complex','[0:v][1:v]overlay=0:0:eof_action=repeat[v]','-map','[v]','-map','2:a?','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','copy','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await b.new_page()
    await pg.goto('file:///home/claude/work33/ov.html');await pg.wait_for_timeout(300)
    for i in range(N):
      u=await pg.evaluate(f'(__draw({i/FPS}),document.getElementById("cv").toDataURL("image/png"))');ff.stdin.write(base64.b64decode(u.split(',')[1]))
    await b.close()
  ff.stdin.close();ff.wait()
asyncio.run(m())
