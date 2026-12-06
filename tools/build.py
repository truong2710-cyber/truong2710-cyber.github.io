"""Build the website into site/. Run from anywhere: python tools/build.py

Set CONTACT_EMAIL to show an email link; it is remembered in tools/contact.txt.
"""

import hashlib
import html
import os
import pathlib
import shutil
import sys

repo = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo / "tools"))
from details import DETAILS  # noqa: E402

tools, out = repo / "tools", repo / "site"
for d in ("img", "cv", "publications", "assets/pdf"):
    (out / d).mkdir(parents=True, exist_ok=True)
shutil.copy(tools / "style.css", out / "style.css")
shutil.copy(tools / "app.js", out / "app.js")
shutil.copy(tools / "paper.js", out / "paper.js")
shutil.copy(tools / "theme.js", out / "theme.js")
# Version tags make browsers fetch new CSS and JS after every change.
VER = {n: hashlib.sha1((out / n).read_bytes()).hexdigest()[:8] for n in ("style.css", "app.js", "paper.js", "theme.js")}

saved = tools / "contact.txt"
email = os.environ.get("CONTACT_EMAIL", "").strip()
if email:
    saved.write_text(email)
elif saved.exists():
    email = saved.read_text().strip()

JNCA = "Journal of Network and Computer Applications"
ME = "<strong>Truong Q. Vu</strong>"

# area, title, authors, venue, image, paper url, code url
PUBS = [
    ("med", "Attention-Based Prototype Calibration for Multi-Rater Few-Shot Medical Image Segmentation",
     f"{ME}, Minh Khoi Ho, Yutong Xie", "MICCAI 2026", "JAPC",
     "https://papers.miccai.org/miccai-2026/paper/3792_paper.pdf", "https://github.com/truong2710-cyber/JAPC"),
    ("cv", "Low-Rank Prompt Adaptation for Open-Vocabulary Object Detection",
     f"Zekun Zhang*, {ME}*, Minh Hoai (* equal contribution)", "ICCV 2025 Workshop", "grounding_dino",
     "https://openaccess.thecvf.com/content/ICCV2025W/MMFM/papers/Zhang_Low-Rank_Prompt_Adaptation_for_Open-Vocabulary_Object_Detection_ICCVW_2025_paper.pdf",
     "https://github.com/cvlab-stonybrook/PromptAdaptOVD"),
    ("cv", "Efficiency-preserving Scene-adaptive Object Detection",
     f"Zekun Zhang, {ME}, Minh Hoai", "BMVC 2024", "moe",
     "https://bmva-archive.org.uk/bmvc/2024/papers/Paper_14/paper.pdf",
     "https://github.com/cvlab-stonybrook/scenes100/tree/main/moe"),
    ("wsn", "STEAM: Securing the connections in wireless sensor networks with varying target priority",
     f"{ME}, Minh T. Trinh, Hien Q. Ta, Hanh T. Nguyen, Binh T.T. Huynh", "Computer Networks, 2026", "steam",
     "https://doi.org/10.1016/j.comnet.2026.112024", None),
    ("wsn", "SPARTA-GEMSTONE: A two-phase approach for efficient node placement in 3D WSNs under Q-Coverage and Q-Connectivity constraints",
     f"{ME}, The Minh Trinh, Thi Hanh Nguyen, Van Chien Trinh, Thi Thanh Binh Huynh, Xuan Thang Nguyen, Cong Phap Huynh",
     f"{JNCA}, 2025", "sparta_gemstone", "https://doi.org/10.1016/j.jnca.2025.104175", "https://github.com/truong2710-cyber/SPARTA-GEMSTONE"),
    ("wsn", "Striking the perfect balance: Multi-objective optimization for minimizing deployment cost and maximizing coverage with Harmony Search",
     f"{ME}, Phuc Tan Nguyen, Thi Hanh Nguyen, Thi Thanh Binh Huynh, Van Chien Trinh, Mikael Gidlund",
     f"{JNCA}, 2024", "hsa", "https://doi.org/10.1016/j.jnca.2024.104006", "https://github.com/truong2710-cyber/HSA"),
    ("wsn", "Node placement optimization under Q-Coverage and Q-Connectivity constraints in wireless sensor networks",
     f"Thi Hanh Nguyen, Thi Thanh Binh Huynh, {ME}, Phuc Tan Nguyen, Cong Phap Huynh",
     f"{JNCA}, 2023", "node", "https://doi.org/10.1016/j.jnca.2022.103578", "https://github.com/truong2710-cyber/GLA-CMFA"),
]

