"""Webinars section for pascalailabs.com in the site's new design system (the one live on /events, /platform).

Shell = the live site's own server-rendered markup and CSS, saved 30 Nov 2026:
  - light nav from _src/live/live-news-body.html, dark-hero nav + footer from _src/live/live-events.html
  - _src/live/_next = the live CSS bundles and fonts
Page bodies copy the live /events and /events/hong-kong-2026 section patterns class for class.
Resources menu gains "Webinars".

    python3 build.py   -> site/
    ./deploy.sh        -> Vercel preview (pascal-webinar-preview)
"""
import html, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "_src", ROOT / "site"
LIVE = "https://www.pascalailabs.com"
DEMO = LIVE + "/demo"
KOTAK = "/webinars/building-an-ai-ready-investment-bank"
M = "/webinars/media"

RESOURCES = [("News", "/news"), ("Events", "/events"), ("Webinars", "/webinars"), ("About", "/about"), ("Careers", "/careers")]
INDUSTRIES = [("Hedge Funds", "/solutions/hedge-funds"), ("Asset & Wealth Management", "/solutions/asset-wealth-management"),
              ("Banks & Financial Institutions", "/solutions/banking"), ("Asset Servicing", "/solutions/asset-servicing"),
              ("Private Equity & Private Credit", "/solutions/private-equity-credit"),
              ("Corporate Treasury & Hedge Accounting", "/solutions/treasury-hedge-accounting"), ("Customer stories", "/customer-stories")]

# live new-design class strings (from /events and /events/hong-kong-2026)
H2 = "font-sora text-[clamp(32px,3.2vw,44px)] font-normal leading-tight tracking-[-0.04em] text-[#0B1F21]"
SEC = "mx-auto w-full max-w-[1280px] px-6 md:px-16 py-20 md:py-[120px]"
IN = "mx-auto w-full max-w-[1280px] px-6 md:px-16"
INPUT = "h-12 w-full rounded border border-[rgba(232,241,238,0.22)] bg-white/[0.04] px-3.5 text-base text-white placeholder:text-white/50 outline-none transition-[border-color,background] focus:border-[#55C390] focus:bg-white/[0.07]"
LABEL = "grid gap-2 text-[13.5px] text-[#9DB8B1]"
CHEVRON = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="wbx-chev shrink-0 text-gray-500" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
LOCK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'


# ---------------------------------------------------------------- live shell
def body(name):
    b = (SRC / "live" / name).read_text()
    b = b[b.index("<body"):]
    return re.sub(r"<script[\s\S]*?</script>", "", b)


def dropdown(items, current):
    links = "".join(
        f'<a href="{h if h.startswith("/webinars") else LIVE + h}" class="block px-4 py-2.5 font-nunito_sans text-[14px] transition-colors md:text-base '
        + ('bg-[rgba(23,26,29,0.03)] text-gray-900' if h == current else 'text-gray-700 hover:bg-[rgba(23,26,29,0.02)] hover:text-primary-500')
        + f'">{html.escape(t)}</a>' for t, h in items)
    return ('<div class="absolute top-full left-1/2 z-50 pt-2 -translate-x-1/2 wbx-dd" hidden>'
            '<div class="min-w-[180px] overflow-hidden rounded-xl bg-white py-1 shadow-[0px_4px_24px_0px_rgba(0,0,0,0.12)]">' + links + '</div></div>')


def fix(s, current="/webinars"):
    s = re.sub(r' srcSet="[^"]*"', "", s)
    s = re.sub(r'src="/_next/image\?url=%2F_next%2Fstatic%2Fmedia%2FFull_logo\.2f52a663\.png[^"]*"', 'src="/_next/static/media/Full_logo.2f52a663.png"', s)
    s = s.replace('loading="lazy" ', "")
    s = re.sub(r'href="/(?!webinars)([^"]*)"', lambda m: f'href="{LIVE}/{m.group(1)}"', s)
    s = s.replace(";opacity:0;transform:translateY(60px)", "").replace(' style="opacity:0;transform:translateY(60px)"', "")
    for label, items in (("Resources", RESOURCES), ("Industries", INDUSTRIES)):
        s = re.sub(r'(<div class="relative"><button type="button" class="flex items-center gap-1[^"]*"[^>]*>' + label + r'<svg.*?</svg></button>)(</div>)',
                   lambda m: m.group(1).replace("<button ", "<button data-dd ", 1) + dropdown(items, current) + m.group(2), s, count=1, flags=re.S)
    s = s.replace('<button class="box-border flex h-9', '<button data-demo class="box-border flex h-9')
    return s


def shell():
    light, dark = body("live-news-body.html"), body("live-events.html")
    nav_l = fix(light[light.index('<nav class'):light.index("</nav>") + 6]).replace("<nav class", '<nav data-wbx-nav="light" class', 1)
    nav_d = fix(dark[dark.index('<nav class'):dark.index("</nav>") + 6]).replace("<nav class", '<nav data-wbx-nav="dark" class', 1)
    foot = fix(dark[dark.index('<div class="bg-gray-950">', dark.index("</main>")):dark.index('<!--$--><!--/$--><div role="region"')])
    top = (f'<div role="region" aria-label="Webinar announcement" class="wbx-topbar fixed top-0 left-0 right-0 z-[60] flex h-9 w-full items-center justify-center bg-primary-500 px-4 text-center font-nunito_sans text-sm text-white">'
           f'<a href="{KOTAK}" class="max-w-full truncate transition-opacity hover:opacity-90"><span>Pascal AI x Kotak Investment Banking — Webinar</span>'
           f'<span class="mx-2 opacity-80">/</span><span class="underline underline-offset-2">Watch Now →</span></a></div>')
    mobile = ('<div class="wbx-mnav" hidden><div class="wbx-mnav-in">'
              + "".join(f'<a href="{LIVE}{h}">{t}</a>' for t, h in [("Product", "/platform"), ("Security", "/security"), ("Pascal Academy", "/pascal-academy")])
              + "<p>Industries</p>" + "".join(f'<a class="sub" href="{LIVE}{h}">{html.escape(t)}</a>' for t, h in INDUSTRIES)
              + "<p>Resources</p>" + "".join(f'<a class="sub" href="{h if h.startswith("/webinars") else LIVE + h}">{t}</a>' for t, h in RESOURCES)
              + f'<a class="wbx-mnav-btn" href="{DEMO}">Book a demo</a></div></div>')
    head = (f'<div style="--webinar-banner-h:36px">{top}{nav_l}{nav_d}'
            '<div class="h-[calc(76px+var(--webinar-banner-h))] max-[979px]:block min-[980px]:h-[calc(73px+var(--webinar-banner-h))]" aria-hidden="true"></div></div>' + mobile)
    body_tag = re.match(r"<body[^>]*>", light).group(0)
    return body_tag, head, foot


