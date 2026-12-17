"""Build the public product pages. Run from any directory; no third-party packages.

The app dashboard and historical editorial articles are maintained separately.
Product information is intentionally independent of ignored release binaries.
"""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = 'https://www.thelayersapp.com'
E = escape

BETA = {
 'en': 'Guard sync, pairing and online classrooms are paused. You can still try the demos.',
 'ja': 'Guard の同期・ペアリングとオンライン教室は休止中です。デモは利用できます。',
 'zh': 'Guard 同步、配对和在线课堂已暂停。仍可体验演示。',
 'vi': 'Tạm dừng đồng bộ Guard, ghép nối và lớp học trực tuyến. Bạn vẫn có thể thử bản demo.',
}

def beta_copy(lang='en'):
    return E(BETA[lang])

ICONS = {
    'layers': '<path d="m3 7 9-5 9 5-9 5z"/><path d="m3 12 9 5 9-5M3 17l9 5 9-5"/>',
    'screen': '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
    'phone': '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M10 18h4"/>',
    'shield': '<path d="m12 2 9 4v6c0 5-9 10-9 10S3 17 3 12V6z"/><path d="m8 12 3 3 5-6"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'book': '<path d="M12 5C8 2 4 3 2 4v15c4-2 7-1 10 1 3-2 6-3 10-1V4c-2-1-6-2-10 1v15"/>',
    'check': '<path d="m5 12 4 4L19 6"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
}

def icon(name):
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONS[name] + '</svg>'

NAV = {
 'en': ['Guard Family','Classroom','Browser Guard','Help','Contact us','Menu','Skip to content','Tools for learning. Room for family life.','Products','Resources','Privacy','Blog','Contact','Home','Open dashboard'],
 'ja': ['Guard Family','教室向け','ブラウザ保護','ヘルプ','お問い合わせ','メニュー','本文へ移動','学びを支えるツール。家族の時間を大切に。','製品','案内','プライバシー','ブログ','お問い合わせ','ホーム','ダッシュボードを開く'],
 'zh': ['Guard Family','课堂工具','浏览器防护','帮助','联系我们','菜单','跳至正文','帮助学习，留出更多家庭时间。','产品','资源','隐私','博客','联系','首页','打开控制面板'],
 'vi': ['Guard Family','Lớp học','Bảo vệ trình duyệt','Trợ giúp','Liên hệ','Menu','Chuyển đến nội dung','Công cụ học tập. Thêm thời gian cho gia đình.','Sản phẩm','Tài nguyên','Quyền riêng tư','Blog','Liên hệ','Trang chủ','Mở bảng điều khiển'],
}

def button(text, href, primary=False):
    return f'<a class="btn btn-{"primary" if primary else "secondary"}" href="{E(href, quote=True)}">{E(text)}</a>'

def card(title, text, bullets=(), href=None, label=None, eyebrow=None, symbol=None):
    parts = ['<article class="card">']
    if symbol: parts.append('<div class="card-icon">' + icon(symbol) + '</div>')
    if eyebrow: parts.append('<span class="eyebrow">' + E(eyebrow) + '</span>')
    parts += ['<h3>' + E(title) + '</h3>', '<p>' + E(text) + '</p>']
    if bullets: parts.append('<ul>' + ''.join('<li>' + E(x) + '</li>' for x in bullets) + '</ul>')
    if href: parts.append(f'<a class="text-link" href="{E(href, quote=True)}">{E(label or "Learn more")}</a>')
    return ''.join(parts) + '</article>'

def section(title, content, description='', eyebrow='', id=None):
    return '<section class="section"' + (f' id="{E(id)}"' if id else '') + '><div class="section-title"><div>' + (f'<span class="eyebrow">{E(eyebrow)}</span>' if eyebrow else '') + f'<h2>{E(title)}</h2></div>' + (f'<p>{E(description)}</p>' if description else '') + '</div>' + content + '</section>'

def hero(title, intro, eyebrow='', actions=(), tags=(), diagram=None, accent=''):
    text = (f'<span class="eyebrow">{E(eyebrow)}</span>' if eyebrow else '') + '<h1>' + E(title) + (f' <em>{E(accent)}</em>' if accent else '') + '</h1><p class="lead">' + E(intro) + '</p>'
    if actions: text += '<div class="actions">' + ''.join(actions) + '</div>'
    if tags: text += '<div class="platforms">' + ''.join('<span class="tag">' + E(x) + '</span>' for x in tags) + '</div>'
    return '<section class="hero' + ('' if diagram else ' simple') + '">' + ('<div class="hero-grid"><div>' + text + '</div>' + diagram + '</div>' if diagram else text) + '</section>'

def notice(text):
    return '<div class="notice"><p>' + E(text) + '</p></div>'

def faq(items):
    return ''.join('<details class="faq"><summary>' + E(q) + '</summary><p>' + E(a) + '</p></details>' for q,a in items)

def cta(title='Talk to the Layers team.', text='', lang='en'):
    return '<section class="cta-band"><div><h2>' + E(title) + '</h2>' + ('<p>' + E(text) + '</p>' if text else '') + '</div>' + button(NAV[lang][4], 'contact.html?topic=access', True) + '</section>'