# Address of each paper's own page, keyed by figure name.
SLUGS = {"JAPC": "japc", "grounding_dino": "prompt-adaptation", "moe": "scene-adaptive-detection", "steam": "steam",
         "sparta_gemstone": "sparta-gemstone", "hsa": "hsa", "node": "gla-cmfa"}

# Abstracts and citations, keyed by title, from the BibTeX file kept in tools/.
abstracts, citations = {}, {}
for entry in (tools / "papers.bib").read_text().split("\n@"):
    fields = {}
    for line in entry.splitlines():
        key, sep, value = line.partition("=")
        if sep:
            fields[key.strip()] = value.strip().rstrip(",").strip("{}")
    if "abstract" in fields:
        abstracts[fields.get("title")] = fields["abstract"]
    if "title" in fields:
        skip = ("abstract", "selected", "preview", "page ")
        kept = [line for line in entry.strip().lstrip("@").splitlines() if not line.startswith(skip)]
        citations[fields["title"]] = "@" + "\n".join(kept)

pubs = ""
for area, title, authors, venue, pic, paper, code in PUBS:
    links = f'<a href="/papers/{SLUGS[pic]}/" aria-label="Project page: {title}">Project page</a>'
    links += f'<a href="{paper}" aria-label="Paper: {title}">Paper</a>'
    if code:
        links += f'<a href="{code}" aria-label="Code: {title}">Code</a>'
    abstract = f"<details><summary>Abstract</summary><p>{html.escape(abstracts[title])}</p></details>" if title in abstracts else ""
    pubs += (f'<article class="pub" data-area="{area}"><img src="/img/{pic}.jpg" alt="Figure from {title}" loading="lazy">'
             f'<div><h3>{title}</h3><p class="authors">{authors}</p><p class="venue">{venue}</p>'
             f'<div class="links">{links}</div>{abstract}</div></article>\n')


def rows(items):
    return "".join(f'<div class="row"><time>{when}</time><div><h4>{what}</h4>{body}</div></div>' for when, what, body in items)


