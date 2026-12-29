#!/usr/bin/env python3
"""Builds the static site. python3 build.py [--preview] [--out DIR]
Edit text in content/, business details in config.json. No dependencies."""
import json,re,sys,html,shutil,pathlib
from diagrams import D
R=pathlib.Path(__file__).parent; C=json.load(open(R/'config.json'))
PRE='--preview' in sys.argv
TEL='tel:+1'+re.sub(r'\D','',C['phone'])[-10:] if C['phone'] else ''
DEMO=bool(re.search(r'555\D*01\d\d$',C['phone']))   # 555-01xx is reserved for fiction and never rings
if C['live'] and DEMO: sys.exit('config.json still has the demo phone number. Set the real one before live:true.')
OUT=pathlib.Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else R/'public'
e=lambda s:html.escape(s,quote=True)
ALT={'hero':'Roofer in a harness walking a shingle roof','repair':'Roofer standing on a shingle roof beside a ladder','colonials':'Row of Colonial style homes with shingle roofs','capebrown':'Older house with a worn brown shingle roof in fall','house2':'White house with gray shingle roof and several gables','street':'Homes with gray shingle roofs and front gables','autumn':'White gabled house among fall trees','metal':'White house with a red metal roof and dormers','plans':'Hand drawing building plans on paper','wood':'Carpenter measuring lumber on site','flat':'Low-slope roof edge on a brick building','woods':'House with dormers surrounded by tall trees','porch':'House with a covered front porch and gable dormers'}
IMGS=['autumn','street','colonials','woods','house2','porch','capebrown']
# Search Console ownership and Google Tag Manager, on every page.
# phone_call_click goes to GA4 on every tap of a phone link. Do not add the same event in GTM, or calls count twice.
# The gtm.start push is what makes GTM's "All Pages" trigger fire.
HEAD_TAGS='<meta name="google-site-verification" content="KFiClW3ImYvapI7MPkm6dVLUZAk7WTF4SVCBMULZKdM">'\
"<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});gtag('js',new Date());document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^=tel]');if(a)gtag('event','phone_call_click',{button_place:a.closest('.bar')?'mobile bar':a.closest('header')?'header':a.closest('footer')?'footer':a.closest('.hero')?'top of page':'page body',transport_type:'beacon'})});</script>"\
'<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-MRR4ZMJ3"></script>'
def load(p):
    h,b=p.read_text().replace('{phone}',C['phone']).split('\n\n',1); m=dict(l.split(': ',1) for l in h.splitlines()); m['body']=b; return m
S={p.stem:load(p) for p in (R/'content/services').glob('*.md')}
PIL=['roof-repair','roof-replacement']
ORD=['emergency-roof-repair','roof-leak-repair','roof-replacement-cost']
assert set(ORD+PIL)==set(S)
KIDS={p:[k for k in ORD if S[k]['parent']==p] for p in PIL}
T=json.load(open(R/'content/data/town_copy.json'))
for x in re.split(r'^# ',(R/'content/data/town_focus.md').read_text(),flags=re.M)[1:]:   # risk, repair and replace copy per town
    n,*L=x.strip().split('\n'); T[n].update(l.split(': ',1) for l in L)
ST=json.load(open(R/'content/data/town_stats.json'))
tslug=lambda t:t.lower().replace(' ','-')+'-ct'
PATH={'home':'','calculator':'roof-cost-calculator/','contact':'contact/','locations':'locations/'}
for p in PIL:
    PATH[p]=p+'/'
    for k in KIDS[p]: PATH[k]=f'{p}/{k}/'
for t in T: PATH[t]=f'locations/{tslug(t)}/'
# roof replacement town pages, one service per page. Key is 'new:'+town
RP=json.loads((R/'content/data/town_replacement.json').read_text())
for t in RP: PATH['new:'+t]=f'roof-replacement/{tslug(t)}/'
BIG=['Hartford','West Hartford','New Britain','Manchester','Bristol','East Hartford','Southington','Glastonbury','Simsbury']
LEGAL=['privacy-policy','terms-of-service','disclaimer','accessibility']
for k in LEGAL: PATH[k]=k+'/'
WHO=C['brand_name'] or 'This website'   # no brand on the site until config.json has one
LG={k:load(R/f'content/legal/{k}.md') for k in LEGAL}
NAME=C['brand_name'] or C['placeholder_name']
LOGO='<svg viewBox="0 0 46 34" aria-hidden="true"><path d="M23 0L46 19l-3 4L23 7 3 23l-3-4Z" fill="#d3212b"/><path d="M8 23L23 11l15 12v11H27V24h-8v10H8Z" fill="currentColor"/></svg>'
PH='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"/></svg>'
def callb(pg,text='Call '+C['phone'],cls='btn call',alt='Request an estimate'):
    # every main button on the site: a phone call when there is a number, the contact page when there is not
    return f'<a class="{cls}" href="{TEL}">{PH}<span>{e(text)}</span></a>' if TEL else f'<a class="btn" href="{pg.url("contact")}">{e(alt)}</a>'