def relationship(lang='en'):
    # Keep the product explorable: this mount renders the React device mockups.
    # The detailed walkthrough below shares the same sample state.
    return '<div data-guard-demo="compact"><noscript><p>Enable JavaScript to explore the interactive app preview.</p></noscript></div>'


def canonical_path(filename):
    path = Path(filename)
    route = path.as_posix()
    return '/' + (route.removesuffix('index.html') if path.name == 'index.html' else route)


def localized_filename(filename, lang):
    return filename if lang == 'en' else lang + '/' + filename


def shell(filename, title, description, content, lang='en', editorial=False, noindex=False):
    path = Path(filename)
    prefix = '../' if len(path.parts) > 1 else ''
    n = NAV[lang]
    def url(route):
        # Localized pages link to a translated route when it exists, otherwise to the English page.
        base, sep, fragment = route.partition('#')
        base, query_sep, query = base.partition('?')
        if lang != 'en' and base in LOCALIZED:
            result = base
        else:
            result = prefix + base
        return result + ('?' + query if query_sep else '') + ('#' + fragment if sep else '')
    routes = [('guard-pro.html',n[0]),('teacher.html',n[1]),('guard.html',n[2]),('support.html',n[3])]
    current = path.name
    localized = current in LOCALIZED and filename == localized_filename(current, lang)
    interactive = localized and current in {'index.html', 'guard-pro.html'} and not editorial
    if interactive:
        walkthrough = '<section class="interactive-section" id="demo" aria-label="Interactive Layers Guard walkthrough"><div data-guard-demo="full"><noscript><p>Enable JavaScript to try the app with sample data.</p></noscript></div></section>'
        if '<!-- walkthrough -->' in content:
            content = content.replace('<!-- walkthrough -->', walkthrough)
        else:
            content = content.replace('</section>', '</section>' + walkthrough, 1)
    demo_assets = (f'<link rel="stylesheet" href="{prefix}assets/product-demo.css"><script src="{prefix}assets/product-demo.js" defer></script>' if interactive else '')
    if current == 'teacher.html' and not editorial:
        demo_assets += f'<link rel="stylesheet" href="{prefix}assets/teacher-demo.css"><script src="{prefix}assets/teacher-demo.js" defer></script>'
    if current == 'guard.html' and not editorial:
        demo_assets += f'<link rel="stylesheet" href="{prefix}assets/browser-guard-demo.css"><script src="{prefix}assets/browser-guard-demo.js" defer></script>'
    navigation = ''.join(f'<a href="{url(route)}"' + (' aria-current="page"' if current==route else '') + '>' + E(label) + '</a>' for route,label in routes)
    brand = '<a class="site-brand" href="' + canonical_path(localized_filename('index.html', lang)) + '">' + icon('layers') + '<span>Layers</span></a>'
    canonical = SITE_URL + canonical_path(filename)
    alts = ''
    lang_links = ''
    if localized and not noindex:
        for code,label in [('en','English'),('ja','日本語'),('zh','中文'),('vi','Tiếng Việt')]:
            target = canonical_path(localized_filename(current, code))
            alts += f'<link rel="alternate" hreflang="{code}" href="{SITE_URL}{target}">\n'
            lang_links += '<a href="' + target + '" lang="' + code + '" hreflang="' + code + '"' + (' aria-current="page"' if code==lang else '') + '>' + label + '</a>'
        alts += f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{canonical_path(current)}">'
    products = [('guard-pro.html','Guard Family'),('guard-desktop.html','Guard for Windows'),('guard-mobile.html','Guard for Android'),('dashboard.html',n[14]),('teacher.html','Layers Teacher'),('student.html','Layers Student'),('guard.html',n[2])]
    resources = [('get.html','Beta'),('support.html',n[3]),('blog/',n[11]),('contact.html',n[12]),('privacy.html',n[10])]
    def links(items): return ''.join('<a href="' + url(route) + '">' + E(label) + '</a>' for route,label in items)
    html = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} — Layers</title><meta name="description" content="{E(description, quote=True)}">