experience = rows([
    ("Nov 2025 – Aug 2026", "Visiting Researcher, MBZUAI", "<ul><li>Designed an attention-based prototype calibration method that predicts a separate segmentation for each expert rater from a few labelled examples (MICCAI 2026, first author).</li><li>Raised mean Dice on seven-rater brain MRI from 54.0% to 66.6% over the DSPNet baseline, adding only 0.3% parameters and under 5% computation time.</li></ul><p>Supervised by Assistant Professor Yutong Xie.</p>"),
    ("Apr 2025 – Jun 2025", "AI Resident, Qualcomm AI Research", "<p>Continued the work on low-rank prompt adaptation for open-vocabulary detection, published at an ICCV 2025 workshop. Supervised by Prof. Minh Hoai Nguyen.</p>"),
    ("Feb 2023 – Mar 2025", "AI Resident, VinAI Research", "<ul><li>Scene-adaptive object detection (BMVC 2024, oral): a mixture-of-experts detector serving 100 camera scenes, gaining +8.4 AP over the base model and +4.65 AP over the best prior method at the base model’s latency.</li><li>Low-rank prompt adaptation (ICCV 2025 workshop, equal first author): raised average AP across five datasets from 26.0 (no adaptation) to 51.9 while training under 0.1% of the detector’s parameters, and matched LoRA with about 34× fewer added parameters. Applied to unseen object instance segmentation with SAM 2, it reached 82.7% against the previous best 70.0% overlap F-measure on HouseCat6D, using about 100× fewer training images.</li><li>Detection and OCR pipeline for obscured license plates (Best Applied Rotation Project, Q2 2024).</li></ul><p>Supervised by Prof. Minh Hoai Nguyen.</p>"),
    ("Oct 2020 – present", "Member, MSO Lab, HUST", "<p>Optimization algorithms for coverage and connectivity in wireless sensor networks, and mentoring new members. Four journal papers: three in Journal of Network and Computer Applications (Q1, IF 7.7) and one in Computer Networks (Q1, IF 4.7).</p><ul><li>STEAM: about 3× fewer relay nodes and 15× less computation time than the previous state of the art.</li><li>SPARTA-GEMSTONE: 13% fewer nodes and about 2,370× faster than the previous state of the art.</li><li>HSA: 10.2% more coverage and 27.7% lower cost than the best baseline in large-scale tests.</li><li>GLA-CMFA: over 3.5× fewer relay nodes than the best baseline.</li></ul><p>Supervised by Assoc. Prof. Thi Thanh Binh Huynh.</p>"),
    ("Aug 2022 – Feb 2023", "AI Engineer Intern, FPT Software", "<p>Built a Rasa chatbot that automates user inquiries for the IT helpdesk team.</p>"),
])
education = rows([
    ("2026 – present", "Institut Polytechnique de Paris", "<p>Master’s in Data and Artificial Intelligence (M1), PhD Track.</p><p class='loc'>Palaiseau, France</p>"),
    ("2019 – 2023", "Hanoi University of Science and Technology", "<p>Bachelor’s in Computer Science, Talented Program.</p><p>GPA 3.90/4.0, ranked first in the program.</p><p class='loc'>Hanoi, Vietnam</p>"),
])
awards = rows([
    ("2024", "Best Applied Rotation Project, Q2", "<p>VinAI Research</p>"),
    ("2024", "Third prize, AI Hackathon: Face Analysis Challenge", "<p>Pixta Vietnam</p>"),
    ("2024", "IELTS Academic 8.0", "<p>British Council</p>"),
    ("2023", "First prize, SoICT Hackathon, Tiki Track", ""),
    ("2023", "Best Presentation Award, graduation thesis", "<p>Optimization committee, HUST</p>"),
    ("2022", "Consolation Prize, SoICT Student Research Conference", ""),
    ("2020, 2023", "Sumitomo Sponsor Scholarship", "<p>Awarded twice at HUST</p>"),
    ("2021 – 2022", "Study Encouragement Scholarship", "<p>Awarded three times at HUST</p>"),
    ("2019", "Top 6, National High School Exam", "<p>Math, Physics and English combination</p>"),
])
skills = rows([("Programming", "Python, C/C++, Java, SQL, LaTeX", ""), ("Languages", "Vietnamese, English", "")])

news = "".join(f'<li><time>{when}</time><p>{what}</p></li>' for when, what in [
    ("Sep 2026", "Started the master’s in Data and AI (PhD Track) at Institut Polytechnique de Paris."),
    ("Jun 2026", "Our paper on multi-rater few-shot medical image segmentation was accepted to MICCAI 2026."),
    ("Jan 2026", "STEAM was published in <i>Computer Networks</i>."),
    ("Nov 2025", "Joined MBZUAI as a visiting researcher."),
    ("Oct 2025", "Our work on low-rank prompt adaptation appeared at an ICCV 2025 workshop."),
    ("Mar 2025", "SPARTA-GEMSTONE was published in <i>Journal of Network and Computer Applications</i>."),
    ("Nov 2024", "Our scene-adaptive object detection paper was an oral at BMVC 2024."),
])

contact = [("Email", "mailto:" + html.escape(email))] if email else []
contact += [("GitHub", "https://github.com/truong2710-cyber"),
            ("LinkedIn", "https://www.linkedin.com/in/truongvu2710/"),
            ("Google Scholar", "https://scholar.google.com/citations?user=5LC4Lm0AAAAJ")]
links = "".join(f'<a href="{url}">{name}</a>' for name, url in contact)

SITE = "https://truong2710-cyber.github.io"
DESC = "Truong Q. Vu is a Data and AI master’s student at Institut Polytechnique de Paris researching medical image segmentation and computer vision."
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230e1930'/%3E"
        "%3Ccircle cx='16' cy='16' r='9' fill='none' stroke='%23f2b134' stroke-width='4'/%3E%3C/svg%3E")
head = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Truong Q. Vu</title><meta name="description" content="{DESC}">
<meta property="og:title" content="Truong Q. Vu"><meta property="og:description" content="{DESC}"><meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/"><meta property="og:image" content="{SITE}/img/portrait.jpg">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#eef1f4">
<link rel="icon" href="{ICON}"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..700;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css?v={VER['style.css']}">
<script src="/theme.js?v={VER['theme.js']}"></script></head>"""

COLORS = ["#6f8bff", "#ff5f9e", "#2fd0bd", "#b18cff", "#ff8a4c", "#7ddc5a", "#4cc9ff"]  # same order as hero.py
layers = "".join(f'<img src="/img/hero/{n}.webp" alt="" data-name="{n}">' for n in [f"rater{i}" for i in range(1, 8)] + ["majority"])
layers += '<img src="/img/hero/disagreement.webp" alt="" data-name="disagreement" hidden>'
buttons = "".join(f'<button type="button" data-layer="rater{i}" aria-pressed="true" aria-label="Rater {i}" style="--c:{c}"><i></i>R{i}</button>' for i, c in enumerate(COLORS, 1))

page = head + f"""<body><a class="skip" href="#main">Skip to content</a><header><nav class="wrap" aria-label="Main"><strong>Truong Q. Vu</strong><a href="#about">About</a><a href="#publications">Publications</a><a href="#cv">CV</a><a href="#contact">Contact</a></nav></header>
<main class="wrap" id="main"><div class="hero"><div><h1>Truong<br>Q. Vu</h1>
<p class="lead">I study how segmentation and detection models can adapt when labels are scarce and experts disagree.</p>
<div class="actions"><a class="btn primary" href="#publications">Read my research</a><a class="btn" href="/assets/pdf/CV_Truong_Vu.pdf">Download CV</a></div></div>
<figure class="viewer"><div class="scan" role="img" aria-label="Brain MRI slice with outlines drawn by seven expert raters and their majority vote"><img src="/img/hero/scan.webp" alt="" width="720" height="720">{layers}</div>
<div class="controls">{buttons}<button type="button" data-layer="majority" aria-pressed="true" style="--c:#f2b134"><i></i>Majority</button><button type="button" data-layer="disagreement" aria-pressed="false" style="--c:#ff3d6e"><i></i>Disagreement</button></div>
<figcaption><p>One brain MRI slice, outlined by seven experts (QUBIQ brain-growth data, from my MICCAI 2026 paper). Toggle raters, or show where they disagree.</p></figcaption></figure></div>
<section id="about"><h2>About</h2><div class="about"><img src="/img/portrait.jpg" alt="Portrait of Truong Q. Vu" width="414" height="547"><div>
<p>I am pursuing a master’s in Data and AI (PhD Track) at Institut Polytechnique de Paris. My research focuses on medical imaging, especially multi-rater few-shot segmentation.</p>
<p>I was a visiting researcher at Mohamed bin Zayed University of Artificial Intelligence (MBZUAI) with Assistant Professor Yutong Xie. Before that, I was an AI Resident at VinAI Research and Qualcomm AI Research, working on efficient object detection with Prof. Minh Hoai Nguyen.</p>
<p>I received my bachelor’s degree in Computer Science from the Talented Program at Hanoi University of Science and Technology in 2023, with a GPA of 3.90/4.0, the highest in the program.</p></div></div>
<div class="areas"><div style="--c:var(--r2)"><h3>Medical image analysis</h3><p>Few-shot segmentation that respects how individual raters differ.</p></div>
<div style="--c:var(--r1)"><h3>Efficient object detection</h3><p>Scene adaptation and prompt tuning for open-vocabulary detectors.</p></div>
<div style="--c:var(--r3)"><h3>Network optimization</h3><p>Heuristic and evolutionary algorithms for wireless sensor networks.</p></div></div></section>
<section id="news"><h2>News</h2><ul class="news">{news}</ul></section>
<section id="publications"><h2>Publications</h2><div class="filters" role="group" aria-label="Filter publications"><button data-filter="all" aria-pressed="true">All</button><button data-filter="med" aria-pressed="false">Medical imaging</button><button data-filter="cv" aria-pressed="false">Object detection</button><button data-filter="wsn" aria-pressed="false">Sensor networks</button></div>
{pubs}</section>
<section id="cv"><h2>CV</h2><h3 class="sub first">Experience</h3>{experience}<h3 class="sub">Education</h3>{education}<h3 class="sub">Awards and certificates</h3>{awards}
<h3 class="sub">Skills</h3>{skills}<p><a class="btn" href="/assets/pdf/CV_Truong_Vu.pdf">Download CV</a></p></section></main>
<footer id="contact"><div class="wrap"><h2>Contact</h2><p>I’m happy to talk about research and collaboration.</p><div class="links">{links}</div></div></footer>
<script src="/app.js?v={VER['app.js']}"></script></body></html>"""
(out / "index.html").write_text(page)

for name in ("cv", "publications"):
    (out / name / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><meta http-equiv="refresh" content="0;url=/#{name}"><a href="/#{name}">Continue</a>')
(out / "404.html").write_text(head + '<body><main class="wrap" style="padding:5rem 0"><h1>Page not found</h1><p class="lead"><a href="/">Go to the home page</a></p></main></body></html>')
(out / ".nojekyll").write_text("")
(out / "robots.txt").write_text("User-agent: *\nAllow: /\n")
print("built", out, "| email link:", "yes" if email else "no")

# One page per paper.
ICONS = {
    "paper": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h8l6 6v14H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M14 2v6h6M9 13h8M9 17h6" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    "code": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "cite": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8 9h8M8 12h5" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
}
AREA = {"med": "Medical imaging", "cv": "Object detection", "wsn": "Sensor networks"}
NAV = ('<a class="skip" href="#main">Skip to content</a><header><nav class="wrap" aria-label="Main"><strong><a href="/">Truong Q. Vu</a></strong>'
       '<a href="/#about">About</a><a href="/#publications">Publications</a><a href="/#cv">CV</a><a href="/#contact">Contact</a></nav></header>')
import json  # noqa: E402

FIGS = json.loads((tools / "figures.json").read_text())  # written by tools/figures.py


def cell(text, tag):
    if text.startswith("**"):
        return f'<{tag} class="best">{text[2:]}</{tag}>'
    return f"<{tag}>{text}</{tag}>"


def table_html(t, number):
    width = len(t["head"])
    head = "".join(f'<th scope="col">{h}</th>' for h in t["head"])
    body = ""
    rows = t["rows"]
    for n, (kind, cells) in enumerate(rows):
        if kind == "group":
            body += f'<tr class="group"><th colspan="{width}" scope="colgroup">{cells}</th></tr>'
            continue
        first = ""
        if cells[0]:
            # A row label followed by rows with an empty label spans them.
            span = 1
            while n + span < len(rows) and rows[n + span][0] != "group" and rows[n + span][1][0] == "":
                span += 1
            first = f'<th scope="row" rowspan="{span}" class="span">{cells[0]}</th>' if span > 1 else f'<th scope="row">{cells[0]}</th>'
        body += f'<tr class="{kind}">{first}' + "".join(cell(c, "td") for c in cells[1:]) + "</tr>"
    center = " center" if t.get("center") else ""
    return (f'<figure class="table{center}"><figcaption><b>Table {number}.</b> {t["caption"]}</figcaption>'
            f'<div class="scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div></figure>')


def figure_html(slug, name, caption, number):
    fig = FIGS[slug][name]
    alt = html.escape(caption, quote=True)
    rows = ""
    for row in fig["rows"]:
        label = f'<p class="row-label">{row["label"]}</p>' if row["label"] else ""
        cells = ""
        for p in row["panels"]:
            sub_label = f'<span class="sub">{p["label"]}</span>' if p["label"] else ""
            pdf = f' data-pdf="{p["pdf"]}"' if p.get("pdf") else ""
            name = f'Figure {number}' + (f', {p["label"]}' if p["label"] else "")
            cells += (f'<div class="panel" style="flex:{p["aspect"] * 100:.2f} 1 0;--a:{p["aspect"]}"><a href="{p["zoom"]}" class="zoomable" data-name="{html.escape(name, quote=True)}"{pdf} aria-label="Enlarge {html.escape(name, quote=True)}">'
                      f'<img src="{p["src"]}" alt="{alt}" loading="lazy" style="aspect-ratio:{p["aspect"]}"></a>{sub_label}</div>')
        share = row.get("share", 1)
        style = f' style="width:{share * 100:.2f}%"' if share < 1 else ""
        many = " many" if len(row["panels"]) > 2 else ""
        rows += f'{label}<div class="prow{many}"{style}>{cells}</div>'
    return (f'<figure class="fig" style="--w:{fig["width"]}px"><div class="frame">{rows}</div>'
            f'<figcaption><b>Figure {number}.</b> {caption} <span class="zoom-hint">Select the figure to enlarge it.</span></figcaption></figure>')


def author_list(raw, marks):
    names = [a.strip() for a in raw.replace("(* equal contribution)", "").split(",")]
    if not marks:
        return ", ".join(names)
    return ", ".join(f"{n}<sup>{m}</sup>" for n, m in zip(names, marks))


for index, (area, title, authors, venue, pic, paper, code) in enumerate(PUBS):
    slug, summary, info = SLUGS[pic], abstracts.get(title, ""), DETAILS[SLUGS[pic]]
    short = html.escape(info["tldr"])
    top = head.replace("<title>Truong Q. Vu</title>", f"<title>{html.escape(title)}</title>")
    top = top.replace(f'content="{DESC}"', f'content="{short}"').replace('content="Truong Q. Vu"', f'content="{html.escape(title)}"')
    top = top.replace(f'content="{SITE}/"', f'content="{SITE}/papers/{slug}/"')
    top = top.replace(f"{SITE}/img/portrait.jpg", SITE + FIGS[slug][info["teaser"][0]]["rows"][0]["panels"][0]["src"])

    affil = "".join(f"<span><sup>{i}</sup>{a}</span>" for i, a in enumerate(info["affiliations"], 1))
    equal = '<p class="equal">* Equal contribution</p>' if "*" in authors else ""
    buttons = f'<a class="pill" href="{paper}">{ICONS["paper"]}Paper</a>'
    if code:
        buttons += f'<a class="pill" href="{code}">{ICONS["code"]}Code</a>'
    buttons += f'<a class="pill" href="#citation">{ICONS["cite"]}BibTeX</a>'

    number = 1
    teaser = figure_html(slug, *info["teaser"], number)
    steps = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in info["method"])
    tables = "".join(table_html(t, i) for i, t in enumerate(info["tables"], 1))
    figs = ""
    for name, caption in info["figures"]:
        number += 1
        figs += figure_html(slug, name, caption, number)

    prev_pub, next_pub = PUBS[index - 1], PUBS[(index + 1) % len(PUBS)]
    pager = (f'<nav class="pager" aria-label="Other papers"><a href="/papers/{SLUGS[prev_pub[4]]}/"><small>Previous paper</small>{prev_pub[1]}</a>'
             f'<a href="/papers/{SLUGS[next_pub[4]]}/"><small>Next paper</small>{next_pub[1]}</a></nav>')
    cite = ""
    if title in citations:
        cite = (f'<section id="citation"><h2>Citation</h2><div class="bib"><button type="button" class="copy" data-copy="bib">Copy</button>'
                f'<pre id="bib"><code>{html.escape(citations[title])}</code></pre></div></section>')

    body = f"""<body class="paper-page area-{area}">{NAV}
