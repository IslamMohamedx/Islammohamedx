import asyncio, sys
from playwright.async_api import async_playwright
BASE='https://ctrlsolutions-eg.com'
CASES=[('/', False, 'en_d'), ('/ar/', True, 'ar_m'), ('/services/video-production/', False, 'svc_en_d'), ('/ar/services/video-production/', True, 'svc_ar_m')]
async def run(p, path, mobile, tag):
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx=await b.new_context(**(dict(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True) if mobile else dict(viewport={'width':1366,'height':900})))
    page=await ctx.new_page()
    errs=[]; bad=[]
    page.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    page.on('pageerror', lambda e: errs.append('pageerror: '+str(e)))
    page.on('response', lambda r: bad.append(f'{r.status} {r.url}') if r.status>=400 and 'ctrlsolutions-eg.com' in r.url else None)
    await page.goto(BASE+path, wait_until='load', timeout=60000)
    await page.evaluate("document.documentElement.style.scrollBehavior='auto'; const el=document.getElementById('studio'); window.scrollTo(0, el.getBoundingClientRect().top+scrollY-(innerWidth<700?84:118))")
    await page.wait_for_timeout(4000)
    info=await page.evaluate("""() => {
      const st=document.getElementById('studio');
      const vis=[...st.querySelectorAll('.st-grid li')].filter(li=>!li.hidden).length;
      const all=st.querySelectorAll('.st-grid li').length;
      const playing=[...st.querySelectorAll('.st-card video')].filter(v=>!v.paused && v.readyState>=2).length;
      const imgsBroken=[...st.querySelectorAll('.st-card img')].filter(i=>i.complete && i.naturalWidth===0).length;
      const more=st.querySelector('.st-more'); 
      return {all, vis, playing, imgsBroken, moreShown: more? !more.hidden : null, cols: getComputedStyle(st.querySelector('.st-grid')).gridTemplateColumns.split(' ').length}
    }""")
    await page.screenshot(path=f'/tmp/live_{tag}.png')
    # open a self-hosted reel in the player
    card=page.locator('.st-card[data-kind="video"]').first
    await card.click()
    await page.wait_for_timeout(3500)
    pl=await page.evaluate("""() => { const d=document.getElementById('vbox'); const v=d.querySelector('video'); return {open:d.open, hasVideo:!!v, ready: v? v.readyState:null, t: v? +v.currentTime.toFixed(2):null, cap: d.querySelector('.vbox-cap b').textContent} }""")
    await page.screenshot(path=f'/tmp/live_{tag}_player.png')
    await page.keyboard.press('Escape'); await page.wait_for_timeout(500)
    # open a Facebook / Instagram embed
    emb=page.locator('.st-card[data-kind="fb"], .st-card[data-kind="ig"]').first
    await emb.click(); await page.wait_for_timeout(4000)
    em=await page.evaluate("""() => { const d=document.getElementById('vbox'); const f=d.querySelector('iframe'); return {open:d.open, iframe: f? f.src.slice(0,70):null} }""")
    await page.keyboard.press('Escape')
    print(tag, info, '| player', pl, '| embed', em)
    if errs: print('   console errors:', errs[:6])
    if bad: print('   HTTP errors:', bad[:6])
    await b.close()
async def main():
    async with async_playwright() as p:
        for c in CASES:
            try: await run(p, *c)
            except Exception as e: print(c[2], 'FAILED', str(e)[:300])
asyncio.run(main())
