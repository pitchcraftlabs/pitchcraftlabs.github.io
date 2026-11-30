#!/usr/bin/env python3
"""Pitchcraft Labs static site generator.
Usage: python3 build.py <out_dir> [--preview]
Shared header/footer live here once (-> header.php / footer.php in WordPress).
--preview writes links as .../index.html so the site works on hosts without directory indexes.
"""
import os, re, sys, json, html, subprocess

OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
SITE = "https://pitchcraftlabs.github.io"
EMAIL = "pitchcraftlabs@gmail.com"
FORM = f"https://formsubmit.co/ajax/{EMAIL}"
PLAY_DEV = "https://play.google.com/store/apps/developer?id=Pitchcraft+Labs"
GITHUB = "https://github.com/pitchcraftlabs"
LEGACY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "legacy")  # original spark-chain legal pages

# ---------------------------------------------------------------- icons
I = {
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
 "play": '<path d="M6 4.5v15a1 1 0 0 0 1.5.86l12.8-7.5a1 1 0 0 0 0-1.72L7.5 3.64A1 1 0 0 0 6 4.5Z"/>',
 "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.1 8.3 7.5 9.5 4.4-1.2 7.5-4.9 7.5-9.5V6L12 3Z"/><path d="m9 12 2 2 4-4"/>',
 "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/>',
 "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17.5" cy="9" r="2.5"/><path d="M16 14.2a5 5 0 0 1 5.5 5"/>',
 "heart": '<path d="M12 20s-7.5-4.5-7.5-10A4.5 4.5 0 0 1 12 7.5 4.5 4.5 0 0 1 19.5 10C19.5 15.5 12 20 12 20Z"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/>',
 "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
 "game": '<rect x="2.5" y="7" width="19" height="11" rx="5.5"/><path d="M7.5 10.5v4M5.5 12.5h4"/><circle cx="15.5" cy="11.5" r="1"/><circle cx="18" cy="14" r="1"/>',
 "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
 "layers": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/>',
 "pin": '<path d="M12 21s7-6.2 7-11.5a7 7 0 1 0-14 0C5 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/>',
 "download": '<path d="M12 4v11m-5-5 5 5 5-5M4 20h16"/>',
 "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
 "bell": '<path d="M6 16V11a6 6 0 1 1 12 0v5l1.5 2h-15L6 16Z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
 "store": '<path d="M4 9.5 5.5 4h13L20 9.5M4 9.5V20h16V9.5M4 9.5a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/><path d="M10 20v-5h4v5"/>',
 "chat": '<path d="M4 5h16v11H9l-5 4V5Z"/><path d="M8 9.5h8M8 12.5h5"/>',
 "phone": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
 "trophy": '<path d="M8 4h8v5a4 4 0 0 1-8 0V4ZM8 6H4.5a3.5 3.5 0 0 0 4 4M16 6h3.5a3.5 3.5 0 0 1-4 4M12 13v4M8.5 20h7M10 17h4"/>',
 "offline": '<path d="M3 3l18 18M8.5 16.5a5 5 0 0 1 7 0M5 13a10 10 0 0 1 4-2.4M19 13a10 10 0 0 0-3.2-2.1M2 9.5a15 15 0 0 1 4.2-2.7M22 9.5a15 15 0 0 0-11-4"/><circle cx="12" cy="20" r="1"/>',
 "lock": '<rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
 "mountain": '<path d="m2 20 7-11 4 6 3-4 6 9H2Z"/>',
 "music": '<path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
 "map": '<path d="M9 4 3 6.5v13L9 17l6 2.5 6-2.5v-13L15 6.5 9 4ZM9 4v13M15 6.5v13"/>',
 "flag": '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
 "battery": '<rect x="2.5" y="7" width="17" height="10" rx="2.5"/><path d="M22 10.5v3M6 10v4M9.5 10v4"/>',
 "translate": '<path d="M4 5h9M8.5 3v2M6 5c.5 3 2.5 6 5.5 7.5M11 5c-.7 3.5-3 6.5-6.5 8"/><path d="m12.5 21 4-10 4 10M14 17.5h5"/>',
 "list": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="m3.5 6 1 1 2-2M3.5 12l1 1 2-2M3.5 18l1 1 2-2"/>',
 "ear": '<path d="M7 9a5 5 0 0 1 10 0c0 3-3 4-3 7a3 3 0 0 1-6 .5"/><path d="M10 10a2 2 0 0 1 4 0"/>',
 "eyeoff": '<path d="M3 3l18 18M10.6 6.1A9.6 9.6 0 0 1 12 6c5 0 9 6 9 6a16 16 0 0 1-2.6 3.1M6.6 6.6C4.1 8.2 3 12 3 12s4 6 9 6a8.6 8.6 0 0 0 4.4-1.2"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
 "rocket": '<path d="M12 15.5 8.5 12C10 7 13.5 3.5 20.5 3.5c0 7-3.5 10.5-8.5 12Z"/><path d="M8.5 12 5 11.5l2.5-3.5h4M12 15.5l.5 3.5 3.5-2.5v-4"/><path d="M6.5 16.5c-1.5.5-2.5 2-3 4 2-.5 3.5-1.5 4-3"/>',
 "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
 "help": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.6"/><circle cx="12" cy="17" r=".6" fill="currentColor"/>',
 "doc": '<path d="M6 3h8l4 4v14H6V3Z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
 "spark": '<path d="M4 20 20 4M14 4h6v6"/>',
}
def ic(n, size=None):
    s = f' width="{size}" height="{size}"' if size else ""
    return f'<svg viewBox="0 0 24 24"{s} fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[n]}</svg>'

MARK = ('<svg class="mark" viewBox="0 0 512 512" aria-hidden="true"><defs><linearGradient id="lm" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#7B4DFF"/><stop offset="1" stop-color="#4A1FD1"/></linearGradient></defs>'
        '<rect width="512" height="512" rx="122" fill="url(#lm)"/>'
        '<rect x="132" y="72" width="112" height="112" rx="24" fill="#fff"/><rect x="132" y="200" width="112" height="112" rx="24" fill="#fff"/>'
        '<path d="M260,96 Q260,72 284,72 A120,120 0 0 1 284,312 Q260,312 260,288 Z" fill="#fff"/>'
        '<rect x="282" y="166" width="52" height="52" rx="16" fill="#FF5C7A"/>'
        '<rect x="132" y="336" width="112" height="112" rx="24" fill="#FFB627" transform="rotate(-10 188 392)"/></svg>')