def faq(items, title="Frequently asked questions"):
    """The live homepage FAQ (dark, dot grid), class for class. It sits last, right on the dark footer."""
    def chev(open_):
        state = "rotate-180 text-gray-25" if open_ else "text-gray-400"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" aria-hidden="true" data-slot="icon" '
                f'class="h-5 w-5 shrink-0 stroke-2 transition-transform duration-200 ease-out {state}"><path stroke-linecap="round" stroke-linejoin="round" d="m19.5 8.25-7.5 7.5-7.5-7.5"></path></svg>')
    rows = "".join(
        f'<div class="border-b border-white/10"><button type="button" class="flex w-full items-center justify-between gap-4 py-6 text-left md:py-7" aria-expanded="{"true" if i == 0 else "false"}">'
        f'<span class="text-base font-semibold leading-snug text-gray-25 md:text-lg">{html.escape(q)}</span>{chev(i == 0)}</button>'
        f'<p class="pb-6 text-base leading-relaxed text-gray-400 md:pb-7"{"" if i == 0 else " hidden"}>{a}</p></div>'
        for i, (q, a) in enumerate(items))
    return ('<section id="faq" data-nav-surface="dark" class="relative isolate w-full bg-gray-950 py-20 md:py-28 px-4 sm:px-8 lg:px-12 xl:px-16" aria-labelledby="faq-title">'
            '<div class="pointer-events-none absolute inset-0 -z-10" aria-hidden="true" style="background-image:radial-gradient(rgba(255,255,255,0.07) 1px, transparent 1px);background-size:28px 28px"></div>'
            '<div class="mx-auto w-full max-w-7xl lg:grid lg:grid-cols-[minmax(0,0.4fr)_minmax(0,0.6fr)] lg:gap-16">'
            f'<h2 id="faq-title" class="font-sora text-[28px] font-normal leading-[1.12] tracking-[-0.02em] text-gray-25 sm:text-[34px] md:text-[40px] lg:sticky lg:top-24 lg:self-start">{title}</h2>'
            f'<div class="w-full wbx-faq">{rows}</div></div></section>')


CTA = (f'<section class="bg-[#052A2E] px-4 sm:px-8 lg:px-12 xl:px-16 py-16 md:py-20" data-nav-surface="dark" aria-labelledby="cta-title">'
       f'<div class="mx-auto w-full max-w-7xl flex flex-col gap-6 md:flex-row md:items-center md:justify-between"><div class="max-w-xl">'
       f'<h2 id="cta-title" class="font-sora text-2xl font-light tracking-tight text-white md:text-3xl">See Pascal on Your Firm&#x27;s Own Data</h2>'
       f'<p class="mt-3 text-base leading-relaxed text-[#B7CCC6]">Book a demo and we will show how context-driven agents work inside your perimeter.</p></div>'
       f'<a class="inline-flex h-11 shrink-0 items-center justify-center rounded-full bg-white px-6 text-sm font-medium text-[#052A2E] hover:bg-white/90" href="{DEMO}">Book a demo</a></div></section>')


def crumbs(*trail):
    out = [f'<span class="flex items-center gap-2"><a class="hover:text-white" href="{LIVE}/">Home</a></span>']
    for i, (t, h) in enumerate(trail):
        last = i == len(trail) - 1
        inner = f'<span class="text-[#E8F1EE]" aria-current="page">{t}</span>' if last else f'<a class="hover:text-white" href="{h}">{t}</a>'
        out.append(f'<span class="flex items-center gap-2"><span aria-hidden="true">/</span>{inner}</span>')
    return '<nav aria-label="Breadcrumb" class="mb-8 flex flex-wrap items-center gap-2 text-sm text-[#9DB8B1]">' + "".join(out) + "</nav>"


def page(path, title, desc, main, extra_head="", extra_js="", og="kotak-ib-poster.jpg"):
    body_tag, head, foot = shell()
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charSet="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"/><link rel="canonical" href="https://pascalailabs.com{path}"/>
<meta property="og:title" content="{html.escape(title)}"/><meta property="og:description" content="{html.escape(desc)}"/><meta property="og:image" content="https://pascalailabs.com{M}/{og}"/>
<link rel="icon" href="{LIVE}/favicon.ico" sizes="any"/>
<link rel="stylesheet" href="/_next/static/css/cc52566c6d25cf74.css"/><link rel="stylesheet" href="/_next/static/css/3669333f827b3e40.css"/>
<link rel="stylesheet" href="{M}/webinars.css"/>{extra_head}
</head>{body_tag}<div class="flex flex-col min-h-screen ">{head}<main class="flex-1">{main}</main>{foot}</div>
<script src="{M}/chrome.js" defer></script>{extra_js}</body></html>"""
    f = OUT / path.lstrip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc)


# ---------------------------------------------------------------- /webinars
WEBINARS = [
    dict(title="Where Alpha Comes From: When Every Fund House Has AI", href="/webinars/where-alpha-comes-from", date="December 8, 2026", iso="2026-12-08",
         meta="45 min", img="kotak-amc-card-3x2.webp", alt="Where Alpha Comes From, with Sudheer Guntupalli and Vibhav Viswanathan", cta="Watch the preview"),
    dict(title="Building an AI-Ready Investment Bank: Where Deal Teams Should Start", href=KOTAK, date="November 12, 2026", iso="2026-11-12",
         meta="51 min", img="kotak-ib-card-3x2.webp", alt="Building an AI-Ready Investment Bank, with Shailesh Jha and Vibhav Viswanathan", cta="Watch the preview"),
    dict(title="Beyond Automation: The Future of Agentic AI Workflows", href=LIVE + "/news", date="June 9, 2026", iso="2026-06-09",
         meta="With Eagle Alpha", img="eagle-alpha-card-3x2.webp", alt="Beyond Automation webinar with Vibhav Viswanathan, Wilson Chan and Rohan Kodialam", cta="Get access"),
    dict(title="How GenAI Is Used by Top Investment Firms", href=LIVE + "/news", date="July 14, 2025", iso="2025-07-14",
         meta="Vibhav Viswanathan", img="genai-card-3x2.webp", alt="How GenAI Is Used By Top Investment Firms, by Vibhav Viswanathan", cta="Get access"),
]

HUB_FAQ = [
    ("Are Pascal webinars free?", "Yes. Every recording is free to watch. Some sessions play a short preview first and ask for a few details before the full recording."),
    ("Who are the webinars for?", "Investment bankers, fund managers, analysts and operations teams working out where AI fits in their own workflows."),
    ("Can I suggest a topic or speaker?", f'Yes. Write to us through the <a class="text-gray-25 underline underline-offset-[3px]" href="{LIVE}/about">About page</a> and the team will get back to you.'),
    ("Do the speakers speak for their firms?", "Guest speakers share their personal views, which do not necessarily represent the views of their employers."),
]


def hub():
    cards = "".join(f"""<li class="list-none"><a class="group flex h-full flex-col overflow-hidden rounded-xl border border-gray-200 bg-white transition-shadow hover:shadow-[0_12px_40px_-12px_rgba(11,31,33,0.18)]" href="{w['href']}"{' rel="noopener"' if w['href'].startswith('http') else ''}>