class Page:
    def __init__(s,path): s.up='../'*path.count('/')
    def url(s,key):
        p=PATH[key]; return (s.up+p+'index.html') if PRE else (s.up+p or './')
    def img(s,n,cls='',eager=False,sizes='(max-width:860px) 100vw, 50vw'):
        return f'<img src="{s.up}img/{n}-800.webp" srcset="{s.up}img/{n}-800.webp 800w, {s.up}img/{n}-1200.webp 1200w, {s.up}img/{n}-1600.webp 1600w" sizes="{sizes}" width="1600" height="992" alt="{e(ALT[n])}" {"fetchpriority=high" if eager else "loading=lazy"}>'
    def inl(s,t):
        t=e(t).replace('&quot;','"').replace('&#x27;',"'")
        t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
        return re.sub(r'\[(.+?)\]\(([^)]+)\)(\{btn\})?',lambda m:callb(s,alt=m[1]) if m[3] and m[2]=='contact' else f'<a{" class=btn" if m[3] else ""} href="{m[2] if m[2].startswith("https://") else s.url(m[2])}">{m[1]}</a>',t)
    def md(s,t):
        o=''
        for b in re.split(r'\n\s*\n',t.strip()):
            L=b.splitlines()
            if L[0].startswith('|'):
                rows=[[s.inl(c.strip()) for c in l.strip('|').split('|')] for l in L if not re.match(r'^\|[-| ]+$',l)]
                o+='<div class="scroll"><table><thead><tr>'+''.join(f'<th>{c}</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr><th scope="row">'+r[0]+'</th>'+''.join(f'<td>{c}</td>' for c in r[1:])+'</tr>' for r in rows[1:])+'</tbody></table></div>'
            elif L[0].startswith('### '): o+=f'<h3>{s.inl(L[0][4:])}</h3>'+(f'<p>{s.inl(" ".join(L[1:]))}</p>' if L[1:] else '')
            elif L[0].startswith('- '): o+='<ul>'+''.join(f'<li>{s.inl(l[2:])}</li>' for l in L)+'</ul>'
            else: o+=f'<p>{s.inl(" ".join(L))}</p>'
        return o
def plain(t): return re.sub(r'\*\*|\{btn\}','',re.sub(r'\[(.+?)\]\([^)]+\)',r'\1',t)).strip()
def h3s(b):
    a=re.split(r'^### ',b,flags=re.M); return a[0].strip(),[(x.split('\n',1)[0].strip(),x.split('\n',1)[1].strip()) for x in a[1:]]
def faq_html(pg,title,qs): return f'<section class="faq gray" id="faq"><div class="in"><h2>{title}</h2>'+''.join(f'<details{" open" if i==0 else ""}><summary><h3>{e(q)}</h3></summary>{pg.md(a)}</details>' for i,(q,a) in enumerate(qs))+'</div></section>'
def kids(pg,ks): return '<div class="kids">'+''.join(f'<a href="{pg.url(k)}"><b>{S[k]["name"]}</b>{e(S[k]["short"])}</a>' for k in ks)+'</div>'
def svc(pg):
    im=[('roof-repair','repair',['roof-leak-repair']),('roof-replacement','capebrown',['roof-replacement-cost']),('emergency-roof-repair','autumn',[])]
    return '<div class="svc">'+''.join(f'<article>{pg.img(i,sizes="(max-width:600px) 100vw, 33vw")}<div class="b"><h3><a href="{pg.url(p)}">{S[p]["name"]}</a></h3><p>{e(S[p]["short"])}</p><ul>'+''.join(f'<li><a href="{pg.url(k)}">{S[k]["name"]}{" in Connecticut" if k==p else ""}</a></li>' for k in [p]+ks)+'</ul></div></article>' for p,i,ks in im)+'</div>'
def towns(pg,pre=''): return '<ul class="towns">'+''.join(f'<li><a href="{pg.url(t)}">{pre+t if pre else t+", CT"}</a></li>' for t in T)+'</ul>'
def newtowns(pg): return '<ul class="towns">'+''.join(f'<li><a href="{pg.url("new:"+t)}">{t}, CT</a></li>' for t in RP)+'</ul>'
def grid(items,pg):
    n=len(items); c='g2' if n in(2,4) else ('g4' if n==8 else '')
    # pad so the last row of a grid never leaves a hole
    pad=(-n)%(4 if c=='g4' else 2 if c else 3)
    return f'<div class="grid {c}">'+''.join(f'<div><h3>{e(h)}</h3>{pg.md(b)}</div>' for h,b in items)+'<div aria-hidden="true"></div>'*pad+'</div>'
def sid(t): return 's-'+'-'.join(re.sub(r'[^a-z0-9 ]','',plain(t).lower()).split()[:7])
def toc(body):
    hs=[re.sub(r' \{.+?\}$','',h).strip() for h in re.findall(r'^## (.+)$',body,flags=re.M)]
    return '' if len(hs)<9 else '<nav class="toc" aria-label="On this page"><div class="in"><details><summary>On this page</summary><ul>'+''.join(f'<li><a href="#{sid(h)}">{e(h)}</a></li>' for h in hs)+'</ul></details></div></nav>'