# ---------------------------------------------------------------- data
APPS = [
 dict(slug="our-tankaria", name="Maaru Tankaria", status="live", cat="Social · Community", icon="our-tankaria.png",
      tag="Your whole village, in one app.",
      short="The all-in-one community app for Tankaria — notices, masjid & janaza updates, a local bazar, chat and a trusted directory.",
      long="Maaru Tankaria brings the residents, families and well-wishers of Tankaria village together in one simple, fast app. Read village notices the moment they're posted, get masjid and janaza updates, buy and sell in the local bazar, talk with the community and find the contacts that matter — all from your phone.",
      play="https://play.google.com/store/apps/details?id=com.tankaria.community", pkg="com.tankaria.community",
      privacy="https://sites.google.com/view/maarutankaria/privacy-policy", rating="12+", color=("#F5A524", "#0F5B45"),
      features=[("bell","Village noticeboard","Announcements, community news and official village notices in one place."),
                ("pin","Masjid & janaza updates","Namaz timings, event info and janaza announcements as they happen."),
                ("store","Tankaria Bazar","A local marketplace to buy, sell and promote items, services and businesses."),
                ("chat","Community chat","Discussions and conversations with people from your own village."),
                ("users","Community directory","Emergency contacts, local services and neighbourhood information."),
                ("lock","Privacy-minded","Data is encrypted in transit and you can ask for your data to be deleted.")],
      screen=[("bell","Village notice"),("pin","Janaza update"),("store","Bazar listing"),("chat","Community chat")]),
 dict(slug="spark-chain", name="Spark Chain", status="soon", cat="Puzzle game", icon="spark-chain.png",
      tag="One tap. Endless chain reactions.",
      short="Tap one rocket, watch it ignite the next, and clear the board in as few taps as possible.",
      long="Spark Chain is a free, offline puzzle game built around one satisfying idea: tap a single rocket and watch it set off the next one, and the next. Plan the perfect first tap to clear the whole board with as few moves as possible, across hundreds of hand-tuned levels and eight worlds full of mirrors, portals, star bombs and frozen rockets.",
      pkg="com.pitchcraftlabs.sparkchain", rating="13+", color=("#7B4DFF", "#2B1B6B"),
      legal=[("Privacy policy","privacy.html"),("Terms","terms.html"),("Delete your data","delete-data.html")],
      features=[("layers","Hundreds of levels","Hand-tuned puzzles across 8 worlds that get smarter as you go."),
                ("rocket","Power pieces","Comet, Cross Blaster and Nova Core — plus mirrors, portals, star bombs and frozen rockets."),
                ("trophy","Leaderboards","Live world leaderboard and achievements with Google Play Games."),
                ("flag","Daily Challenge","A fresh challenge every day, plus missions and badges to collect."),
                ("offline","Plays offline","Small download, no account needed, play anywhere."),
                ("heart","Free to play","Rewarded ads are optional — you never have to watch one to keep playing.")],
      screen=[("rocket","World 1 · Level 12"),("trophy","Leaderboard"),("flag","Daily Challenge"),("layers","8 worlds")]),
 dict(slug="hill-rush", name="Hill Rush", status="soon", cat="Racing · Physics", icon="hill-rush.png",
      tag="Climb higher. Go further.",
      short="A physics-driven hill-climb racer with original handcrafted levels, punchy sound and global leaderboards.",
      long="Hill Rush is our take on the hill-climb racer: balance your throttle, read the terrain and push your ride as far up the hills as it will go. Every level is designed from scratch, with its own music, sound effects and a quick tutorial so anyone can jump straight in.",
      rating="—", color=("#FFB627", "#E5484D"),
      features=[("mountain","Real physics","Every bump, slope and landing is driven by a physics engine — skill matters."),
                ("map","Original levels","Handcrafted stages built from scratch, not copied from anyone."),
                ("music","Fresh sound & music","Original sound effects and soundtrack made for the game."),
                ("trophy","Leaderboards","See how far you climb compared with players everywhere."),
                ("game","Quick tutorial","Learn the controls in seconds and start racing."),
                ("heart","Free to play","Download and play for free.")],
      screen=[("mountain","Stage 1 · Countryside"),("trophy","Best distance"),("map","Choose stage"),("music","Sound on")]),
 dict(slug="kriya", name="KRIYA", status="soon", cat="Productivity · Voice", icon="kriya.png",
      tag="Say it. KRIYA remembers it.",
      short="A hands-free voice task assistant — wake it with your voice, speak in your own language, and your task is saved.",
      long="KRIYA turns your voice into tasks. Say “Wake Up KRIYA”, speak naturally in Gujarati, Hindi, English or another language, and the task is saved exactly in the language you spoke. Voice lock means it listens to your voice only — so a room full of KRIYA phones won't all wake up at once.",
      rating="—", color=("#A855F7", "#1A1D3A"),
      features=[("mic","Hands-free wake word","Say “Wake Up KRIYA” and it starts listening — even from other apps."),
                ("ear","Voice lock","Responds only to the phone owner's voice."),
                ("translate","Any language","Speak in Gujarati, Hindi, English and more — tasks stay in your language."),
                ("list","Tasks by voice","Add tasks without typing a single word."),
                ("battery","Battery friendly","Designed to work on your phone's default battery settings."),
                ("eyeoff","Ad-free","A clean, focused experience with no ads.")],
      screen=[("mic","Listening…"),("list","Call Ahmed at 5"),("translate","દૂધ લાવવું"),("check","Task saved")]),
]
LIVE = [a for a in APPS if a["status"] == "live"]; SOON = [a for a in APPS if a["status"] == "soon"]

NAV = [("Apps", "apps/"), ("About", "about/"), ("Press", "press/"), ("Support", "support/"), ("Contact", "contact/")]

# ---------------------------------------------------------------- helpers
def esc(s): return html.escape(s, quote=True)

class Page:
    def __init__(self, path):
        self.path = path  # e.g. "about/index.html"
        self.depth = path.count("/")
    def u(self, target):
        """relative URL to target ('' = home, 'apps/', 'spark-chain/privacy.html', 'assets/...')"""
        pre = "../" * self.depth
        if PREVIEW and (target == "" or target.endswith("/")): target += "index.html"
        return (pre + target) or "./"

def badge(a):
    return ('<span class="badge badge--live"><span class="dot-live"></span>Live on Play</span>' if a["status"] == "live"
            else '<span class="badge badge--soon">Coming soon</span>')

def head(p, title, desc, canon, extra=""):
    full = title if "Pitchcraft" in title else f"{title} · Pitchcraft Labs"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}/{canon}">
<meta name="theme-color" content="#0E0A24">
<meta property="og:type" content="website"><meta property="og:site_name" content="Pitchcraft Labs">
<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}/{canon}"><meta property="og:image" content="{SITE}/assets/img/brand/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{p.u('favicon.png')}">
<link rel="apple-touch-icon" href="{p.u('assets/img/brand/apple-touch-icon.png')}">
<link rel="manifest" href="{p.u('site.webmanifest')}">
<link rel="preload" href="{p.u('assets/fonts/poppins-Bold.woff')}" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{p.u('assets/css/main.css')}">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="loader" aria-hidden="true"><div class="lb"><i></i><i></i><i></i><i></i></div></div>
<div class="bg-glow" aria-hidden="true"></div><div class="bg-grid" aria-hidden="true"></div><div class="cursor-glow" aria-hidden="true"></div><div class="noise" aria-hidden="true"></div>
'''

def header(p, active):
    links = "".join(f'<a href="{p.u(h)}"{" aria-current=\"page\"" if active == n else ""}>{n}</a>' for n, h in NAV)
    return f'''<header class="site-header">
  <div class="bar">
    <a class="brand" href="{p.u('')}" aria-label="Pitchcraft Labs home">{MARK}<span>Pitchcraft<small>LABS</small></span></a>
    <nav class="nav" aria-label="Main">{links}<a class="btn btn--sm" href="{p.u('')}#beta" style="color:#fff">Join the beta</a></nav>
    <a class="btn btn--sm header-cta" href="{p.u('contact/')}" data-magnetic>Let's talk {ic('arrow')}</a>
    <button class="nav-toggle" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</header>
