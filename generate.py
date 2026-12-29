import base64, datetime, textwrap, json, math, os, sys, urllib.request
from html import escape

USER = os.getenv("GITHUB_REPOSITORY_OWNER", "josiahsmejkal")
BIO = "Computer Science Engineering student | AI developer"
# paste your full profile links; empty ones are hidden
SOCIAL = {
    "LinkedIn": "https://www.linkedin.com/in/josiah-smejkal/",
    "Website": "https://josiahsmejkal.in",
    "Instagram": "https://www.instagram.com/x.smejkal/",
    "Email": "mailto:josiahsmejkal@gmail.com",
}
TYPING = ["AI developer", "Computer Science Engineering student", "Founder, Nexora Gen Digital Solutions"]
TECH = ["Python", "TypeScript", "PyTorch", "Flutter", "HTML", "CSS", "Linux", "Git"]
G = ["#39d353", "#26a641", "#006d32", "#0e4429"]

QUERY = """query($u:String!){user(login:$u){
name bio avatarUrl location websiteUrl
recent:repositories(first:2,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){nodes{name pushedAt}}
pinnedItems(first:4,types:REPOSITORY){nodes{... on Repository{name description url stargazerCount primaryLanguage{name}}}}
top:repositories(first:4,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:STARGAZERS,direction:DESC}){nodes{name description url stargazerCount primaryLanguage{name}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday date}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
nodes{stargazerCount primaryLanguage{name}}}}}"""

