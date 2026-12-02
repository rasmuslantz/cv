"""Build the portfolio's editable static pages. Run with Python 3 from any directory."""
from pathlib import Path
from html import escape
import json

root = Path(__file__).resolve().parents[1]
content = json.loads((root / 'source/portfolio.json').read_text())
apps, jobs = content['apps'], content['experience']
by_slug = {a['slug']:a for a in apps}
site = 'https://rasmuslantz.github.io/cv/'
store = 'https://apps.apple.com/es/developer/rasmus-lantz/id1835161840?l=en-GB'
github = 'https://github.com/rasmuslantz'
linkedin = 'https://www.linkedin.com/in/rasmus-lantz/'
mail = 'mailto:rasmus.lantz@gmail.com'
def link(url, label, cls=''):
    return f'<a class="{cls}" href="{escape(url,quote=True)}">{escape(label)}</a>'
def document(title,description,body,prefix='',route=''):
    home=prefix+'index.html'
    links=''.join(link(home+'#'+section,label) for section,label in [('apps','Apps'),('automation','Automation'),('experience','Experience')])
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description,quote=True)}">
<link rel="canonical" href="{site}{route}"><meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(description,quote=True)}">
<meta property="og:image" content="{site}assets/portfolio-preview.jpg">
<link rel="icon" href="{prefix}favicon.svg"><link rel="stylesheet" href="{prefix}styles.css"><script defer src="{prefix}script.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="wrap mast"><a class="brand" href="{home}">Rasmus Lantz</a><nav aria-label="Main">{links}{link(prefix+'Rasmus_Lantz_CV.pdf','CV (PDF)','cvlink')}</nav></header>
<main id="main">{body}</main>
<footer class="wrap end" id="contact"><div><h2>Get in touch</h2>{link(mail,'rasmus.lantz@gmail.com')}</div><nav aria-label="Elsewhere">{link(github,'GitHub')}{link(linkedin,'LinkedIn')}{link(store,'App Store')}</nav></footer>
</body></html>'''
def art(a,i,prefix='',eager=False):
    alt=a['captions'][i-1] if i else ''
    return f'<img src="{prefix}assets/apps/{a["slug"]}-{i}.webp" alt="{escape(alt,quote=True)}" loading="{"eager" if eager else "lazy"}" decoding="async" width="{490 if i else 144}" height="{1050 if i else 144}">'
def tile(a):
    return f'''<a href="apps/{a['slug']}.html" class="tile">{art(a,0)}<div><h3>{a['name']}</h3><p>{a['subtitle']}</p></div><span class="arr" aria-hidden="true">↗</span></a>'''
def tower(slug,i,cls):
    a=by_slug[slug]
    return f'<a href="apps/{slug}.html" class="shot {cls}" aria-label="View {a["name"]}">{art(a,i,eager=True)}</a>'
hero = f'''<section class="wrap hero"><div class="herocopy"><p class="location">Software engineer in Barcelona</p>
<h1>Rasmus <br>Lantz<span>.</span></h1>
<p class="intro">I build apps, automate the work behind small businesses and help people get software working.</p>
<div class="actions">{link('#apps','Explore my apps','button')}{link('Rasmus_Lantz_CV.pdf','Download CV','underline')}</div></div>
<figure class="heroart"><div class="spread">{tower('opocentro',1,'left')}{tower('bemyv',1,'right')}{tower('drivesplit',2,'front')}</div><figcaption>OpoCentro, DriveSplit and BeMyV <span>App Store releases</span></figcaption></figure></section>'''
app_index = f'''<section class="wrap section" id="apps"><div class="sectionhead"><div><h2>Published apps</h2><p>Seven independent releases. Open a project for screenshots and the engineering behind it.</p></div>{link(store,'App Store portfolio','underline')}</div><div class="tiles">{''.join(tile(by_slug[key]) for key in ['opocentro','drivesplit','bemyv','noelli','comu','neon-swipe','rumbo'])}</div></section>'''
def case(name, label,body,stack):
    return f'<article class="case"><p class="client">{escape(name)}</p><h3>{escape(label)}</h3><p>{escape(body)}</p><p class="stack">{escape(stack)}</p></article>'
systems = '<section class="tint" id="automation"><div class="wrap section"><div class="sectionhead"><h2>Automation in practice</h2></div><div class="cases">'+case('LLORCASA INOX','From supplier certificates to delivery notes','A supplier’s quality certificate arrived by email. My workflow extracted its data, checked it against programmed rules and generated the shipment document. A typical run took under two minutes, compared with 15–20 minutes of manual preparation. I also built a dashboard and a customer-facing chatbot.','n8n · LLM API · React')+case('Casa Puffy','Support that knows when to hand over','At the Shopify business I co-founded, I automated about 90% of routine email support and sent exceptions to a human. I also built the creator referral and payout platform, along with an Instagram support bot that answered around 100 new messages a day.','Next.js · TypeScript · Shopify APIs · Webhooks')+'</div></div></section>'
tools_cards=[]
for name,sub,desc,stack in content['other']:
    image = '<a href="https://pinshift.pages.dev/"><img class="toolshot" src="assets/pinshift.webp" loading="lazy" alt="PinShift on macOS with a demo coordinate selected on the map"></a>' if name=='PinShift' else ''
    route = link('https://pinshift.pages.dev/','Visit PinShift','underline') if name=='PinShift' else ''
    tools_cards.append('<div>'+case(sub,name,desc,stack)+image+route+'</div>')
more='<section class="wrap section" id="tools"><div class="sectionhead"><h2>Tools & infrastructure</h2></div><div class="cases">'+''.join(tools_cards)+'</div></section>'

def job(i,j):
    name,role,when,intro,bullets=j
    return f'''<details class="job" {'open' if i==0 else ''}><summary><span class="jobdate">{when}</span><span><strong>{name}</strong><small>{role}</small></span><span class="toggle" aria-hidden="true"></span></summary>