'''

def footer(p):
    apps = "".join(f'<li><a href="{p.u(a["slug"]+"/")}">{a["name"]}</a></li>' for a in APPS)
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-about">
        <a class="brand" href="{p.u('')}">{MARK}<span>Pitchcraft<small>LABS</small></span></a>
        <p>An independent studio from India crafting Android apps and games people actually enjoy using — block by block.</p>
        <div class="socials">
          <a href="mailto:{EMAIL}" aria-label="Email">{ic('mail')}</a>
          <a href="{PLAY_DEV}" target="_blank" rel="noopener" aria-label="Google Play">{ic('play')}</a>
          <a href="{GITHUB}" target="_blank" rel="noopener" aria-label="GitHub">{ic('github')}</a>
        </div>
      </div>
      <div><h4>Apps</h4><ul>{apps}<li><a href="{p.u('apps/')}">All apps →</a></li></ul></div>
      <div><h4>Studio</h4><ul><li><a href="{p.u('about/')}">About</a></li><li><a href="{p.u('press/')}">Press kit</a></li><li><a href="{p.u('contact/')}">Contact</a></li><li><a href="{p.u('')}#beta">Beta testing</a></li></ul></div>
      <div><h4>Help</h4><ul><li><a href="{p.u('support/')}">Support &amp; FAQ</a></li><li><a href="{p.u('privacy/')}">Privacy policy</a></li><li><a href="{p.u('terms/')}">Terms of use</a></li><li><a href="{p.u('support/')}#delete">Delete your data</a></li></ul></div>
    </div>
    <div class="giant" aria-hidden="true">Pitchcraft</div>
    <div class="foot-bottom"><span>© <span data-year>2026</span> Pitchcraft Labs · Made in India</span><a href="mailto:{EMAIL}">{EMAIL}</a></div>
  </div>
</footer>
<button class="back-top" aria-label="Back to top"><svg viewBox="0 0 48 48" width="48" height="48" style="position:absolute;inset:-1px"><circle cx="24" cy="24" r="22" fill="none" stroke="#FFB627" stroke-width="2" transform="rotate(-90 24 24)"/></svg>{ic('arrow')}</button>
<div class="toast" role="status" aria-live="polite"></div>
<script src="{p.u('assets/js/main.js')}" defer></script>
</body>
</html>
'''

def app_card(p, a, wide=False, i=0):
    tags = "".join(f'<span class="tag">{t}</span>' for t in a["cat"].split(" · "))
    return f'''<a class="card app-card rv rv-d{i%4+1}{' app-card--wide' if wide else ''}" href="{p.u(a['slug']+'/')}" data-status="{a['status']}" data-tilt="6">
  <span class="shine"></span>
  <div class="top"><img class="app-ic" src="{p.u('assets/img/apps/'+a['icon'])}" alt="{a['name']} icon" width="120" height="120" loading="lazy">{badge(a)}</div>
  <div class="body"><div class="tags">{tags}</div><h3>{a['name']}</h3><p>{a['short']}</p><span class="more">{'View app' if a['status']=='live' else 'Get a sneak peek'} {ic('arrow')}</span></div>
</a>'''

def beta_form(p, apps_default="All upcoming apps", subject="Beta tester signup"):
    opts = "".join(f"<option>{x}</option>" for x in ["All upcoming apps"] + [a["name"] for a in SOON])
    opts = opts.replace(f"<option>{apps_default}</option>", f"<option selected>{apps_default}</option>")
    return f'''<form class="beta-form" action="https://formsubmit.co/{EMAIL}" method="POST" data-ajax="{FORM}" data-ok="You're on the list! We'll email you the tester invite.">
  <input type="hidden" name="_subject" value="{subject}"><input type="hidden" name="_template" value="table">
  <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="notify">
    <label class="hp" for="be-{subject[:4]}">Gmail address</label>
    <input id="be-{subject[:4]}" type="email" name="email" required placeholder="Your Gmail address" autocomplete="email">
    <input type="hidden" name="app" value="{apps_default}">
    <button class="btn btn--amber" type="submit">Join the beta {ic('arrow')}</button>
  </div>
  <div class="form-msg" role="status" aria-live="polite"></div>
</form>'''

PAGES = {}
def write(path, content):
    PAGES[path] = content
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

