import hashlib, sys
S='/home/claude/studio'
def h(p): return hashlib.sha1(open(p,'rb').read()).hexdigest()[:10]
cssv=h(f'{S}/site/assets/studio/studio.css'); jsv=h(f'{S}/site/assets/studio/studio.js')
CSS_TAG=f'<link rel="stylesheet" href="/assets/studio/studio.css?v={cssv}">'
JS_TAG=f'<script src="/assets/studio/studio.js?v={jsv}" defer></script>'
def assemble(lang, src_html):
    s=open(src_html,encoding='utf-8').read()
    old=open(f'/tmp/old_block_{lang}.html',encoding='utf-8').read()+'</div>'
    assert s.count(old)==1, 'old block not unique/missing'
    new=open(f'{S}/build/block_{lang}.html',encoding='utf-8').read()
    s=s.replace(old,new)
    site_css='<link rel="stylesheet" href="/assets/css/site.css?v=72edf9eb67">'
    assert s.count(site_css)==1
    s=s.replace(site_css, site_css+'\n'+CSS_TAG)
    site_js='<script src="/assets/js/site.js?v=de40c855d9" defer></script>'
    assert s.count(site_js)==1
    s=s.replace(site_js, site_js+JS_TAG)
    return s, old, new
def assemble_svc(lang, src_html):
    s=open(src_html,encoding='utf-8').read()
    i=s.find('<h2 id="work">'); j=s.find('<div class="note">',i)
    anchor=s[i:j]
    assert s.count(anchor)==1 and anchor.endswith('</p>\n')
    new=open(f'{S}/build/block_svc_{lang}.html',encoding='utf-8').read()
    s=s.replace(anchor, anchor+new+'\n')
    site_css='<link rel="stylesheet" href="/assets/css/site.css?v=72edf9eb67">'
    assert s.count(site_css)==1; s=s.replace(site_css, site_css+'\n'+CSS_TAG)
    site_js='<script src="/assets/js/site.js?v=de40c855d9" defer></script>'
    assert s.count(site_js)==1; s=s.replace(site_js, site_js+JS_TAG)
    return s, anchor, anchor+new+'\n'
if __name__=='__main__':
    for lang in ('en','ar'):
        s,_,_=assemble_svc(lang, f'/tmp/vp_{lang}.html')
        open(f'{S}/preview/svc_{lang}.html','w',encoding='utf-8').write(s)
    for lang in ('en','ar'):
        s,_,_=assemble(lang, f'/tmp/live_{lang}.html')
        open(f'{S}/preview/{lang}.html','w',encoding='utf-8').write(s)
    print('css',CSS_TAG); print('js',JS_TAG)