<div class="relative aspect-[3/2] w-full overflow-hidden bg-[#E8EDEB]"><img alt="{html.escape(w['alt'])}" decoding="async" class="wbx-fill object-cover transition-transform duration-300 group-hover:scale-[1.02]" src="{M}/{w['img']}" width="1200" height="800"/></div>
<div class="flex flex-1 flex-col p-5 md:p-6"><p class="text-xs font-medium uppercase tracking-wider text-[#6B7979]"><time dateTime="{w['iso']}">{w['date']}</time><span aria-hidden="true"> · </span>{html.escape(w['meta'])}</p>
<h3 class="mt-3 font-sora text-xl font-light leading-snug tracking-tight text-[#0B1F21] group-hover:text-[#07434A] md:text-[1.35rem]">{html.escape(w['title'])}</h3>
<span class="mt-auto pt-5 text-sm font-medium text-[#279C7B]">{w['cta']}</span></div></a></li>""" for w in WEBINARS)
    main = f"""<section class="-mt-[73px] bg-[#052A2E] px-4 sm:px-8 lg:px-12 xl:px-16 pb-16 pt-[8.75rem] text-white md:pb-20 md:pt-40" data-nav-surface="dark" aria-labelledby="webinars-hub-title"><div class="mx-auto w-full max-w-7xl">{crumbs(("Webinars", "/webinars"))}
<div class="mt-8 grid gap-8 lg:grid-cols-2 lg:gap-16"><h1 id="webinars-hub-title" class="font-sora text-4xl font-light tracking-tight md:text-5xl lg:text-6xl">Webinars</h1>
<p class="max-w-lg self-end text-lg leading-relaxed text-[#B7CCC6]">Recorded conversations with bankers, fund managers and the Pascal team on where AI is working across institutional finance.</p></div></div></section>
<section class="border-b border-gray-200 bg-white px-4 sm:px-8 lg:px-12 xl:px-16 py-14 md:py-20" aria-labelledby="od-title"><div class="mx-auto w-full max-w-7xl"><div class="max-w-2xl">
<h2 id="od-title" class="font-sora text-3xl font-light tracking-tight text-[#0B1F21] md:text-4xl">On-Demand Sessions</h2>
<p class="mt-4 text-base leading-relaxed text-[#33464A]">Watch any time. New sessions are added after each live event.</p></div>
<ul class="mt-10 grid list-none gap-6 p-0 sm:grid-cols-2 lg:grid-cols-3 lg:gap-8">{cards}</ul></div></section>
{CTA}{faq(HUB_FAQ)}"""
    page("/webinars", "Webinars | Pascal AI", "On-demand webinars from Pascal AI on how investment banks, asset managers and hedge funds put AI to work.", main)


# ---------------------------------------------------------------- Kotak page
CHAPTERS = [(0, "0:00", "Introductions"), (224, "3:44", "Where a deal team's time goes"), (470, "7:50", "Breaking down the pitch book"),
            (848, "14:08", "Data sources and precision"), (990, "16:30", "AI and the breadth of research"),
            (1162, "19:22", "The ROI: 25 to 30 hours per analyst"), (1425, "23:45", "What stays with the banker"),
            (1611, "26:51", "Business development and deal sourcing"), (1741, "29:01", "From experiments to production"),
            (2207, "36:47", "Data privacy and governance"), (2410, "40:10", "Audience Q&A: the cost of waiting"),
            (2590, "43:10", "Trust and hallucinations"), (2679, "44:39", "Does AI replace analysts?"), (2797, "46:37", "Which teams should go first")]
PREVIEW = {224: "In the preview", 470: "Starts in the preview"}

DISCLAIMER = ("The views expressed in this webinar are the speakers' personal views and do not necessarily reflect the views of Kotak Investment Banking, "
              "Kotak Mahindra Group, Pascal AI Labs or any other organisation. This session is for information only and does not constitute investment advice or a recommendation.")

KOTAK_FAQ = [
    ("Is the webinar free?", "Yes. The first five minutes play without sign-up, and the full 51-minute recording is free after a short form."),
    ("Who is the webinar for?", "Investment bankers, deal team leads and anyone planning how a bank or advisory firm should start using AI."),
    ("Do the speakers represent their firms' views?", "No. The views expressed are the speakers' personal views. The session is for information only and is not investment advice."),
    ("Can I see Pascal on my own deal work?", f'Yes. <a class="text-gray-25 underline underline-offset-[3px]" href="{DEMO}">Book a demo</a> and the team will walk through pitch book and company profile workflows on your documents.'),
]


def speaker(img, name, role, org, li):
    return (f'<div class="grid content-start gap-0.5"><div class="relative mb-4 aspect-[4/5] w-full max-w-[260px] overflow-hidden bg-[#8E8A8A]">'
            f'<img alt="{name}" class="wbx-fill object-cover" src="{M}/{img}" width="600" height="750"/></div>'
            f'<p class="font-sora text-[18px] font-medium tracking-tight text-[#0B1F21] md:text-[19px]">{name}</p>'
            f'<p class="text-[14.5px] leading-snug text-[#33464A]">{role}</p><p class="text-[14.5px] text-[#6B7979]">{org}</p>'
            + (f'<a href="{li}" target="_blank" rel="noopener noreferrer" class="mt-3 text-[13.5px] text-[#6B7979] underline decoration-[#D3D9D5] underline-offset-[3px] hover:text-[#0B1F21]">LinkedIn profile</a>' if li else "") + '</div>')


def kotak():
    chapters = "".join(
        f'<li data-t="{t}"><button type="button"><time>{ts}</time><span class="font-sora">{html.escape(n)}</span>'
        + (f'<em>{PREVIEW[t]}</em>' if t in PREVIEW else f'<i class="wb-lock">{LOCK}</i>') + "</button></li>" for t, ts, n in CHAPTERS)
    main = f"""<section class="-mt-[73px] bg-[#052A2E] text-white" data-nav-surface="hero" aria-labelledby="page-title">