# ================================================================ HOME
def home():
    p = Page("index.html")
    term = [
      dict(type=1, t="pitchcraft status --all", h='<span class="p">$</span> pitchcraft status --all', wait=500),
      dict(h='<span class="c">// scanning studio…</span>', wait=400),
      dict(h='<span class="ok">✓</span> Maaru Tankaria   <span class="ok">LIVE</span> <span class="c">· Google Play</span>', wait=320),
      dict(h='<span class="wip">◐</span> Spark Chain      <span class="wip">TESTING</span>', wait=260),
      dict(h='<span class="wip">◐</span> Hill Rush        <span class="wip">TESTING</span>', wait=260),
      dict(h='<span class="wip">◐</span> KRIYA            <span class="wip">TESTING</span>', wait=500),
      dict(type=1, t="pitchcraft ship --next", h='<span class="p">$</span> pitchcraft ship --next', wait=400),
      dict(h='<span class="v">→</span> crafting the next build, block by block…', wait=200),
    ]
    marquee_items = ["Kotlin","Android","Jetpack Compose","XML Views","Firebase","Google Play Games","AdMob","OneSignal","Cloudflare Workers","Material Design","Speech recognition","Game physics"]
    mq = "".join(f"<span>{m}</span>" for m in marquee_items) * 2
    ld = json.dumps({"@context":"https://schema.org","@type":"Organization","name":"Pitchcraft Labs","url":SITE,"logo":SITE+"/assets/img/brand/pitchcraft-icon-512.png","email":EMAIL,"address":{"@type":"PostalAddress","addressCountry":"IN"},"sameAs":[PLAY_DEV,GITHUB]})
    soon_cards = "".join(app_card(p, a, i=i) for i, a in enumerate(SOON))
    body = f'''{head(p, "Pitchcraft Labs — Android apps & games, crafted in India", "Pitchcraft Labs is an independent studio from India building Android apps and games: Maaru Tankaria (live), Spark Chain, Hill Rush and KRIYA.", "", f'<script type="application/ld+json">{ld}</script>\n')}
{header(p, "Home")}
<main id="main">
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <div class="pill fade-up"><b><span class="dot-live"></span>NEW</b> Maaru Tankaria is live on Google Play</div>
      <h1 class="h-display"><span class="line"><span>We craft apps</span></span><span class="line"><span>&amp; games, <span class="grad-text">block</span></span></span><span class="line"><span><span class="grad-text">by block.</span></span></span></h1>
      <p class="lead fade-up d1">Pitchcraft Labs is an independent studio from India. We design, build and ship Android apps and games that are fast, friendly and respectful of your privacy.</p>
      <div class="btns fade-up d2">
        <a class="btn" href="{p.u('apps/')}" data-magnetic>Explore our apps {ic('arrow')}</a>
        <a class="btn btn--ghost" href="#beta" data-magnetic>Become a beta tester</a>
      </div>
      <div class="stats fade-up d3">
        <div class="stat"><b data-count="4">0</b><span>Apps &amp; games built</span></div>
        <div class="stat"><b data-count="1">0</b><span>Live on Google Play</span></div>
        <div class="stat"><b data-count="3">0</b><span>Launching soon</span></div>
        <div class="stat"><b data-count="100" data-suffix="%">0</b><span>Made in India</span></div>
      </div>
    </div>
    <div class="hero-visual" aria-hidden="true">
      <div class="orbit"></div><div class="orbit orbit--2"></div>
      <div class="assembly"><i class="blk blk-a"></i><i class="blk blk-b"></i><i class="blk blk-c"></i><i class="blk blk-d"></i><i class="blk blk-e"></i></div>
      <div class="float-chip chip-1"><img src="{p.u('assets/img/apps/our-tankaria.png')}" alt=""><span>Maaru Tankaria<small>● live</small></span></div>
      <div class="float-chip chip-2"><img src="{p.u('assets/img/apps/spark-chain.png')}" alt=""><span>Spark Chain<small>◐ in testing</small></span></div>
      <div class="float-chip chip-3"><img src="{p.u('assets/img/apps/kriya.png')}" alt=""><span>KRIYA<small>◐ in testing</small></span></div>
    </div>
  </div>
</section>

<div class="marquee" aria-label="Technologies we use"><div class="marquee-track">{mq}</div></div>

<section class="section" id="apps">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="eyebrow">01 — Our work</span><h2 class="h-1" data-split>Apps people open every day.</h2></div>
      <a class="btn btn--ghost" href="{p.u('apps/')}">All apps {ic('arrow')}</a>
    </div>
    <div class="grid g-3">
      {app_card(p, LIVE[0], wide=True)}
      <div class="card rv rv-d2" style="display:flex;flex-direction:column;justify-content:space-between;gap:24px">
        <div><div class="ico">{ic('rocket')}</div><h3 class="h-3">3 launches on the way</h3><p>Spark Chain, Hill Rush and KRIYA are finished and heading into closed testing on Google Play.</p></div>
        <a class="btn btn--sm btn--amber" href="#beta" style="align-self:flex-start">Test them first {ic('arrow')}</a>
      </div>
      {soon_cards}
    </div>
  </div>
</section>

<section class="section section--tight">
  <div class="wrap grid g-2" style="align-items:center;gap:clamp(30px,6vw,80px)">
    <div class="rv">
      <span class="eyebrow">02 — How we work</span>
      <h2 class="h-1" data-split>Small studio. Serious craft.</h2>
      <p class="lead" style="margin-top:20px">We're a lean, developer-led team, so every app gets hands-on attention — from the first sketch to the last line of code and every update after launch.</p>
    </div>
    <div class="term rv rv-d2"><div class="term-top"><i></i><i></i><i></i><span>~/pitchcraft-labs — zsh</span></div><pre class="term-body" data-terminal='{esc(json.dumps(term))}'></pre></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">03 — What we build</span><h2 class="h-1" data-split>Built for real people.</h2></div></div>
    <div class="grid g-4">
      <div class="card rv rv-d1"><div class="ico">{ic('phone')}</div><h3 class="h-3">Android apps</h3><p>Native Kotlin apps with clean, modern UI that feel fast on every phone — not just flagships.</p></div>
      <div class="card rv rv-d2"><div class="ico">{ic('game')}</div><h3 class="h-3">Mobile games</h3><p>Original puzzle and physics games with handcrafted levels, leaderboards and fair, optional ads.</p></div>
      <div class="card rv rv-d3"><div class="ico">{ic('users')}</div><h3 class="h-3">Community platforms</h3><p>Apps that bring a village, a group or a community together — notices, chat, marketplace and more.</p></div>
      <div class="card rv rv-d4"><div class="ico">{ic('mic')}</div><h3 class="h-3">Voice &amp; smart tools</h3><p>Hands-free, multilingual experiences that work in the language you actually speak.</p></div>
    </div>
  </div>
</section>

<section class="section section--tight">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">04 — Process</span><h2 class="h-1" data-split>From idea to Google Play.</h2></div></div>
    <div class="steps"><span class="progress"></span>
      <div class="step"><span class="num">01</span><h3>Idea</h3><p>Every app starts with a real problem or a fun mechanic worth playing.</p></div>
      <div class="step"><span class="num">02</span><h3>Craft</h3><p>We design and build it block by block — UI, code, sound and every detail.</p></div>
      <div class="step"><span class="num">03</span><h3>Test</h3><p>Closed testing with real users on Google Play, then polish based on feedback.</p></div>
      <div class="step"><span class="num">04</span><h3>Launch</h3><p>Public release — followed by regular updates that keep it getting better.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">05 — Our promise</span><h2 class="h-1" data-split>What you can expect from us.</h2></div></div>
    <div class="grid g-3">
      <div class="card rv rv-d1"><div class="ico">{ic('shield')}</div><h3 class="h-3">Privacy by default</h3><p>We collect only what an app genuinely needs, and every app has a clear privacy policy and a way to delete your data.</p></div>
      <div class="card rv rv-d2"><div class="ico">{ic('bolt')}</div><h3 class="h-3">Light &amp; fast</h3><p>Small downloads, quick start-up and smooth performance on budget phones too.</p></div>
      <div class="card rv rv-d3"><div class="ico">{ic('heart')}</div><h3 class="h-3">Free &amp; fair</h3><p>Our apps are free to download. Where there are ads, they're kept fair and never block what matters.</p></div>
    </div>
  </div>
</section>

<section class="section section--tight" id="beta">
  <div class="wrap">
    <div class="cta rv">
      <div class="blocks" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
      <span class="eyebrow" style="color:#fff">Closed testing · Google Play</span>
      <h2 class="h-1">Play our next apps before anyone else.</h2>
      <p>Spark Chain, Hill Rush and KRIYA are entering closed testing. Leave your Gmail address and we'll send you a free tester invite on Google Play.</p>
      {beta_form(p)}
    </div>
  </div>
</section>
</main>
{footer(p)}'''
    write("index.html", body)

# ================================================================ APPS
def apps():
    p = Page("apps/index.html")
    cards = "".join(app_card(p, a, i=i) for i, a in enumerate(APPS))
    body = f'''{head(p, "Our apps & games", "All apps and games by Pitchcraft Labs — Maaru Tankaria, Spark Chain, Hill Rush and KRIYA.", "apps/")}
{header(p, "Apps")}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / Apps</div>
  <span class="eyebrow">Portfolio</span>
  <h1 class="h-1" data-split>Everything we've crafted.</h1>
  <p class="lead">One app live on Google Play, three more finished and getting ready for launch. Tap any card to see what it does.</p>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
  <div class="tabs" role="tablist" data-tabs="#app-grid"><span class="ind"></span>
    <button role="tab" aria-selected="true" data-filter="all">All ({len(APPS)})</button>
    <button role="tab" aria-selected="false" data-filter="live">Live ({len(LIVE)})</button>
    <button role="tab" aria-selected="false" data-filter="soon">Coming soon ({len(SOON)})</button>
  </div>
  <div class="grid g-2" id="app-grid">{cards}</div>
</div></section>
<section class="section section--tight"><div class="wrap"><div class="cta rv">
  <div class="blocks" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <h2 class="h-2">Want early access?</h2><p>Join closed testing and help shape our next launches.</p>{beta_form(p)}
</div></div></section>
</main>
{footer(p)}'''
    write("apps/index.html", body)

