"""Build mediabuying.ctrlsolutions-eg.com into dist/.
python3 build.py            # figures (changed only) + og images + all pages
python3 build.py --no-og    # skip og images (faster while writing)"""
import datetime, hashlib, html, json, os, re, shutil, sys, urllib.parse
import markdown
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from content.course import SITE, MODULES, TOOLS  # noqa: E402
from content import sponsor as SP  # noqa: E402
from tools import figures as FIGS  # noqa: E402

DIST = os.path.join(ROOT, "dist")
LESSONS = os.path.join(ROOT, "content", "lessons")
STATE_PAGES = os.path.join(ROOT, "state", "pages.json")
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
PASS_MARK = 4  # of 5 quiz questions

LOGO = open(os.path.join(ROOT, "static", "img", "ctrl-logo.svg"), encoding="utf-8").read().strip()
WA_ICON = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1.1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.6-.3z"/></svg>')


def wa(msg):
    return f"https://wa.me/{SITE['wa']}?text=" + urllib.parse.quote(msg, safe="")


def ar_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


# ---------------------------------------------------------------- markdown
BOX_TITLES = {"tip": "نصيحة", "warn": "خلي بالك", "eg": "مثال من السوق المصري", "note": "معلومة", "ok": "النتيجة"}
FIG_RE = re.compile(r"^\{\{fig\s+([\w-]+)(?:\s*\|\s*(.+?))?\}\}\s*$", re.M)


def preprocess(src):
    """::: blocks → html wrappers (md_in_html keeps markdown inside)."""
    out, stack = [], []
    for line in src.split("\n"):
        m = re.match(r"^:::\s*(\w+)?\s*(.*)$", line)
        if m and (m.group(1) or stack):
            kind, title = m.group(1), m.group(2).strip()
            if kind:
                stack.append(kind)
                if kind == "steps":
                    out.append('<div class="steps-wrap" markdown="1">')
                else:
                    t = title or BOX_TITLES.get(kind, "")
                    out.append(f'<div class="box {kind}" markdown="1">')
                    out.append(f'<div class="bt">{html.escape(t)}</div>')
                out.append("")
            else:
                stack.pop()
                out.append("")
                out.append("</div>")
            continue
        out.append(line)
    assert not stack, "unclosed ::: block"
    return "\n".join(out)


def fig_html(fid, caption, figs):
    f = figs.get(fid)
    assert f, f"figure {fid} missing"
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    w, h = f["w"], f["h"]
    return (f'<figure class="fig"><a href="/assets/fig/{fid}.webp" data-lb>'
            f'<img src="/assets/fig/{fid}-1x.webp" srcset="/assets/fig/{fid}-1x.webp {w}w, /assets/fig/{fid}.webp {w * 2}w" '
            f'sizes="(min-width: 900px) 740px, 100vw" width="{w}" height="{h}" alt="{html.escape(f["alt"])}" loading="lazy" decoding="async"></a>{cap}</figure>')


# Math in Arabic (RTL) text gets reordered by the bidi algorithm ("9 ÷ 375" shows as "375 ÷ 9").
# Wrap every number-operator-number run in an LTR isolate so it reads like a calculator.
_NUM = r"(?:<strong>)?\(?\d[\d,.]*%?\)?(?:</strong>)?"
EQ_RE = re.compile(_NUM + r"(?:\s*[÷×−+=]\s*" + _NUM + r")+")