<meta name="theme-color" content="#142c38"><link rel="canonical" href="{canonical}">
<meta property="og:title" content="{E(title, quote=True)} — Layers"><meta property="og:description" content="{E(description, quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:type" content="website">
{alts}
{'<meta name="robots" content="noindex,follow">' if noindex else ''}
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/site.css"><script src="{prefix}assets/site.js" defer></script>
{demo_assets}
<noscript><style>.menu-toggle{{display:none!important}}</style></noscript>
</head>
<body class="site{' editorial' if editorial else ''}">
<a class="skip-link" href="#main">{n[6]}</a>
<header class="site-header"><div class="container header-row">{brand}
<button class="menu-toggle" aria-expanded="false" aria-controls="site-nav">{n[5]}</button>
<nav class="site-nav" id="site-nav" aria-label="{'Main navigation' if lang=='en' else n[8]}">{navigation}<a class="nav-contact" href="{url('contact.html?topic=access')}">{n[4]}</a></nav>
<a class="btn btn-primary header-action" href="{url('contact.html?topic=access')}">{n[4]}</a>
</div></header>
<main id="main" class="container"><aside class="service-status" role="note">{beta_copy(lang)}</aside>{content}</main>
<footer class="site-footer"><div class="container"><div class="footer-grid"><div class="footer-brand-block">{brand}<p>{n[7]}</p><p>{beta_copy(lang)}<br><a href="mailto:contact@thelayersapp.com">contact@thelayersapp.com</a></p></div><div class="footer-group"><strong>{n[8]}</strong>{links(products)}</div><div class="footer-group"><strong>{n[9]}</strong>{links(resources)}</div></div><div class="footer-bottom"><span>© 2026 Layers</span><nav class="language-links" aria-label="Language">{lang_links}</nav></div></div></footer>
</body></html>
'''
    target = ROOT / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding='utf-8')

LOCALIZED = {'index.html','get.html','guard-pro.html','support.html','soho.html','layersinstall.html'}

def home():
    intro = hero('Screen time at home.', 'Set limits across Windows and Android, guide browsing in Chrome, or bring captions and study tools into class.', 'Layers for families and schools',
                 [button('Explore the apps', '#apps', True), button('Parent dashboard', 'dashboard.html')],
                 diagram=relationship(), accent='Focus in class.')
    apps = (
        card('Guard Family', 'Share a daily allowance across a PC and phone. Review requests in one inbox.', href='guard-pro.html', label='Explore Guard Family', symbol='shield')
        + card('Classroom', 'Caption a lesson, mark up slides and send links to student browsers.', href='teacher.html', label='Try the teacher toolbar', symbol='book')
        + card('Browser Guard', 'Set website rules and bedtime for one browser profile.', href='guard.html', label='Try Browser Guard', symbol='globe')
    )
    return intro + '<section id="apps" class="cards lineup" aria-label="Layers apps">' + apps + '</section><!-- walkthrough -->' + cta()

def guard_family():
    intro = hero('One allowance.', 'Split a daily limit across Windows and Android. See each child’s devices together and respond to requests from your browser.', 'Guard Family',
                 [button('Try the demo','#demo',True),button('Open dashboard','dashboard.html')],
                 diagram=relationship(), accent='Two devices.')
    tools = (
        card('Windows', 'Set app limits, schedule bedtime and check startup and firewall permissions.', href='guard-desktop.html',label='Windows guide',symbol='screen')
        + card('Android','Manage apps and sites on phones and tablets. Check VPN and usage permissions.',href='guard-mobile.html',label='Android guide',symbol='phone')
        + card('Chrome','Export blocked domains, review them in Browser Guard and import a copy. Repeat after changes. Chrome adds no minutes to the pool.',href='guard.html',label='Browser Guard',symbol='globe')
    )
    return (intro + section('How shared time works', '''<div class="pool">
        <strong>90 min <small>Daily limit</small></strong><span>−</span>
        <label><b>25</b> min <small>Windows</small><input type="range" min="0" max="90" value="25" aria-label="Windows minutes used" hidden></label><span>−</span>
        <label><b>15</b> min <small>Android</small><input type="range" min="0" max="90" value="15" aria-label="Android minutes used" hidden></label><span>=</span>
        <strong><output>50 min</output><small>Left to share</small></strong></div>''',
        'When sync resumes, keep the dashboard open and both devices online. Using both at once counts twice. Late reports can let usage exceed the limit.')
        + section('On each device', '<div class="cards">' + tools + '</div>',id='setup')
        + section('Family questions', faq([
            ('Can I set a shorter limit on one device?', 'Yes. A tighter device limit still applies, even with time left in the pool.'),
            ('Did my change take effect?', 'Check the selected device’s last report, permissions and response. Saved rules continue locally when offline. New commands need a connection.'),
            ('Where do I answer requests?', 'Open the dashboard inbox, check the child and device, then approve or decline. The Android Controller also offers parent controls.'),
            ('Can I add a new device?', 'Device sync and pairing are paused. Contact the team for help with an existing device.')]))
        + cta())

def teacher():
    return hero('Teach over your slides.', 'Caption speech, draw on the lesson and share links with student browsers from a floating Windows toolbar.', 'Layers Teacher', [button('Try the toolbar','#teacher-demo',True),button('Layers Student','student.html')]) + '<section id="teacher-demo" aria-label="Interactive Layers Teacher walkthrough"><div data-teacher-demo><noscript><div class="notice"><p>Enable JavaScript to explore the Windows Teacher toolbar with sample data.</p></div></noscript></div></section>' + section('Teaching tools that stay close.', '<div class="cards">' + card('Speech translation & captions','Use push-to-talk speech recognition and translation with floating captions. Speech and translation use online services; a microphone and connection are needed.',symbol='globe') + card('Timer & random picker','Use countdown and stopwatch modes. Save class lists and select students at random.',symbol='clock') + card('Screen annotation','Draw over the screen and use a pointer while presenting. Keep your slides visible as you draw.',symbol='screen') + card('Dictionary & word support','Look up definitions and synonyms, or translate a word or phrase between languages.',symbol='book') + card('Noise meter','Show microphone levels and set a classroom noise threshold. Results depend on your microphone and room setup.',symbol='phone') + card('Classroom connection','Create a room, share a code, and work with students who have the Layers Student browser extension.',symbol='layers') + '</div>') + section('Connect the class with a room code.', '<div class="split"><div class="prose"><p>Create a room in Teacher for Windows. Students enter the room code in Layers Student. The teacher toolbar can then send a link, apply Focus Mode or browser lockdown, maintain blocked websites, and set classroom schedules.</p><p>Students can ask for help from their toolbar. These controls act through the extension in participating browsers; they do not control the whole student computer.</p></div>' + card('A separate connection from Guard','Classroom rooms connect teachers and student browsers. Guard Family pairs child devices with a parent account. You don’t need to mix the two systems.',href='layersinstall.html',label='Read the classroom setup guide') + '</div>') + notice('Contact us for the current Windows build and activation instructions. Older public downloads may not contain the current features. Layers Teacher for Mac and the separate Layers Talk app are discontinued.') + section('Access & trial behaviour', '<div class="prose"><p>The Windows app includes a local 14-day trial. It does not collect payment details or automatically bill when the trial ends. At expiry it asks for a licence key.</p><p>We’re inviting teachers to try Layers free of charge during the closed beta, in exchange for honest feedback and testimonials. Email contact@thelayersapp.com for a build and activation instructions. Existing Gumroad keys are still supported for Windows activation.</p></div>') + cta('Tell us about your classroom.','Share your Windows setup and the languages or classroom tools you need.')

def student():
    return hero('A little help, right on the page.', 'Layers Student adds learning tools to supported websites in Chrome and Edge. Use it independently for study, or join a teacher’s room for classroom activities.', 'Layers Student', [button('Contact for extension access','contact.html?topic=student',True),button('Classroom setup','layersinstall.html')], ['Chrome & Edge','Free student extension']) + section('Read, understand, and keep going.', '<div class="cards">' + card('Dictionary & translation','Define words, find synonyms, and translate selections. Dictionary and translation queries use online services.',symbol='book') + card('Read aloud','Listen to selected text, a paragraph, or an article. Choose an available browser voice and reading speed.',symbol='phone') + card('Notes & selection tools','Keep a scratchpad and open learning actions from selected text. Preferences and notes are stored in your browser.',symbol='screen') + card('Speech translation','Use push-to-talk where browser speech recognition is available. Microphone permission and a connection are needed.',symbol='globe') + card('Classroom focus','Join a room to receive the teacher’s links, focus settings, blocked-site rules and schedules. Send a help request when you need assistance.',symbol='layers') + card('PDF reading','Open supported PDFs through the extension’s included viewer. Browser-internal pages and some protected pages cannot host the toolbar.',symbol='book') + '</div>') + notice('Layers Student is a learning extension. The separate Layers Guard browser extension is for local parent controls. Guard Family’s Windows and Android device apps are different again.') + cta('Get the right student extension.','Tell us whether you’re joining a classroom or using the learning tools independently.')

def browser_guard():
    return hero('Set boundaries in Chrome.', 'Choose which sites open and when. Browser Guard keeps rules, alerts and a parent PIN in the browser profile.', 'Browser Guard · Chrome and Edge', [button('Try Browser Guard','#browser-guard-demo',True),button('Guard Family','guard-pro.html')]) + '<section id="browser-guard-demo" aria-label="Interactive Browser Guard extension walkthrough"><div data-browser-guard-demo><noscript><div class="notice"><p>Enable JavaScript to explore Browser Guard with sample rules and browsing scenarios.</p></div></noscript></div></section>' + section('Simple rules for the browser.', '<div class="cards">' + card('Blocked websites','Add sites locally or review and import a blocked list from Guard Family into Chrome. Import again after changes.',symbol='shield') + card('Browsing schedule','Set allowed browsing hours and bedtime rules. Saved settings stay in the browser.',symbol='clock') + card('Content protection','Scan supported page text for concerning patterns and show a blur or alert. Scanning is best-effort and may miss content or produce false positives.',symbol='book') + '</div>') + section('Know what it covers.', '<div class="split"><div class="prose"><p>Browser Guard does not pair with the Guard Family dashboard. Its settings and PIN-gated parent panel are local to the browser.</p><p>It does not manage native apps, other browsers, routers, or the entire Windows account. Disabling or removing the extension can reduce protection. Browser permissions, private browsing settings, and the child’s Windows account type matter.</p></div>' + card('Need device-level controls?','For Windows and Android app rules, screen-time reporting, device locks and remote requests, use Guard Family with its child apps.',href='guard-pro.html',label='Explore Guard Family',symbol='phone') + '</div>') + section('Optional Windows Secure Mode', '<div class="prose"><p>Parents using Chrome on Windows can apply the separate Secure Mode toolkit. It configures Chrome policies that can reduce routes around browser protection, such as Guest Mode, Incognito, extra profiles and extension Developer Mode.</p><p>Administrator approval is required. Use a Standard User account for the child. Force-install protection needs the correct published Guard extension ID; the policy toolkit alone is not the Guard for Windows app.</p></div><div class="actions">' + button('Read Windows Secure Mode guidance','guard-windows.html') + '</div>') + cta('Ask us for browser setup guidance.','We’ll help you identify the correct extension and explain its limits before you install it.')

def desktop():
    return hero('Family rules for their Windows PC.', 'Guard for Windows is the child app that connects a Windows computer to your Layers Guard parent account. It runs in the notification area and applies the rules you set from the dashboard.', 'Guard for Windows', [button('Get support','contact.html?topic=windows',True),button('Open dashboard','dashboard.html')], ['Windows 10/11','Child-device app']) + section('What the Windows app does', '<div class="cards">' + card('Time & schedules','Track active foreground use, enforce daily and per-app limits, and apply bedtime and allowed app/site windows.',symbol='clock') + card('App & website controls','Block selected Windows applications and websites, pause internet access, and show a lock when the parent or schedule requires it.',symbol='shield') + card('Requests & diagnostics','Children can request time or access. Parents can inspect connection, startup and permission diagnostics and use PIN-gated stop or unpair actions.',symbol='screen') + '</div>') + section('Check Windows permissions', '<div class="prose"><p>Device sync and pairing are paused. On a connected device, check permissions after restarting and confirm the latest report in the dashboard.</p><p>Startup is registered during pairing. Different Windows accounts can have different protection capabilities. A standard child session may run with reduced protection when administrator-only website or firewall controls are unavailable.</p></div>' + notice('A paired or online device is not necessarily fully protected. Review diagnostics and the protection status. The app does not guarantee that every Windows session has full controls, or that a child with administrator access cannot change system settings.'))  + cta()

def mobile():
    return hero('Family rules for their Android device.', 'Guard for Android is the child app for Android phones and tablets. Use the parent dashboard to manage app rules, website restrictions, time limits and schedules.', 'Guard for Android', [button('Get support','contact.html?topic=android',True),button('Open dashboard','dashboard.html')], ['Android child app','Browser-based Parent Dashboard']) + section('Controls depend on the right permissions.', '<div class="cards">' + card('Website rules','A local Android VPN service applies site restrictions and internet lockout rules. Android must allow the VPN to stay active.',symbol='globe') + card('App use & limits','Accessibility and usage access support foreground app detection, app blocking, screen-time reporting and per-app limits.',symbol='clock') + card('Locks & requests','Lock overlays show bedtime, time-limit and parent lock states. Children can ask for more time or access.',symbol='phone') + '</div>') + section('Check background access.', '<div class="prose"><p>Device sync and pairing are paused. On a connected device, check permissions after restarting and confirm the latest report in the dashboard.</p><p>Android manufacturers can restrict background services. Disabled permissions or a stopped service can limit enforcement. Another VPN can conflict with the app’s VPN, so check your device setup.</p></div>') + notice('The current lineup does not include an iOS child app, location tracking, or a Mac child app.')  + cta()

def access():
    return hero('Layers closed beta', 'Participants try the apps free and share feedback and testimonials. Guard sync, pairing and online classrooms are paused. Contact us about other products or an existing device.', 'Access', [button('Contact us','contact.html?topic=access',True),button('Open dashboard','dashboard.html')]) + section('What would you like to use?', '<div class="cards">' + card('Guard Family','Parent controls in a browser, with child apps for Windows and Android.',href='guard-pro.html',label='Explore Guard Family',symbol='shield') + card('Layers Teacher','The Windows classroom toolbar: captions, timer, picker, annotation, dictionary and classroom connection.',href='teacher.html',label='Explore Teacher',symbol='book') + card('Browser tools','The free Student learning extension and the separate local Guard protection extension.',href='student.html',label='Explore Student',symbol='screen') + '</div>') + notice('Layers Mac is discontinued. Layers Talk is a legacy product and is no longer offered as a separate active app. Please contact us if you have an older build or licence.') + section('Already have access?', faq([('Where do I activate a licence?','Enter your existing key when the app or dashboard asks for it. If it is rejected, contact us with the product, version and order reference. Do not send payment-card details.'),('Does the teacher trial renew automatically?','The current Windows trial is local: after 14 days the app asks for a key. It does not collect a payment method or create an automatic charge.'),('Which download should I use?','Ask for the current build for your device and product. Source versions and older download links do not establish which build is installed on your device.'),('Can I use a Mac to manage my child’s devices?','Yes, a compatible Mac browser can open the web parent dashboard. The child devices supported by the active app lineup are Windows and Android.')])) + cta()

def contact():
    form = '''<form id="contact-form" class="contact-form">
