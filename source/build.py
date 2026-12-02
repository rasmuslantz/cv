"""Render the portfolio from its verified content. No browser build step is required."""

import json
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

root = Path(__file__).resolve().parents[1]
source = root / "source"
data = json.loads((source / "portfolio.json").read_text())
cases = json.loads((source / "workflows.json").read_text())
apps = sorted(data["apps"], key=lambda a: a["slug"] != "drivesplit")
site = "https://rasmuslantz.github.io/cv/"
store = "https://apps.apple.com/es/developer/rasmus-lantz/id1835161840?l=en-GB"
github = "https://github.com/rasmuslantz"
linkedin = "https://www.linkedin.com/in/rasmus-lantz/"
mail = "mailto:rasmus.lantz@gmail.com"


def link(href, label, cls=""):
    return f'<a href="{escape(href, quote=True)}" class="{cls}">{escape(label)}</a>'


def shell(title, description, body, prefix="", path="", cover=None):
    if cover is None:
        cover = "assets/portfolio-preview.jpg?card=app-library"
        image_alt = "Rasmus Lantz, App Developer · Automation. A phone displaying BeMyV, COMU, DriveSplit, OpoCentro, Noelli, Neon Swipe and Rumbo beside an n8n workflow."
        image_size = '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
    else:
        image_alt = escape(title.split("|")[0].strip() + " project cover", quote=True)
        image_size = ""
    page_assets = ""
    if path in ("automation.html", "career.html"):
        page_assets = '<link rel="stylesheet" href="work-pages.css"><script defer src="work-pages.js"></script>'
    home = prefix + "index.html"
    nav_items = [
        ("projects.html", "Apps"),
        ("automation.html", "Automation"),
        ("career.html", "Career"),
    ]
    nav = "".join(
        f'<a href="{prefix}{url}"'
        + (
            ' aria-current="page"'
            if path == url or (label == "Apps" and path.startswith("apps/"))
            else ""
        )
        + f">{label}</a>"
        for url, label in nav_items
    )
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{site}{path}"><meta name="theme-color" content="#fcfaf4">
<meta property="og:type" content="website"><meta property="og:url" content="{site}{path}">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:image" content="{site}{cover}">
<meta property="og:image:alt" content="{image_alt}">{image_size}<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{site}{cover}"><meta name="twitter:image:alt" content="{image_alt}">
<link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg?brand=rl"><link rel="manifest" href="{prefix}site.webmanifest?brand=rl"><link rel="apple-touch-icon" href="{prefix}assets/rasmus-lantz-rl.png?brand=rl"><link rel="stylesheet" href="{prefix}styles.css?v=rl"><script defer src="{prefix}script.js?v=studio"></script>{page_assets}</head><body>
<a class="skip" href="#main">Skip to content</a><header class="mast wrap"><a class="brand" href="{home}"><img class="brand-symbol" src="{prefix}assets/rl-icon.webp?brand=rl" width="38" height="38" alt=""><span class="brand-name">Rasmus Lantz</span></a>
<nav aria-label="Main navigation">{nav}<a class="cv" href="{prefix}Rasmus_Lantz_CV.pdf" download="Rasmus_Lantz_CV.pdf" aria-label="Download CV (PDF)">CV ↓</a></nav></header>
<main id="main">{body}</main>
<footer class="wrap footer" id="contact"><div><h2>Get in touch</h2>{link(mail, "rasmus.lantz@gmail.com")}</div><nav aria-label="External profiles">{link(github, "GitHub ↗")}{link(linkedin, "LinkedIn ↗")}{link(store, "App Store ↗")}</nav></footer></body></html>'''


def shot_path(a, ref, prefix=""):
    if isinstance(ref, int):
        return f"{prefix}assets/apps/{a['slug']}-{ref}.webp"
    return f"{prefix}assets/{ref}.webp"


def picture(a, ref, alt="", prefix="", cls="", eager=False):
    return f'<img class="{cls}" src="{shot_path(a, ref, prefix)}" alt="{escape(alt, quote=True)}" loading="{"eager" if eager else "lazy"}" decoding="{"sync" if eager else "async"}">'


def screenshots(a):
    return list(enumerate(a["captions"], 1)) + [tuple(pair) for pair in a["extras"]]


def path_to_app(a, prefix=""):
    return f"{prefix}apps/{a['slug']}.html"


def stage(a, first=False):
    slug = a["slug"]
    screens = "".join(
        picture(
            a, ref, "", cls="device" if isinstance(ref, str) else "poster", eager=first
        )
        for ref in a["hero"]
    )
    return f"""<article class="feature cover-photo visual-{slug}" id="feature-{slug}" {"hidden" if not first else ""}>
<div class="feature-copy">{picture(a, 0, "", cls="feature-icon", eager=first)}<p class="feature-type">{escape(a["subtitle"])}</p><h2 class="wordmark">{a["name"]}</h2><p class="feature-desc">{escape(a["cover"])}</p>
{link(path_to_app(a), "Explore " + a["name"] + " →", "on-dark")}</div><div class="visual-pair" aria-hidden="true">{screens}</div></article>"""


def switcher():
    items = []
    for i, a in enumerate(apps):
        items.append(
            f'''<a href="{path_to_app(a)}" data-show="{a["slug"]}" aria-controls="feature-{a["slug"]}" {'aria-current="true"' if i == 0 else ""}>{picture(a, 0, eager=True)}<span>{a["name"]}</span></a>'''
        )
    return (
        '<nav class="dock" aria-label="Choose a featured app">'
        + "".join(items)
        + "</nav>"
    )


def app_reel():
    projects = [
        ("comu", "COMU", "Community court bookings", "The resident dashboard and the court booking screen in COMU."),
        ("drivesplit", "DriveSplit", "Shared trips and expenses", "A route through Barcelona and the resulting passenger cost split in DriveSplit."),
        ("opocentro", "OpoCentro", "Police exam practice", "The study dashboard and a practice question in OpoCentro."),
    ]
    shots, captions = [], []
    for index, (slug, name, summary, alt) in enumerate(projects):
        state = 'class="reel-shot is-active" fetchpriority="high"' if index == 0 else 'class="reel-shot" hidden decoding="async"'
        shots.append(f'<img {state} src="assets/studio/{slug}.webp" width="1200" height="800" alt="{alt}">')
        hidden = "" if index == 0 else " hidden"
        captions.append(f'<a class="reel-caption" href="apps/{slug}.html"{hidden}><img src="assets/apps/{slug}-0.webp" width="36" height="36" alt=""><span><strong>{name} <span aria-hidden="true">↗</span></strong><small>{summary}</small></span></a>')
    return f'''<figure class="app-reel" aria-label="Selected app screenshots"><div class="reel-stage">{"".join(shots)}</div>
