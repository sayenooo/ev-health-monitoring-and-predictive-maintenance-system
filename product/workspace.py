"""Shared server-rendered application shell, preserving module-specific forms/scripts."""
from html import escape
import re
NAV = (
    ("Main", (("/driver", "Driver mode", "EV"), ("/", "Overview", "01"), ("/#garage", "My vehicles", "02"), ("/#ingestion", "Check vehicle", "03"), ("/maintenance", "Maintenance", "06"), ("/reports", "Reports", "07"))),
    ("Vehicle tools", (("/alerts", "Review alerts", "08"), ("/cockpit", "Vehicle cockpit", "EV"), ("/vehicle", "Component explorer", "04"), ("/fleet", "Fleet inventory", "09"), ("/live", "Live telemetry", "05"))),
    ("Research", (("/models", "Model center", "10"), ("/ml", "Research inference", "11"), ("/replay", "Research replay", "12"), ("/#research", "Evidence", "13"))),
    ("Settings & help", (("/account", "Account & storage", "14"), ("/guide", "Quick start", "15"))),
)
ICONS = {"10":"M2 7 12 2l10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5","11":"M4 18V6m0 12h16 M7 15l4-4 3 2 5-7","12":"M3 12a9 9 0 1 1 3 7 M3 5v7h7 M12 7v5l3 2","13":"M4 20V4h16v16z M8 8h8 M8 12h8 M8 16h4","14":"M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M4 21v-2a8 8 0 0 1 16 0v2","15":"M3 4h7l2 2 2-2h7v16h-7l-2 1-2-1H3z M12 6v15","01":"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z","EV":"M3 16v-4l3-6h12l3 6v4z M5 16v3 M19 16v3 M3 12h18 M7 14h1 M16 14h1","02":"M3 10 12 3l9 7v11H3z M8 21v-8h8v8","03":"M12 3v12m-5-5 5 5 5-5 M4 16v5h16v-5","04":"M12 2 22 8v8l-10 6-10-6V8z M2 8l10 6 10-6 M12 14v8","05":"M2 12h5l3-8 4 16 3-8h5","06":"M14 5a5 5 0 0 0-6 6L3 16a3 3 0 0 0 4 4l5-5a5 5 0 0 0 6-6l-3 3-3-3z","07":"M5 3h10l4 4v14H5z M14 3v5h5 M8 12h8 M8 16h8","08":"M5 17h14l-2-4V8a5 5 0 0 0-10 0v5z M10 20h4","09":"M2 15v-4l3-5h14l3 5v4z M4 15v3 M20 15v3 M7 12h1 M16 12h1"}
def nav_icon(num):
    return '<svg class="hc-nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+ICONS[num]+'"/></svg>'
SCOPES = {"/":"Local garage · saved report overview","/vehicle":"Local saved report · conceptual geometry","/maintenance":"Local review workflow","/live":"Separate temporary stream · unverified","/fleet":"Local fleet inventory · saved reports only","/alerts":"Saved report review groups · not live warnings","/reports":"Local saved measurement report · no diagnosis","/models":"Model registry · source-separated research readiness","/ml":"Separate research sources · not live vehicle diagnosis","/replay":"Archived research assets · not vehicle data","/account":"Optional cloud account · separate storage","/guide":"Quick start · research demonstration"}
def render_workspace(path,route):
    page=path.read_text(encoding="utf-8")
    groups=[]
    for group,items in NAV:
        links=[]
        for href,label,num in items:
            current=' aria-current="page"' if href==route else ''
            links.append(f'<a href="{escape(href)}"{current}>{nav_icon(num)}{escape(label)}</a>')
        if group == "Main":
            groups.append(f'<div class="hc-nav-group hc-main-nav"><span>Workspace</span>{"".join(links)}</div>')
        else:
            opened = ' open' if any(href == route for href, _, _ in items) else ''
            groups.append(f'<details class="hc-nav-group hc-nav-more"{opened}><summary>{escape(group)}</summary><div>{"".join(links)}</div></details>')
    shell='<div class="hc-shell"><aside class="hc-sidebar"><a class="hc-brand" href="/">healthcar<span>.</span></a><div class="hc-brand-sub">RESEARCH MODE</div><button type="button" id="hc-nav-toggle" aria-expanded="false" aria-controls="hc-navigation">Menu</button><nav id="hc-navigation" aria-label="Workspace navigation">'+''.join(groups)+'</nav><div class="hc-side-footer">Research prototype · v3.9<br>Not safety-certified</div></aside>'
    header='<header class="hc-context"><div><span class="hc-kicker">HealthCar / '+escape(SCOPES[route])+'</span></div><div class="hc-context-right"><span id="hc-active-context" aria-live="polite">Local garage: checking…</span><a href="/#garage">Switch vehicle</a></div></header>'
    if "<main>" not in page or "</main>" not in page: raise ValueError("Invalid page template")
    page=page.replace("</head>",'<link rel="stylesheet" href="/workspace.css"><link rel="stylesheet" href="/studio.css"></head>',1)
    page=re.sub(r'<body\b([^>]*)>',lambda m: '<body'+(re.sub(r'class="([^"]*)"',r'class="\1 studio-workspace"',m.group(1),count=1) if 'class="' in m.group(1) else m.group(1)+' class="studio-workspace"')+'>',page,count=1)
    page=page.replace("<main>",shell+'<main>'+header,1).replace("</main>","</main></div>",1)
    # Garage script is already included on local vehicle pages.
    scripts='' if 'src="/garage.js"' in page else '<script src="/garage.js"></script>'
    page=page.replace("</body>",scripts+'<script src="/workspace.js"></script></body>',1)
    return page.encode("utf-8")
