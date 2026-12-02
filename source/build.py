"""Render the portfolio from its verified content. No browser build step is required."""

from pathlib import Path
from html import escape
import json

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
        cover = "assets/portfolio-preview.jpg?brand=rl"
        image_alt = "Rasmus Lantz, apps and automation for iOS and Android"
        image_size = '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
    else:
        image_alt = escape(title.split("|")[0].strip() + " project cover", quote=True)
        image_size = ""
    home = prefix + "index.html"
    nav = (
        link(prefix + "projects.html", "Apps")
        + link(home + "#automation", "Automation")
        + link(home + "#experience", "Career")
    )
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{site}{path}"><meta name="theme-color" content="#faf9f5">
<meta property="og:type" content="website"><meta property="og:url" content="{site}{path}">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:image" content="{site}{cover}">
<meta property="og:image:alt" content="{image_alt}">{image_size}<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{site}{cover}"><meta name="twitter:image:alt" content="{image_alt}">
<link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg?brand=rl"><link rel="apple-touch-icon" href="{prefix}assets/rasmus-lantz-rl.png"><link rel="stylesheet" href="{prefix}styles.css"><script defer src="{prefix}script.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a><header class="mast wrap"><a class="brand" href="{home}"><img class="monogram" src="{prefix}favicon.svg?brand=rl" width="34" height="34" alt=""><span class="brand-name">Rasmus Lantz</span></a>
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


def home_intro():
    return """<section class="intro wrap" aria-labelledby="intro-title"><div><p class="location">Software engineer · Barcelona</p><h1 id="intro-title">Apps <em>&amp;</em> automation.</h1></div><p>I’m Rasmus. I build mobile apps and help small teams automate everyday work, from answering a shopper’s question to preparing a shipment of steel.</p></section>"""


def app_collection():
    controls = """<div class="slide-controls" hidden>
<button type="button" class="playback" aria-label="Pause slideshow"><span class="playback-icon" aria-hidden="true"></span></button>
<button type="button" class="prev-slide" aria-label="Previous app">←</button>
<span class="slide-position" aria-hidden="true">1 / 7</span>
<button type="button" class="next-slide" aria-label="Next app">→</button></div>"""
    return f"""<section class="wrap collection" id="apps" aria-label="Featured apps">
<div class="show-window">{controls}<div class="stage">{"".join(stage(a, i == 0) for i, a in enumerate(apps))}</div></div>{switcher()}
<div class="shelf-links">{link("projects.html", "Browse all seven apps →", "textlink")}{link(store, "App Store portfolio ↗", "quietlink")}</div></section>"""


def route_examples(c):
    if "examples" not in c:
        return ""
    options = []
    for i, (label, outcome) in enumerate(c["examples"]):
        key = f"{c['slug']}-example-{i}"
        options.append(
            f'<label><input type="radio" name="{c["slug"]}-examples" aria-describedby="{key}" {"checked" if i == 0 else ""}>'
            f'{escape(label)}</label><p id="{key}">{escape(outcome)}</p>'
        )
    return (
        '<fieldset class="routes"><legend>Try an example request</legend><div>'
        + "".join(options)
        + "</div></fieldset>"
    )


def flow_panel(c, i):
    tabid = "case-" + c["slug"]
    steps = "".join(
        f"<li><strong>{escape(name)}</strong><span>{escape(detail)}</span></li>"
        for name, detail in c["steps"]
    )
    measure = (
        f'<div class="measure"><b>{escape(c["metric"])}</b><span>{escape(c["unit"])}</span></div>'
        if c["metric"]
        else ""
    )
    if "before" in c:
        measure = f'<figure class="times"><figcaption>Time per delivery note</figcaption><div>Manual preparation<strong>{escape(c["before"])}</strong></div><i class="manual-bar" aria-hidden="true"></i><div>Automated run<strong>{escape(c["after"])}</strong></div><i class="automated-bar" aria-hidden="true"></i></figure>'
    return f'''<details class="case" id="{tabid}" name="casebook" {"open" if i == 0 else ""}><summary><span class="case-owner">{escape(c["company"])}</span><span>{escape(c["label"])}</span><i aria-hidden="true"></i></summary><div class="case-body">
<div class="case-main"><h3>{escape(c["title"])}</h3><p>{escape(c["context"])}</p><p>{escape(c["build"])}</p>
<h4>What changed</h4><p>{escape(c["result"])}</p><p class="tech">{escape(c["tools"])}</p></div>
<div class="flow">{measure}<h4>How it works</h4><ol>{steps}</ol>{route_examples(c)}</div></div></details>'''


