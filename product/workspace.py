"""Shared server-rendered application shell, preserving module-specific forms/scripts."""
from html import escape
NAV = (
    ("Workspace", (("/", "Overview", "01"), ("/cockpit", "Vehicle cockpit", "EV"), ("/#garage", "My garage", "02"), ("/#ingestion", "Import telemetry", "03"), ("/vehicle", "EV explorer", "04"), ("/live", "Live telemetry", "05"), ("/maintenance", "Maintenance", "06"), ("/reports", "Reports center", "07"), ("/alerts", "Alert center", "08"), ("/fleet", "Fleet management", "09"))),
    ("Research", (("/models", "Model center", "10"), ("/ml", "Research inference", "11"), ("/replay", "Research replay", "12"), ("/#research", "Evidence", "13"))),
    ("Settings", (("/account", "Cloud account", "14"), ("/guide", "Quick start", "15"))),
)
SCOPES = {"/":"Local garage · saved report overview","/vehicle":"Local saved report · conceptual geometry","/maintenance":"Local review workflow","/live":"Separate temporary stream · unverified","/fleet":"Local fleet inventory · saved reports only","/alerts":"Saved report review groups · not live warnings","/reports":"Local saved measurement report · no diagnosis","/models":"Model registry · source-separated research readiness","/ml":"Separate research sources · not live vehicle diagnosis","/replay":"Archived research assets · not vehicle data","/account":"Optional cloud account · separate storage","/guide":"Quick start · research demonstration"}
def render_workspace(path,route):
    page=path.read_text(encoding="utf-8")
    groups=[]
    for group,items in NAV:
        links=[]
        for href,label,num in items:
            current=' aria-current="page"' if href==route else ''
            links.append(f'<a href="{escape(href)}"{current}><span class="hc-nav-num">{num}</span>{escape(label)}</a>')
        groups.append(f'<div class="hc-nav-group"><span>{escape(group)}</span>{"".join(links)}</div>')
    shell='<div class="hc-shell"><aside class="hc-sidebar"><a class="hc-brand" href="/">HealthCar<span>.</span></a><div class="hc-brand-sub">DIAGNOSTICS WORKSPACE</div><button type="button" id="hc-nav-toggle" aria-expanded="false" aria-controls="hc-navigation">Menu</button><nav id="hc-navigation" aria-label="Workspace navigation">'+''.join(groups)+'</nav><div class="hc-side-footer">Research prototype · v3.9<br>Not safety-certified</div></aside>'
    header='<header class="hc-context"><div><span class="hc-kicker">HealthCar / '+escape(SCOPES[route])+'</span></div><div class="hc-context-right"><span id="hc-active-context" aria-live="polite">Local garage: checking…</span><a href="/#garage">Switch vehicle</a></div></header>'
    if "<main>" not in page or "</main>" not in page: raise ValueError("Invalid page template")
    page=page.replace("</head>",'<link rel="stylesheet" href="/workspace.css"></head>',1)
    page=page.replace("<main>",shell+'<main>'+header,1).replace("</main>","</main></div>",1)
    # Garage script is already included on local vehicle pages.
    scripts='' if 'src="/garage.js"' in page else '<script src="/garage.js"></script>'
    page=page.replace("</body>",scripts+'<script src="/workspace.js"></script></body>',1)
    return page.encode("utf-8")