# ================================================================ APP PAGES
def app_page(a):
    p = Page(f"{a['slug']}/index.html")
    g1, g2 = a["color"]
    feats = "".join(f'<div class="card feature rv rv-d{i%3+1}"><div class="ico" style="background:{g1}22;color:{g1}">{ic(f[0])}</div><div><h3>{f[1]}</h3><p>{f[2]}</p></div></div>' for i, f in enumerate(a["features"]))
    rows = "".join(f'<div class="scr-row"><i>{ic(s[0],16)}</i><div style="flex:1"><b style="font-weight:600">{s[1]}</b><span></span></div></div>' for s in a["screen"])
    if a["status"] == "live":
        cta = f'<a class="btn" href="{a["play"]}" target="_blank" rel="noopener" data-magnetic>{ic("play")} Get it on Google Play</a><a class="btn btn--ghost" href="{p.u("support/")}#{a["slug"]}">Get help</a>'
        legal = f'<a href="{a["privacy"]}" target="_blank" rel="noopener">Privacy policy ↗</a><a href="{p.u("support/")}#delete">Delete your data</a><a href="{p.u("support/")}#{a["slug"]}">FAQ</a>'
        status, price = "Live", "Free"
    else:
        cta = f'<a class="btn btn--amber" href="#beta" data-magnetic>{ic("bell")} Join the beta</a><a class="btn btn--ghost" href="{p.u("apps/")}">All apps</a>'
        legal = "".join(f'<a href="{p.u(a["slug"]+"/"+h)}">{t}</a>' for t, h in a.get("legal", [])) + f'<a href="{p.u("support/")}#soon">FAQ</a>'
        status, price = "Closed testing", "Free"
    pkg = f'<p class="fine mono dim" style="margin-top:18px;font-size:13px">Package: {a["pkg"]}</p>' if a.get("pkg") else ""
    ld = {"@context":"https://schema.org","@type":"SoftwareApplication","name":a["name"],"operatingSystem":"Android","applicationCategory":"GameApplication" if "game" in a["cat"].lower() or "Racing" in a["cat"] else "SocialNetworkingApplication" if a["slug"]=="our-tankaria" else "ProductivityApplication","offers":{"@type":"Offer","price":"0","priceCurrency":"INR"},"author":{"@type":"Organization","name":"Pitchcraft Labs"}}
    if a.get("play"): ld["url"] = a["play"]
    beta = "" if a["status"] == "live" else f'''<section class="section section--tight" id="beta"><div class="wrap"><div class="cta rv" style="background:linear-gradient(135deg,{g1},{g2})">
  <div class="blocks" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <span class="eyebrow" style="color:#fff">Closed testing</span><h2 class="h-2">Be one of the first to try {a['name']}.</h2>
  <p>Leave your Gmail address and we'll add you to the {a['name']} closed test on Google Play. It's free, and your feedback goes straight to the developer.</p>
  {beta_form(p, a['name'], f"Beta signup — {a['name']}")}</div></div></section>'''
    body = f'''{head(p, f"{a['name']} — {a['tag']}", a["short"], a["slug"] + "/", f'<script type="application/ld+json">{json.dumps(ld)}</script>\n<style>.bg-glow{{background:radial-gradient(40% 50% at 20% 20%,{g1}55,transparent 70%),radial-gradient(35% 45% at 80% 30%,{g2}55,transparent 70%)}}</style>\n')}
{header(p, "Apps")}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / <a href="{p.u('apps/')}">Apps</a> / {a['name']}</div>
  <div class="grid g-2" style="align-items:center;gap:clamp(40px,6vw,80px)">
    <div>
      <div class="app-hero">
        <img class="app-ic" src="{p.u('assets/img/apps/'+a['icon'])}" alt="{a['name']} icon" width="170" height="170">
        <div><div class="badges">{badge(a)}<span class="tag">{a['cat']}</span></div><h1 class="h-1">{a['name']}</h1></div>
      </div>
      <p class="lead" style="margin:28px 0 12px;color:#fff;font-weight:500">{a['tag']}</p>
      <p class="muted" style="max-width:600px">{a['long']}</p>
      <div class="btns" style="margin-top:30px">{cta}</div>
      <div class="subnav">{legal}</div>{pkg}
    </div>
    <div class="phone-wrap rv"><div class="phone"><div class="screen" style="background:linear-gradient(180deg,{g2},var(--ink-2) 55%)"><span class="notch"></span>
      <div class="scr-head"><b>{a['name']}</b><small>{a['tag']}</small></div>{rows}
      <div style="flex:1"></div><div style="margin:14px;padding:14px;border-radius:16px;background:linear-gradient(135deg,{g1},{g2});text-align:center;font-weight:600;font-size:13px">{'Open app' if a['status']=='live' else 'Coming soon'}</div>
    </div></div></div>
  </div>
  <dl class="specs rv"><div><dt>Status</dt><dd>{status}</dd></div><div><dt>Platform</dt><dd>Android</dd></div><div><dt>Price</dt><dd>{price}</dd></div><div><dt>Developer</dt><dd>Pitchcraft Labs</dd></div></dl>
</div></section>
<section class="section" style="padding-top:20px"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Features</span><h2 class="h-2" data-split>What's inside {a['name']}.</h2></div></div>
  <div class="grid g-3">{feats}</div>
</div></section>
{beta}
<section class="section section--tight"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">More from us</span><h2 class="h-2">Other apps by Pitchcraft Labs</h2></div><a class="btn btn--ghost" href="{p.u('apps/')}">All apps {ic('arrow')}</a></div>
  <div class="grid g-3">{''.join(app_card(p, b, i=i) for i, b in enumerate([x for x in APPS if x is not a]))}</div>
</div></section>
</main>
{footer(p)}'''
    write(f"{a['slug']}/index.html", body)

# ================================================================ ABOUT
def about():
    p = Page("about/index.html")
    body = f'''{head(p, "About us", "Pitchcraft Labs is an independent, developer-led studio from India building Android apps and games.", "about/")}
{header(p, "About")}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / About</div>
  <span class="eyebrow">Our story</span>
  <h1 class="h-display" data-split>Pitch an idea. Craft it right.</h1>
  <p class="lead">That's the whole name, and the whole philosophy. Pitchcraft Labs is an independent, developer-led studio from India that turns ideas into Android apps and games — and treats each one like a craft, not a checkbox.</p>
</div></section>

<section class="section section--tight"><div class="wrap grid g-2" style="gap:clamp(30px,6vw,90px)">
  <div class="rv">
    <span class="eyebrow">Why we exist</span>
    <h2 class="h-2">Great apps shouldn't only come from big companies.</h2>
  </div>
  <div class="rv rv-d2 muted" style="font-size:17px">
    <p class="mt-0">We started Pitchcraft Labs to build the apps we wished existed — for our own community, for people who love a good puzzle, for anyone who'd rather speak a task than type it.</p>
    <p>Being small is our advantage. There's no committee between a good idea and the code, and no layer between your feedback and the developer who reads it. When you email us, a real person who built the app replies.</p>
    <p class="mb-0">Our logo says it best: a "P" built from blocks, with the last block still dropping into place. We're always building the next piece.</p>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Values</span><h2 class="h-1" data-split>What we stand for.</h2></div></div>
  <div class="grid g-4">
    <div class="card rv rv-d1"><span class="value-num">/01</span><h3 class="h-3">Craft over clutter</h3><p>Fewer features, done properly. Every screen earns its place.</p></div>
    <div class="card rv rv-d2"><span class="value-num">/02</span><h3 class="h-3">Privacy by default</h3><p>We collect the minimum, explain it clearly and let you delete it.</p></div>
    <div class="card rv rv-d3"><span class="value-num">/03</span><h3 class="h-3">Built for Bharat</h3><p>Made in India, for real phones, real networks and real languages.</p></div>
    <div class="card rv rv-d4"><span class="value-num">/04</span><h3 class="h-3">Ship, listen, improve</h3><p>Launch is the start. Your feedback shapes every update.</p></div>
  </div>
</div></section>

<section class="section section--tight"><div class="wrap grid g-2" style="gap:clamp(30px,6vw,90px)">
  <div class="rv"><span class="eyebrow">Journey</span><h2 class="h-1">The story so far.</h2><p class="lead" style="margin-top:18px">A young studio with a full pipeline.</p></div>
  <div class="timeline">
    <div class="tl"><time>2026</time><h3>Pitchcraft Labs is founded</h3><p>An independent studio in India with one goal: build apps and games people genuinely enjoy.</p></div>
    <div class="tl"><time>November 2026</time><h3>Maaru Tankaria goes live</h3><p>Our first app launches on Google Play — a complete community app for Tankaria village.</p></div>
    <div class="tl now"><time>Now</time><h3>Three apps in closed testing</h3><p>Spark Chain, Hill Rush and KRIYA are built and heading into closed testing on Google Play.</p></div>
    <div class="tl"><time>Next</time><h3>Public launches &amp; more</h3><p>Public releases on Google Play, regular updates — and new ideas already on the drawing board.</p></div>
  </div>
</div></section>

<section class="section section--tight"><div class="wrap"><div class="cta rv">
  <div class="blocks" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <h2 class="h-2">Have an idea, a question or a partnership in mind?</h2>
  <p>We'd love to hear from you.</p>
  <div class="btns"><a class="btn btn--amber" href="{p.u('contact/')}" data-magnetic>Get in touch {ic('arrow')}</a><a class="btn btn--ghost" href="{p.u('press/')}">Press kit</a></div>
</div></div></section>
</main>
{footer(p)}'''
    write("about/index.html", body)