<figcaption><div class="reel-captions">{"".join(captions)}</div>
<div class="reel-controls" role="group" aria-label="App preview controls" hidden>
<button type="button" class="reel-previous" aria-label="Previous app preview">←</button>
<button type="button" class="reel-play" aria-label="Pause app previews"><span class="reel-symbol" aria-hidden="true"></span></button>
<button type="button" class="reel-next" aria-label="Next app preview">→</button></div></figcaption></figure>'''


def home_intro():
    return f"""<header class="workshop-hero wrap"><div class="hero-copy"><p class="location">Software developer in Barcelona</p><h1>Rasmus <em>Lantz.</em></h1>
<p>I make mobile apps and automate the work people repeat. I like figuring out why something feels awkward, sketching another way to do it and putting that idea in someone’s hands.</p>
<nav class="hero-actions" aria-label="Explore my work"><a class="solid" href="#apps">Explore my apps ↓</a><a class="textlink" href="automation.html">See my automations →</a></nav></div>
{app_reel()}</header>"""


def automation_overview():
    return """<section class="automation-band" id="automation"><div class="wrap band-grid"><div><p class="section-label">Business automation</p><h2>Work I’ve <em>automated.</em></h2>
<p>A steel supplier had to retype a quality certificate for every shipment. A two-person shop kept answering the same emails. These are the workflows I designed for the people doing that work.</p>
<a class="light-link" href="automation.html">Explore all five automations →</a></div>
<a class="delivery-print" href="automation.html#case-delivery"><span class="print-head">LLORCASA INOX <span aria-hidden="true">↗</span></span><strong>From certificate<br>to delivery note.</strong>
<span class="print-flow"><span>Supplier PDF</span><i aria-hidden="true">→</i><span>n8n</span><i aria-hidden="true">→</i><span>Delivery note</span></span>
<span class="print-foot"><b>15–20 min</b> manually <i aria-hidden="true">→</i> <b>under 2 min</b> automated</span></a></div></section>"""


def career_overview():
    return """<section class="wrap career-preview" id="experience"><div><h2>Career.</h2><p>My working week spans enterprise support and independent product development.</p>
<a class="textlink" href="career.html">See my full timeline →</a></div><div class="current-list">
<a href="career.html#computacenter"><small>Mar 2023 – Present</small><strong>Computacenter</strong><span>First Line Analyst ↗</span></a>
<a href="career.html#independent"><small>Jun 2024 – Present</small><strong>Independent Developer</strong><span>Apps and tools ↗</span></a>
</div></section>"""


def work_icon(name):
    return f'<svg class="work-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="assets/work-icons.svg#{name}"></use></svg>'


def object_image(name, eager=False):
    return f'<img class="work-object" src="assets/objects/{name}.webp" width="294" height="261" alt="" loading="{"eager" if eager else "lazy"}">'


def flow_diagram(case):
    icons = {
        "delivery": ("mail", "fields", "rules", "send"),
        "support": ("mail", "branch", "box", "person"),
        "instagram": ("chat", "fields", "link", "chart"),
        "affiliates": ("fields", "person", "tag", "wallet"),
        "tickets": ("call", "book", "ticket", "person"),
    }
    branches = case["slug"] == "support"
    nodes = []
    for i, ((name, detail), icon) in enumerate(
        zip(case["steps"], icons[case["slug"]], strict=True)
    ):
        hop = min(i, 2) if branches else i
        nodes.append(
            f'<li class="flow-node" style="--hop:{hop}"><span class="flow-port">{work_icon(icon)}</span><div><b>{escape(name)}</b><span>{escape(detail)}</span></div></li>'
        )
    if branches:
        paths = (
            "".join(nodes[:2])
            + '<li class="flow-fork"><ul aria-label="Possible outcomes">'
            + "".join(nodes[2:])
            + "</ul></li>"
        )
    else:
        paths = "".join(nodes)
    return f'''<figure class="flow-diagram {"has-fork" if branches else ""}"><figcaption><span>Workflow</span><button type="button" class="flow-replay" hidden>{work_icon("play")}Trace workflow</button></figcaption>