<div class="{IN} pb-0 pt-36 md:pt-[180px]">{crumbs(("Webinars", "/webinars"), ("Kotak Investment Banking", KOTAK))}
<p class="wbx-kick flex flex-wrap items-center gap-3.5 text-[15px] text-white/78"><span class="border-r border-white/35 pr-3.5 font-medium text-white">Webinar</span><span>Kotak Investment Banking x Pascal AI</span></p>
<h1 id="page-title" class="wbx-h1 mt-6 max-w-[980px] font-sora text-[clamp(36px,4.4vw,64px)] font-normal leading-[1.04] tracking-[-0.04em] text-white">Building an AI-Ready Investment Bank</h1>
<p class="wbx-h1-sub mt-4 font-sora text-[clamp(24px,2.6vw,38px)] font-normal leading-tight tracking-[-0.03em] text-white/86">Where Deal Teams Should Start</p>
<div class="mt-[34px] flex"><a href="#watch" class="inline-flex h-11 items-center justify-center rounded-full bg-white px-5 text-[15px] font-medium text-[#052A2E] hover:bg-white/90">Watch the preview</a></div></div>
<div class="relative mt-20 {IN}"><dl class="grid border-t border-white/20 py-[26px] md:grid-cols-3">
<div class="grid gap-1.5 py-3.5 md:py-0 md:pr-8"><dt class="text-[13px] text-white/58">Recorded</dt><dd class="text-lg font-medium text-white">12 November 2026</dd></div>
<div class="grid gap-1.5 border-t border-white/14 py-3.5 md:border-l md:border-t-0 md:border-white/20 md:px-8 md:py-0"><dt class="text-[13px] text-white/58">Length</dt><dd class="text-lg font-medium text-white">51 minutes<small class="mt-0.5 block text-[13.5px] font-normal text-white/60">First 5 minutes free to watch</small></dd></div>
<div class="grid gap-1.5 border-t border-white/14 py-3.5 md:border-l md:border-t-0 md:border-white/20 md:pl-8 md:py-0"><dt class="text-[13px] text-white/58">Speakers</dt><dd class="text-lg font-medium text-white">Shailesh Jha and Vibhav Viswanathan<small class="mt-0.5 block text-[13.5px] font-normal text-white/60">Kotak Investment Banking · Pascal AI Labs</small></dd></div>
</dl></div></section>

<section id="watch" class="bg-[#031B1E] px-6 md:px-16 pb-16 pt-4 md:pb-20" data-nav-surface="dark" aria-label="Webinar video"><div class="mx-auto w-full max-w-[1152px]">
<div class="wb-player" data-webinar="kotak-ib-ai-ready-investment-bank" data-length="51 minutes" data-preview-start="223.5" data-preview-len="315" data-full-src="">
<video class="wb-video" controls playsinline preload="metadata" poster="{M}/kotak-ib-poster.webp" width="1280" height="720" aria-label="Webinar video: Building an AI-Ready Investment Bank"><source src="{M}/kotak-ib-preview.mp4" type="video/mp4"></video>
<div class="wb-gate" hidden><div class="wb-gate-in"><p class="wb-gate-k">End of the free preview</p><p class="wb-gate-h font-sora">Watch the full 51-minute session</p>
<p class="wb-gate-p">The rest covers data sources, the ROI case, governance, audience questions and which teams should go first.</p>
<a class="inline-flex h-11 items-center justify-center rounded-full bg-white px-6 text-[15px] font-medium text-[#052A2E] hover:bg-white/90" href="#access">Sign up to keep watching</a>
<button type="button" class="wb-replay">Replay the preview</button></div></div></div>
<div class="wbx-under"><p class="wb-status"><span class="wb-badge">Free preview</span><span data-status>5 minutes of 51. Sign up below for the full recording.</span></p>
<p class="wbx-disc"><span>Disclaimer:</span> {DISCLAIMER}</p></div></div></section>

<section class="{SEC}" aria-labelledby="about-title"><div class="{IN}"><div class="grid items-start gap-8 md:grid-cols-[1fr_1.5fr] md:gap-16">
<h2 id="about-title" class="{H2}">About the webinar</h2>
<div class="space-y-[22px] text-lg leading-[1.7] text-[#33464A]"><p><strong class="font-medium text-[#0B1F21]">Shailesh Jha</strong> (VP, Kotak Investment Banking) joins <strong class="font-medium text-[#0B1F21]">Vibhav Viswanathan</strong> (Co-founder and CEO, Pascal AI Labs) to talk through where AI fits in a deal team's week.</p>
<p>They cover where an analyst's hours go today, how a pitch book breaks down into steps AI can take on, the data sources and precision bankers need, the return on the time saved, and what it takes to move from trials to production with the right governance in place.</p></div></div>
<dl class="mt-14 grid border-y border-[#E3E7E4] md:grid-cols-3"><div class="py-6 md:pr-7"><dt class="text-[13px] text-[#6B7979]">Format</dt><dd class="mt-2 text-base leading-snug text-[#0B1F21]">Recorded fireside conversation with audience Q&amp;A</dd></div>
<div class="border-t border-[#E3E7E4] py-6 md:border-l md:border-t-0 md:px-7"><dt class="text-[13px] text-[#6B7979]">For</dt><dd class="mt-2 text-base leading-snug text-[#0B1F21]">Investment bankers, deal team leads and their analysts</dd></div>
<div class="border-t border-[#E3E7E4] py-6 md:border-l md:border-t-0 md:pl-7"><dt class="text-[13px] text-[#6B7979]">Access</dt><dd class="mt-2 text-base leading-snug text-[#0B1F21]">Free preview, full recording after sign-up</dd></div></dl></div></section>

<section class="border-t border-[#E3E7E4] {SEC}" aria-labelledby="speakers-title"><div class="{IN} grid items-start gap-8 md:grid-cols-[1fr_1.5fr] md:gap-16">
<h2 id="speakers-title" class="{H2}">Speakers</h2><div class="grid grid-cols-2 gap-5 md:gap-12">
{speaker("speaker-shailesh.webp", "Shailesh Jha", "Vice President", "Kotak Investment Banking", "https://www.linkedin.com/in/shailesh-jha-075271a/")}
{speaker("speaker-vibhav.webp", "Vibhav Viswanathan", "Co-founder and CEO", "Pascal AI Labs", "https://www.linkedin.com/in/vibhav-viswanathan-13550015")}
</div></div></section>

<section class="border-t border-[#E3E7E4] bg-[#F6F3EA] {SEC}" aria-labelledby="ch-title"><div class="{IN}">
<h2 id="ch-title" class="{H2} mb-4">What&#x27;s Covered</h2><p class="mb-12 max-w-[640px] text-base leading-relaxed text-[#33464A]">Fourteen chapters. The free preview covers the first two topics; pick any chapter after you sign up.</p>
<ol class="wb-ch m-0 list-none border-b border-[#D3D9D5] p-0">{chapters}</ol></div></section>