# ================================================================ CONTACT
def contact():
    p = Page("contact/index.html")
    topics = "".join(f"<option>{t}</option>" for t in ["General question", "App support / bug report", "Beta testing", "Business & partnerships", "Press & media", "Privacy / delete my data"])
    body = f'''{head(p, "Contact", "Get in touch with Pitchcraft Labs — support, partnerships, press and privacy requests.", "contact/")}
{header(p, "Contact")}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / Contact</div>
  <span class="eyebrow">Contact</span>
  <h1 class="h-display" data-split>Let's build something.</h1>
  <p class="lead">Questions, feedback, bugs or business — send us a message and we'll reply as soon as we can, usually within 1–2 working days.</p>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap contact-grid">
  <div class="rv">
    <a class="c-item" href="mailto:{EMAIL}"><span class="ico">{ic('mail')}</span><span><b>Email</b><span>{EMAIL}</span></span></a>
    <a class="c-item" href="{p.u('support/')}"><span class="ico">{ic('help')}</span><span><b>Support &amp; FAQ</b><span>Quick answers about our apps</span></span></a>
    <a class="c-item" href="{PLAY_DEV}" target="_blank" rel="noopener"><span class="ico">{ic('play')}</span><span><b>Google Play</b><span>See all our apps on Play</span></span></a>
    <div class="c-item"><span class="ico">{ic('pin')}</span><span><b>Based in</b><span>India · working with people everywhere</span></span></div>
  </div>
  <form class="card rv rv-d2" style="padding:clamp(24px,4vw,40px)" action="https://formsubmit.co/{EMAIL}" method="POST" data-ajax="{FORM}" data-ok="Message sent! We'll get back to you soon.">
    <input type="hidden" name="_subject" value="New message from pitchcraftlabs website"><input type="hidden" name="_template" value="table">
    <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="grid g-2" style="gap:0 18px">
      <div class="field"><label for="c-name">Your name</label><input id="c-name" name="name" required autocomplete="name"></div>
      <div class="field"><label for="c-email">Email</label><input id="c-email" type="email" name="email" required autocomplete="email"></div>
    </div>
    <div class="field"><label for="c-topic">Topic</label><select id="c-topic" name="topic">{topics}</select></div>
    <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message" required placeholder="Tell us a bit about it. For bugs, please include your phone model and app version."></textarea></div>
    <button class="btn" type="submit" data-magnetic>Send message {ic('arrow')}</button>
    <p class="dim" style="font-size:13px;margin:16px 0 0">By sending this form you agree to our <a href="{p.u('privacy/')}" style="text-decoration:underline">privacy policy</a>.</p>
    <div class="form-msg" role="status" aria-live="polite"></div>
  </form>
</div></section>
</main>
{footer(p)}'''
    write("contact/index.html", body)

# ================================================================ SUPPORT
def support():
    p = Page("support/index.html")
    def qa(q, a): return f'<details><summary>{q}<i></i></summary><div class="ans">{a}</div></details>'
    t = APPS[0]
    body = f'''{head(p, "Support & FAQ", "Help and frequently asked questions for Pitchcraft Labs apps, including how to delete your data.", "support/")}
{header(p, "Support")}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / Support</div>
  <span class="eyebrow">Help centre</span>
  <h1 class="h-1" data-split>How can we help?</h1>
  <p class="lead">Answers to common questions about our apps. Can't find yours? <a href="{p.u('contact/')}" style="color:var(--amber)">Contact us</a> or email <a href="mailto:{EMAIL}" style="color:var(--amber)">{EMAIL}</a>.</p>
  <div class="subnav"><a href="#general">General</a><a href="#our-tankaria">Maaru Tankaria</a><a href="#spark-chain">Spark Chain</a><a href="#soon">Upcoming apps</a><a href="#delete">Delete your data</a></div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap" style="max-width:900px">
  <div class="faq-group rv" id="general"><h2>General</h2><div class="faq">
    {qa("Are your apps free?", "<p>Yes. All our apps and games are free to download. Some show ads to support development; where we offer optional extras, it will always be clearly shown in the app.</p>")}
    {qa("Which phones are supported?", "<p>Our apps are built for Android and published on Google Play. They're designed to run smoothly on budget phones as well as flagships.</p>")}
    {qa("Are your apps available on iPhone?", "<p>Not yet — we're focused on Android for now. If you'd like an iOS version of one of our apps, tell us through the contact form.</p>")}
    {qa("How do I report a bug?", f'<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> or use the <a href="{p.u("contact/")}">contact form</a>. Please include the app name, your phone model, Android version and what you were doing when it happened. Screenshots help a lot.</p>')}
  </div></div>
  <div class="faq-group rv" id="our-tankaria"><h2><img src="{p.u('assets/img/apps/our-tankaria.png')}" alt="">Maaru Tankaria</h2><div class="faq">
    {qa("Where can I download Maaru Tankaria?", f'<p>It’s available free on <a href="{t["play"]}" target="_blank" rel="noopener">Google Play</a>.</p>')}
    {qa("Where is the privacy policy?", f'<p>You can read the Maaru Tankaria privacy policy <a href="{t["privacy"]}" target="_blank" rel="noopener">here</a>.</p>')}
    {qa("How do I delete my account and data?", '<p>See <a href="#delete">Delete your data</a> below — send us a request from the email or phone number linked to your account and we will remove it.</p>')}
  </div></div>
  <div class="faq-group rv" id="spark-chain"><h2><img src="{p.u('assets/img/apps/spark-chain.png')}" alt="">Spark Chain</h2><div class="faq">
    {qa("Does Spark Chain need an account or internet?", "<p>No. It plays offline and your progress is stored on your phone. Leaderboards and achievements use Google Play Games when you're online.</p>")}
    {qa("How do I reset my progress or delete my data?", f'<p>Open the game → Settings → Reset progress, or uninstall it. Full details are on the <a href="{p.u("spark-chain/delete-data.html")}">Spark Chain data deletion page</a>.</p>')}
    {qa("Legal", f'<p><a href="{p.u("spark-chain/privacy.html")}">Privacy policy</a> · <a href="{p.u("spark-chain/terms.html")}">Terms</a></p>')}
  </div></div>
  <div class="faq-group rv" id="soon"><h2>Upcoming apps — Spark Chain, Hill Rush &amp; KRIYA</h2><div class="faq">
    {qa("When will they launch?", "<p>All three are built and going through closed testing on Google Play. They'll launch publicly once testing is complete — join the beta to get them first.</p>")}
    {qa("How do I become a beta tester?", f'<p>Leave your Gmail address in the <a href="{p.u("")}#beta">beta form</a>. We’ll add it to the closed test and email you an invite link. Open the link on your Android phone, tap <b>Become a tester</b>, then install the app from Google Play. Please keep it installed for at least 14 days and share feedback.</p>')}
    {qa("Why does it need a Gmail address?", "<p>Google Play closed tests work with Google accounts, so we need the address you use for the Play Store on your phone.</p>")}
  </div></div>
  <div class="faq-group rv" id="delete"><h2>Delete your data</h2><div class="card" style="padding:30px">
    <p class="mt-0">You can ask us to delete your data from any Pitchcraft Labs app at any time.</p>
    <ol class="muted" style="padding-left:1.2em">
      <li>Email <a href="mailto:{EMAIL}?subject=Delete%20my%20data" style="color:var(--amber)">{EMAIL}</a> with the subject <b style="color:#fff">“Delete my data – [app name]”</b>.</li>
      <li>Send it from the email (or include the phone number) linked to your account so we can find it.</li>
      <li>We'll confirm and complete deletion within 30 days.</li>
    </ol>
    <p class="mb-0 muted">Spark Chain has its own step-by-step guide: <a href="{p.u("spark-chain/delete-data.html")}" style="color:var(--amber)">Delete your Spark Chain data</a>.</p>
  </div></div>
</div></section>
</main>
{footer(p)}'''
    write("support/index.html", body)