def wrap_eq(out):
    parts = re.split(r"(<code>.*?</code>|<pre>.*?</pre>|<[^>]+>)", out, flags=re.S)
    # re-join tags we allow inside an equation, so a run like "= <strong>310</strong>" stays together
    text = ""
    for p in parts:
        text += p
    def sub(m):
        t = m.group(0)
        if t.count("<strong>") != t.count("</strong>"):
            print("  ! unbalanced bold in equation:", strip_tags(t))
            return t
        return f'<span class="eq" dir="ltr">{t}</span>'
    # only touch text outside tags/code: mask those first
    masks = []
    def mask(m):
        tok = m.group(0)
        if tok in ("<strong>", "</strong>"):
            return tok
        masks.append(tok)
        return f"\x00{len(masks) - 1}\x00"
    masked = re.sub(r"<code>.*?</code>|<pre>.*?</pre>|<script.*?</script>|<[^>]+>", mask, out, flags=re.S)
    masked = EQ_RE.sub(sub, masked)
    return re.sub(r"\x00(\d+)\x00", lambda m: masks[int(m.group(1))], masked)


def render_md(src, figs, adbreak_html=""):
    used = []

    def fig_sub(m):
        used.append(m.group(1))
        cap = m.group(2) or ""
        cap = markdown.markdown(cap).replace("<p>", "").replace("</p>", "") if cap else ""
        return "\n" + fig_html(m.group(1), cap, figs) + "\n"

    src = FIG_RE.sub(fig_sub, src)
    src = src.replace("{{sponsor}}", "\n" + adbreak_html + "\n")
    src = preprocess(src)
    out = markdown.markdown(src, extensions=["extra", "sane_lists", "md_in_html"], output_format="html")
    out = re.sub(r"<!--steps-->\s*<ol>", '<ol class="steps">', out)
    out = wrap_eq(out)
    # "- [ ] item" task lists (the pre-publish checklist): real checkboxes, state kept per page by site.js
    out = re.sub(r"<li>\[ \]\s*(.*?)</li>", r'<li class="task"><input type="checkbox" aria-label="تم"><span>\1</span></li>', out, flags=re.S)
    heads = []

    def h2(m):
        i = len(heads) + 1
        text = strip_tags(m.group(1)).strip()
        heads.append({"id": f"s{i}", "text": text})
        return f'<h2 id="s{i}"><span class="n">{i:02d}</span><span>{m.group(1)}</span></h2>'

    out = re.sub(r"<h2>(.*?)</h2>", h2, out)
    return out, heads, used


def steps_mark(src):
    """Before markdown: a '::: steps' block becomes a marker comment right before its list."""
    return re.sub(r"^:::\s*steps\s*$\n(.*?)^:::\s*$", lambda m: "<!--steps-->\n\n" + m.group(1), src, flags=re.S | re.M)


# ---------------------------------------------------------------- page state (sitemap lastmod)
def lastmod(state, path, content):
    h = hashlib.sha1(content.encode()).hexdigest()[:12]
    rec = state.get(path)
    today = datetime.date.today().isoformat()
    if not rec or rec["hash"] != h:
        state[path] = {"hash": h, "lastmod": today}
    return state[path]["lastmod"]