<section id="access" class="bg-[#052A2E] text-[#E8F1EE] {SEC}" data-nav-surface="dark" aria-labelledby="access-title"><div class="{IN} grid items-start gap-10 lg:grid-cols-[1fr_1.35fr] lg:gap-20">
<div><h2 id="access-title" class="font-sora text-[clamp(32px,3.2vw,44px)] font-normal leading-tight tracking-[-0.04em] text-white">Watch the full recording</h2>
<p class="mt-4 max-w-[420px] text-[17px] leading-relaxed text-[#B7CCC6]">Share a few details to watch all 51 minutes, including the audience questions.</p></div>
<div><form class="grid gap-5 wb-form" data-webinar-form novalidate>
<div class="grid gap-5 sm:grid-cols-2"><label class="{LABEL}">Full name<input autoComplete="name" required class="{INPUT}" name="name"/></label><label class="{LABEL}">Work email<input type="email" autoComplete="email" required class="{INPUT}" name="email"/></label></div>
<div class="grid gap-5 sm:grid-cols-2"><label class="{LABEL}">Company name<input autoComplete="organization" required class="{INPUT}" name="organization"/></label><label class="{LABEL}">Job title<input autoComplete="organization-title" required class="{INPUT}" name="jobTitle"/></label></div>
<p class="wb-err" role="alert" hidden></p>
<div class="mt-2 flex flex-col items-start justify-between gap-6 border-t border-[rgba(141,226,181,0.16)] pt-6 sm:flex-row sm:items-center"><p class="max-w-[380px] text-[13px] text-[#9DB8B1]">By submitting, you agree to be contacted by us about this and future sessions.</p>
<button type="submit" class="inline-flex h-12 shrink-0 items-center justify-center rounded-full bg-white px-7 text-[15px] font-medium text-[#052A2E] transition hover:bg-white/90 disabled:opacity-60">Watch the full session</button></div></form>
<div class="wb-done" hidden><p class="font-sora text-2xl text-white">You&#x27;re in</p><p class="mt-3 text-[17px] leading-relaxed text-[#B7CCC6]" data-done-msg></p></div></div></div></section>

<section class="{SEC}" aria-labelledby="host-title"><div class="{IN}"><h2 id="host-title" class="{H2} mb-12">Hosted by</h2><div class="grid gap-6 md:grid-cols-2">
<div class="grid grid-rows-[auto_1fr] border border-[#E3E7E4] bg-white"><div class="flex min-h-[200px] items-center justify-center border-b border-[#E3E7E4] bg-[#F3F7F5] p-8"><img alt="Pascal AI" src="{M}/pascal-logo.png" class="h-12 w-auto"/></div>
<div class="p-8"><h3 class="font-sora text-[26px] font-normal leading-tight tracking-tight text-[#0B1F21]">Pascal AI Labs</h3><p class="mt-3.5 text-base leading-relaxed text-[#33464A]">Context-driven AI agents for institutional finance, across the front, middle and back office for <a class="text-[#1E8673] underline decoration-[#1E8673]/35 underline-offset-[3px]" href="{LIVE}/solutions/banking">banks</a>, <a class="text-[#1E8673] underline decoration-[#1E8673]/35 underline-offset-[3px]" href="{LIVE}/solutions/hedge-funds">hedge funds</a> and <a class="text-[#1E8673] underline decoration-[#1E8673]/35 underline-offset-[3px]" href="{LIVE}/solutions/asset-wealth-management">asset managers</a>.</p></div></div>
<div class="grid grid-rows-[auto_1fr] border border-[#E3E7E4] bg-white"><div class="flex min-h-[200px] items-center justify-center border-b border-[#E3E7E4] bg-[#F3F7F5] p-8"><img alt="Kotak Investment Banking" src="{M}/kotak-ib-logo.png" class="h-12 w-auto"/></div>
<div class="p-8"><h3 class="font-sora text-[26px] font-normal leading-tight tracking-tight text-[#0B1F21]">Kotak Investment Banking</h3><p class="mt-3.5 text-base leading-relaxed text-[#33464A]">The investment banking arm of the Kotak Mahindra Group, advising companies on capital raising and mergers and acquisitions.</p></div></div>
</div></div></section>
{CTA}{faq(KOTAK_FAQ)}"""
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"VideoObject","name":"Building an AI-Ready Investment Bank: Where Deal Teams Should Start",'
          '"description":"Shailesh Jha (VP, Kotak Investment Banking) and Vibhav Viswanathan (Co-founder and CEO, Pascal AI Labs) on where deal teams should start with AI.",'
          f'"thumbnailUrl":"https://pascalailabs.com{M}/kotak-ib-poster.jpg","uploadDate":"2026-11-30","duration":"PT50M46S",'
          f'"contentUrl":"https://pascalailabs.com{M}/kotak-ib-preview.mp4","publisher":{{"@type":"Organization","name":"Pascal AI Labs"}}}}</script>')
    page(KOTAK, "Building an AI-Ready Investment Bank | Webinar | Pascal AI",
         "Webinar with Kotak Investment Banking on where deal teams should start with AI: pitch books, data sources, ROI, governance and which teams go first.",
         main, extra_head=ld, extra_js=f'<script src="{M}/webinar.js" defer></script>')


# ---------------------------------------------------------------- Kotak AMC page (Sudheer Guntupalli, 8 Dec 2026)
AMC = "/webinars/where-alpha-comes-from"
# output timeline of kotak-amc-webinar/output/Kotak-AMC-x-Pascal-AI-Webinar.mp4 (44:57)
AMC_CHAPTERS = [(0, "0:00", "Introductions"), (78, "1:18", "How AI is changing investment research"), (273, "4:33", "Where an analyst's time goes"),
                (850, "14:10", "What AI gives back to the desk"), (1212, "20:12", "The ROI of AI"),
                (1492, "24:52", "Is there still an edge when everyone has AI?"), (1984, "33:04", "Where a fund house should start"),
                (2331, "38:51", "Audience Q&A: trusting AI output"), (2566, "42:46", "Cutting through the AI hype")]
AMC_PREVIEW = {78: "In the preview", 273: "Starts in the preview", 1984: "Excerpt in the preview"}
# preview clip (kotak-amc-webinar/web_preview.py) = full 1:17.7-6:21.3, a 2.5 s card, then full 37:05.9-38:47.0 at preview 306.1
AMC_PT = {1984: 306.1}  # chapter -> where its excerpt starts inside the preview clip

AMC_DISCLAIMER = ("The views expressed in this webinar are the speakers' personal views and do not necessarily reflect the views of Kotak Mahindra Asset Management Company, "
                  "Kotak Mahindra Group, Pascal AI Labs or any other organisation. This session is for information only and does not constitute investment advice or a recommendation.")
AMC_NO_RECO = ("Any companies, stocks, sectors or mutual fund schemes mentioned in this session are used only as examples to explain a point. "
               "Nothing in it is a recommendation or solicitation to buy, sell or hold any security or scheme, and it should not be relied on for any investment decision. "
               "Please consult your financial adviser before investing. Mutual fund investments are subject to market risks; read all scheme related documents carefully.")

AMC_FAQ = [  # the live homepage FAQ, word for word (17 Dec 2026)
    ("How does Pascal manage my data?", "AES-256 encryption in transit and at rest, SOC 2 Type II infrastructure, strict access controls and an audit log on every action. Pascal can run on-prem or inside your VPC."),
    ("Can I upload my own data to Pascal?", "Yes. PDFs, Excel, PowerPoint, Word and images. Pascal extracts and analyses each file while preserving its original structure, and the Pascal Data Agent turns them into structured, entity-tagged data."),
    ("How does Pascal fit into existing workflows?", "Pascal works in Excel, PowerPoint, Word, Outlook, Teams and Slack, connects to SharePoint and your data providers, and brings your context into any LLM through MCP. Teams keep their existing habits, from the front office to the back office."),
    ("How does Pascal use my data?", "Pascal does not use your prompts or data for model training. Your data only serves your team, and every user sees only what their role allows."),
    ("How quickly can my team get started with Pascal?", "Full deployment takes under four weeks, including connecting your systems and setting permissions."),
    ("What kind of accuracy can I expect from Pascal?", "Every output carries source citations, and every claim is auditable back to the filing, transcript or document it came from."),
]


def amc():
    chapters = "".join(
        f'<li data-t="{t}"' + (f' data-pt="{AMC_PT[t]}"' if t in AMC_PT else "") + f'><button type="button"><time>{ts}</time><span>{html.escape(n)}</span>'
        + (f'<em>{AMC_PREVIEW[t]}</em>' if t in AMC_PREVIEW else f'<i class="wb-lock">{LOCK}</i>') + "</button></li>" for t, ts, n in AMC_CHAPTERS)
    li_icon = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>'

    def sp(img, name, role, org, li):
        return (f'<div class="wbn-card wbn-sp"><img alt="{name}" src="{M}/{img}" width="800" height="1000"/><h3>{name}</h3><p>{role}<br>{org}</p>'
                f'<a href="{li}" target="_blank" rel="noopener noreferrer">{li_icon}LinkedIn</a></div>')

    main = f"""<div class="wbn">