def sections(pg,body,key):
    out='';faqs=[];flip=0
    for sec in re.split(r'^## ',body,flags=re.M)[1:]:
        first,b=(sec.split('\n',1)+[''])[:2]
        m=re.match(r'(.+?)(?: \{(.+?)\})?$',first.strip()); title=e(m[1]).replace('&#x27;',"'"); a=(m[2] or 'default').split(); k=a[0]
        tone=next((x for x in('gray','dark') if x in a),''); b=b.strip()
        n0=len(out); hid=sid(m[1])
        def tag(o): return o[:n0]+o[n0:].replace('<h2>',f'<h2 id="{hid}">',1)
        if k=='faq': faqs=h3s(b)[1]; out=tag(out+faq_html(pg,title,faqs)); continue
        if k in('split','diagram'):
            flip+=1
            med=pg.img(a[1]) if k=='split' else f'<div class="fig">{D[a[1]]}</div>'
            out+=f'<section class="{tone}"><div class="in split {"flip" if flip%2==0 else ""}"><div class="m">{med}</div><div class="t"><h2>{title}</h2>{pg.md(b)}</div></div></section>'; out=tag(out); continue
        if k=='default': out=tag(out+f'<section class="{tone}"><div class="in two"><h2>{title}</h2><div class="t">{pg.md(b)}</div></div></section>'); continue
        intro,items=h3s(b); tail=''
        if items:
            h,x=items[-1]; mm=re.search(r'\n\n(\[[^\]]+\]\([^)]+\)\{btn\})\s*$',x)
            if mm: items[-1]=(h,x[:mm.start()]); tail=f'<p style="margin:32px 0 0">{pg.inl(mm[1])}</p>'
        head=f'<div class="head"><h2>{title}</h2>{pg.md(intro) if intro else ""}</div>'
        inner={'cards':lambda:grid(items,pg),'steps':lambda:'<ol class="steps">'+''.join(f'<li><h3>{e(h)}</h3>{pg.md(x)}</li>' for h,x in items)+'</ol>','services':lambda:svc(pg),'children':lambda:kids(pg,KIDS[key]),'towns':lambda:towns(pg)}[k]()
        out=tag(out+f'<section class="{tone}"><div class="in">{head}{inner}{tail}</div></section>')
    return out,faqs
def crumbs(pg,trail): return '<nav class="crumb" aria-label="Breadcrumb">'+' / '.join(f'<a href="{pg.url(k)}">{n}</a>' if k else n for k,n in trail)+'</nav>'
def hero(pg,h1,lead,img,trail=None):
    return f'<div class="hero">{pg.img(img,eager=True,sizes="100vw")}<div class="in">{crumbs(pg,trail) if trail else ""}<h1>{e(h1)}</h1><p class="lead">{e(lead)}</p><div class="acts">{callb(pg)}</div>{NOTE}</div></div>'
NOTE='<p class="note"><strong>Free estimates.</strong> Open 24 hours, 7 days a week, all over Connecticut.</p>'
def strip(pg,body):
    # one call prompt in the middle of a long page
    c=body.split('</section>'); 
    if not TEL or len(c)<10: return body
    i=len(c)//2
    c[i]=f'<section class="strip"><div class="in"><p><strong>Rather talk it through?</strong> Call and tell us what your roof is doing, day or night.</p>{callb(pg)}</div></section>'+c[i]
    return '</section>'.join(c)
def cta(pg,t='Get a free roofing estimate',p='Call any time, day or night. Tell us your town and what is wrong, and we will help you get it fixed.'):
    return f'<section class="cta"><div class="in"><div><h2>{t}</h2><p>{p}</p></div>{callb(pg)}</div></section>'
def shell(pg,key,title,desc,main,ld):
    cur=lambda k:' aria-current="page"' if k==key else ''
    items=''.join(f'<li><a href="{pg.url(p)}"{cur(p)}>{S[p]["name"]}</a><ul>'+''.join(f'<li><a href="{pg.url(k)}"{cur(k)}>{S[k]["name"]}</a></li>' for k in KIDS[p])+'</ul></li>' for p in PIL)
    links=f'<li><a href="{pg.url("home")}"{cur("home")}>Home</a></li>{items}<li><a href="{pg.url("calculator")}"{cur("calculator")}>Cost calculator</a></li><li><a href="{pg.url("locations")}"{cur("locations")}>Locations</a></li>'
    logo=f'<a class="logo" href="{pg.url("home")}">{LOGO}<span>{e(NAME).replace(" ","<br>",1) if not C["brand_name"] else e(NAME)}</span></a>'
    call=callb(pg,C['phone'],alt='Get an estimate')
    bar=f'<div class="bar">{callb(pg)}</div>' if TEL else ''
    robots='<meta name="robots" content="noindex, nofollow">' if not C['live'] or key=='404' else '<meta name="robots" content="index, follow, max-image-preview:large">'
    canon=f'<link rel="canonical" href="{C["base_url"].rstrip("/")}/{PATH.get(key,"")}">' if C['base_url'] and key in PATH else ''
    b=C['base_url'].rstrip('/')
    og=f'<meta property="og:site_name" content="{e(NAME)}"><meta property="og:url" content="{b}/{PATH[key]}"><meta property="og:image" content="{b}/img/share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(NAME)}, call {e(C["phone"])}"><meta name="twitter:card" content="summary_large_image">' if b and key in PATH else ''
    who=''.join(f'<p>{e(C[k])}</p>' for k in('address','email') if C[k])+(callb(pg) if TEL else '')
    foot=f'<footer><div class="in"><div class="c"><div>{logo}<p>Roof repair, roof replacement and emergency roof repair for homes across Connecticut.</p>{who}<p>Free estimates<br>Open 24 hours, 7 days a week</p><p><strong>Service area</strong><br>Hartford County and homes across Connecticut, USA</p></div>'+''.join(f'<div><h2>{S[p]["name"]}</h2><ul>'+''.join(f'<li><a href="{pg.url(k)}">{S[k]["name"]}</a></li>' for k in [p]+KIDS[p])+'</ul></div>' for p in PIL)+'<div><h2>Areas we serve</h2><ul>'+''.join(f'<li><a href="{pg.url(t)}">{t}, CT</a></li>' for t in BIG)+'</ul></div>'+f'</div><p class="fine"><a href="{pg.url("locations")}">All Connecticut locations</a> &nbsp; <a href="{pg.url("contact")}">Contact</a>'+''.join(f' &nbsp; <a href="{pg.url(k)}">{LG[k]["name"]}</a>' for k in LEGAL)+f'{" &nbsp; Registration "+e(C["license"]) if C["license"] else ""}</p><p class="disc"><strong>Disclaimer:</strong> {e(WHO)} is a free service that helps homeowners connect with independent roofing providers. We don\'t warrant or guarantee any work performed. Before work begins, please confirm that the provider you hire holds any license, registration and insurance the job requires.</p></div></footer>'
    lds=''.join(f'<script type="application/ld+json">{json.dumps(x,ensure_ascii=False).replace("</","<\\/")}</script>' for x in ld)
    search=f'<meta name="claude:search" content="{e(desc)}">' if PRE else ''
    return f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">{HEAD_TAGS}<title>{e(title)}</title>{search}<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(desc)}">{robots}{canon}<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website">{og}<link rel="icon" href="{pg.up}favicon.ico" sizes="48x48"><link rel="icon" href="{pg.up}img/icon.svg" type="image/svg+xml" sizes="any"><link rel="icon" href="{pg.up}img/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="{pg.up}apple-touch-icon.png"><link rel="preload" href="{pg.up}fonts/montserrat-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{pg.up}style.css">{lds}</head><body><a class="skip" href="#main">Skip to content</a><header class="top"><div class="in">{logo}<ul class="nav">{links}</ul>{call}<details class="mob"><summary>Menu</summary><nav aria-label="Mobile"><ul>{links}<li><a href="{pg.url("contact")}">Contact</a></li></ul></nav></details></div></header><main id="main">{main}</main>{foot}{bar}</body></html>\n'
