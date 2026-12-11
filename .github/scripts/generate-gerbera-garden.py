import os, json, urllib.request, math
from pathlib import Path
from datetime import date, timedelta
query = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){commitContributionsByRepository(maxRepositories:100){contributions(first:100){nodes{occurredAt commitCount} pageInfo{hasNextPage}}} contributionCalendar{weeks{contributionDays{date weekday}}}}}}"""
today=date.today()
variables={"login":"MrZayidKhan","from":str(today-timedelta(days=364))+"T00:00:00Z","to":str(today)+"T23:59:59Z"}
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":query,"variables":variables}).encode(),headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"violet-garden"})
with urllib.request.urlopen(req,timeout=60) as response: data=json.load(response)
if data.get("errors"): raise RuntimeError(data["errors"])
collection=data["data"]["user"]["contributionsCollection"]
counts={}
for repo in collection["commitContributionsByRepository"]:
    for node in repo["contributions"]["nodes"]:
        d=node["occurredAt"][:10]
        counts[d]=counts.get(d,0)+node["commitCount"]
weeks=collection["contributionCalendar"]["weeks"]
w=64+len(weeks)*20
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="252" viewBox="0 0 {w} 252" role="img"><title>Gerbera garden — visible commit days</title><style>.bloom{{animation:open 1.8s ease-out backwards;transform-box:fill-box;transform-origin:center}}.halo{{animation:shine 3s ease-in-out infinite}}@keyframes open{{from{{transform:scale(.05);opacity:.15}}to{{transform:scale(1);opacity:1}}}}@keyframes shine{{50%{{opacity:.45}}}}@media(prefers-reduced-motion:reduce){{.bloom,.halo{{animation:none}}}}</style><defs><radialGradient id="glow"><stop stop-color="#e5aaff" stop-opacity=".9"/><stop offset="1" stop-color="#a65cff" stop-opacity="0"/></radialGradient><g id="flower">']
for ring,n,rx,ry,cy,color in [(0,14,1.3,4.1,-4.3,"#c88aff"),(1,11,.9,2.8,-3,"#f2c8ff")]:
    for i in range(n): parts.append(f'<ellipse cx="0" cy="{cy}" rx="{rx}" ry="{ry}" fill="{color}" transform="rotate({i*360/n+ring*12})"/>')
parts.append('</g></defs><rect width="100%" height="100%" rx="16" fill="#171022"/><text x="20" y="25" fill="#e9caff" font-family="sans-serif" font-size="17" font-weight="bold">GERBERA / COMMIT GARDEN</text><text x="20" y="43" fill="#bda0d9" font-family="sans-serif" font-size="11">Every commit day blooms · more commits, brighter petals</text>')
last=""
for i,week in enumerate(weeks):
    for day in week["contributionDays"]:
        d=day["date"]; x=45+i*20; y=77+day["weekday"]*20
        month=d[:7]
        if month!=last:
            parts.append(f'<text x="{x}" y="61" font-family="sans-serif" font-size="10" fill="#bda0d9">{date.fromisoformat(d).strftime("%b")}</text>'); last=month
        n=counts.get(d,0)
        if not n:
            parts.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#3b2854"/>'); continue
        level=min(1,math.log1p(n)/math.log(21))
        scale=.68+.32*level
        parts.append(f'<g transform="translate({x} {y})"><title>{d}: {n} commits</title><circle class="halo" r="10" fill="url(#glow)" opacity="{.2+.8*level:.2f}" style="animation-delay:{i*.07:.2f}s"/><g transform="scale({scale:.2f})"><g class="bloom" style="animation-delay:{i*.045:.2f}s" opacity="{.55+.45*level:.2f}"><use href="#flower"/><circle r="2.6" fill="#f9d991"/><circle r="1.1" fill="#79512b"/></g></g></g>')
parts.append(f'<text x="20" y="232" font-family="sans-serif" font-size="11" fill="#e9caff">{sum(counts.values())} visible commits · {len(counts)} flowering days · daily refresh</text></svg>')
Path("dist").mkdir(exist_ok=True)
Path("dist/gerbera-garden.svg").write_text("".join(parts),encoding="utf-8")