<main id="main"><div class="ph wrap"><a class="back" href="/#publications">All publications</a>
<p class="venue-chip"><span>{venue}</span><span>{AREA[area]}</span></p>
<h1>{title}</h1><p class="who">{author_list(authors, info["author_affil"])}</p>
<p class="affil">{affil}</p>{equal}<div class="pills">{buttons}</div></div>
<div class="wrap narrow"><p class="tldr"><b>In short.</b> {info["tldr"]}</p></div>
<div class="wrap wide">{teaser}</div>
<div class="wrap narrow">
<section><h2>Abstract</h2><p>{html.escape(summary)}</p></section>
<section><h2>The problem</h2><p>{info["problem"]}</p></section>
<section><h2>How it works</h2><ol class="steps">{steps}</ol></section>
<section><h2>Results</h2><p>{info["results_text"]}</p></section></div>
<div class="wrap wide">{tables}{figs}</div>
<div class="wrap narrow"><section><h2>Limitations and notes</h2><p>{info["limitations"]}</p></section>{cite}</div>
<div class="wrap wide">{pager}</div></main>
<footer class="slim"><div class="wrap"><p><a href="/">Truong Q. Vu</a>. Figures and tables are from the paper.</p></div></footer>
<script src="/paper.js?v={VER['paper.js']}"></script></body></html>"""
    (out / "papers" / slug).mkdir(parents=True, exist_ok=True)
    (out / "papers" / slug / "index.html").write_text(top + body)
print("paper pages:", len(PUBS))