TW={'roof-repair':'Roof repair by town','roof-replacement':'Roof replacement by city'}
def ld_faq(q): return {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':a,'acceptedAnswer':{'@type':'Answer','text':plain(b)}} for a,b in q]}
BU=C['base_url'].rstrip('/')
CT={'@type':'State','name':'Connecticut','containedInPlace':{'@type':'Country','name':'United States'}}
HC={'@type':'AdministrativeArea','name':'Hartford County','containedInPlace':{'@type':'State','name':'Connecticut'}}   # the 29 town pages are the 29 towns of this county
city=lambda t:{'@type':'City','name':t,'containedInPlace':HC}
def ld_org(full=False):
    # One business entity with the same @id on every page. Organization, not LocalBusiness or RoofingContractor:
    # those need a public street address, and the roofing itself is done by independent contractors.
    o={'@type':'Organization','@id':BU+'/#organization','name':NAME,'url':BU+'/','telephone':'+1'+re.sub(r'\D','',C['phone'])[-10:]}
    if full: o.update({'description':'Roof repair, roof replacement and emergency roof repair for Connecticut homes. Work is carried out by independent local roofing contractors.','areaServed':[CT,HC],
        'contactPoint':{'@type':'ContactPoint','contactType':'customer service','telephone':o['telephone'],'areaServed':'US-CT','availableLanguage':'English','hoursAvailable':{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],'opens':'00:00','closes':'23:59'}}})
    return o
def ld_page(key,title,desc):
    u=f'{BU}/{PATH[key]}'; ty={'contact':'ContactPage','locations':'CollectionPage'}.get(key,'WebPage')
    o={'@context':'https://schema.org','@type':ty,'@id':u+'#webpage','url':u,'name':title,'description':desc,'inLanguage':'en-US','isPartOf':{'@type':'WebSite','@id':BU+'/#website','url':BU+'/','name':NAME},'publisher':ld_org()}
    return o
def ld_site(): return [{'@context':'https://schema.org','@type':'WebSite','@id':BU+'/#website','url':BU+'/','name':NAME,'inLanguage':'en-US','publisher':{'@id':BU+'/#organization'}},{'@context':'https://schema.org',**ld_org(True)}]
def ld_svc(n,d,area,kind=None):
    return {'@context':'https://schema.org','@type':'Service','name':n,'serviceType':kind or n,'description':d,'areaServed':area,'broker':ld_org()}