# ================================================================ PRESS
def press():
    p = Page("press/index.html")
    colors = [("Craft Violet","#5B2EFF"),("Lab Ink","#140F2E"),("Spark Amber","#FFB627"),("Launch Coral","#FF5C7A")]
    sw = "".join(f'<div class="swatch rv rv-d{i+1}"><div class="c" style="background:{h}{";box-shadow:inset 0 0 0 1px var(--line)" if h=="#140F2E" else ""}"><button data-copy="{h}">Copy</button></div><div class="t"><b>{n}</b><code>{h}</code></div></div>' for i, (n, h) in enumerate(colors))
    assets = [("Logo — horizontal (light)","logo-horizontal-light.png","pv--light"),("Logo — horizontal (dark)","logo-horizontal-dark.png","pv--dark"),
              ("App icon / mark","pitchcraft-icon-512.png","pv--dark"),("App-icon corner badge","app-icon-corner-badge.png","pv--dark"),
              ("Header image 4096×2304","pitchcraft-header-4096.jpg","pv--dark")]
    ac = "".join(f'<div class="card asset rv rv-d{i%3+1}" style="padding:20px"><div class="pv {c}"><img src="{p.u("assets/img/brand/"+f)}" alt="{n}" loading="lazy"></div><div style="display:flex;justify-content:space-between;align-items:center;gap:10px"><b style="font-size:15px">{n}</b><a class="btn btn--sm btn--ghost" href="{p.u("assets/img/brand/"+f)}" download>{ic("download")} PNG</a></div></div>' for i, (n, f, c) in enumerate(assets)).replace("download>"+ic("download")+" PNG</a></div></div>", "download>"+ic("download")+" PNG</a></div></div>")
    body = f'''{head(p, "Press kit", "Pitchcraft Labs press kit: logos, brand colours, company facts and boilerplate.", "press/")}
{header(p, "Press")}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / Press</div>
  <span class="eyebrow">Press kit</span>
  <h1 class="h-1" data-split>Brand assets &amp; company facts.</h1>
  <p class="lead">Everything you need to write about Pitchcraft Labs. For interviews or more information, email <a href="mailto:{EMAIL}" style="color:var(--amber)">{EMAIL}</a>.</p>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
  <dl class="specs rv" style="margin-top:0"><div><dt>Company</dt><dd>Pitchcraft Labs</dd></div><div><dt>Founded</dt><dd>2026</dd></div><div><dt>Based in</dt><dd>India</dd></div><div><dt>Focus</dt><dd>Android apps &amp; games</dd></div></dl>
  <h2 class="h-2" style="margin:80px 0 24px">About Pitchcraft Labs</h2>
  <div class="copybox rv"><button class="btn btn--sm btn--ghost" data-copy="#boiler">Copy</button><p id="boiler" style="margin:0;padding-right:70px">Pitchcraft Labs is an independent, developer-led studio from India that builds Android apps and games. Its first app, Maaru Tankaria, is a community app for Tankaria village and is live on Google Play. Its upcoming titles — the chain-reaction puzzle game Spark Chain, the hill-climb racer Hill Rush and the multilingual voice task assistant KRIYA — are in closed testing. Pitchcraft Labs focuses on fast, friendly, privacy-minded apps made for real people.</p></div>
  <h2 class="h-2" style="margin:80px 0 24px">Logos</h2>
  <div class="grid g-3">{ac}</div>
  <p class="dim" style="font-size:14px;margin-top:18px">Please don't stretch, recolour, rotate or add effects to the logo, and keep clear space around it.</p>
  <h2 class="h-2" style="margin:80px 0 24px">Brand colours</h2>
  <div class="grid g-4">{sw}</div>
  <p class="dim" style="font-size:14px;margin-top:18px">Typeface: <b style="color:#fff">Poppins</b> (Bold for headings, Regular/Medium for text).</p>
</div></section>
</main>
{footer(p)}'''
    write("press/index.html", body)

# ================================================================ LEGAL
def legal(slug, title, desc, inner, active=None):
    p = Page(f"{slug}/index.html")
    body = f'''{head(p, title, desc, slug + "/")}
{header(p, active)}
<main id="main">
<section class="page-hero"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / {title}</div>
  <h1 class="h-1">{title}</h1>
  <div class="subnav"><a href="{p.u('privacy/')}"{' aria-current="page"' if slug=='privacy' else ''}>Privacy policy</a><a href="{p.u('terms/')}"{' aria-current="page"' if slug=='terms' else ''}>Terms of use</a><a href="{p.u('support/')}#delete">Delete your data</a></div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><article class="prose">{inner.replace("{U}", p.u(""))}</article></div></section>
</main>
{footer(p)}'''
    write(f"{slug}/index.html", body)

