"""Shared server-rendered application shell, preserving module-specific forms/scripts."""
from html import escape
NAV = (
    ("Workspace", (("/", "Overview", "01"), ("/#garage", "My garage", "02"), ("/#ingestion", "Import telemetry", "03"), ("/vehicle", "EV explorer", "04"), ("/live", "Live telemetry", "05"), ("/maintenance", "Maintenance", "06"), ("/reports", "Reports center", "07"), ("/alerts", "Alert center", "08"))),
    ("Research", (("/models", "Model center", "09"), ("/ml", "Research inference", "10"), ("/replay", "Research replay", "11"), ("/#research", "Evidence", "12"))),
    ("Settings", (("/account", "Cloud account", "13"), ("/guide", "Quick start", "14"))),
)
SCOPES = {"/":"Local garage · saved report overview","/vehicle":"Local saved report · conceptual geometry","/maintenance":"Local review workflow","/live":"Separate temporary stream · unverified","/alerts":"Saved report review groups · not live warnings","/reports":"Local saved measurement report · no diagnosis","/models":"Model registry · source-separated research readiness","/ml":"Separate research sources · not live vehicle diagnosis","/replay":"Archived research assets · not vehicle data","/account":"Optional cloud account · separate storage","/guide":"Quick start · research demonstration"}
def render_workspace(path,route):
    page=path.read_text(encoding="utf-8")
    groups=[]
    for group,items in NAV:
        links=[]
        for href,label,num in items:
            current=' aria-current="page"' if href==route else ''
            links.append(f'<a href="{escape(href)}"{current}><span class="hc-nav-num">{num}</span>{escape(label)}</a>')
        groups.append(f'<div class="hc-nav-group"><span>{escape(group)}</span>{"".join(links)}</div>')
    shell='<div class="hc-shell"><aside class="hc-sidebar"><a class="hc-brand" href="/">HealthCar<span>.</span></a><div class="hc-brand-sub">VEHICLE INTELLIGENCE</div><nav aria-label="Workspace navigation">'+''.join(groups)+'</nav><div class="hc-side-footer">Research prototype · v1.8<br>Not safety-certified</div></aside>'
    header='<header class="hc-context"><div><span class="hc-kicker">HealthCar / '+escape(SCOPES[route])+'</span></div><div class="hc-context-right"><span id="hc-active-context" aria-live="polite">Local garage: checking…</span><a href="/#garage">Switch vehicle</a></div></header>'
    if "<main>" not in page or "</main>" not in page: raise ValueError("Invalid page template")
    page=page.replace("</head>",'<link rel="stylesheet" href="/workspace.css"></head>',1)
    page=page.replace("<main>",shell+'<main>'+header,1).replace("</main>","</main></div>",1)
    # Garage script is already included on local vehicle pages.
    scripts='' if 'src="/garage.js"' in page else '<script src="/garage.js"></script>'
    page=page.replace("</body>",scripts+'<script src="/workspace.js"></script></body>',1)
    return page.encode("utf-8")
