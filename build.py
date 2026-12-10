import base64, json, os, sys, random, datetime, urllib.request
from html import escape

USER = "Dhyana312"
QUERY = """query($u:String!){user(login:$u){followers{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""

def fetch():
    if "--sample" in sys.argv:  # layout test only
        langs = [("Python", "#3572A5", 5), ("JavaScript", "#f1e05a", 3), ("Java", "#b07219", 2)]
        nodes = [{"stargazerCount": 0, "languages": {"edges": [{"size": s, "node": {"name": n, "color": c}} for n, c, s in langs]}}]
        weeks = [{"contributionDays": [{"contributionCount": random.choice([0]*7 + [1, 2, 4]), "date": ""} for _ in range(7)]} for _ in range(53)]
        total = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
        return {"followers": {"totalCount": 0}, "repositories": {"totalCount": 0, "nodes": nodes},
                "contributionsCollection": {"contributionCalendar": {"totalContributions": total, "weeks": weeks}}}
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    res = json.load(urllib.request.urlopen(req))
    if "errors" in res:
        sys.exit(str(res["errors"]))
    return res["data"]["user"]

random.seed(3)
data = fetch()
repos = data["repositories"]
cal = data["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
days = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
total, active, busiest = cal["totalContributions"], sum(1 for d in days if d), max(days or [0])
stars = sum(r["stargazerCount"] for r in repos["nodes"])

# each repository counts equally, so one large notebook does not dominate
weight, color = {}, {}
for r in repos["nodes"]:
    edges = r["languages"]["edges"]
    size = sum(e["size"] for e in edges)
    for e in edges:
        n = e["node"]["name"]
        weight[n] = weight.get(n, 0) + e["size"] / size
        color[n] = e["node"]["color"] or "#8fa6c4"
all_w = sum(weight.values()) or 1
langs = sorted(weight.items(), key=lambda x: -x[1])[:5]

o = []
def r(x, y, w, h, c, e="", rx=0): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}" {e}/>')
def t(x, y, s, sz=13, c="#e6eefc", e=""): o.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" {e}>{escape(str(s))}</text>')
def poly(p, c): o.append('<polygon points="%s" fill="%s"/>' % (" ".join(f"{x:.1f},{y:.1f}" for x, y in p), c))
B, M = 'font-weight="700"', 'text-anchor="middle"'
def panel(x, y, w, h): r(x, y, w, h, "#08121f", 'stroke="#1d5f73" stroke-width="1.5"', 12)
def stars_in(x, y, w, h, n):
    for _ in range(n):
        r(x + random.randrange(w), y + random.randrange(h), 3, 3, "#bfefff", f'class="tw" style="animation-delay:{random.random()*2:.2f}s"')

W, H = 900, 1180
r(0, 0, W, H, "#03080f", rx=18)

# 1. animated header, static photo
panel(14, 14, 872, 300); stars_in(30, 24, 560, 270, 26)
t(36, 52, "@" + USER, 14, "#2de2c0", B)
t(36, 100, "Dhyana Dave", 44, "#ffffff", B + ' class="glow"')
t(36, 128, "CSE student | Data analytics + Full stack", 15, "#9fb4d0")
for i, (v, l) in enumerate([(repos["totalCount"], "Public repositories"), (stars, "Stars"), (total, "Contributions (12 months)"), (data["followers"]["totalCount"], "Followers")]):
    y = 164 + i * 26
    r(36, y - 11, 11, 11, "#2de2c0", f'class="tw" style="animation-delay:{i*.4}s"', 3)
    t(56, y, v, 15, "#2de2c0", B); t(106, y, l, 14, "#c8d4ee")
x = 36
for n, c, w in [("Python", "#4aa8ff", 74), ("SQL", "#b57bff", 54), ("React", "#ffa94d", 68), ("Node.js", "#7cf29c", 80), ("Power BI", "#ffd84d", 88)]:
    r(x, 272, w, 26, "#0d1c2e", f'stroke="{c}"', 7); t(x + w / 2, 290, n, 13, c, M); x += w + 10
photo = base64.b64encode(open("portrait.png", "rb").read()).decode()
o.append(f'<image x="640" y="26" width="188" height="288" style="image-rendering:pixelated" href="data:image/png;base64,{photo}"/>')

# 2. space shooter built from real contribution days
panel(14, 328, 872, 270); stars_in(30, 340, 840, 245, 40)
t(36, 360, "SPACE SHOOTER", 18, "#b57bff", B)
t(864, 360, "♥ ♥ ♥", 18, "#ff4d6d", 'text-anchor="end"')
for i, w in enumerate(weeks[-53:]):
    for j, d in enumerate(w["contributionDays"]):
        x, y, n = 40 + i * 15.5, 376 + j * 15, d["contributionCount"]
        if n:
            c = "#b8ffcb" if n > 3 else "#4ade80"
            o.append(f'<g class="hit" style="animation-delay:{i/53*10:.2f}s">')
            r(x, y, 11, 8, c); r(x, y + 8, 3, 3, c); r(x + 8, y + 8, 3, 3, c); r(x + 2, y + 2, 2, 2, "#08121f"); r(x + 7, y + 2, 2, 2, "#08121f")
            o.append("</g>")
        else:
            r(x + 3, y + 3, 4, 4, "#12303a")
o.append('<g class="ship">')
r(49, 496, 3, 26, "#7ff6ff", 'class="laser"')
poly([(50, 522), (58, 540), (58, 548), (70, 562), (70, 570), (30, 570), (30, 562), (42, 548), (42, 540)], "#e8f1ff")
r(46, 542, 8, 10, "#4aa8ff"); r(40, 570, 6, 9, "#ffa94d", 'class="tw"'); r(54, 570, 6, 9, "#ffa94d", 'class="tw"')
o.append("</g>")
t(36, 556 + 28, f"SCORE {total}", 15, "#2de2c0", B)

# 3. 3D contribution city
panel(14, 612, 872, 300); stars_in(30, 622, 840, 90, 14)
t(36, 646, "The city I built this year", 19, "#fff", B)
t(36, 682, "CONTRIBUTIONS", 12, "#2de2c0", B); t(36, 716, total, 34, "#fff", B)
t(36, 740, f"{active} active days", 13, "#9fb4d0"); t(36, 760, f"Busiest day: {busiest}", 13, "#9fb4d0")
cells = [(i, j, d["contributionCount"]) for i, w in enumerate(weeks[-53:]) for j, d in enumerate(w["contributionDays"])]
for i, j, n in sorted(cells, key=lambda c: c[0] + c[1]):
    x, y = 262 + i * 11.4 - j * 9, 744 + i * 2 + j * 7
    top = [(x, y), (x + 11, y + 1.2), (x + 3, y + 7), (x - 8, y + 5.8)]
    h = 12 + 68 * n / busiest if n else 0
    if not n:
        poly(top, "#10343a"); continue
    up = [(a, b - h) for a, b in top]
    o.append(f'<g class="rise" style="animation-delay:{i*.04:.2f}s">')
    poly([top[3], top[2], up[2], up[3]], "#12907e"); poly([top[2], top[1], up[1], up[2]], "#0b6458"); poly(up, "#5cf2d0")
    o.append("</g>")

# 4. language stack
panel(14, 926, 390, 240)
t(34, 958, "Language Stack", 18, "#fff", B); t(34, 978, "Repository-weighted", 12, "#2de2c0")
for i, (n, v) in enumerate(langs):
    y, p = 1006 + i * 30, 100 * v / all_w
    o.append(f'<circle cx="39" cy="{y-4}" r="5" fill="{color[n]}"/>')
    t(52, y, n[:14], 13); t(196, y, f"{p:.0f}%", 12, color[n], B)
    r(236, y - 10, 150, 9, "#14263a", rx=4); r(236, y - 10, max(4, 1.5 * p), 9, color[n], f'class="grow" style="animation-delay:{i*.2}s"', 4)

# 5. featured projects
panel(418, 926, 468, 240)
t(438, 958, "Featured Projects", 18, "#fff", B)
for k, (name, lines, tags, c) in enumerate([
    ("StreamIndia", ["OTT churn and user", "engagement analytics", "15K+ subscribers"], ["Power BI", "SQL", "Python"], "#2de2c0"),
    ("Gatherly", ["Social media and", "real-time chat", "platform"], ["React", "Node.js", "PostgreSQL"], "#b57bff")]):
    x = 434 + k * 222
    r(x, 974, 214, 176, "#0d1c2e", f'stroke="{c}" class="edge"', 10)
    o.append(f'<circle cx="{x+18}" cy="998" r="5" fill="{c}" class="tw"/>')
    t(x + 30, 1003, name, 15, "#fff", B)
    for i, s in enumerate(lines): t(x + 14, 1030 + i * 18, s, 12, "#9fb4d0")
    for i, s in enumerate(tags):
        r(x + 14, 1082 + i * 21, 90, 17, "#08121f", f'stroke="{c}"', 5); t(x + 59, 1095 + i * 21, s, 11, c, M)

if "--sample" in sys.argv:
    t(450, 620, "SAMPLE NUMBERS - LAYOUT PREVIEW ONLY", 22, "#ff6fa5", B + " " + M)

css = """text{font-family:Segoe UI,Helvetica,Arial,sans-serif}
.tw{animation:tw 2s steps(2) infinite}@keyframes tw{50%{opacity:.2}}
.glow{animation:gl 3s ease-in-out infinite}@keyframes gl{50%{fill:#7ff6ff}}
.ship{animation:sh 10s linear infinite}@keyframes sh{to{transform:translateX(806px)}}
.laser{animation:la .5s linear infinite}@keyframes la{to{transform:translateY(-110px);opacity:0}}
.hit{animation:ht 10s linear infinite}@keyframes ht{0%,6%{opacity:.15}7%,100%{opacity:1}}
.rise{animation:ri 6s ease-in-out infinite}@keyframes ri{50%{transform:translateY(-6px)}}
.grow{transform-box:fill-box;transform-origin:left;animation:gr 5s ease-out infinite}@keyframes gr{0%{transform:scaleX(0)}30%,100%{transform:scaleX(1)}}
.edge{animation:ed 3s ease-in-out infinite}@keyframes ed{50%{stroke-width:3}}"""
open("profile.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><style>{css}</style>{"".join(o)}</svg>')