<section class="wbn-hero" data-nav-surface="hero" aria-labelledby="page-title"><div class="wbn-in">
<nav aria-label="Breadcrumb" class="wbn-crumbs"><a href="{LIVE}/">Home</a><span aria-hidden="true">/</span><a href="/webinars">Webinars</a><span aria-hidden="true">/</span><span aria-current="page">Kotak Mutual Fund</span></nav>
<p class="wbn-kick"><b>Webinar</b>&nbsp;&nbsp;·&nbsp;&nbsp;Kotak Mutual Fund x Pascal AI</p>
<h1 id="page-title" class="wbn-h1">Where Alpha Comes From</h1>
<p class="wbn-sub">When Every Fund House Has AI</p>
<div class="wbn-actions"><a href="#watch" class="wbn-btn wbn-btn-w">Watch the preview</a><a href="#access" class="wbn-btn wbn-btn-o">Get the full recording</a></div>
<dl class="wbn-facts"><div><dt>Recorded</dt><dd>8 December 2026</dd></div><div><dt>Length</dt><dd>45 minutes<small>First 5 minutes free to watch</small></dd></div>
<div><dt>Speakers</dt><dd>Sudheer Guntupalli and Vibhav Viswanathan<small>Kotak Mutual Fund · Pascal AI Labs</small></dd></div></dl>

<div id="watch" aria-label="Webinar video">
<div class="wb-player" data-webinar="kotak-amc-where-alpha-comes-from" data-length="45 minutes" data-preview-start="77.7" data-preview-len="407.2" data-seg-len="303.6" data-resume="381.3" data-full-src="">
<video class="wb-video" controls playsinline preload="metadata" poster="{M}/kotak-amc-poster.webp" width="1280" height="720" aria-label="Webinar video: Where Alpha Comes From"><source src="{M}/kotak-amc-preview.mp4" type="video/mp4"></video>
<div class="wb-gate" hidden><div class="wb-gate-in"><p class="wb-gate-k">End of the free preview</p><p class="wb-gate-h">Watch the full 45-minute session</p>
<p class="wb-gate-p">The rest covers the three I's of ideation, what AI gives back to the desk, the ROI case, where the edge comes from and audience questions on trust.</p>
<a class="wbn-btn wbn-btn-w" href="#access">Sign up to keep watching</a>
<button type="button" class="wb-replay">Replay the preview</button></div></div></div>
<div class="wbn-under"><p class="wb-status"><span class="wb-badge">Free preview</span><span data-status>5 minutes of 45. Sign up for the full recording.</span></p><a href="#access">Get the full recording</a></div>
<div class="wbn-disc"><p><strong>Disclaimer.</strong> {AMC_DISCLAIMER}</p><p><strong>No stock recommendation.</strong> {AMC_NO_RECO}</p></div>
</div></div></section>

<section class="wbn-sec wbn-grey" aria-labelledby="about-title"><div class="wbn-in"><div class="wbn-split">
<h2 id="about-title" class="wbn-h2">About the webinar</h2>
<div><p class="wbn-lead">AI has moved into the investment process faster than most fund houses expected. In Mercer&#x27;s February 2026 survey of 131 asset managers globally, 55% had integrated AI into at least one of their investment processes, and 91% plan to increase their use of AI over the next 12 months. As the same models reach every desk and get cheaper each year, access to AI will stop being an advantage on its own. The open question for active managers is where the edge goes next.</p>
<p class="wbn-lead"><strong>Sudheer Guntupalli</strong>, Fund Manager at Kotak Mutual Fund, and <strong>Vibhav Viswanathan</strong>, co-founder and CEO of Pascal AI Labs, take on that question from 2 sides: the investment desk, and the work of building AI for financial institutions. They discuss what AI has already changed in investment research and why access to models alone won&#x27;t stay a differentiator. They also cover why a firm&#x27;s proprietary research, institutional memory and ability to update its views may matter more, how the jobs of analysts and fund managers will change, and what governance a fund house needs before AI can influence an investment decision.</p></div></div>
<dl class="wbn-meta wbn-card"><div><dt>Format</dt><dd>Recorded fireside conversation with audience Q&amp;A</dd></div><div><dt>For</dt><dd>Fund managers, research analysts and investment heads</dd></div><div><dt>Access</dt><dd>Free preview, full recording after sign-up</dd></div></dl>
</div></section>