<ol class="flow-path" aria-label="{escape(case["label"])} workflow">{paths}</ol></figure>'''


def automation_page():
    directory = []
    articles = []
    for case in cases:
        slug = case["slug"]
        directory.append(
            f'<a href="#case-{slug}">{object_image(slug, eager=True)}<span>{escape(case["label"])}</span><small>{escape(case["company"])}</small>{work_icon("down")}</a>'
        )
        examples = ""
        if "examples" in case:
            examples = (
                '<dl class="routing">'
                + "".join(
                    f"<div><dt>{escape(label)}</dt><dd>{escape(outcome)}</dd></div>"
                    for label, outcome in case["examples"]
                )
                + "</dl>"
            )
        metric = ""
        if case["metric"]:
            metric = f'<div class="outcome-figure"><strong>{escape(case["metric"])}</strong><span>{escape(case["unit"])}</span></div>'
        articles.append(f"""<article class="workflow-spread" id="case-{slug}"><header><p class="section-label">{escape(case["company"])}</p><h2>{escape(case["label"])}</h2><p class="workflow-sub">{escape(case["title"])}</p></header>
<div class="workflow-copy"><p>{escape(case["context"])}</p><p>{escape(case["build"])}</p></div>
{flow_diagram(case)}{examples}
<div class="case-result">{metric}<div><h3>Outcome</h3><p>{escape(case["result"])}</p></div></div><p class="stack-line">{escape(case["tools"])}</p></article>""")
    return f"""<div class="wrap longform work-cases"><header class="page-intro"><div>{link("index.html", "← Portfolio", "back")}<h1>Automation<em>.</em></h1></div>
<p>Five systems I designed for real teams. Follow a supplier certificate, a customer request or a set of call notes from arrival to the person who needs the result.</p></header>
<nav class="object-directory" aria-label="Jump to an automation">{"".join(directory)}</nav>{"".join(articles)}</div>"""


def career_chart(records):
    """Show overlapping roles at monthly resolution using their published dates."""
    current = datetime.now(ZoneInfo("Europe/Madrid")).date()
    months = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    def month_index(label):
        if label == "Present":
            return current.year * 12 + current.month - 1
        month, year = label.split()
        return int(year) * 12 + months.index(month)

    ranges = []
    for name, _, dates, _, _ in data["experience"]:
        first, last = dates.split(" – ")
        ranges.append(
            (
                name,
                records[name][0],
                month_index(first),
                month_index(last) + 1,
                last == "Present",
                dates,
            )
        )
    first_year = min(item[2] for item in ranges) // 12
    start = first_year * 12
    total = max(item[3] for item in ranges) - start
    axis = "".join(
        f'<span style="left:{(year * 12 - start) * 100 / total:.2f}%">{year}</span>'
        for year in range(first_year, current.year + 1)
    )
    bars = []
    for name, slug, first, last, ongoing, dates in ranges:
        bars.append(
            f'<a href="#{slug}" aria-label="{escape(name)}: {escape(dates)}"><span>{escape(name)}</span><i aria-hidden="true"><b class="{"ongoing" if ongoing else "finished"}" style="left:{(first - start) * 100 / total:.2f}%;width:{(last - first) * 100 / total:.2f}%"></b></i></a>'
        )
    return f'<figure class="career-chart"><figcaption>Work over time <small><i class="legend-live"></i>Ongoing <i class="legend-past"></i>Completed</small></figcaption><div class="chart-years" aria-hidden="true">{axis}</div>{"".join(bars)}</figure>'


def role_detail_art(slug):
    objects = {
        "computacenter": "tickets",
        "llorcasa": "delivery",
        "casa-puffy": "support",
        "keystream": "keystream",
    }
    if slug != "independent":
        return object_image(objects[slug])
    selected = ["bemyv", "drivesplit", "opocentro"]
    icons = "".join(
        f'<img src="assets/apps/{name}-0.webp" width="56" height="56" alt="" loading="lazy">'
        for name in selected
    )
    return f'<div class="role-apps" aria-hidden="true">{icons}</div>'


def career_page():
    records = {
        "Computacenter": (
            "computacenter",
            "automation.html#case-tickets",
            "See the ticket drafting workflow",
        ),
        "Independent Developer": (
            "independent",
            "projects.html",
            "Browse my published apps",
        ),
        "LLORCASA INOX": (
            "llorcasa",
            "automation.html#case-delivery",
            "See the delivery note workflow",
        ),
        "Casa Puffy": (
            "casa-puffy",
            "automation.html#case-support",
            "Explore email support at Casa Puffy",
        ),
        "Keystream Holding AB": ("keystream", None, None),
    }
    events = []
    for name, role, dates, intro, bullets in data["experience"]:
        slug, target, label = records[name]
        proof = link(target, label + " →", "textlink") if target else ""
        events.append(f'''<li class="timeline-stop" id="{slug}"><div class="timeline-date">{role_detail_art(slug)}<span>{escape(dates)}</span></div><div class="timeline-copy">