<div class="form-row"><div><label for="name">Your name</label><input id="name" name="name" autocomplete="name" maxlength="120" required></div><div><label for="email">Reply email</label><input id="email" name="email" type="email" autocomplete="email" maxlength="254" required></div></div>
<label for="topic">What can we help with?</label><select id="topic" name="topic"><option value="access">Closed beta enquiry</option><option value="guard">Guard Family</option><option value="teacher">Layers Teacher</option><option value="student">Layers Student</option><option value="browser-guard">Browser Guard</option><option value="windows">Guard for Windows</option><option value="android">Guard for Android</option><option value="bug">Bug or setup problem</option><option value="payment">Payment or licence question</option><option value="other">Something else</option></select>
<label for="message">Your message</label><textarea id="message" name="message" maxlength="4000" required aria-describedby="message-help"></textarea><p id="message-help" class="small">For a setup problem, include the product, version and device. For a charge question, include the receipt’s merchant and order reference. Hide sensitive payment details.</p>
<button class="btn btn-primary" type="submit">Prepare email draft</button><p id="form-status" class="form-status" role="status">This form prepares a draft. You send it from your email app or webmail.</p>
<div id="draft-box" class="draft-box" hidden><a class="btn btn-secondary" id="email-draft-link" href="mailto:contact@thelayersapp.com">Open draft in email app</a><label for="email-draft" style="margin-top:20px">Or copy this draft into your webmail</label><textarea id="email-draft" readonly></textarea></div>
</form>'''
    return hero('How can we help?', 'Ask about the closed beta or get support. Guard sync, pairing and online classrooms are paused.', 'Contact') + '<div class="split"><div>' + card('Email the team','You can always email directly. If the draft form does not work on your device, use your usual email app or webmail.',href='mailto:contact@thelayersapp.com',label='contact@thelayersapp.com',symbol='book') + '</div><div class="card">' + form + '<noscript><p>JavaScript is unavailable. Email <a href="mailto:contact@thelayersapp.com">contact@thelayersapp.com</a> directly from your email app or webmail.</p></noscript></div></div><div style="height:64px"></div>'

def support():
    return hero('Help with the Layers family.', 'Start with the product you’re using. Classroom rooms, browser-local protection and family device pairing are separate setups.', 'Help & guidance', [button('Contact the team','contact.html',True)]) + section('Choose your setup.', '<div class="cards">' + card('Family controls','Review an existing Windows or Android device. Check protection status before relying on rules.',href='guardinstall.html',label='Family setup guide',symbol='shield') + card('Classroom tools','Connect Layers Teacher on Windows with Layers Student in participating Chrome or Edge browsers.',href='layersinstall.html',label='Classroom setup guide',symbol='book') + card('Browser protection','Configure the free Guard extension locally. For Chrome on Windows, optional Secure Mode reduces some browser bypass routes.',href='guard-windows.html',label='Windows Secure Mode guide',symbol='screen') + '</div>') + section('Common questions', faq([('My device is online. Why do controls need attention?','Online describes connectivity. Protection also depends on permissions, startup and running services. Check the device’s protection status and diagnostics, then contact us with the product and version.'),('A pairing code no longer works.','Device sync and pairing are paused. Contact us if the device appears paired but is missing from your account.'),('What if my child device is offline?','The dashboard may show old information until the device reconnects. Saved rules and schedules are applied locally where the child app is running, but new remote commands need a connection.'),('I have an unexpected charge.','Send the receipt’s merchant, transaction date, product name and order reference, with payment details hidden. The current teacher trial does not create an automatic charge. We cannot identify the payment from the app name alone.'),('The website form did not send my message.','The contact page prepares an email draft rather than forwarding mail. Press Send in your email app, or copy the draft into webmail. You can also email contact@thelayersapp.com directly.'),('Are Mac apps still available?','No. Layers Mac is discontinued. Use the web dashboard in a compatible browser to manage supported Windows and Android child devices.')])) + cta('Still need a hand?','Tell us the product, device and what you see. Include a screenshot with private information hidden if it helps.')

def family_guide():
    return hero('Check a connected device.', 'Device sync and pairing are paused. Check existing controls on the device. Wait for service to resume before following the dashboard steps below.', 'Guard Family', [button('Open dashboard','dashboard.html',True),button('Contact support','contact.html?topic=guard')]) + section('Review your settings', '<div class="prose"><ol><li>Check the last report, startup settings and permissions.</li><li>Review daily limits, bedtime and blocked apps or websites.</li><li>For shared time, keep the dashboard open and both devices connected.</li><li>Check the inbox for requests and confirm changes on the device.</li></ol></div>') + '<div class="cards two">' + card('Windows child setup','Read the account, administrator permission, startup and diagnostics requirements.',href='guard-desktop.html',label='Windows guidance',symbol='screen') + card('Android child setup','Read the VPN, accessibility, usage, overlay and background-service requirements.',href='guard-mobile.html',label='Android guidance',symbol='phone') + '</div>' + notice('Do not confuse the free browser Guard extension with Guard Family’s child apps. The extension does not pair to this dashboard. Mac child apps are discontinued.') + section('Before you finish', '<div class="prose"><p>Check each device after a restart. If the dashboard shows missing permissions, reduced protection, or an old report, resolve that before relying on a rule. Use child-device diagnostics where available.</p><p>For unpairing, use the parent controls provided by the app. An online status or a saved rule alone does not prove that enforcement is active.</p></div>') + cta()

def classroom_guide():
    return hero('Set up your classroom connection.', 'Use Layers Teacher on a Windows PC and Layers Student in the students’ Chrome or Edge browsers. Online rooms are paused. Save these steps for when service resumes.', 'Classroom setup', [button('Contact us','contact.html?topic=teacher',True)]) + section('From teacher toolbar to student browser.', '<div class="prose"><ol><li>Ask us for the current Windows Teacher build and the correct Student extension. Teacher for Mac is discontinued.</li><li>Open Layers Teacher on Windows. Open Classroom and create a room.</li><li>Have students open Layers Student in a supported webpage and enter the room code. Their connection appears in the classroom panel.</li><li>Try sending a classroom link and show students how to ask for help.</li><li>Configure Focus Mode, blocked sites or schedules for the lesson. Explain when browser restrictions will be applied.</li></ol><p>Room codes connect a classroom; they are different from Guard Family device pairing codes. Classroom extension controls apply within participating browsers, not the whole student computer.</p><p>Microphone, translation and dictionary features may need permissions and a network connection. The toolbar cannot run on browser-internal pages such as chrome:// pages.</p></div>') + notice('Ask the team for the Student extension link. Browser Guard is a separate extension for parents.') + cta('Get your classroom ready.','Tell us how many students you have, the browsers they use, and the languages you work with.')

def secure_mode():
    return hero('Make Chrome’s rules harder to sidestep.', 'Windows Secure Mode is an optional policy toolkit for the browser Guard extension. It is separate from Guard for Windows and requires parent administrator approval.', 'Chrome on Windows', [button('Contact for setup guidance','contact.html?topic=browser-guard',True),button('Browser Guard overview','guard.html')], ['Windows 10/11','Google Chrome','Administrator setup']) + section('Understand the changes first.', '<div class="prose"><p>The toolkit can disable Chrome Guest Mode, Incognito, adding profiles, and extension Developer Mode. With the correct published Guard extension ID, it can also configure force-installation.</p><p>These settings affect Chrome on the computer. They do not block other browsers or native apps. A child should use a Windows Standard User account. Without a verified Guard extension ID, force-install protection is incomplete.</p><ol><li>Contact us for the correct Guard extension and current policy setup instructions.</li><li>Configure the extension’s local parent controls. Review the toolkit and keep its backup/restore instructions.</li><li>Run parent setup with administrator permission only after confirming the correct extension ID. Check the result before giving the PC back to the child.</li><li>Confirm the child’s Standard User account and test the expected Chrome rules.</li></ol></div>') + notice('Secure Mode helps reduce some browser bypass routes. It does not make a computer impossible to bypass and does not replace a device app or parent supervision. Older setup downloads may refer to an unconfirmed extension listing; ask us for current guidance.') + cta()

def privacy():
    return hero('Privacy across the Layers family.', 'See what stays on your device and what the apps share with online services.', 'Privacy · Updated 17 December 2026') + '<div class="prose">' + notice('This notice describes the current product implementation. Contact us about the build you use, access to your data, or deletion. It does not claim that all data stays on your device.') + '''