def ld_crumb(tr,key):
    b=C['base_url'].rstrip('/'); return [{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':f'{b}/{PATH[k or key]}'} for i,(k,n) in enumerate(tr)]}] if b else []
N=0
def write(key,title,desc,main,ld,path=None):
    global N; N+=1; path=PATH[key] if path is None else path
    f=OUT/path/'index.html'; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(shell(Page(path),key,title,desc,main,([ld_page(key,title,desc)] if BU else [])+ld))
EX=json.loads((R/'content/data/town_extra.json').read_text())
HELP=[lambda l:'We can help with any '+l('roof-repair','roof repair')+', from a few shingles to a '+l('roof-leak-repair','roof leak')+' nobody has been able to find. Water coming in now? Call for '+l('emergency-roof-repair','emergency roof repair')+'.',
 lambda l:'Stain on the ceiling? Ask about '+l('roof-leak-repair','roof leak repair')+'. Storm damage or a tree on the roof? Get '+l('emergency-roof-repair','emergency help')+' at any hour. For everything else, start with a simple '+l('roof-repair','roof repair')+'.',
 lambda l:'If the '+l('roof-leak-repair','roof is leaking')+', do not wait for the next storm. And if it cannot wait until morning, call for '+l('emergency-roof-repair','emergency roof repair')+'. We are open day and night.',
 lambda l:'Big or small, call and tell us about it. We can help with '+l('roof-leak-repair','leaks')+', '+l('emergency-roof-repair','storm damage')+' and every other kind of '+l('roof-repair','roof repair')+'.']
PICK=json.loads((R/'content/data/town_services.json').read_text())
def town_services(pg,t):
    # six repair services per town, chosen for its homes. Wording rotates so neighboring towns do not read the same
    n=list(T).index(t); V=PICK['services']
    ks=PICK['towns'].get(t,PICK['default'])
    return f'<section class="gray"><div class="in"><div class="head"><h2>Roof repair services in {t}, CT</h2><p>{PICK["intro"][n%len(PICK["intro"])].replace("TOWN",t)}</p></div>'+grid([(V[k]['name'],V[k]['text'][(n+i)%len(V[k]['text'])]) for i,k in enumerate(ks)],pg)+'</div></section>'
def town_sections(pg,t):
    d=T[t]
    o=f'<section><div class="in split"><div class="m">{pg.img(IMGS[list(T).index(t)%len(IMGS)])}</div><div class="t"><h2>Common roof problems in {t}</h2><p>{e(d["intro"])}</p><p>{e(d["local"])}</p></div></div></section>'
    link=lambda k,x:f'<a href="{pg.url(k)}">{x}</a>'
    at=f'<section class="gray"><div class="in split"><div class="t"><h2>Roof repair prices in {t}</h2><p>Got a leak or missing shingles? Call {e(C["phone"])} at any hour, tell us what part of {t} you are in, and get a free estimate in writing.</p>{callb(pg)}</div><div class="scroll"><table><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in [
        ('Roof leak repair','About $150 to $1,500'),('Chimney flashing','About $400 to $1,600'),('Larger repairs','About $1,500 to $5,000 or more'),('Common problem',e(d['risk'])),('Estimates','Free, in writing'),('Hours','24 hours, 7 days a week')])+'</tbody></table><p class="src">Typical 2026 Connecticut prices from published cost guides. '+link('calculator','Estimate your repair cost')+'.</p></div></div></section>'
    fix=f'<section><div class="in two"><h2>Roof repair in {t}</h2><div class="t"><p>{e(d["repair"])}</p><p>'+HELP[list(T).index(t)%4](link)+'</p>'+(f'<p>If the roof is past repair, ask about a '+link('new:'+t,f'new roof in {t}')+'.</p>' if t in RP else '')+'</div></div></section>'
    fix+=town_services(pg,t)
    call=f'<section class="dark"><div class="in"><div class="head"><h2>How roof repair works in {t}</h2></div><ol class="steps"><li><h3>Call and describe it</h3><p>Age of the roof, where it leaks and in what weather. Photos from the ground help later.</p></li><li><h3>Have the roof looked at</h3><p>The roof and the attic both get checked, and you get a free written estimate.</p></li><li><h3>Get it repaired</h3><p>Approve the price, pick a time, and keep the photos of the finished repair.</p></li></ol><p style="margin:32px 0 0">{callb(pg)}</p></div></section>'
    x=EX.get(t); more=f'<section><div class="in"><div class="head"><h2>{e(x["title"])}</h2><p>{e(x["intro"])}</p></div>{grid([tuple(i) for i in x["items"]],pg)}</div></section>' if x else ''
    o=at+fix+more+(o.replace('<section>','<section class="gray">',1) if more else o)+call
    o+=f'<section><div class="in two"><h2>Areas we serve in {t}</h2><div class="t"><ul class="chips">'+''.join(f'<li><span>{e(a)}</span></li>' for a in d['areas'])+f'</ul><h3 style="margin:30px 0 14px">Roof repair in nearby towns</h3><ul class="chips">'+''.join(f'<li><a href="{pg.url(n)}">{n}</a></li>' for n in d['near'])+f'</ul><p style="margin:22px 0 0"><a href="{pg.url("locations")}">All Connecticut towns</a></p></div></div></section>'
    return o