<section class="wbn-sec wbn-grey2" aria-labelledby="speakers-title"><div class="wbn-in wbn-split">
<h2 id="speakers-title" class="wbn-h2">Speakers</h2><div class="wbn-speakers">
{sp("speaker-sudheer.webp", "Sudheer Guntupalli", "Fund Manager", "Kotak Mutual Fund", "https://www.linkedin.com/in/sudheer-guntupalli-8482186b/")}
{sp("speaker-vibhav-wbn.webp", "Vibhav Viswanathan", "Co-founder and CEO", "Pascal AI Labs", "https://www.linkedin.com/in/vibhav-viswanathan-13550015")}
</div></div></section>

<section class="wbn-sec wbn-dark" data-nav-surface="dark" aria-labelledby="ch-title"><div class="wbn-in wbn-split">
<div><h2 id="ch-title" class="wbn-h2">What&#x27;s covered</h2><p class="wbn-lead" style="margin-top:16px;font-size:16px;max-width:340px">Nine chapters. The free preview covers the first two; pick any chapter after you sign up.</p></div>
<ol class="wb-ch m-0 list-none p-0">{chapters}</ol></div></section>

<section id="access" class="wbn-sec wbn-grey" aria-labelledby="access-title"><div class="wbn-in wbn-signup">
<div><h2 id="access-title" class="wbn-h2">Watch the full recording</h2><p class="wbn-lead">Share a few details to watch all 45 minutes, including the audience questions.</p></div>
<div class="wbn-card wbn-form-card"><form class="wb-form wbn-form" data-webinar-form novalidate>
<div class="wbn-row"><label>Full name<input autoComplete="name" required name="name"/></label><label>Work email<input type="email" autoComplete="email" required name="email"/></label></div>
<div class="wbn-row"><label>Company name<input autoComplete="organization" required name="organization"/></label><label>Job title<input autoComplete="organization-title" required name="jobTitle"/></label></div>
<p class="wb-err" role="alert" hidden></p>
<div class="wbn-form-foot"><p>By submitting, you agree to be contacted by us about this and future sessions.</p><button type="submit" class="wbn-btn">Watch the full session</button></div></form>
<div class="wb-done" hidden><p>You&#x27;re in</p><p data-done-msg></p></div></div></div></section>

<section class="wbn-sec wbn-grey2" aria-labelledby="host-title"><div class="wbn-in"><h2 id="host-title" class="wbn-h2">Hosted by</h2><div class="wbn-hosts">
<div class="wbn-card wbn-host"><div class="wbn-host-logo"><img alt="Pascal AI" src="{M}/pascal-logo.png" style="height:44px"/></div>
<div><h3>Pascal AI Labs</h3><p>Context-driven AI agents for institutional finance, across the front, middle and back office for <a href="{LIVE}/solutions/banking">banks</a>, <a href="{LIVE}/solutions/hedge-funds">hedge funds</a> and <a href="{LIVE}/solutions/asset-wealth-management">asset managers</a>.</p></div></div>
<div class="wbn-card wbn-host"><div class="wbn-host-logo"><img alt="Kotak Mutual Fund" src="{M}/kotak-mf-logo.png" style="height:64px"/></div>
<div><h3>Kotak Mutual Fund</h3><p>Managed by Kotak Mahindra Asset Management Company, the asset management arm of the Kotak Mahindra Group.</p></div></div>
</div></div></section>
</div>
{faq(AMC_FAQ)}"""
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"VideoObject","name":"Where Alpha Comes From: When Every Fund House Has AI",'
          '"description":"Sudheer Guntupalli (Fund Manager, Kotak Mutual Fund) and Vibhav Viswanathan (Co-founder and CEO, Pascal AI Labs) on where the edge comes from when every fund house has AI.",'
          f'"thumbnailUrl":"https://pascalailabs.com{M}/kotak-amc-poster.jpg","uploadDate":"2026-12-17","duration":"PT44M57S",'
          f'"contentUrl":"https://pascalailabs.com{M}/kotak-amc-preview.mp4","publisher":{{"@type":"Organization","name":"Pascal AI Labs"}}}}</script>')
    page(AMC, "Where Alpha Comes From | Webinar | Pascal AI",
         "Webinar with Kotak Mutual Fund on where the edge comes from when every fund house has AI: analyst time, ROI, institutional context and trusting AI output.",
         main, extra_head=ld, extra_js=f'<script src="{M}/webinar.js" defer></script>', og="kotak-amc-poster.jpg")


# ---------------------------------------------------------------- demo-request thank-you
# The one-click "Yes, set up a demo for me" link in the Kotak IB cold email lands here. Kit tags the clicker
# (link trigger), so this page only has to confirm. Not linked from the site, not indexed.
RECORDING = "https://drive.google.com/file/d/1Hb_eTYlIS2VAoK7Zj2oc_fkcNep62COk/view"


def demo_requested():
    main = f"""<section class="-mt-[73px] bg-[#052A2E] text-white" data-nav-surface="hero" aria-labelledby="page-title">
<div class="{IN} pb-24 pt-36 md:pt-[180px]"><div class="max-w-[760px]">
<div id="ask"><p class="wbx-kick flex flex-wrap items-center gap-3.5 text-[15px] text-white/78"><span class="border-r border-white/35 pr-3.5 font-medium text-white">Demo request</span><span>One last step</span></p>
<h1 id="page-title" class="wbx-h1 mt-6 max-w-[980px] font-sora text-[clamp(36px,4.4vw,64px)] font-normal leading-[1.04] tracking-[-0.04em] text-white">Confirm your demo request</h1>
<p class="mt-6 max-w-[620px] text-lg leading-relaxed text-[#B7CCC6]">Click below and someone from the Pascal team will email you to set up a 15-minute demo at a time that suits you.</p>
<div class="mt-10 flex flex-wrap gap-4"><button type="button" id="confirm" class="inline-flex h-11 items-center justify-center rounded-full bg-white px-6 text-[15px] font-medium text-[#052A2E] hover:bg-white/90">Confirm my demo request</button></div></div>
<div id="done" hidden><p class="wbx-kick flex flex-wrap items-center gap-3.5 text-[15px] text-white/78"><span class="border-r border-white/35 pr-3.5 font-medium text-white">Demo request</span><span>Received</span></p>
<p class="wbx-h1 mt-6 max-w-[980px] font-sora text-[clamp(36px,4.4vw,64px)] font-normal leading-[1.04] tracking-[-0.04em] text-white">Thank you. We&#x27;ll be in touch shortly.</p>
<p class="mt-6 max-w-[620px] text-lg leading-relaxed text-[#B7CCC6]">We&#x27;ll run the workflows Shailesh describes on your team&#x27;s own material.</p>
<div class="mt-10 flex flex-wrap gap-4"><a href="{RECORDING}" target="_blank" rel="noopener" class="inline-flex h-11 items-center justify-center rounded-full bg-white px-6 text-[15px] font-medium text-[#052A2E] hover:bg-white/90">Watch the recording</a>
<a href="{LIVE}/platform" class="inline-flex h-11 items-center justify-center rounded-full border border-white/40 px-6 text-[15px] font-medium text-white hover:bg-white/10">Explore the platform</a></div></div>
</div></div></section>"""
    page("/webinars/demo-requested", "Thank you | Pascal AI", "Your demo request has been received.", main,
         extra_head='<meta name="robots" content="noindex, nofollow"/>', extra_js=ALERT_JS.replace("__SRC__", "kotak"))


# Same demo ask, for Alpha & Agents Substack posts (link in the post's closing section).
SUBSTACK = "https://vibhavviswanathan.substack.com"


def demo_requested_newsletter():
    main = f"""<section class="-mt-[73px] bg-[#052A2E] text-white" data-nav-surface="hero" aria-labelledby="page-title">
