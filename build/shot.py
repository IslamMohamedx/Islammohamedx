import asyncio, sys, os, mimetypes
from playwright.async_api import async_playwright
S='/home/claude/studio'
async def main(lang='en', mobile=False, click=None, out='/tmp/st.png', full=False, filt=None, pg='home'):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx=await b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1366,'height':900}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
        page=await ctx.new_page()
        url='https://ctrlsolutions-eg.com/' + ('ar/' if lang=='ar' else '') + ('services/video-production/' if pg=='svc' else '')
        fname=(f'svc_{lang}' if pg=='svc' else lang)
        async def handle(route):
            u=route.request.url
            if u.split('?')[0] in (url,):
                await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=open(f'{S}/preview/{fname}.html',encoding='utf-8').read())
            elif '/assets/studio/' in u:
                path=S+'/site'+u.split('ctrlsolutions-eg.com')[1].split('?')[0]
                if os.path.exists(path):
                    await route.fulfill(status=200, content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream', body=open(path,'rb').read())
                else: await route.fulfill(status=404, body='')
            else:
                await route.continue_()
        await page.route('**/*', handle)
        await page.goto(url, wait_until='domcontentloaded')
        await page.wait_for_timeout(1500)
        await page.evaluate("document.documentElement.style.scrollBehavior='auto'; const el=document.getElementById('studio'); window.scrollTo(0, el.getBoundingClientRect().top+scrollY-(innerWidth<700?84:118))")
        await page.wait_for_timeout(2500)
        if filt:
            await page.click(f'.st-chip[data-f="{filt}"]'); await page.wait_for_timeout(1500)
        if click:
            await page.click(f'.st-card[data-slug="{click}"]'); await page.wait_for_timeout(4000)
        await page.screenshot(path=out, full_page=False)
        errs=await page.evaluate("[...document.querySelectorAll('.st-card.is-playing')].length")
        print('playing previews:', errs)
        await b.close()
args=dict(a.split('=',1) for a in sys.argv[1:])
asyncio.run(main(lang=args.get('lang','en'), mobile=args.get('mobile')=='1', click=args.get('click'), out=args.get('out','/tmp/st.png'), filt=args.get('filt'), pg=args.get('pg','home')))