<h2>Who to contact</h2><p>Layers is maintained by the Layers team. Email <a href="mailto:contact@thelayersapp.com">contact@thelayersapp.com</a> for privacy or product questions. Windows and Android are the active app platforms; Mac apps and the separate Layers Talk product are discontinued.</p>
<h2>Guard Family: parent accounts and child devices</h2><p>The web dashboard and Android Controller use Firebase Authentication for parent accounts and Firebase Realtime Database for paired devices. Parent account sign-in includes an email address. Device association, pairing records and parent controls are stored in the connected service.</p><p>Shared time uses daily totals from grouped devices while the dashboard is open. Blocked domains can be manually copied into Chrome. Paired child apps can report device information, online/connection status, protection capability, daily and per-app usage totals, alerts, and child requests. Schedules, blocked websites/apps, parent commands and audit events are stored so controls can work across the parent and child devices.</p><p>Content alerts may include a category and the relevant app, window title, or detected text depending on the platform. Screen-time reports can identify apps used. These are sensitive family activity records; discuss monitoring with the child and use the permissions appropriate for your household.</p><p>PIN values are hashed for the shared device-control contract. Apps also store pairing and control state locally so saved rules can survive a restart. A hashed PIN is still security-sensitive information.</p>
<h2>Layers Teacher and classrooms</h2><p>The Windows teacher app stores preferences, class lists, saved room details and trial/licence state locally. Classroom connection sends room information, presence, schedules and commands to Firebase. The Student extension can send classroom presence and help requests. Classroom connection is not wholly offline.</p><p>Speech recognition uses an online service when you enable microphone translation. Audio is sent for recognition. Translation sends the relevant text to Google’s translation service. Dictionary lookups send words or phrases to the Free Dictionary API; translation can be used to support an English definition lookup. Layers does not promise that these third-party services store nothing.</p>
<h2>Layers Student</h2><p>The extension stores its room, language, focus, schedule, text-to-speech, scratchpad and toolbar preferences in browser-local storage. Translation and dictionary features contact online services. Read-aloud uses the browser’s available speech synthesis; availability and processing depend on the chosen browser and voice.</p>
<h2>The free browser Guard extension</h2><p>The independent Guard extension stores its parent settings, blocked lists, schedule, scanner preferences, PIN hash and bounded alert history in browser-local storage. Its page scanner checks supported webpage text locally against patterns. It does not send those settings to the Guard Family dashboard.</p><p>The extension needs broad website access to apply browser protection. Its scope is the configured browser; it is separate from the Windows or Android child-device agent.</p>
<h2>Licences and payment services</h2><p>Layers is running a free closed beta in exchange for honest feedback and testimonials. Email contact@thelayersapp.com to express interest. This website does not publish prices or embed checkout. Existing Windows Gumroad licence activation sends the product identifier, licence key and a usage-count request to Gumroad’s verification API. The Windows machine fingerprint is used in local licence state; the current verification request does not include it.</p><p>The Guard dashboard and Android licence code can send a licence key and product identifier to the Layers validation endpoint. Validation is not a payment or automatic-renewal flow. If you previously purchased through a provider, its own receipt and privacy terms apply.</p>
<h2>This website and contact drafts</h2><p>The public information pages load a shared font from Google Fonts. Hosting and font providers receive the normal information associated with a web request, such as an IP address and request headers. The parent dashboard loads the libraries needed to connect to Firebase.</p><p>The contact form prepares an email draft in your browser. It does not submit your message to a website mail server. If you choose to open and send the draft, your email service handles the message. You can instead copy the draft into webmail or email us directly.</p><p>A separately maintained assistant Worker, if used by a deployed build, sends submitted chat messages to Anthropic to generate a response. The refreshed public pages do not embed that assistant. Do not send passwords, PINs, full card details, or confidential student/family records in a support chat.</p>
<h2>Managing your information</h2><p>Use the available parent and child controls to review devices, rules, alerts and requests, and unpair devices you no longer use. Unpairing is not a promise that every historical record, provider log or account record is deleted. Contact us to request account or data deletion, or to ask which records a particular build retains.</p><p>Browser-local notes and preferences can be removed through the extension or browser storage controls. Disabling or removing a child app or extension can stop its protection. Keep any information you need before clearing storage.</p>
<h2>External service information</h2><p>Service-provider details are available from <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">Google</a>, <a href="https://firebase.google.com/support/privacy" target="_blank" rel="noopener noreferrer">Firebase</a>, <a href="https://gumroad.com/privacy" target="_blank" rel="noopener noreferrer">Gumroad</a>, and <a href="https://privacy.anthropic.com/" target="_blank" rel="noopener noreferrer">Anthropic</a>. Contact the Layers team if you need help understanding which services your build uses.</p>
</div><div style="height:64px"></div>'''

PAGES = {
 'index.html': ('Learning tools & family device controls','Explore Layers classroom tools and Guard Family. Windows and Android child apps, a parent web dashboard, and independent browser tools. Contact us.',home),
 'guard-pro.html': ('Guard Family','Manage supported Windows and Android child devices from the Layers Guard web dashboard. Device sync and pairing are paused.',guard_family),
 'teacher.html': ('Layers Teacher for Windows','A Windows classroom toolbar for speech translation, captions, timers, random picker, annotation, dictionary and student browser connection.',teacher),
 'student.html': ('Layers Student','Free Chrome and Edge learning tools: dictionary, translation, read aloud, notes and classroom connection. Contact for current extension access.',student),
 'guard.html': ('Browser Guard','Free browser-local parent controls for Chrome and Edge. Website rules, schedules and best-effort content scanning, separate from Guard Family.',browser_guard),
 'guard-desktop.html': ('Guard for Windows','The Windows child app for Guard Family. Parent-led pairing, permission setup, screen-time rules, app/site restrictions and diagnostics.',desktop),
 'guard-mobile.html': ('Guard for Android','The Android child app for Guard Family. Review VPN, accessibility, usage and background permissions.',mobile),
 'get.html': ('Closed beta','Contact Layers for current Windows and Android builds and browser extension access. Free closed beta in exchange for honest feedback and testimonials. Mac apps are discontinued.',access),
 'contact.html': ('Contact the Layers team','Ask about the free closed beta, setup, bugs or licences. Prepare an email draft or email the Layers team directly.',contact),
 'support.html': ('Help & setup guidance','Help for Guard Family, Windows and Android child devices, classroom tools and browser-local protection.',support),
 'guardinstall.html': ('Guard Family setup','Check connected Windows and Android devices, permissions and protection status.',family_guide),
 'layersinstall.html': ('Classroom setup','Connect Layers Teacher for Windows to Layers Student in Chrome or Edge using a classroom code.',classroom_guide),
 'guard-windows.html': ('Windows Secure Mode','Optional Chrome policies for browser Guard on Windows. Parent administrator setup, Standard User guidance and protection limits.',secure_mode),
 'privacy.html': ('Privacy across the Layers family','How Layers handles classroom connection, parent accounts, paired Windows and Android devices, browser-local settings, online services and contact drafts.',privacy),
}

def build():
    for filename,(title,description,render) in PAGES.items():
        shell(filename,title,description,render())
    # Printing is a dedicated, functional guide rather than a separate product claim.
    shell('guardinstall-print.html','Guard Family setup — print guide',PAGES['guardinstall.html'][1],family_guide() + '<style>@media print{.site-header,.site-footer,.cta-band,.actions{display:none!important}.site{background:white!important}.card{box-shadow:none;break-inside:avoid}.container{width:100%!important}.section{padding:20px 0}a{color:inherit!important}}</style>')
    from localized_content import build_localized
    build_localized(shell,hero,card,section,notice,button,relationship,NAV)

if __name__ == '__main__':
    build()
    print('Built',len(PAGES)+1,'English product pages.')