PRIVACY = f'''<p class="fine">Effective date: 30 November 2026</p>
<p>This policy explains how <b>Pitchcraft Labs</b> (“we”, “us”) handles information when you visit this website, <b>pitchcraftlabs.github.io</b>. Each of our apps has its own privacy policy, linked below, which explains what that app collects.</p>
<h2>1. Information you give us</h2>
<p>When you use the contact form or the beta-tester form, we receive what you type — for example your name, email address, the topic you choose and your message. We use it only to reply to you, to add you to a Google Play closed test you asked to join, or to handle a support or data request.</p>
<p>Forms on this site are delivered to our inbox by <b>FormSubmit</b> (formsubmit.co), a form-forwarding service. You can also email us directly at <a href="mailto:{EMAIL}">{EMAIL}</a> instead of using a form.</p>
<h2>2. Information collected automatically</h2>
<p>This website does <b>not</b> use cookies, advertising trackers or analytics tools. Our fonts and images are served from this website itself.</p>
<p>The site is hosted on <b>GitHub Pages</b>. Like most web hosts, GitHub may log technical data such as your IP address for security and to keep the service running. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">GitHub Privacy Statement</a>.</p>
<h2>3. How long we keep it</h2>
<p>We keep messages and tester sign-ups only as long as needed for the purpose you sent them for, and delete them when you ask us to.</p>
<h2>4. Sharing</h2>
<p>We don't sell your personal information and we don't share it with third parties for their marketing. It is only processed by the services named above so that the website and forms work.</p>
<h2>5. Your rights</h2>
<p>You can ask us to access, correct or delete the information you have sent us. Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we will respond within 30 days.</p>
<h2>6. Our apps</h2>
<ul>
<li><b>Maaru Tankaria</b> — <a href="{APPS[0]["privacy"]}" target="_blank" rel="noopener">privacy policy</a></li>
<li><b>Spark Chain</b> — <a href="{{U}}spark-chain/privacy.html">privacy policy</a> · <a href="{{U}}spark-chain/delete-data.html">delete your data</a></li>
<li><b>Hill Rush</b> and <b>KRIYA</b> — privacy policies will be published here before public launch.</li>
</ul>
<h2>7. Children</h2>
<p>This website is not directed to children under 13, and we do not knowingly collect personal information from them. If you believe a child has sent us information, contact us and we will delete it.</p>
<h2>8. Changes</h2>
<p>We may update this policy from time to time. The latest version will always be on this page with its effective date.</p>
<h2>9. Contact</h2>
<p>Pitchcraft Labs · India · <a href="mailto:{EMAIL}">{EMAIL}</a></p>'''

TERMS = f'''<p class="fine">Effective date: 30 November 2026</p>
<p>These terms apply to your use of this website, <b>pitchcraftlabs.github.io</b>, run by <b>Pitchcraft Labs</b>. By using the site you agree to them. Our apps have their own terms, shown in each app or on its page.</p>
<h2>1. Using this website</h2>
<p>You may browse the site and share links to it. Please don't misuse it — for example by trying to disrupt it, sending spam through its forms or using it for anything unlawful.</p>
<h2>2. Our content and brand</h2>
<p>The text, graphics, logos, app names and icons on this site belong to Pitchcraft Labs unless stated otherwise. You may use the materials in our <a href="{{U}}press/">press kit</a> to write about us, following the guidance there. Otherwise, please don't copy or reuse our content without permission.</p>
<h2>3. Third-party services and links</h2>
<p>The site links to services we don't control, such as Google Play and GitHub. Their own terms and policies apply when you use them.</p>
<h2>4. Beta testing</h2>
<p>Pre-release versions offered through closed testing may contain bugs and may change or stop working. They're provided to help us improve the apps before launch.</p>
<h2>5. No warranty</h2>
<p>We work hard to keep the information here accurate, but the site is provided “as is”. Details about upcoming apps — including features and launch timing — may change.</p>
<h2>6. Limitation of liability</h2>
<p>To the extent allowed by law, Pitchcraft Labs is not liable for any indirect or consequential loss arising from your use of this website.</p>
<h2>7. Governing law</h2>
<p>These terms are governed by the laws of India.</p>
<h2>8. Changes and contact</h2>
<p>We may update these terms; the latest version will be on this page. Questions? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>'''

# ================================================================ SPARK CHAIN LEGACY LEGAL (content unchanged, new design)
def legacy():
    for fn, title in [("privacy.html","Privacy Policy – Spark Chain"),("terms.html","Terms – Spark Chain"),("delete-data.html","Delete your data – Spark Chain")]:
        src = open(os.path.join(LEGACY, fn), encoding="utf-8").read()
        m = re.search(r"<main>(.*?)</main>", src, re.S)
        inner = m.group(1) if m else src
        inner = inner.replace('href="../spark-chain/', 'href="').replace('href="../', 'href="__ROOT__')
        desc = re.search(r'<meta name="description" content="([^"]*)"', src)
        p = Page(f"spark-chain/{fn}")
        inner = inner.replace("__ROOT__", p.u(""))
        sub = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h==fn else ""}>{t}</a>' for t, h in [("Privacy","privacy.html"),("Terms","terms.html"),("Delete data","delete-data.html")])
        body = f'''{head(p, title, desc.group(1) if desc else title, "spark-chain/" + fn)}
{header(p, "Apps")}
<main id="main">
<section class="page-hero" style="padding-bottom:30px"><div class="wrap">
  <div class="crumbs"><a href="{p.u('')}">Home</a> / <a href="{p.u('spark-chain/')}">Spark Chain</a> / {title.split(' – ')[0]}</div>
  <div style="display:flex;align-items:center;gap:16px"><img src="{p.u('assets/img/apps/spark-chain.png')}" alt="" width="56" height="56" style="border-radius:16px"><span class="eyebrow" style="margin:0">Spark Chain</span></div>
  <div class="subnav">{sub}</div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><article class="prose">{inner}</article></div></section>
</main>
{footer(p)}'''
        write(f"spark-chain/{fn}", body)

# ================================================================ 404
def notfound():
    p = Page("404.html")
    # 404 can be served at any depth on GitHub Pages -> use absolute root links on the real site
    body = f'''{head(p, "Page not found", "This page doesn't exist.", "404.html")}
{header(p, None)}
<main id="main" class="nf"><div>
  <div class="code" aria-label="404">4<span class="hole"></span>4</div>
  <h1 class="h-2" style="margin-top:20px">A block is missing here.</h1>
  <p class="lead mx-auto" style="margin:16px auto 34px">The page you're looking for doesn't exist or has moved.</p>
  <div class="btns" style="justify-content:center"><a class="btn" href="{p.u('')}">Back to home {ic('arrow')}</a><a class="btn btn--ghost" href="{p.u('apps/')}">See our apps</a></div>
</div></main>
{footer(p)}'''
    if not PREVIEW:
        body = re.sub(r'(href|src)="(?!https?:|mailto:|#|/)([^"]*)"', lambda m: f'{m.group(1)}="/{m.group(2)}"' if m.group(2) not in ("./",) else f'{m.group(1)}="/"', body)
    write("404.html", body)

# ================================================================ extras
def extras():
    urls = [""] + [h for _, h in NAV] + [a["slug"] + "/" for a in APPS] + ["privacy/", "terms/", "spark-chain/privacy.html", "spark-chain/terms.html", "spark-chain/delete-data.html"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>2026-11-30</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(OUT, "site.webmanifest"), "w").write(json.dumps({"name":"Pitchcraft Labs","short_name":"Pitchcraft","start_url":"/","display":"standalone","background_color":"#0E0A24","theme_color":"#0E0A24","icons":[{"src":"/assets/img/brand/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"/assets/img/brand/pitchcraft-icon-512.png","sizes":"512x512","type":"image/png"}]}, indent=1))

home(); apps(); [app_page(a) for a in APPS]; about(); contact(); support(); press()
legal("privacy", "Privacy Policy", "How Pitchcraft Labs handles information on this website.", PRIVACY)
legal("terms", "Terms of Use", "Terms of use for the Pitchcraft Labs website.", TERMS)
legacy(); notfound(); extras()
print("built", len(PAGES), "pages ->", OUT, "(preview)" if PREVIEW else "")