def calculator():
    # prices live in content/data/calculator.json, the arithmetic is in static/calc.js
    m=load(R/'content/calculator.md'); P=json.loads((R/'content/data/calculator.json').read_text()); P.pop('_note'); pg=Page(PATH['calculator'])
    usd=lambda r:f'${r[0]:,} to ${r[1]:,}'
    b=m['body'].replace('{repair_table}','| Repair | Small | Medium | Large |\n|---|---|---|---|\n'+'\n'.join(f"| {x['name']} | "+' | '.join(usd(i) for i in x['r'])+' |' for x in P['repair'].values()))
    b=b.replace('{material_table}','| Material | Installed, per sq ft of roof |\n|---|---|\n'+'\n'.join(f"| {x['name']} | {usd(x['r'])} |" for x in P['material'].values()))
    body,q=sections(pg,b,'calculator')
    P['towns']={t:{'u':pg.url(t),'med':ST[t]['med'] if t in ST else None,'n':pg.url('new:'+t) if t in RP else None} for t in T}
    sel=lambda n,l,o:f'<div><label class="l" for="c-{n}">{l}</label><select id="c-{n}" name="{n}">'+''.join(f'<option value="{k}"{" selected" if d else ""}>{x}</option>' for k,x,d in [(i+(0,))[:3] for i in o])+'</select></div>'
    ck=lambda n,l:f'<label class="ck"><input type="checkbox" name="{n}">{l}</label>'
    town=sel('town','Your town (optional)',[('','Choose a town')]+[(t,t) for t in T])
    num=lambda n,l:sel(n,l,[('0','None'),('1','1'),('2','2'),('3','3'),('4','4')])
    form='<form id="calc" autocomplete="off"><fieldset><legend>What do you need a price for?</legend><div class="r"><label><input type="radio" name="job" value="repair" checked>Roof repair</label><label><input type="radio" name="job" value="new">New roof</label></div></fieldset>'
    form+='<div id="f-repair"><div class="f">'+sel('problem','What is the problem?',[(k,x['name']) for k,x in P['repair'].items()])+sel('extent','How big is it?',[('0','Small, one spot',1),('1','Medium, one side or detail'),('2','Large, several spots or wet wood')])+sel('rstories','Floors in the home',[('1','1'),('2','2',1),('3','3 or more')])+sel('rage','Age of the roof',[('unk','Not sure'),('new','Under 10 years'),('mid','10 to 20 years'),('old','Over 20 years')])+'</div><div class="f" id="no-flat">'+sel('rroof','Roof material',[('asphalt','Asphalt shingles'),('metal','Metal'),('slate','Slate'),('wood','Wood shingles')])+sel('rpitch','Roof slope',[('normal','Low or average'),('steep','Steep, not safe to walk on')])+'</div><fieldset><legend>Anything else?</legend>'+ck('urgent','Water is coming in and it needs a temporary cover first')+ck('soft','The wood feels soft or the ceiling is sagging')+'</fieldset></div>'
    form+='<div id="f-new" hidden><div class="f">'+sel('areamode','What size do you know?',[('home','Living area of the home'),('roof','Roof area')])+'<div><label class="l" id="known-label" for="c-known">Living area of the home in sq ft</label><input id="c-known" name="known" type="number" inputmode="numeric" min="200" max="12000" step="50" value="2000"></div>'+sel('material','New roof material',[(k,x['name']) for k,x in P['material'].items()])+sel('nstories','Floors in the home',[('1','1'),('2','2',1),('3','3 or more')])+'</div><div class="f" id="from-home">'+sel('garage','Attached garage or one-story wing',[('0','None'),('280','1-car size'),('500','2-car size',1),('750','3-car size')])+'</div><div class="f" id="no-flat2">'+sel('npitch','Roof slope',[('low','Low, like many ranches'),('mid','Average',1),('steep','Steep, like many Capes'),('vsteep','Very steep, like a Tudor')])+num('dormers','Dormers')+'</div><div class="f">'+num('chimneys','Chimneys')+num('skylights','Skylights')+'</div><fieldset><legend>Anything else?</legend>'+ck('layers','There are two layers of shingles now')+ck('nsoft','Some of the roof deck is soft or sagging')+'</fieldset></div>'
    form+='<div class="f">'+town+'</div></form>'
    calc=f'<section><div class="in"><div class="head"><h2>Get your price range</h2></div><noscript><style>#calc-wrap{{display:none}}</style><p>The calculator needs JavaScript. The price tables below show the same figures.</p></noscript><div class="calc" id="calc-wrap">{form}<div class="res"><div id="calc-out" aria-live="polite"></div>{callb(pg)}<p class="src">A planning range from published 2026 figures, not a quote. Your price depends on the condition of your roof.</p></div></div></div></section>'
    data='<script type="application/json" id="calc-data">'+json.dumps(P).replace('</','<\\/')+f'</script><script src="{pg.up}calc.js" defer></script>'
    tr=[('home','Home'),(None,m['name'])]
    app={'@context':'https://schema.org','@type':'WebApplication','name':m['h1'],'description':m['desc'],'applicationCategory':'UtilitiesApplication','operatingSystem':'Any','offers':{'@type':'Offer','price':'0','priceCurrency':'USD'}}
    write('calculator',m['title'],m['desc'],hero(pg,m['h1'],m['lead'],m['img'],tr)+calc+body+cta(pg,'Want a firm price? Get a free estimate','Call with your town and the range you got. We are open 24 hours a day.')+data,[app,ld_faq(q)]+ld_crumb(tr,'calculator'))