# ---------------------------------------------------------------- build
def main():
    no_og = "--no-og" in sys.argv
    if os.path.exists(DIST):
        for name in os.listdir(DIST):
            if name == "assets":
                continue
            p = os.path.join(DIST, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(os.path.join(DIST, "assets"), exist_ok=True)
    for sub in ("css", "js", "og"):
        os.makedirs(os.path.join(DIST, "assets", sub), exist_ok=True)

    figs = FIGS.render(os.path.join(DIST, "assets", "fig"))

    # static: fonts, images, css/js with hashed names
    for sub in ("fonts", "img"):
        src = os.path.join(ROOT, "static", sub)
        dst = os.path.join(DIST, "assets", sub)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    assets = {}
    for kind, name in (("css", "site.css"), ("js", "site.js")):
        data = open(os.path.join(ROOT, "static", kind, name), "rb").read()
        h = hashlib.sha1(data).hexdigest()[:10]
        for old in os.listdir(os.path.join(DIST, "assets", kind)):
            os.remove(os.path.join(DIST, "assets", kind, old))
        fn = f"{kind}/{name.split('.')[0]}.{h}.{kind}"
        open(os.path.join(DIST, "assets", fn), "wb").write(data)
        assets[kind] = fn
    for f in ("favicon.ico", "favicon.svg", "apple-touch-icon.png"):
        shutil.copy(os.path.join(ROOT, "static", "root", f), os.path.join(DIST, f))
    shutil.copy(os.path.join(ROOT, "verify", "googlef8106a62f25c1a73.html"), DIST)
    key = open(os.path.join(ROOT, "static", "indexnow.key"), encoding="utf-8").read().strip()
    open(os.path.join(DIST, key + ".txt"), "w").write(key)

    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")), autoescape=True, trim_blocks=True, lstrip_blocks=True)

    def ar_n(n, one, few):
        """Egyptian Arabic count: 3–10 take the plural, everything else the singular (13 درس، 5 دروس، 1 درس)."""
        n = int(n)
        return f"{n} {few if 3 <= n % 100 <= 10 else one}"
    env.filters["ar_n"] = ar_n
    S = dict(SITE, updated_ar=ar_date(SITE["updated"]))
    year = datetime.date.today().year
    state = json.load(open(STATE_PAGES)) if os.path.exists(STATE_PAGES) else {}

    # lesson index (which bodies exist)
    flat = []
    for mi, m in enumerate(MODULES):
        for li, l in enumerate(m["lessons"]):
            p = os.path.join(LESSONS, m["key"], l["slug"] + ".md")
            l["lid"] = f"{m['key']}/{l['slug']}"
            l["url"] = f"/{m['key']}/{l['slug']}/"
            l["built"] = os.path.exists(p)
            l["src"] = p
            l["minutes"] = l.get("minutes", 8)
            flat.append((m, l))
    built = [(m, l) for m, l in flat if l["built"]]

    # pre-pass: read bodies to know minutes/figures for listings
    from content import quizzes as QZ
    from content import glossary as GL
    breaks = SP.BREAKS

    def adbreak(i, context="lesson"):
        b = breaks[i % len(breaks)]
        return Markup(env.get_template("_adbreak.html").render(b=b, wa=wa, logo=Markup(LOGO), wa_icon=Markup(WA_ICON), context=context))

    for gi, (m, l) in enumerate(built):
        src = open(l["src"], encoding="utf-8").read()
        src = steps_mark(src)
        l["html"], l["heads"], used = render_md(src, figs, adbreak(gi))
        l["html"] = Markup(l["html"])
        l["nfigs"] = len(used)
        words = len(re.findall(r"\w+", strip_tags(l["html"])))
        l["minutes"] = max(3, round(words / 165 + len(used) * 0.25))
        l["figs_used"] = used
    for m in MODULES:
        m["minutes"] = sum(l["minutes"] for l in m["lessons"])

    cmap_html = Markup(env.get_template("_cmap.html").render(MODULES=MODULES, TOOLS=TOOLS))
    common = dict(S=S, MODULES=MODULES, TOOLS=TOOLS, wa=wa, logo=Markup(LOGO), wa_icon=Markup(WA_ICON),
                  css=assets["css"], js=assets["js"], year=year, WA_DEFAULT=SP.WA_DEFAULT, WA_RUN=SP.WA_RUN)
    pages = []  # (path, lastmod, priority)
    og_jobs = []

    def write(path, tpl, page, **ctx):
        cm = cmap_html
        if page.get("lid"):
            cm = Markup(str(cmap_html).replace(f'href="/{page["lid"]}/"', f'href="/{page["lid"]}/" aria-current="page"'))
        out = env.get_template(tpl).render(page=page, cmap=cm, **common, **ctx)
        fp = os.path.join(DIST, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(DIST, path.lstrip("/"))
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        open(fp, "w", encoding="utf-8").write(out)
        return out

    org = {"@type": "Organization", "@id": "https://ctrlsolutions-eg.com/#org", "name": "CTRL Solutions",
           "url": "https://ctrlsolutions-eg.com/", "logo": {"@type": "ImageObject", "url": "https://ctrlsolutions-eg.com/assets/img/ctrl-logo-512.png", "width": 512, "height": 512},
           "sameAs": ["https://ctrlsolutions-eg.com/ar/"]}

    def crumbs_ld(items):
        return {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": S["base"] + u} for i, (n, u) in enumerate(items)]}

    def ld(*objs):
        return Markup(json.dumps({"@context": "https://schema.org", "@graph": list(objs)}, ensure_ascii=False).replace("</", "<\\/"))

    # ---- lessons
    for gi, (m, l) in enumerate(built):
        mods_lessons = [x for x in m["lessons"]]
        idx = mods_lessons.index(l) + 1
        prev = next_ = None
        if gi > 0:
            pm, pl = built[gi - 1]
            prev = {"url": pl["url"], "nav": pl["nav"]}
        if gi + 1 < len(built):
            nm, nl = built[gi + 1]
            next_ = {"url": nl["url"], "nav": nl["nav"], "label": "الدرس اللي بعده" if nm is m else f"الجزء اللي بعده: {nm['title']}"}
        content_hash_src = str(l["html"]) + l["title"] + l["desc"]
        lm = lastmod(state, l["url"], content_hash_src)
        l["updated"] = lm
        l["updated_ar"] = ar_date(lm)
        og = f"{m['key']}-{l['slug']}.jpg"
        og_jobs.append((og, l["title"], m))
        url = S["base"] + l["url"]
        article = {"@type": "Article", "headline": l["title"][:110], "description": l["desc"], "inLanguage": "ar",
                   "author": {"@id": org["@id"]}, "publisher": {"@id": org["@id"]}, "datePublished": S["published"],
                   "dateModified": lm, "mainEntityOfPage": url, "image": f"{S['base']}/assets/og/{og}",
                   "isPartOf": {"@id": S["base"] + "/#course"}, "learningResourceType": "Lesson"}
        page = {"title": l["seo"] + " | كورس الميديا باينج" if len(l["seo"]) <= 44 else l["seo"], "og_title": l["title"],
                "desc": l["desc"], "url": url, "og": og, "article": True, "updated": lm, "lid": l["lid"], "color": m["color"],
                "nav": "course", "jsonld": ld(org, article, crumbs_ld([("الكورس", "/"), (m["full"], f"/{m['key']}/"), (l["nav"], l["url"])]))}
        write(l["url"], "lesson.html", page, m=m, l=l, idx=idx, total=len(m["lessons"]), prev=prev, nxt=next_)
        pages.append((l["url"], lm, "0.8"))

    # ---- modules
    for mi, m in enumerate(MODULES):
        url = f"/{m['key']}/"
        quiz = QZ.QUIZZES.get(m["key"], [])
        listing = "".join(l["title"] + str(l["built"]) for l in m["lessons"]) + json.dumps(quiz, ensure_ascii=False)
        lm = lastmod(state, url, listing + m["pitch"])
        og = f"{m['key']}.jpg"
        og_jobs.append((og, m["full"], m))
        items = [{"@type": "ListItem", "position": i + 1, "url": S["base"] + l["url"], "name": l["title"]}
                 for i, l in enumerate([x for x in m["lessons"] if x["built"]])]
        page = {"title": m["seo"], "desc": m["desc"], "url": S["base"] + url, "og": og, "color": m["color"], "nav": "course",
                "jsonld": ld(org, {"@type": "ItemList", "name": m["full"], "itemListElement": items},
                             crumbs_ld([("الكورس", "/"), (m["full"], url)]))}
        nm = MODULES[mi + 1] if mi + 1 < len(MODULES) else None
        write(url, "module.html", page, m=m, quiz=quiz, pass_mark=PASS_MARK, next_mod=nm, adbreak=adbreak(mi * 3 + 1, "module"))
        pages.append((url, lm, "0.9"))

    # ---- home
    n_figs = len(figs)
    sample = dict(figs["meta-objective"], id="meta-objective")
    first = built[0][1]["url"] if built else "/basics/"
    course_ld = {"@type": "Course", "@id": S["base"] + "/#course", "name": "كورس الميديا باينج المجاني",
                 "description": "كورس ميديا باينج مجاني بالعربي بيشرح إعلانات فيسبوك وإنستجرام وجوجل ويوتيوب وX ولينكد إن خطوة بخطوة بالصور.",
                 "provider": {"@id": org["@id"]}, "inLanguage": "ar", "isAccessibleForFree": True,
                 "educationalLevel": "Beginner", "teaches": ["إعلانات فيسبوك", "إعلانات إنستجرام", "إعلانات جوجل", "إعلانات يوتيوب", "إعلانات X", "إعلانات لينكد إن"],
                 "offers": {"@type": "Offer", "price": 0, "priceCurrency": "EGP", "category": "Free"},
                 "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": f"PT{max(1, round(sum(m['minutes'] for m in MODULES) / 60))}H"},
                 "syllabusSections": [{"@type": "Syllabus", "name": m["full"], "description": m["pitch"]} for m in MODULES]}
    website = {"@type": "WebSite", "@id": S["base"] + "/#website", "url": S["base"] + "/", "name": "كورس الميديا باينج", "inLanguage": "ar", "publisher": {"@id": org["@id"]}}
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SP.HOME_FAQ]}
    key_rows = [[MODULES[0], MODULES[1], MODULES[2]], [MODULES[3], MODULES[4], MODULES[5]], [MODULES[6]], [MODULES[7]]]
    home_page = {"title": "كورس ميديا باينج مجاني بالعربي: فيسبوك وجوجل ويوتيوب ولينكد إن", "og_title": "كورس الميديا باينج المجاني — 6 منصات بالصور",
                 "desc": "كورس ميديا باينج مجاني بالعربي: إعلانات فيسبوك وإنستجرام وجوجل ويوتيوب وX ولينكد إن خطوة بخطوة بالصور، مع حاسبات واختبارات وشهادة. برعاية CTRL Solutions.",
                 "url": S["base"] + "/", "og": "home.jpg", "nav": "course", "jsonld": ld(org, website, course_ld, faq_ld)}
    og_jobs.append(("home.jpg", "كورس الميديا باينج المجاني", None))
    out = write("/", "home.html", home_page, first_url=first, n_lessons=len(built), n_figs=n_figs, key_rows=key_rows,
                sample=sample, faq=SP.HOME_FAQ, adbreak=Markup('<div class="wrap">' + str(adbreak(0, "home")) + "</div>"))
    pages.append(("/", lastmod(state, "/", str(len(built)) + str(n_figs)), "1.0"))

    # ---- tools
    tool_cards = "".join(f'<a class="mod" href="/tools/{t["slug"]}/"><h3>{html.escape(t["nav"])}</h3><p>{html.escape(t["desc"])}</p></a>' for t in TOOLS)
    page = {"title": "أدوات مجانية للميديا باير: حاسبات و UTM | كورس الميديا باينج", "desc": "حاسبة الإعلانات (CPM وCPC وROAS)، حاسبة أعلى تكلفة أوردر ونقطة التعادل، ومولّد روابط UTM. أدوات مجانية بالعربي.",
            "url": S["base"] + "/tools/", "og": "tools.jpg", "nav": "tools", "jsonld": ld(org, crumbs_ld([("الكورس", "/"), ("الأدوات", "/tools/")]))}
    og_jobs.append(("tools.jpg", "أدوات مجانية للميديا باير", None))
    write("/tools/", "page.html", page, h1="أدوات مجانية للميديا باير", lede="حاسبات بتوفر عليك الإكسل، وكلها بتشتغل على جهازك ومفيش بيانات بتتبعت لحد.",
          crumb="الأدوات", body=Markup(f'<div class="mods">{tool_cards}</div>'))
    pages.append(("/tools/", lastmod(state, "/tools/", tool_cards), "0.7"))
    for t in TOOLS:
        url = f"/tools/{t['slug']}/"
        body = env.get_template(f"tools/{t['slug']}.html").render(wa=wa, WA_RUN=SP.WA_RUN)
        og = f"tool-{t['slug']}.jpg"
        og_jobs.append((og, t["title"], None))
        app = {"@type": "WebApplication", "name": t["title"], "url": S["base"] + url, "applicationCategory": "BusinessApplication",
               "operatingSystem": "Any", "inLanguage": "ar", "offers": {"@type": "Offer", "price": 0, "priceCurrency": "EGP"}, "publisher": {"@id": org["@id"]}}
        page = {"title": t["seo"], "desc": t["desc"], "url": S["base"] + url, "og": og, "nav": "tools",
                "jsonld": ld(org, app, crumbs_ld([("الكورس", "/"), ("الأدوات", "/tools/"), (t["nav"], url)]))}
        write(url, "page.html", page, h1=t["title"], lede=t["desc"], crumb=t["nav"], crumb_parent=("/tools/", "الأدوات"), body=Markup(body))
        pages.append((url, lastmod(state, url, body), "0.7"))

    # ---- glossary
    terms = sorted(GL.TERMS, key=lambda x: x[0].lower())
    body = env.get_template("glossary_body.html").render(terms=terms)
    dterms = {"@type": "DefinedTermSet", "name": "قاموس مصطلحات الإعلانات الممولة", "hasDefinedTerm": [
        {"@type": "DefinedTerm", "name": f"{en} ({ar})", "description": d} for en, ar, d in terms]}
    page = {"title": "قاموس مصطلحات الإعلانات والميديا باينج بالعربي", "desc": f"شرح {len(terms)} مصطلح في الإعلانات الممولة والميديا باينج بالعربي: CPM وCPC وROAS وPixel وLookalike وغيرهم، بكلام بسيط وأمثلة.",
            "url": S["base"] + "/glossary/", "og": "glossary.jpg", "nav": "glossary", "jsonld": ld(org, dterms, crumbs_ld([("الكورس", "/"), ("القاموس", "/glossary/")]))}
    og_jobs.append(("glossary.jpg", "قاموس مصطلحات الإعلانات", None))
    write("/glossary/", "page.html", page, h1="قاموس مصطلحات الإعلانات", lede="كل مصطلح إنجليزي هتقابله في Ads Manager وGoogle Ads وCampaign Manager، بالعربي البسيط.",
          crumb="القاموس", body=Markup(body))
    pages.append(("/glossary/", lastmod(state, "/glossary/", body), "0.7"))

    # ---- certificate
    body = env.get_template("certificate_body.html").render(MODULES=MODULES, pass_mark=PASS_MARK)
    page = {"title": "شهادة إتمام كورس الميديا باينج | برعاية CTRL Solutions", "desc": "خلّص دروس الكورس واختبارات الأجزاء واطبع شهادة إتمام باسمك من كورس الميديا باينج المجاني.",
            "url": S["base"] + "/certificate/", "og": "certificate.jpg", "nav": "cert", "noads": True, "jsonld": ld(org, crumbs_ld([("الكورس", "/"), ("الشهادة", "/certificate/")]))}
    og_jobs.append(("certificate.jpg", "شهادة إتمام كورس الميديا باينج", None))
    write("/certificate/", "page.html", page, h1="شهادة إتمام الكورس", lede="خلّص الاختبارات الثمانية (4 من 5 في كل اختبار) واكتب اسمك، والشهادة تتعمل على جهازك وتنزلها صورة.",
          crumb="الشهادة", body=Markup(body))
    pages.append(("/certificate/", lastmod(state, "/certificate/", body), "0.5"))

    # ---- about CTRL (sponsor)
    body = env.get_template("about_body.html").render(wa=wa, wa_icon=Markup(WA_ICON), logo=Markup(LOGO), B=SP.BREAKS)
    page = {"title": "CTRL Solutions راعي كورس الميديا باينج: إنجازاتنا وشغلنا", "desc": "CTRL Solutions شركة مصرية للإعلانات الممولة والمحتوى والمتاجر والتطبيقات. أرقام حقيقية من Ads Manager وشغل لبراندات في مصر. كلّمنا على واتساب.",
            "url": S["base"] + "/about-ctrl/", "og": "about-ctrl.jpg", "nav": "ctrl", "wa": SP.WA_RUN, "jsonld": ld(org, crumbs_ld([("الكورس", "/"), ("عن CTRL", "/about-ctrl/")]))}
    og_jobs.append(("about-ctrl.jpg", "CTRL Solutions راعي الكورس", None))
    write("/about-ctrl/", "page.html", page, h1="CTRL Solutions، راعي الكورس", lede="شركة تسويق إلكتروني في مصر: إعلانات، محتوى، فيديو، متاجر أونلاين وتطبيقات. فريق واحد وهدف واحد: أوردرات حقيقية.",
          crumb="عن CTRL", body=Markup(body))
    pages.append(("/about-ctrl/", lastmod(state, "/about-ctrl/", body), "0.6"))

    # ---- privacy + 404
    body = env.get_template("privacy_body.html").render()
    page = {"title": "سياسة الخصوصية | كورس الميديا باينج", "desc": "إزاي موقع كورس الميديا باينج بيتعامل مع بياناتك: تقدمك محفوظ على جهازك بس، وGoogle Analytics وMeta Pixel لقياس الزيارات.",
            "url": S["base"] + "/privacy/", "og": "home.jpg", "nav": "", "jsonld": ld(org)}
    write("/privacy/", "page.html", page, h1="سياسة الخصوصية", crumb="سياسة الخصوصية", body=Markup(body))
    pages.append(("/privacy/", lastmod(state, "/privacy/", body), "0.2"))
    page = {"title": "الصفحة مش موجودة | كورس الميديا باينج", "desc": "الصفحة دي مش موجودة.", "url": S["base"] + "/404.html", "og": "home.jpg", "robots": "noindex", "noads": True, "jsonld": ld(org)}
    write("/404.html", "page.html", page, h1="الصفحة دي مش موجودة", lede="يمكن اللينك اتغير. ابدأ من خريطة الكورس.",
          body=Markup('<p><a class="btn btn-p" href="/">الرئيسية</a> <a class="btn" href="/#modules">خريطة الكورس</a></p>'))

    # ---- og images
    if not no_og:
        from tools import og as OG
        OG.render(og_jobs, os.path.join(DIST, "assets", "og"))

    # ---- sitemap, robots, htaccess
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, lm, pr in pages:
        sm.append(f"<url><loc>{S['base']}{path}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
    open(os.path.join(DIST, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {S['base']}/sitemap.xml\n")
    ht = open(os.path.join(ROOT, "static", "htaccess.tpl"), encoding="utf-8").read()
    host = S["base"].split("//")[1]
    ht = ht.replace("{HOST}", host).replace("{HOST_RE}", host.replace(".", r"\.")).replace("{FOLDER}", "mediabuying")
    open(os.path.join(DIST, ".htaccess"), "w", encoding="utf-8").write(ht)
    os.makedirs(os.path.dirname(STATE_PAGES), exist_ok=True)
    json.dump(state, open(STATE_PAGES, "w"), indent=1, ensure_ascii=False, sort_keys=True)
    print(f"built {len(built)} lessons, {len(MODULES)} modules, {len(figs)} figures, {len(pages)} sitemap urls")


if __name__ == "__main__":
    main()
