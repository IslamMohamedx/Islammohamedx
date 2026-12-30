import json, html
B='/assets/studio/v/'
ORIGIN='https://ctrlsolutions-eg.com'
IG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1.1" fill="currentColor" stroke="none"/></svg>'
FB='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6V21h3.1Z"/></svg>'
PLAY='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.2-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5Z"/></svg>'
LEFT='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg>'
RIGHT='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>'
X='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>'
# slug, kind, src, link, cat, views, plat, name_en, label_en, name_ar, label_ar, date, dur, desc_en, desc_ar
R=[
 ('zakharef-357k','fb','1788285285868142','https://www.facebook.com/reel/1788285285868142','talk','357K','fb','Zakharef Al Nasr','Housing project tour, Jordan','زخارف النصر','جولة في مشروع سكني، الأردن',None,None,None,None),
 ('sama-opening','video',B+'sama-opening.mp4','https://www.instagram.com/reel/DaTRGuRs4FH/','talk','332K','ig','Sama Perfumes','Store opening, on camera','سما برفيومز','افتتاح الفرع قدام الكاميرا','2026-07-02',24,'On-camera reel for the opening of the Sama Perfumes store in Heliopolis, Cairo. 332K views on Instagram.','ريل افتتاح فرع سما برفيومز في مصر الجديدة، تقديم قدام الكاميرا. 332 ألف مشاهدة على إنستجرام.'),
 ('prizero-surface','video',B+'prizero-surface.mp4','https://www.instagram.com/reel/DaDuBGWoBVG/','talk','140K','ig','PRIZERO','Surface Laptop 3 review','بريزيرو','ريفيو Surface Laptop 3','2026-06-26',31,'On-camera laptop review reel for PRIZERO Electronics: the Microsoft Surface Laptop 3. 140K views on Instagram.','ريل ريفيو لابتوب Microsoft Surface Laptop 3 لبريزيرو للإلكترونيات قدام الكاميرا. 140 ألف مشاهدة على إنستجرام.'),
 ('euro-brands','video',B+'euro-brands.mp4','https://www.instagram.com/reel/DESlnrfieEH/','film','131K','ig','Euro Brands','Store walkthrough','يورو براندز','جولة في المحل','2025-03-23',37,'Store walkthrough reel for Euro Brands, an original-brands clothing store in Maadi, Cairo. 131K views on Instagram.','ريل جولة في محل يورو براندز للبراندات الأوريجينال في المعادي. 131 ألف مشاهدة على إنستجرام.'),
 ('zakharef-234k','fb','1779668539728922','https://www.facebook.com/reel/1779668539728922','talk','234K','fb','Zakharef Al Nasr','Residential building showcase, Jordan','زخارف النصر','عرض عمارة سكنية، الأردن',None,None,None,None),
 ('dd-china','video',B+'dd-china.mp4','https://www.instagram.com/reel/DhC-CT-IIwd/','talk','118K','ig','DD Perfumes Store','From the factory floor in China','دي دي برفيومز','من قلب المصنع في الصين','2026-12-17',27,'On-camera reel for DD Perfumes Store, shot inside a factory in China. 118K views on Instagram.','ريل لدي دي برفيومز من جوه مصنع في الصين، تقديم قدام الكاميرا. 118 ألف مشاهدة على إنستجرام.'),
 ('prizero-latitude','video',B+'prizero-latitude.mp4','https://www.instagram.com/reel/DZiG_W7kt3c/','talk','100K','ig','PRIZERO','Dell Latitude 5580 review','بريزيرو','ريفيو Dell Latitude 5580','2026-06-13',23,'On-camera laptop review reel for PRIZERO Electronics: the Dell Latitude 5580. 100K views on Instagram.','ريل ريفيو لابتوب Dell Latitude 5580 لبريزيرو للإلكترونيات قدام الكاميرا. 100 ألف مشاهدة على إنستجرام.'),
 ('dd-wholesale','video',B+'dd-wholesale.mp4','https://www.instagram.com/reel/DbS_3m6MM4b/','talk','104K','ig','DD Perfumes Store','Wholesale warehouse tour','دي دي برفيومز','جولة في مخزن الجملة','2026-07-27',26,'On-camera reel for DD Perfumes Store, walking through the wholesale warehouse. 104K views on Instagram.','ريل لدي دي برفيومز، جولة قدام الكاميرا في مخزن الجملة. 104 ألف مشاهدة على إنستجرام.'),
 ('hefny-mix','video',B+'hefny-mix.mp4',None,'talk',None,None,'Mostafa Hefny','Mix or master? Explained','مصطفى حفني','يعني إيه مكس وماستر؟','2026-03-30',37,'On-camera explainer with music producer Mostafa Hefny on the difference between mixing and mastering.','فيديو شرح قدام الكاميرا مع المنتج الموسيقي مصطفى حفني عن الفرق بين المكس والماستر.'),
 ('moez','video',B+'moez.mp4',None,'film',None,None,'El-Moez Street','Cinematic short, vol. 1','شارع المعز','فيلم قصير، الجزء الأول','2025-04-17',49,'Cinematic short film shot on El-Moez Street in historic Cairo, volume 1.','فيلم قصير بطابع سينمائي اتصور في شارع المعز في القاهرة التاريخية، الجزء الأول.'),
 ('zakharef-99k','fb','1666263997800620','https://www.facebook.com/reel/1666263997800620','talk','99K','fb','Zakharef Al Nasr','New project walkthrough, Jordan','زخارف النصر','جولة في مشروع جديد، الأردن',None,None,None,None),
 ('one-day','video',B+'one-day.mp4',None,'talk',None,None,'One Day','Ramadan talk series','يوم واحد','سلسلة رمضان قدام الكاميرا','2025-02-23',28,'Episode from a Ramadan talk series, filmed on camera.','حلقة من سلسلة رمضان، تقديم قدام الكاميرا.'),
 ('freshii','video',B+'freshii.mp4',None,'film',None,None,'Freshii Egypt','Restaurant promo','فريشي مصر','إعلان المطعم','2024-07-12',33,'Promo reel for a Freshii Egypt restaurant.','ريل إعلاني لمطعم فريشي مصر.'),
 ('davinci','video',B+'davinci.mp4',None,'film',None,None,'Da Vinci Art Academy','Academy promo','أكاديمية دافنشي للفنون','إعلان الأكاديمية','2025-04-17',26,'Promo reel for Da Vinci Art Academy, filmed in the studio while a portrait is painted.','ريل إعلاني لأكاديمية دافنشي للفنون، اتصور في الاستوديو وقت رسم بورتريه.'),
 ('hefny-khatwa','ig','DdexLxzIUvT','https://www.instagram.com/reel/DdexLxzIUvT/','music',None,'ig','Mostafa Hefny and Khateeb','Khatwa, a new track','مصطفى حفني وخطيب','تراك خطوة',None,None,None,None),
 ('hefny-newegyptgold','ig','DHjn0-uIEqQ','https://www.instagram.com/reel/DHjn0-uIEqQ/','music',None,'ig','New Egypt Gold','Jingle and sound design','نيو إيجيبت جولد','جينجل وتصميم صوت',None,None,None,None),
 ('hefny-vogue','ig','C_TZ9IKNtKa','https://www.instagram.com/reel/C_TZ9IKNtKa/','music',None,'ig','Vogue Arabia','Original music for a film','فوج العربية','موسيقى أصلية لفيلم',None,None,None,None),
 ('hefny-bas-3ady','ig','Da0klGXqNSM','https://www.instagram.com/reel/Da0klGXqNSM/','music',None,'ig','Mostafa Hefny','Bas 3ady, a new track','مصطفى حفني','تراك بس عادي يعني',None,None,None,None),
]
cats={'talk':0,'film':0,'music':0}
for r in R: cats[r[4]]+=1
TOTALK=sum(float(r[5][:-1]) for r in R if r[5])
def esc(s): return html.escape(s, quote=True)
def block(lang, variant='home'):
    ar = lang=='ar'; narrow = variant=='service'
    t = dict(
      title='أحدث شغل الاستوديو' if ar else 'Latest from the studio',
      sub=('ريلز قدام الكاميرا، وأفلام للبراندات، وموسيقى وصوت عملناهم لعملائنا. أرقام المشاهدات هي الأرقام الحقيقية على إنستجرام وفيسبوك.' if ar else
           'On-camera reels, brand films, and music and sound we made for our clients. View counts are the real numbers on Instagram and Facebook.'),
      total_n='+1.6M' if ar else '1.6M+', total_l='مشاهدة على الريلز اللي هنا' if ar else 'views on the reels below',
      f_all='الكل' if ar else 'All', f_talk='قدام الكاميرا' if ar else 'On camera', f_film='أفلام للبراندات' if ar else 'Brand films', f_music='موسيقى وصوت' if ar else 'Music and sound',
      filt='فلترة الريلز' if ar else 'Filter the reels', views='مشاهدة' if ar else 'views', more='اعرض كل الريلز' if ar else 'Show all reels',
      note='الأرقام من إنستجرام وفيسبوك يوم 30 ديسمبر 2026.' if ar else 'Numbers from Instagram and Facebook on 30 December 2026.',
      follow='تابع ‎@ctrlsolutions.eg' if ar else 'Follow @ctrlsolutions.eg', play='شغّل' if ar else 'Play', player='مشغل الريلز' if ar else 'Reel player',
      close='إغلاق' if ar else 'Close', prev='السابق' if ar else 'Previous', nxt='التالي' if ar else 'Next', opens='بيفتح في مشغل' if ar else 'opens a player')
    o=[]
    if narrow:
        o.append('<div class="st st--narrow" id="studio" data-limit="8">')
        o.append(f'      <div class="st-head"><p class="st-total"><b>{t["total_n"]}</b><span>{t["total_l"]}</span></p></div>')
    else:
        o.append('<div class="work-block st" id="studio" data-limit="12">')
        o.append(f'      <div class="st-head" data-rv>\n        <div><h3 class="work-title">{t["title"]}</h3><p class="work-sub">{t["sub"]}</p></div>\n        <p class="st-total"><b>{t["total_n"]}</b><span>{t["total_l"]}</span></p>\n      </div>')
    o.append(f'      <div class="st-filters" role="group" aria-label="{t["filt"]}">'
             f'<button type="button" class="st-chip" data-f="all" aria-pressed="true">{t["f_all"]} <span>{len(R)}</span></button>'
             f'<button type="button" class="st-chip" data-f="talk" aria-pressed="false">{t["f_talk"]} <span>{cats["talk"]}</span></button>'
             f'<button type="button" class="st-chip" data-f="film" aria-pressed="false">{t["f_film"]} <span>{cats["film"]}</span></button>'
             f'<button type="button" class="st-chip" data-f="music" aria-pressed="false">{t["f_music"]} <span>{cats["music"]}</span></button></div>')
    o.append('      <ul class="st-grid"' + ('' if narrow else ' data-rv') + '>')
    for (slug,kind,src,link,cat,views,plat,ne,le,na,la,date,dur,de,da) in R:
        name = na if ar else ne; label = la if ar else le
        vtxt = f'{views} {t["views"]}' if views else ''
        attrs=[f'type="button"','class="st-card"',f'data-slug="{slug}"',f'data-kind="{kind}"',f'data-src="{esc(src)}"',f'data-name="{esc(name)}"',f'data-label="{esc(label)}"']
        if kind=='video': attrs.append(f'data-prev="{B}{slug}-p.mp4"')
        if link: attrs.append(f'data-link="{esc(link)}"')
        if views: attrs.append(f'data-views="{esc(vtxt)}"')
        attrs.append(f'aria-label="{esc(t["play"])}: {esc(name)}، {esc(label)} ({t["opens"]})"' if ar else f'aria-label="{esc(t["play"])}: {esc(name)}, {esc(label)} ({t["opens"]})"')
        inner=[f'<img src="{B}{slug}.webp" alt="" width="540" height="960" loading="lazy" decoding="async">']
        if kind=='video': inner.append('<video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>')
        if views: inner.append(f'<span class="st-views">{IG if plat=="ig" else FB}{vtxt}</span>')
        inner.append(f'<span class="st-play" aria-hidden="true">{PLAY}</span>')
        inner.append(f'<span class="st-cap"><b><bdi>{esc(name)}</bdi></b><span>{esc(label)}</span></span>')
        o.append(f'<li data-cat="{cat}"><button {" ".join(attrs)}>{"".join(inner)}</button></li>')
    o.append('      </ul>')
    o.append(f'      <div class="st-foot"><p class="st-note">{t["note"]}</p><div class="st-btns"><button type="button" class="btn btn--sm st-more" hidden>{t["more"]} ({len(R)})</button><a class="btn btn--sm" href="https://www.instagram.com/ctrlsolutions.eg/" target="_blank" rel="noopener" data-ev="click_instagram">{t["follow"]}</a></div></div>')
    o.append(f'      <dialog class="vbox" id="vbox" aria-label="{t["player"]}"><div class="vbox-in"><div class="vbox-stage"></div><div class="vbox-bar"><div class="vbox-cap"><b></b><span></span></div><a class="vbox-link" href="#" target="_blank" rel="noopener" hidden></a></div></div>'
             f'<button type="button" class="vbox-x" aria-label="{t["close"]}">{X}</button><button type="button" class="vbox-nav vbox-prev" aria-label="{t["prev"]}">{LEFT}</button><button type="button" class="vbox-nav vbox-next" aria-label="{t["nxt"]}">{RIGHT}</button></dialog>')
    # JSON-LD for self-hosted videos
    graph=[]
    for (slug,kind,src,link,cat,views,plat,ne,le,na,la,date,dur,de,da) in R:
        if kind!='video': continue
        graph.append({"@type":"VideoObject","@id":f"{ORIGIN}/{'ar/' if ar else ''}{'services/video-production/' if narrow else ''}#video-{slug}","name":(f"{na}: {la}" if ar else f"{ne}: {le}"),
            "description":da if ar else de,"thumbnailUrl":f"{ORIGIN}{B}{slug}.webp","uploadDate":f"{date}T12:00:00+02:00","duration":f"PT{dur}S",
            "contentUrl":f"{ORIGIN}{B}{slug}.mp4","inLanguage":"ar","publisher":{"@id":f"{ORIGIN}/#org"},"creator":{"@id":f"{ORIGIN}/#org"}})
    o.append('      <script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False,separators=(',',':'))+'</script>')
    o.append('    </div>')
    return '\n'.join(o)
for lang in ('en','ar'):
    open(f'/home/claude/studio/build/block_{lang}.html','w',encoding='utf-8').write(block(lang))
    open(f'/home/claude/studio/build/block_svc_{lang}.html','w',encoding='utf-8').write(block(lang,'service'))
print('cats',cats,'total views K',TOTALK)