def main():
    shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(R/'static',OUT)
    h=load(R/'content/home.md'); pg=Page(''); body,q=sections(pg,h['body'],'home')
    opts=[('It is leaking','roof-leak-repair'),('Storm damage','emergency-roof-repair'),('Shingles are missing','roof-repair'),('The roof is old','roof-replacement'),('I need a price','calculator'),('Find my town','locations')]
    hr=f'<div class="hero home">{pg.img(h["img"],eager=True,sizes="100vw")}<div class="in"><div><h1>{h["h1"]}</h1><p class="lead">{e(h["lead"])}</p><div class="acts">{callb(pg)}<a class="btn ghost" href="{pg.url("calculator")}">Estimate my cost</a></div>{NOTE}</div><div class="pick"><h2>What does your roof need?</h2><div>'+''.join(f'<a href="{pg.url(k)}">{n}</a>' for n,k in opts)+'</div></div></div></div>'
    write('home',h['title'],h['desc'],hr+body+cta(pg),[ld_svc('Roof repair and roof replacement in Connecticut',h['desc'],[CT,HC],['Roof repair','Roof replacement','Emergency roof repair']),ld_faq(q)]+ld_site())
    calculator()
    for k,m in S.items():
        pg=Page(PATH[k]); body,q=sections(pg,m['body'],k); par=m.get('parent')
        tr=[('home','Home')]+([(par,S[par]['name'])] if par else [])+[(None,m['name'])]
        rel=f'<section class="gray"><div class="in"><div class="head"><h2>{TW[k]}</h2><p>Pick your town, or call us now. We serve homeowners all over Connecticut.</p></div>{towns(pg) if k=="roof-repair" else newtowns(pg)}</div></section>' if k in TW else ''
        rel+=f'<section><div class="in"><div class="head"><h2>Other roofing services</h2><p>Want local prices? <a href="{pg.url("locations")}">Find your town</a>.</p></div>{kids(pg,[x for x in PIL+ORD if x!=k][:4])}</div></section>'
        write(k,m['title'],m['desc'],hero(pg,m['h1'],m['lead'],m['img'],tr)+toc(m['body'])+strip(pg,body)+rel+cta(pg),[ld_svc(m['name'],m['desc'],CT),ld_faq(q)]+ld_crumb(tr,k))
    for t,d in T.items():
        pg=Page(PATH[t]); q=[tuple(x) for x in d['q']+EX.get(t,{}).get('q',[])]
        q.insert(0,(f'How much does roof repair cost in {t}, CT?',f'Most roof leak repairs run about $150 to $1,500, and larger repairs with new decking about $1,500 to $5,000 or more, based on published 2026 prices. Once your {t} roof has been looked at, you get a firm price in writing.'))
        q.append((f'Do I need a permit for roof repair in {t}?',f'Small repairs often do not. Bigger jobs may, so check with the {t} building department before work starts.'))
        desc=f'Need roof repair in {t}, CT? Call {C["phone"]}, day or night, for leaks, missing shingles and storm damage. Free written estimates.'
        tr=[('home','Home'),('locations','Locations'),(None,t)]
        write(t,f'Roof Repair {t}, CT | Leak & Storm Damage Repair',desc,hero(pg,f'Roof repair in {t}, CT',f'Leaking roof, missing shingles or storm damage? Call day or night and get your {t} roof repaired.',IMGS[(list(T).index(t)+3)%len(IMGS)],tr)+town_sections(pg,t)+faq_html(pg,'Roof repair questions',q)+cta(pg,f'Need roof repair in {t}?','Call for a free estimate on leaks, missing shingles and storm damage, day or night.'),[ld_svc(f'Roof repair in {t}, CT',desc,city(t),'Roof repair'),ld_faq(q)]+ld_crumb(tr,t))
    for t,x in RP.items():
        k='new:'+t; pg=Page(PATH[k]); d=T[t]; link=lambda a,b:f'<a href="{pg.url(a)}">{b}</a>'
        n=f'Roof replacement in {t}, CT'; desc=f'Roof replacement in {t}, CT: free estimates, typical 2026 prices and what your new roof should include. Call {C["phone"]}, open 24/7.'
        tr=[('home','Home'),('roof-replacement','Roof replacement'),(None,t)]
        q=[(f'How much does a roof replacement cost in {t}, CT?',f'An asphalt roof on a 2,000 square foot home typically runs about $10,000 to $22,000, based on published 2026 prices. Size, slope, old layers and the wood underneath decide the rest. Have your {t} roof measured to get a firm price.')]+[tuple(i) for i in x['q']]+[(f'Do I need a permit to replace a roof in {t}?',f'Yes, in most cases. {t} sets its own fee. Make sure your estimate says who takes care of the permit.')]
        m=f'<section><div class="in split"><div class="m">{pg.img(IMGS[(list(T).index(t)+1)%len(IMGS)])}</div><div class="t"><h2>Signs you need a new roof in {t}</h2><p>{e(d["replace"])}</p><p>Only one leak, or a few missing shingles? '+link(t,f'Roof repair in {t}')+f' may be all you need.</p>{callb(pg)}</div></div></section>'
        m+='<section class="gray"><div class="in two"><h2>New roof cost in '+t+'</h2><div class="t"><div class="scroll"><table><thead><tr><th>Material</th><th>For 2,000 sq ft of roof</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in [('Architectural asphalt','About $8,000 to $16,000'),('Rubber membrane, flat roofs','About $10,000 to $24,000'),('Standing seam metal','About $18,000 to $36,000'),('Natural slate','About $24,000 to $48,000')])+'</tbody></table></div><p class="src">Typical 2026 prices from published cost guides, for the roof itself. Old layers, new decking and chimney work are extra. Compare '+link('roof-replacement-cost','roof replacement cost')+' by material, or <a href="'+pg.url('calculator')+'#new">estimate yours</a>.</p></div></div></section>'
        m+=f'<section><div class="in"><div class="head"><h2>{e(x["title"])}</h2><p>{e(x["intro"])}</p></div>{grid([tuple(i) for i in x["items"]],pg)}</div></section>'+f'<section class="gray"><div class="in two"><h2>Get your {t} roof priced</h2><div class="t"><p>{e(x["age"])}</p>{callb(pg)}</div></div></section>'
        m+=f'<section class="dark"><div class="in"><div class="head"><h2>How roof replacement works in {t}</h2></div><ol class="steps"><li><h3>Call with the basics</h3><p>Your street, the age of the roof, the number of layers if you know it, and any leaks.</p></li><li><h3>Have the roof measured</h3><p>The roof, the attic and the vents all get checked. The price should list decking per sheet.</p></li><li><h3>Pick your roof and a date</h3><p>Choose the material and color, approve the written price, and get your '+link('roof-replacement','new roof')+f' booked.</p></li></ol><p style="margin:32px 0 0">{callb(pg)}</p></div></section>'
        m+=f'<section><div class="in two"><h2>Areas we serve in {t}</h2><div class="t"><ul class="chips">'+''.join(f'<li><span>{e(a)}</span></li>' for a in d['areas'])+f'</ul><h3 style="margin:30px 0 14px">Roof replacement nearby</h3><ul class="chips">'+''.join(f'<li><a href="{pg.url("new:"+z)}">{z}</a></li>' for z in ([z for z in d["near"] if z in RP]+[z for z in RP if z!=t and z not in d["near"]])[:4])+'</ul></div></div></section>'
        write(k,f'Roof Replacement {t}, CT | New Roof Cost & Estimates',desc,hero(pg,n,x['lead'],IMGS[(list(T).index(t)+4)%len(IMGS)],tr)+m+faq_html(pg,'Roof replacement questions',q)+cta(pg,f'Need a new roof in {t}?','Call for a free estimate. Tell us how old the roof is and which part of town you are in.'),[ld_svc(n,desc,city(t),'Roof replacement'),ld_faq(q)]+ld_crumb(tr,k))
    pg=Page('locations/')
    loc=hero(pg,'Roofing service areas in Connecticut','From Hartford to the Farmington Valley, we help with roof repair and roof replacement in every town below. Pick yours, or call now.','street',[('home','Home'),(None,'Locations')])+f'<section><div class="in"><div class="head"><h2>Roof repair by town</h2><p>Not on the list? Call anyway. We serve homeowners all over Connecticut.</p></div>{towns(pg)}</div></section><section><div class="in"><div class="head"><h2>Roof replacement by city</h2></div>{newtowns(pg)}</div></section>'+cta(pg)
    write('locations','Roofing Service Areas in Connecticut | Hartford County','Roof repair and roof replacement across Hartford County and the rest of Connecticut. See the 29 towns we serve or call any time, day or night.',loc,ld_crumb([('home','Home'),(None,'Locations')],'locations'))
    pg=Page('contact/')
    tips='<ul style="margin-top:18px"><li>Your town, and roughly how old the roof is</li><li>Shingle, metal, slate or flat</li><li>Where the leak shows, and in what weather</li><li>One or two stories</li><li>Any date you are working toward, such as a house sale</li></ul>'
    con=hero(pg,'Talk to us about your roof' if TEL else 'Request a roofing estimate','Say what the roof is doing and where the house is. We are open 24 hours a day for roof repair, roof replacement and emergencies.','plans',[('home','Home'),(None,'Contact')])
    if not TEL: con=re.sub(r'<div class="acts">.*?</div>','',con)
    if TEL: con+=f'<section><div class="in split"><div class="callbox"><h2>Call about your roof</h2><a class="num" href="{TEL}">{e(C["phone"])}</a><div class="scroll"><table><tbody><tr><th scope="row">Hours</th><td>24 hours, 7 days a week</td></tr><tr><th scope="row">Area</th><td>All of Connecticut</td></tr><tr><th scope="row">Services</th><td>Roof repair, roof replacement, emergency roof repair</td></tr><tr><th scope="row">Estimates</th><td>Free, and in writing before any work starts</td></tr></tbody></table></div><p style="margin:0">If anyone is hurt or a wire is down, call 911 or your electric utility first.</p></div><div><h2>Helpful to have ready</h2>{tips}</div></div></section>'
    write('contact','Contact Us | Roof Repair & Replacement in Connecticut' if TEL else 'Request a Roofing Estimate in Connecticut',f'Call {C["phone"]} for roof repair, roof replacement or emergency roof repair anywhere in Connecticut. Free estimates, open 24 hours a day, 7 days a week.',con,ld_crumb([('home','Home'),(None,'Contact')],'contact'))
    for k,m in LG.items():
        pg=Page(PATH[k]); b=m['body'].replace('{Name}',WHO).replace('{name}',C['brand_name'] or 'this website')
        intro,*secs=re.split(r'^## ',b,flags=re.M)
        art=f'<p class="upd">Last updated {m.get("updated",C["legal_updated"])}</p>'+(pg.md(intro) if intro.strip() else '')+''.join(f'<h2>{e(x.split(chr(10),1)[0])}</h2>{pg.md(x.split(chr(10),1)[1])}' for x in secs)
        write(k,m['title'],m['desc'],f'<section class="legal"><div class="in">{crumbs(pg,[("home","Home"),(None,m["name"])])}<h1>{m["title"]}</h1>{art}</div></section>',[])
    if not PRE:
        pg=Page(''); f=shell(pg,'404','Page not found','Page not found',f'<section><div class="in"><h1>Page not found</h1><p style="margin-top:18px">That page does not exist. Try the <a href="/">homepage</a> or the <a href="/locations/">list of towns</a>.</p></div></section>',[]).replace('href="./"','href="/"')
        f=re.sub(r'(href|src)="(?!/|#|http|tel)([^"]+)"',r'\1="/\2"',f); (OUT/'404.html').write_text(f)
        ht='ErrorDocument 404 /404.html\nOptions -Indexes\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp "access plus 1 month"\nExpiresByType font/woff2 "access plus 1 year"\n</IfModule>\n'
        if not C['live']: ht+='<IfModule mod_headers.c>\nHeader set X-Robots-Tag "noindex, nofollow"\n</IfModule>\n'
        (OUT/'.htaccess').write_text(ht)
        if '--out' not in sys.argv:
            # Vercel ignores .htaccess, so the same noindex switch is written to vercel.json
            hd=[] if C['live'] else [{'source':'/(.*)','headers':[{'key':'X-Robots-Tag','value':'noindex, nofollow'}]}]
            hd.append({'source':'/fonts/(.*)','headers':[{'key':'Cache-Control','value':'public, max-age=31536000'}]})
            hd.append({'source':'/img/(.*)','headers':[{'key':'Cache-Control','value':'public, max-age=2592000'}]})
            (R.parent/'vercel.json').write_text(json.dumps({'$schema':'https://openapi.vercel.sh/vercel.json','framework':None,'installCommand':'','buildCommand':'echo "Pages are prebuilt in site/public"','outputDirectory':'site/public','trailingSlash':True,'headers':hd},indent=2)+'\n')
        # crawling stays allowed on purpose: a blocked crawler can never see the noindex
        rb='User-agent: *\nAllow: /\n'
        if C['live'] and C['base_url']:
            b=C['base_url'].rstrip('/'); rb+=f'Sitemap: {b}/sitemap.xml\n'
            (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{b}/{p}</loc></url>' for p in PATH.values())+'</urlset>\n')
        (OUT/'robots.txt').write_text(rb)
    print(N,'pages ->',OUT)
main()