<div class="{IN} pb-24 pt-36 md:pt-[180px]"><div class="max-w-[760px]">
<div id="ask"><p class="wbx-kick flex flex-wrap items-center gap-3.5 text-[15px] text-white/78"><span class="border-r border-white/35 pr-3.5 font-medium text-white">Demo request</span><span>One last step</span></p>
<h1 id="page-title" class="wbx-h1 mt-6 max-w-[980px] font-sora text-[clamp(36px,4.4vw,64px)] font-normal leading-[1.04] tracking-[-0.04em] text-white">Confirm your demo request</h1>
<p class="mt-6 max-w-[620px] text-lg leading-relaxed text-[#B7CCC6]">Leave your work email and someone from the Pascal team will write to you to set up a 15-minute demo at a time that suits you.</p>
<style>#demo-email::placeholder{{color:rgba(255,255,255,.6)}}#demo-email:focus{{border-color:#fff}}</style><form id="demo-form" class="mt-10 flex flex-wrap" style="max-width:620px;gap:12px"><label for="demo-email" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Work email</label>
<input id="demo-email" type="email" required autocomplete="email" placeholder="Work email" style="height:44px;min-width:260px;flex:1;border-radius:999px;border:1px solid rgba(255,255,255,.4);background:rgba(255,255,255,.08);padding:0 20px;font-size:15px;color:#fff;outline:none"/>
<button type="submit" id="confirm" class="inline-flex h-11 items-center justify-center rounded-full bg-white px-6 text-[15px] font-medium text-[#052A2E] hover:bg-white/90">Confirm my demo request</button></form></div>
<div id="done" hidden><p class="wbx-kick flex flex-wrap items-center gap-3.5 text-[15px] text-white/78"><span class="border-r border-white/35 pr-3.5 font-medium text-white">Demo request</span><span>Received</span></p>
<p class="wbx-h1 mt-6 max-w-[980px] font-sora text-[clamp(36px,4.4vw,64px)] font-normal leading-[1.04] tracking-[-0.04em] text-white">Thank you. We&#x27;ll be in touch shortly.</p>
<p class="mt-6 max-w-[620px] text-lg leading-relaxed text-[#B7CCC6]">We&#x27;ll walk through Pascal on your team&#x27;s own material.</p>
<div class="mt-10 flex flex-wrap gap-4"><a href="{SUBSTACK}" target="_blank" rel="noopener" class="inline-flex h-11 items-center justify-center rounded-full bg-white px-6 text-[15px] font-medium text-[#052A2E] hover:bg-white/90">Read Alpha &amp; Agents</a>
<a href="{LIVE}/platform" class="inline-flex h-11 items-center justify-center rounded-full border border-white/40 px-6 text-[15px] font-medium text-white hover:bg-white/10">Explore the platform</a></div></div>
</div></div></section>"""
    page("/newsletter/demo-requested", "Thank you | Pascal AI", "Your demo request has been received.", main,
         extra_head='<meta name="robots" content="noindex, nofollow"/>', extra_js=NEWSLETTER_JS)


# The page always asks for a work email, so every alert names a real address. From Kit the link also carries
# ?s={{ subscriber.id }} (src=aakit), which adds their Kit profile to the alert.
# Substack can't put a subscriber id in the link, so there this page asks for a work email and sends it in the POST body
# (never in the URL). ?p=<post key> names the post in the alert.
NEWSLETTER_JS = """<script>(function(){var q=new URLSearchParams(location.search),pk=(q.get("p")||"").toLowerCase().replace(/[^a-z0-9-]/g,"").slice(0,60),s=(q.get("s")||"").replace(/[^0-9]/g,""),t0=Date.now(),mv=0;
history.replaceState(null,"",location.pathname);
var em=document.getElementById("demo-email");
["mousemove","touchstart","scroll","keydown"].forEach(function(e){addEventListener(e,function(){mv++},{passive:true})});
document.getElementById("demo-form").addEventListener("submit",function(ev){ev.preventDefault();
var d={dt:Date.now()-t0,mv:mv,tr:ev.isTrusted?1:0,wd:navigator.webdriver?1:0};
fetch("https://alpha-agents-mailer.vercel.app/api/demo-click?src="+(s?"aakit":"aa")+"&s="+s+"&p="+pk+"&h="+encodeURIComponent(JSON.stringify(d)),{method:"POST",keepalive:true,mode:"cors",headers:{"Content-Type":"application/json"},body:JSON.stringify({email:em.value.trim()})}).catch(function(){});
document.getElementById("ask").hidden=true;document.getElementById("done").hidden=false;});})();</script>"""


# Tells the team someone asked: one call to the alpha-agents-mailer alert endpoint, which emails marketing@
# with a link to the subscriber in Kit. Runs in the browser, so link scanners that don't run JS won't trigger it.
ALERT_JS = """<script>(function(){var q=new URLSearchParams(location.search),s=(q.get("s")||"").replace(/[^0-9]/g,""),t0=Date.now(),mv=0;
history.replaceState(null,"",location.pathname);
["mousemove","touchstart","scroll","keydown"].forEach(function(e){addEventListener(e,function(){mv++},{passive:true})});
document.getElementById("confirm").addEventListener("click",function(ev){
var d={dt:Date.now()-t0,mv:mv,tr:ev.isTrusted?1:0,wd:navigator.webdriver?1:0,px:ev.clientX||0};
fetch("https://alpha-agents-mailer.vercel.app/api/demo-click?src=__SRC__&s="+s+"&h="+encodeURIComponent(JSON.stringify(d)),{method:"POST",keepalive:true,mode:"cors"}).catch(function(){});
document.getElementById("ask").hidden=true;document.getElementById("done").hidden=false;});})();</script>"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "live" / "_next", OUT / "_next")
    media = OUT / "webinars" / "media"
    shutil.copytree(SRC / "media", media)
    for f in ("webinars.css", "chrome.js", "webinar.js"):
        shutil.copy(SRC / f, media / f)
    hub()
    kotak()
    amc()
    demo_requested()
    demo_requested_newsletter()
    print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("index.html")))


if __name__ == "__main__":
    main()