def workflows():
    return (
        '<section class="workflows" id="automation"><div class="wrap workflow-inner"><header class="section-head"><div><p class="section-label">Client work</p><h2>Inside the workflows.</h2></div><p>Five systems I built for document handling, commerce and technical support.</p></header>'
        + "".join(flow_panel(c, i) for i, c in enumerate(cases))
        + "</div></section>"
    )


def tools_section():
    pin, infra = data["other"]
    return f"""<section class="wrap block" id="tools"><header class="section-head"><div><p class="section-label">Independent tools</p><h2>Desktop & infrastructure.</h2></div></header>
<div class="tools-grid"><article><figure><img src="assets/pinshift.webp" loading="lazy" alt="PinShift running on macOS with a test coordinate selected"></figure><h3>{pin[0]}</h3><p>{escape(pin[2])}</p><p class="tech">{escape(pin[3])}</p>{link("https://pinshift.pages.dev/", "Visit PinShift ↗", "textlink")}</article>
<article><figure><img src="assets/raspberry-pi.webp" loading="lazy" alt="Illustrative rendering of a Raspberry Pi with power and Ethernet connected"><figcaption>Illustration of the hardware</figcaption></figure>
<h3>n8n on a Raspberry Pi</h3><p>{escape(infra[2])} The workflows run on the server while I manage it remotely through Tailscale.</p><p class="tech">{escape(infra[3])}</p></article></div></section>"""


def experience():
    entries = []
    for name, role, when, intro, bullets in data["experience"]:
        entries.append(
            f'<details class="job"><summary><span>{escape(when)}</span><strong>{escape(name)}</strong><small>{escape(role)}</small><i aria-hidden="true"></i></summary><div>{("<p>" + escape(intro) + "</p>") if intro else ""}<ul>'
            + "".join("<li>" + escape(b) + "</li>" for b in bullets)
            + "</ul></div></details>"
        )
    return (
        '<section class="wrap block" id="experience"><header class="section-head"><h2>Experience.</h2><p>Alongside these roles, I’ve designed, released and supported independent products since June 2024.</p></header>'
        + "".join(entries)
        + "</section>"
    )


def education():
    skills = "".join(
        "<dt>" + escape(k) + "</dt><dd>" + escape(v) + "</dd>" for k, v in data["tools"]
    )
    return f"""<section class="wrap block ed" id="education"><div><h2>Education & languages.</h2><dl><dt>Mid Sweden University</dt><dd>Software Engineering, 180 ECTS · Sep 2024 – Jun 2028 expected. My degree is fully online and compatible with full-time work. Coursework includes object-oriented and reactive programming in Java.</dd><dt>Stanford University</dt><dd>Code in Place (CS106A), certificate of completion, June 2023. Python, data structures and a final project.</dd><dt>Languages</dt><dd>Swedish and Spanish (native). English and Catalan (fluent).</dd></dl></div><div><h2>Technical skills.</h2><dl>{skills}</dl></div></section>"""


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
            f'''<a class="catalog-card visual-{a["slug"]}" href="{path_to_app(a)}"><div class="catalog-art cover-photo visual-{a["slug"]}">{sample}</div><div class="catalog-name">{picture(a, 0)}<div><h2 class="wordmark">{a["name"]}</h2><p>{escape(a["subtitle"])}</p></div><span aria-hidden="true">↗</span></div></a>'''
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
        + workflows()
        + tools_section()
        + experience()
        + education()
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
    for i, a in enumerate(apps):
        (root / path_to_app(a)).write_text(detail(a, apps[(i + 1) % len(apps)]))
    routes = {
        "case-studies": "automation",
        "automation": "automation",
        "engineering": "tools",
        "results": "apps",
        "experience": "experience",
        "now": "experience",
        "hobbies": "apps",
        "contact": "contact",
    }
    for page, section in routes.items():
        dest = "index.html#" + section
        (root / f"{page}.html").write_text(
            f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Rasmus Lantz · Portfolio</title><link rel="canonical" href="{site}"><meta http-equiv="refresh" content="0;url={dest}"></head><body><p><a href="{dest}">Continue to the portfolio</a></p></body></html>\n'
        )
    pages = ["", "projects.html"] + [path_to_app(a) for a in apps]
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{site}{page}</loc></url>\n" for page in pages)
        + "</urlset>\n"
    )


if __name__ == "__main__":
    render()