<div class="jobbody">{f"<p>{escape(intro)}</p>" if intro else ""}<ul>{''.join('<li>'+escape(x)+'</li>' for x in bullets)}</ul></div></details>'''
experience = '<section class="wrap section" id="experience"><div class="sectionhead"><div><h2>Experience</h2><p>Alongside these roles, I’ve designed, released and supported independent products since June 2024.</p></div></div>'+''.join(job(i,j) for i,j in enumerate(jobs))+'</section>'
education = '<section class="wrap section learning" id="education"><div><h2>Education & languages</h2><h3>Mid Sweden University</h3><p>Software Engineering, 180 ECTS · Sep 2024 – Jun 2028 expected. My degree is fully online and compatible with full-time work. Coursework includes object-oriented and reactive programming in Java.</p><h3>Stanford University</h3><p>Code in Place (CS106A), certificate of completion, June 2023. Python, data structures and a final project.</p><h3>Languages</h3><p>Swedish and Spanish (native). English and Catalan (fluent).</p></div><div><h2>Technical skills</h2>'+''.join('<h3>'+escape(k)+'</h3><p>'+escape(v)+'</p>' for k,v in content['tools'])+'</div></section>'
(root/'index.html').write_text(document('Rasmus Lantz | Software Engineer', 'Mobile apps, business automation and developer tools by Rasmus Lantz in Barcelona.',hero+app_index+systems+more+experience+education))
(root/'apps').mkdir(exist_ok=True)
for i,a in enumerate(apps):
    slug,name=a['slug'],a['name']
    prefix='../'
    nextapp=apps[(i+1)%len(apps)]
    gallery=''.join(f'<figure><a class="expand" href="../assets/apps/{slug}-{n}.webp" aria-label="Enlarge: {escape(caption,quote=True)}">{art(a,n,prefix)}</a><figcaption>{escape(caption)}</figcaption></figure>' for n,caption in enumerate(a['captions'],1))
    body=f'''<article class="wrap project"><a class="back" href="../index.html#apps">← All apps</a><header class="projecthead"><div class="appname">{art(a,0,prefix,True)}<div><p class="location">{escape(a['subtitle'])}</p><h1>{name}</h1></div></div>
<div class="actions">{link(a['store'],'View on App Store','button')}{link(a['website'],'Product website','underline')}</div></header>
<div class="brief"><p>{escape(a['summary'])}</p><div><h2>Built with</h2><p>{escape(a['stack'])}</p></div></div>
<div class="gallery">{gallery}</div><div class="story"><h2>What I worked on</h2><p>{escape(a['detail'])}</p>{('<p>'+escape(a['metric'])+'.</p>') if slug=='opocentro' else ''}</div>
<div class="next">{link('../index.html#apps','Back to all apps','underline')}{link(nextapp['slug']+'.html','Next project · '+nextapp['name'],'underline')}</div></article>'''
    (root/'apps'/f'{slug}.html').write_text(document(f'{name} | Rasmus Lantz',a['summary'],body,prefix,'apps/'+slug+'.html'))
# Preserve incoming links to the old site. Static links also work with JavaScript disabled.
routes={'projects':'apps','case-studies':'automation','automation':'automation','engineering':'tools','results':'apps','experience':'experience','now':'experience','hobbies':'apps','contact':'contact'}
for page,section in routes.items():
    dest='index.html#'+section
    (root/f'{page}.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Rasmus Lantz · Portfolio</title><link rel="canonical" href="{site}"><meta http-equiv="refresh" content="0;url={dest}"></head><body><p><a href="{dest}">Continue to the portfolio</a></p></body></html>\n')
pages=['']+['apps/'+a['slug']+'.html' for a in apps]
(root/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{site}{page}</loc></url>\n' for page in pages)+'</urlset>\n')