<h2>{escape(name)}</h2><h3>{escape(role)}</h3>{f"<p>{escape(intro)}</p>" if intro else ""}
<ul>{"".join("<li>" + escape(b) + "</li>" for b in bullets)}</ul>{proof}</div></li>''')
    return f"""<div class="wrap longform work-career"><div class="career-opening"><header class="page-intro">{link("index.html", "← Portfolio", "back")}<h1>Career<em>.</em></h1>
<p>I started by building a tool for iOS developers. Today I work in technical support, publish my own apps and bring what I learn from both into automation projects.</p></header>{career_chart(records)}</div>
<nav class="case-directory" aria-label="On this page">{link("#timeline", "Experience")}{link("#education", "Education")}{link("#languages", "Languages")}{link("#skills", "Technical skills")}</nav>
<ol class="timeline" id="timeline" aria-label="Professional experience, ongoing roles first">{"".join(events)}</ol>{education()}</div>"""


def education():
    skill_icons = {
        "Development": "code",
        "Backend & automation": "network",
        "Engineering tools": "tools",
    }
    groups = "".join(
        f"<div><dt>{work_icon(skill_icons[name])}{escape(name)}</dt><dd>{escape(items)}</dd></div>"
        for name, items in data["tools"]
    )
    languages = "".join(
        f'<div><dt><span aria-hidden="true">{code}</span>{name}</dt><dd>{level}</dd></div>'
        for code, name, level in [
            ("SV", "Swedish", "Native"),
            ("ES", "Spanish", "Native"),
            ("EN", "English", "Fluent"),
            ("CA", "Catalan", "Fluent"),
        ]
    )
    return f"""<div class="background-sections"><section id="education"><h2>Education.</h2><div class="ledger"><article>
{work_icon("cap")}<div><span>Sep 2024 – Jun 2028 expected</span><h3>Mid Sweden University</h3><p>Software Engineering · 180 ECTS. My degree is fully online and compatible with full-time work. Coursework includes object-oriented and reactive programming in Java.</p></div></article><article>
{work_icon("terminal")}<div><span>Jun 2023</span><h3>Stanford University</h3><p>Code in Place (CS106A), certificate of completion. Python, data structures and a final project.</p></div></article></div></section>
<section id="languages"><h2>Languages.</h2><dl class="language-list">{languages}</dl></section>
<section id="skills"><h2>Technical skills.</h2><dl class="skill-ledger">{groups}</dl></section></div>"""


def app_collection():
    controls = """<div class="slide-controls" hidden>
<button type="button" class="playback" aria-label="Pause slideshow"><span class="playback-icon" aria-hidden="true"></span></button>
<button type="button" class="prev-slide" aria-label="Previous app">←</button>
<span class="slide-position" aria-hidden="true">1 / 7</span>
<button type="button" class="next-slide" aria-label="Next app">→</button></div>"""
    return f"""<section class="wrap collection" id="apps" aria-label="Featured apps">
<header class="apps-heading"><h2>Independent apps.</h2><p>Seven App Store releases, from road trips to exam practice.</p></header>
<div class="show-window">{controls}<div class="stage">{"".join(stage(a, i == 0) for i, a in enumerate(apps))}</div></div>{switcher()}
<div class="shelf-links">{link("projects.html", "Browse all seven apps →", "textlink")}{link(store, "App Store portfolio ↗", "quietlink")}</div></section>"""


def tools_section():
    pin, infra = data["other"]
    return f"""<section class="wrap block" id="tools"><header class="section-head"><div><p class="section-label">Independent tools</p><h2>Desktop & infrastructure.</h2></div></header>
<div class="tools-grid"><article><figure><img src="assets/pinshift.webp" loading="lazy" alt="PinShift running on macOS with a test coordinate selected"></figure><h3>{pin[0]}</h3><p>{escape(pin[2])}</p><p class="tech">{escape(pin[3])}</p>{link("https://pinshift.pages.dev/", "Visit PinShift ↗", "textlink")}</article>
<article><figure><img src="assets/raspberry-pi.webp" loading="lazy" alt="Illustrative rendering of a Raspberry Pi with power and Ethernet connected"><figcaption>Illustration of the hardware</figcaption></figure>
<h3>n8n on a Raspberry Pi</h3><p>{escape(infra[2])} The workflows run on the server while I manage it remotely through Tailscale.</p><p class="tech">{escape(infra[3])}</p></article></div></section>"""


def image_series(a):
    slides = []
    for ref, caption in screenshots(a):
        url = shot_path(a, ref, "../")
        slides.append(
            f'<figure class="frame"><a class="expand" href="{url}" aria-label="Enlarge: {escape(caption, quote=True)}">{picture(a, ref, caption, "../")}</a><figcaption>{escape(caption)}</figcaption></figure>'
        )
    return "".join(slides)


def detail(a, nextapp):
    prefix = "../"
    slug = a["slug"]
    story = a["story"]
    name = escape(a["name"])
    top = f"""<header class="app-heading wrap">
{link("../projects.html", "← All apps", "back")}
<div class="case-cover cover-photo visual-{slug}"><div class="case-cover-copy">
{picture(a, 0, "", prefix, "app-icon", True)}
<p class="feature-type">{escape(a["subtitle"])}</p><h1 class="wordmark">{name}</h1>
<p class="case-deck">{escape(a["cover"])}</p>
<nav aria-label="Product links">{link(a["store"], "App Store ↗", "on-dark")}{link(a["website"], "Product website ↗", "cover-link")}</nav></div></div>
<nav class="case-index" aria-label="On this page">{link("#story", "The story")}{link("#screens", "Screenshots")}{link("#build", "Build notes")}</nav></header>"""
    narrative = f"""<section class="wrap case-story" id="story" aria-labelledby="story-title">
<div><p class="section-label">Why I built it</p><h2 id="story-title">{escape(story["title"])}</h2><p>{escape(story["why"])}</p></div>
<aside aria-label="Published result"><h3>What shipped</h3><p>{escape(story["shipped"])}</p></aside></section>"""
    gallery = f"""<section class="wrap gallery-section" id="screens" aria-label="Product screenshots"><div class="gallery-head"><h2>In the app<span> / {len(screenshots(a))} views</span></h2><div class="rail-controls" hidden><button type="button" data-rail="-1" aria-label="Previous screenshots">←</button><button type="button" data-rail="1" aria-label="Next screenshots">→</button></div></div><div class="gallery-rail" tabindex="0">{image_series(a)}</div></section>"""
    notes = f"""<section class="wrap breakdown" id="build"><div><h2>Build notes.</h2><p>{escape(a["detail"])}</p></div><div><h3>Built with</h3><p>{escape(a["stack"])}</p></div></section>
<nav class="wrap project-nav" aria-label="More projects">{link("../projects.html", "All seven apps", "textlink")}{link(nextapp["slug"] + ".html", "Next · " + nextapp["name"] + " →", "textlink")}</nav>"""
    return shell(
        a["name"] + " | Rasmus Lantz",
        a["summary"],
        top + narrative + gallery + notes,
        prefix,
        f"apps/{slug}.html",
        cover="assets/trip-photo.webp"
        if slug == "drivesplit"
        else f"assets/covers/{slug}.webp",
    )


def library():
    cards = []
    for a in apps:
        sample = "".join(picture(a, n, eager=True) for n in a["hero"])
        cards.append(
            f'''<a class="catalog-card visual-{a["slug"]}" href="{path_to_app(a)}"><div class="catalog-art cover-photo visual-{a["slug"]}">{sample}</div><div class="catalog-name">{picture(a, 0)}<div><h2 class="wordmark">{a["name"]}</h2><p>{escape(a["subtitle"])}</p></div><span aria-hidden="true">↗</span></div><p class="catalog-description">{escape(a["cover"])}</p></a>'''
        )
    return (
        '<section class="wrap library"><header>'
        + link("index.html", "← Portfolio", "back")
        + '<h1>The app library.</h1><p>Seven independent App Store releases. Open an app to explore its screens, product decisions and tools.</p></header><div class="catalog">'
        + "".join(cards)
        + "</div></section>"
    )


def render():
    home = (
        home_intro()
        + app_collection()
        + automation_overview()
        + career_overview()
        + tools_section()
    )
    (root / "index.html").write_text(
        shell(
            "Rasmus Lantz | Apps & automation",
            "Mobile apps, business automation and developer tools by Rasmus Lantz in Barcelona.",
            home,
        )
    )
    (root / "projects.html").write_text(
        shell(
            "App library | Rasmus Lantz",
            "Seven released apps, their screenshots and the work behind them.",
            library(),
            path="projects.html",
        )
    )
    (root / "automation.html").write_text(
        shell(
            "Automation | Rasmus Lantz",
            "Five automation case studies in industrial documents, e-commerce and IT support.",
            automation_page(),
            path="automation.html",
        )
    )
    (root / "career.html").write_text(
        shell(
            "Career | Rasmus Lantz",
            "Professional timeline, independent development, education, languages and technical skills.",
            career_page(),
            path="career.html",
        )
    )
    for i, a in enumerate(apps):
        (root / path_to_app(a)).write_text(detail(a, apps[(i + 1) % len(apps)]))
    routes = {
        "case-studies": "automation.html",
        "engineering": "index.html#tools",
        "results": "projects.html",
        "experience": "career.html",
        "now": "career.html",
        "hobbies": "projects.html",
        "contact": "index.html#contact",
    }
    for page, dest in routes.items():
        (root / f"{page}.html").write_text(
            f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Rasmus Lantz · Portfolio</title><link rel="canonical" href="{site}{dest}"><meta http-equiv="refresh" content="0;url={dest}"></head><body><p><a href="{dest}">Continue to the portfolio</a></p></body></html>\n'
        )
    pages = ["", "projects.html", "automation.html", "career.html"] + [
        path_to_app(a) for a in apps
    ]
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{site}{page}</loc></url>\n" for page in pages)
        + "</urlset>\n"
    )


if __name__ == "__main__":
    render()
