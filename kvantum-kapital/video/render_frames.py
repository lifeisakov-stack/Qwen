import asyncio,sys,time
from playwright.async_api import async_playwright
a,b=int(sys.argv[1]),int(sys.argv[2])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await br.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file://'+sys.argv[3]+''); await pg.wait_for_timeout(500)
        t=time.time()
        for f in range(a,b):
            await pg.evaluate(f'render({f})'); await pg.screenshot(path=f'fr/{f:05d}.jpg',type='jpeg',quality=92)
            if f%200==0: print(f,round(time.time()-t),flush=True)
        await br.close()
asyncio.run(main())