def fetch():
    token = os.getenv("GITHUB_TOKEN")
    if "--sample" in sys.argv:
        return dict(bio="", latest=("ecommerce_project","2026-12-26T09:00:00Z"), total=363, streak=6, current=6, name="Josiah Smejkal", avatar=None, location="Tamil Nadu, India", site="",
            weeks=[{"contributionDays":[{"contributionCount":(w*7+i*5)%11//8*(w%5),"weekday":i,"date":str(datetime.date(2025,12,21)+datetime.timedelta(w*7+i))} for i in range(7)]} for w in range(53)],
            repos=[dict(name=n,description=t,url=f"https://github.com/{USER}/{n}",stargazerCount=k,primaryLanguage={"name":l}) for n,t,k,l in
              [("Cardgame.com","",1,"HTML"),("Gemas","Free games",0,"JavaScript"),("ecommerce_project","tryloop project ecommerce website",1,"TypeScript"),("sample-repo","Sample fourth project",0,"Python")]], stats=[40,1,0,7,26], langs=[("TypeScript",57),("HTML",24),("CSS",11),("JavaScript",8)])
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query":QUERY,"variables":{"u":USER}}).encode(), {"Authorization":f"bearer {token}"})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    c, r = u["contributionsCollection"], u["repositories"]
    best = run = 0
    for w in c["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            run = run + 1 if d["contributionCount"] else 0
            best = max(best, run)
    count = {}
    for n in r["nodes"]:
        if n["primaryLanguage"]:
            k = n["primaryLanguage"]["name"]; count[k] = count.get(k,0) + 1
    top = sorted(count.items(), key=lambda x:-x[1])[:4]
    s = sum(v for _,v in top) or 1
    langs = [(k, round(v*100/s)) for k,v in top]
    if langs: langs[0] = (langs[0][0], 100 - sum(v for _,v in langs[1:]))
    days = [x for w in c["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    if days and not days[-1]["contributionCount"]: days = days[:-1]
    current = 0
    for x in reversed(days):
        if not x["contributionCount"]: break
        current += 1
    latest = next((n for n in u["recent"]["nodes"] if n["name"].lower() != USER.lower()), None)
    return dict(bio=" ".join((u["bio"] or "").split()), latest=(latest["name"], latest["pushedAt"]) if latest else None, current=current, name=u["name"] or USER, avatar=u["avatarUrl"], location=u["location"] or "",
        site=u["websiteUrl"] or "", weeks=c["contributionCalendar"]["weeks"],
        repos=u["pinnedItems"]["nodes"] or u["top"]["nodes"], total=c["contributionCalendar"]["totalContributions"], streak=best, langs=langs,
        stats=[c["totalCommitContributions"], c["totalPullRequestContributions"], c["totalIssueContributions"],
               sum(n["stargazerCount"] for n in r["nodes"]), r["totalCount"]])

def text(x,y,s,fill="#e6edf3",size=13,extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(str(s))}</text>'

def sq(x,y,fill,delay,size=11):
    return f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{fill}"/>'

def card(name,w,h,title,sub,body):
    css = ("text{font-family:ui-monospace,Menlo,Consolas,monospace}"
           ".p,.f{opacity:0;animation:in 9s infinite both}@keyframes in{0%{opacity:0}8%,92%{opacity:1}100%{opacity:.15}}"
           "@media(prefers-reduced-motion:reduce){.p,.f{opacity:1;animation:none}}")
    head = "".join(f'<rect x="{20+i%3*7}" y="{19+i//3*7}" width="6" height="6" fill="{G[(i*2)%4]}"/>' for i in range(6)) if title else ""
    open(name,"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>'
        f'<rect width="{w}" height="{h}" rx="10" fill="#0b130d" stroke="#1d2b21"/>{head}'
        f'{text(52,31,title,size=15,extra="font-weight=\"bold\"")}{text(62+len(title)*9,31,sub,"#8b9e90",12)}{body}</svg>')

d = fetch()
rows = [("e4c13bf", textwrap.shorten(d["bio"] or BIO, 68, placeholder="…")), ("5f3a826", "Writing " + ", ".join(k for k,_ in d["langs"][:3])),
        ("1124ab3", f'{d["total"]} contributions in the last year'), ("5765ef5", f'Longest streak: {d["streak"]} days')]
if d["latest"]:
    repo, when = d["latest"]
    day = datetime.datetime.fromisoformat(when.replace("Z","+00:00")).astimezone(datetime.timezone(datetime.timedelta(hours=5,minutes=30)))
    rows.insert(1, ("9b7d2e4", f"Latest push: {repo[:36]} on {day:%d %b %Y, %I:%M %p} IST"))
b = '<rect x="20" y="50" width="840" height="215" rx="6" fill="none" stroke="#1d2b21"/>' + text(36,76,"$ git log --graph --oneline --decorate","#8b9e90")
b += '<rect x="44" y="108" width="2" height="140" fill="#26a641"/>'
for i,(h,msg) in enumerate(rows):
    y = 108 + i*35
    g = sq(39,y-10,G[0 if i==0 else 1],i*.4) + text(66,y,h,"#26a641")
    x = 132
    if i == 0:
        g += text(x,y,"(HEAD -> main)",G[0],extra='font-weight="bold"'); x += 122
    b += f'<g class="f" style="animation-delay:{i*.4}s">{g}{text(x,y,msg)}</g>'
card("about.svg",880,285,"About","git log --graph",b)

b = ""
top = math.log1p(max(d["stats"]) or 1)
for i,(label,v) in enumerate(zip(["Commits","PRs","Issues","Stars","Repos"], d["stats"])):
    x = 30 + i*80
    n = max(1, round(9*math.log1p(v)/top)) if v else 0
    for r in range(n):
        for c in range(3):
            b += sq(x+c*13, 208-r*13, G[min(3,(n-1-r)*4//max(n,1))], .3+r*.08)
    b += text(x+18, 200-n*13+13 if n else 215, v, size=14, extra='text-anchor="middle" font-weight="bold"')
    b += text(x+18,240,label,"#8b9e90",11,'text-anchor="middle"')
card("stats.svg",430,270,"Stats","last 12 months",b + text(215,260,"log scale","#8b9e90",9,'text-anchor="middle"'))

b, cells = "", []
for i,(k,v) in enumerate(d["langs"]):
    cells += [G[i]]*v
    y = 75 + i*27
    b += sq(215,y-10,G[i],i*.2) + text(235,y,k) + text(405,y,f"{v}%",extra='text-anchor="end"')
for i,col in enumerate(cells[:100]):
    b += sq(22+i%10*17, 55+i//10*17, col, i*.012, 14)
card("languages.svg",430,270,"Languages","by repository",b + text(22,250,"1 square = 1%","#8b9e90",10))

def typing(x,y):
    out, n = "", len(TYPING)
    for i,line in enumerate(TYPING):
        a, m, e = i/n, (i+.5)/n, (i+1)/n
        times = f"0;{a:.3f};{m:.3f};{e-.001:.3f};{e:.3f};1"
        w = len(line)*9.2
        out += (f'<clipPath id="t{i}"><rect x="{x}" y="{y-16}" height="22" width="0"><animate attributeName="width" dur="{n*3}s" repeatCount="indefinite" '
                f'keyTimes="{times}" values="0;0;{w};{w};0;0"/></rect></clipPath>'
                f'<g clip-path="url(#t{i})">{text(x,y,line+"_",size=15)}</g>')
    return out

# header: pixel avatar and dot-matrix name
FONT = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "2bed 6bae 3923 6b6e 79a7 79a4 396b 5bed 7497 126a 5bad 4927 5f6d 6b6d 2b6a 6ba4 2b73 6bad 388e 7492 5b6f 5b6a 5bfd 5aad 5a92 72a7".split()))
# photo: 64x64 green pixel art, drawn row by row with a scan line, on a loop
N, P = 64, 3
src = os.getenv("AVATAR_FILE") or d["avatar"]
if src:
    import io
    from PIL import Image, ImageOps
    raw = urllib.request.urlopen(src, timeout=30).read() if src.startswith("http") else open(src, "rb").read()
    im = Image.open(io.BytesIO(raw)).convert("L")
    px = ImageOps.autocontrast(im, cutoff=1).resize((N,N), Image.LANCZOS).load()
else:
    px = None
TONES = ["#07100a","#0e2b17","#0e4429","#006d32","#178a39","#26a641","#39d353","#aff5b4"]
import random
rnd = random.Random(3)
T, tiles = 4, {}
for y in range(N):
    v = [(px[x,y] if px else max(0,255-int(math.hypot(x-32,y-32)*7)))*8//256 for x in range(N)]
    for x in range(N):
        tiles.setdefault((x//T, y//T), "")
        tiles[(x//T, y//T)] += f'<rect x="{20+x*P}" y="{20+y*P}" width="{P}" height="{P}" fill="{TONES[v[x]]}"/>'
b = ""
for cells in tiles.values():  # blocks arrive in random order, hold, then scatter again
    on = .02 + rnd.random()*.25
    off = .9 + rnd.random()*.07
    b += (f'<g>{cells}<animate attributeName="opacity" dur="10s" repeatCount="indefinite" '
          f'values="0;0;1;1;0;0" keyTimes="0;{on:.3f};{on+.02:.3f};{off:.3f};{off+.02:.3f};1"/></g>')
b += "".join(f'<path d="M{20+i*P} 20v{N*P}M20 {20+i*P}h{N*P}" stroke="#0b130d" stroke-width=".5"/>' for i in range(N+1))
# soft diagonal light sweep once the picture is complete
b += (f'<clipPath id="pic"><rect x="20" y="20" width="{N*P}" height="{N*P}"/></clipPath><g clip-path="url(#pic)">'
      '<polygon points="-40,20 0,20 -60,212 -100,212" fill="#aff5b4" opacity=".25">'
      '<animateTransform attributeName="transform" type="translate" dur="10s" repeatCount="indefinite" values="0 0;0 0;330 0;330 0" keyTimes="0;.4;.6;1"/></polygon></g>')
# border light running around the photo
b += (f'<rect x="15" y="15" width="{N*P+10}" height="{N*P+10}" rx="6" fill="none" stroke="#39d353" stroke-width="2" stroke-dasharray="120 688">'
      '<animate attributeName="stroke-dashoffset" dur="4s" repeatCount="indefinite" from="808" to="0"/></rect>')

# name drawn as a contribution graph (5x7 letters, one hex byte per column)
BIG = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543".split()))
name = d["name"].upper()[:18]
cols = max(1, len(name)*6-1)
step = min(8, 610//cols)
lit = set()
for i,ch in enumerate(name):
    for c,byte in enumerate(bytes.fromhex(BIG.get(ch,"00"*5))):
        lit |= {(i*6+c, r) for r in range(7) if byte >> r & 1}
# decode effect: noise that settles into the name, left to right, then repeats
import random
rnd = random.Random(7)
SHADES = ["#152019"] + G[::-1]
for c in range(cols):
    for r in range(7):
        x, y = 240+c*step, 58+r*step
        final = G[(c*3+r*5)%7//5] if (c,r) in lit else SHADES[0]
        done = .08 + c/cols*.5
        times, values = [0], [rnd.choice(SHADES)]
        t = .025
        while t < done:
            times.append(t); values.append(rnd.choice(SHADES)); t += .025
        times.append(done); values.append(final)
        b += (f'<rect x="{x}" y="{y}" width="{step-1}" height="{step-1}" rx="2" fill="{final}">'
              f'<animate attributeName="fill" dur="8s" repeatCount="indefinite" calcMode="discrete" '
              f'values="{";".join(values)}" keyTimes="{";".join(f"{k:.3f}" for k in times)}"/></rect>')
b += text(720,128,"Less","#8b9e90",10) + "".join(f'<rect x="{750+i*11}" y="120" width="9" height="9" fill="{col}"/>' for i,col in enumerate(["#152019"]+G[::-1])) + text(810,128,"More","#8b9e90",10)
b += text(240,45,f"~/{USER} $ whoami","#8b9e90") + typing(240,145) + text(240,175,d["location"],"#8b9e90") + text(240,200,"@"+USER,G[1])
card("header.svg",880,232,"","",b)

# tech stack: two rows scrolling in opposite directions
DOTS = {"Python":"#4b8bbe","TypeScript":"#3178c6","PyTorch":"#ee4c2c","Flutter":"#54c5f8","HTML":"#e34c26","CSS":"#8a5cf6","Linux":"#e3b341","Git":"#f05033"}
# official logos from the Devicon library, embedded so GitHub can show them
ICONS = {"Python":"python","TypeScript":"typescript","PyTorch":"pytorch","Flutter":"flutter","HTML":"html5","CSS":"css3","Linux":"linux","Git":"git",
         "JavaScript":"javascript","React":"react","Node.js":"nodejs","Docker":"docker","Firebase":"firebase","Dart":"dart"}
logos = {}
for t in TECH:
    if t in ICONS:
        try:
            url = f"https://raw.githubusercontent.com/devicons/devicon/v2.16.0/icons/{ICONS[t]}/{ICONS[t]}-original.svg"
            logos[t] = "data:image/svg+xml;base64," + base64.b64encode(urllib.request.urlopen(url,timeout=30).read()).decode()
        except Exception as err:
            print("no logo for", t, err)
def mark(t, x, y):
    if t in logos:
        return f'<circle cx="{x}" cy="{y}" r="17" fill="#e6edf3"/><use href="#logo-{ICONS[t]}" x="{x-12}" y="{y-12}"/>'
    return f'<circle cx="{x}" cy="{y}" r="6" fill="{DOTS.get(t,G[0])}"/>'

def row(items, y, left, rid):
    W = 190
    items = items * (1 + 880 // (len(items)*W or 1))
    loop = len(items)*W
    chips = "".join(f'<rect x="{i*W}" y="{y}" width="176" height="44" rx="22" fill="#111d15" stroke="{G[1]}"/>{mark(t,i*W+26,y+22)}{text(i*W+52,y+27,t,size=15)}' for i,t in enumerate(items*2))
    a, z = (0,-loop) if left else (-loop,0)
    return f'<clipPath id="{rid}"><rect x="20" y="{y-2}" width="840" height="48"/></clipPath><g clip-path="url(#{rid})"><g>{chips}<animateTransform attributeName="transform" type="translate" from="{a} 0" to="{z} 0" dur="{loop//45}s" repeatCount="indefinite"/></g></g>'
half = (len(TECH)+1)//2
card("tech.svg",880,170,"Tech stack","tools I build with","<defs>"+"".join(f'<image id="logo-{ICONS[t]}" href="{u}" width="24" height="24"/>' for t,u in logos.items())+"</defs>"+row(TECH[:half],52,True,"r1")+row(TECH[half:] or TECH,108,False,"r2"))

# contributions
b, last, food = "", "", {}
for w,week in enumerate(d["weeks"][-53:]):
    month = datetime.date.fromisoformat(week["contributionDays"][0]["date"]).strftime("%b")
    if month != last and w < 51:
        if w: b += text(50+w*12,52,month,"#8b9e90",10)
        last = month
    for x in week["contributionDays"]:
        n, wd = x["contributionCount"], x["weekday"]
        b += sq(50+w*12, 60+wd*12, "#152019", w*.02, 10)
        if n: food[(w,wd)] = G[max(0,3-(n-1)//2)]
# hunt: always go to the nearest green square, one cell at a time
pos, route, eaten, left = (0,3), [(0,3)], {}, set(food)
while left:
    goal = min(left, key=lambda c:(abs(c[0]-pos[0])+abs(c[1]-pos[1]), c))
    while pos != goal:
        w, wd = pos
        pos = (w+(1 if goal[0]>w else -1), wd) if w != goal[0] else (w, wd+(1 if goal[1]>wd else -1))
        route.append(pos)
        if pos in left: eaten[pos] = len(route)-1; left.remove(pos)
    if pos in left: eaten[pos] = len(route)-1; left.remove(pos)
steps = max(1, len(route)-1)
dur = max(8, steps*.09)
for (w,wd),col in food.items():
    t = min(.94, eaten[(w,wd)]/steps*.95)
    b += (f'<rect x="{50+w*12}" y="{60+wd*12}" width="10" height="10" rx="2" fill="{col}">'
          f'<animate attributeName="opacity" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="discrete" values="1;0;1" keyTimes="0;{t:.4f};.98"/></rect>')
path = "M" + " L".join(f"{50+w*12},{60+wd*12}" for w,wd in route)
for i in reversed(range(12)):
    lag = i*dur*.95/steps
    on = max(.001, (i-3)/12*.7)
    b += (f'<rect width="10" height="10" rx="{5 if i==0 else 3}" fill="{"#ffd866" if i==0 else "#d29922"}" fill-opacity="{1-i*.05:.2f}" opacity="0">'
          f'<animate attributeName="opacity" dur="{dur:.2f}s" begin="{lag:.3f}s" repeatCount="indefinite" calcMode="discrete" values="0;1;0" keyTimes="0;{on:.3f};.98"/>'
          f'<animateMotion dur="{dur:.2f}s" begin="{lag:.3f}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;.95;1" path="{path}"/></rect>')
for i,(label,v) in enumerate([("Total contributions",d["total"]),("Current streak",f'{d["current"]} days'),("Longest streak",f'{d["streak"]} days')]):
    b += text(705,55+i*40,label,"#8b9e90",11) + text(705,74+i*40,v,size=18)
for wd,name_ in ((1,"Mon"),(3,"Wed"),(5,"Fri")):
    b += text(20,69+wd*12,name_,"#8b9e90",10)
b += text(560,162,"Less","#8b9e90",10) + "".join(f'<rect x="{590+i*13}" y="153" width="10" height="10" rx="2" fill="{c}"/>' for i,c in enumerate(["#152019"]+G[::-1])) + text(658,162,"More","#8b9e90",10)
flat = [x for wk in d["weeks"] for x in wk["contributionDays"]]
run, best = [], []
for x in flat:
    run = run + [x["date"]] if x["contributionCount"] else []
    if len(run) > len(best): best = run
if best:
    fmt = lambda t: datetime.date.fromisoformat(t).strftime("%b %d")
    b += text(20,162,f"Longest streak: {fmt(best[0])} to {fmt(best[-1])}","#8b9e90",10)
card("contributions.svg",880,175,"Contributions","last 12 months",b)

card("projects.svg",880,60,"Projects","click a card to open it","".join(sq(540+i*13,24,G[3-i//6],i*.05,10) for i in range(24)))

links = []
for i,r in enumerate(d["repos"][:4]):
    lines = textwrap.wrap(r["description"] or "No description yet", 52, max_lines=2, placeholder="…")
    lang = (r["primaryLanguage"] or {}).get("name","")
    dot = {"Python":"#3572A5","TypeScript":"#3178c6","JavaScript":"#f1e05a","HTML":"#e34c26","CSS":"#663399","Dart":"#00B4AB"}.get(lang,"#8b9e90")
    glow = ''.join(f'<rect x="1.5" y="1.5" width="427" height="137" rx="10" fill="none" stroke="{G[0]}" stroke-width="{sw}" opacity="{o}"/>' for sw,o in ((7,.08),(3,.2),(1,.8)))
    body = '<g>' + glow + '<animate attributeName="opacity" values="1;.35;1" dur="3s" repeatCount="indefinite"/></g>' + text(20,48,r["url"].replace("https://","")[:56],"#8b9e90",10) + "".join(text(20,64+j*18,l,size=12) for j,l in enumerate(lines))
    body += f'<circle cx="25" cy="116" r="5" fill="{dot}"/>' + text(36,120,lang,size=11) + text(380,120,f'★ {r["stargazerCount"]}',"#8b9e90",11)
    card(f"project{i}.svg",430,140,r["name"][:34],"",body)
    links.append(f'<a href="{r["url"]}"><img src="./project{i}.svg" width="49%" alt="{escape(r["name"])}"></a>')

buttons = [("GitHub",f"https://github.com/{USER}")] + [(k,v) for k,v in SOCIAL.items() if v]
btn = []
for label,url in buttons:
    open(f"link-{label}.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="140" height="110" viewBox="0 0 140 110" font-family="monospace" font-weight="bold"><rect x="4" y="4" width="132" height="102" rx="18" fill="#05070a" stroke="#3d444d" stroke-width="2"/><rect x="14" y="14" width="112" height="84" rx="12" fill="#2b3138"/><g><rect x="20" y="16" width="100" height="72" rx="10" fill="#454c55"/><text x="70" y="59" text-anchor="middle" font-size="17" fill="{G[0]}">{label}</text><animateTransform attributeName="transform" type="translate" values="0 0;0 6;0 0;0 0" keyTimes="0;.06;.12;1" dur="5s" begin="{len(btn)}s" repeatCount="indefinite"/></g></svg>')
    btn.append(f'<a href="{escape(url if "://" in url or url.startswith("mailto:") else "https://"+url)}"><img src="./link-{label}.svg" width="19%" alt="{label}"></a>')

b = text(20,32,"$ git push origin main",G[0]) + "".join(sq(20+i*14,48,G[max(0,3-i//15)],i*.03) for i in range(60)) + text(20,85,"Everything up-to-date",G[1])
open("footer.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="105"><style>text{{font-family:monospace}}.p{{opacity:0;animation:in 9s infinite both}}@keyframes in{{0%{{opacity:0}}8%,92%{{opacity:1}}100%{{opacity:.15}}}}</style><rect width="880" height="105" rx="10" fill="#0b130d"/>{b}</svg>')

img = lambda f: f'<img src="./{f}.svg" width="100%" alt="{f}">'
half = '<img src="./stats.svg" width="49%" alt="Stats"> <img src="./languages.svg" width="49%" alt="Languages">'
# Keep the GitPulse badge in the generated README. This file is rewritten
# on every scheduled run, so the badge must be part of the generator itself.
GITPULSE_BADGE = (
    f'[![GitPulse](https://gitpluse.vercel.app/api/badge/{USER})]'
    f'(https://gitpluse.vercel.app/u/{USER})'
)

sections = [
    '<img src="./header.svg" width="100%" alt="header">',
    img("about"),
    img("tech"),
    half,
    img("contributions"),
    img("projects"),
    " ".join(links),
    " ".join(btn),
    GITPULSE_BADGE,
    img("footer"),
]
open("README.md", "w", encoding="utf-8").write(
    "\\n\\n".join(f'<p align="center">{x}</p>' for x in sections)
)
