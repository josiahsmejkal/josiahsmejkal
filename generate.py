import json, math, os, sys, urllib.request
from html import escape

USER = os.getenv("GITHUB_REPOSITORY_OWNER", "josiahsmejkal")
BIO = "Computer Science Engineering student | Python developer"
# paste your full profile links; empty ones are hidden
SOCIAL = {
    "LinkedIn": "",
    "Instagram": "",
    "X": "",
    "YouTube": "",
    "Email": "",   # mailto:you@example.com
}
G = ["#39d353", "#26a641", "#006d32", "#0e4429"]

QUERY = """query($u:String!){user(login:$u){
name avatarUrl location websiteUrl
pinnedItems(first:3,types:REPOSITORY){nodes{... on Repository{name description url stargazerCount primaryLanguage{name}}}}
top:repositories(first:3,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:STARGAZERS,direction:DESC}){nodes{name description url stargazerCount primaryLanguage{name}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
nodes{stargazerCount primaryLanguage{name}}}}}"""

def fetch():
    token = os.getenv("GITHUB_TOKEN")
    if "--sample" in sys.argv:
        return dict(total=363, streak=6, current=6, name="Josiah Smejkal", avatar=None, location="Tamil Nadu, India", site="",
            weeks=[{"contributionDays":[{"contributionCount":(w*7+i*5)%11//8*(w%5),"weekday":i} for i in range(7)]} for w in range(53)],
            repos=[dict(name=n,description=t,url=f"https://github.com/{USER}/{n}",stargazerCount=k,primaryLanguage={"name":l}) for n,t,k,l in
              [("Cardgame.com","",1,"HTML"),("Gemas","Free games",0,"JavaScript"),("ecommerce_project","tryloop project ecommerce website",1,"TypeScript")]], stats=[40,1,0,7,26], langs=[("TypeScript",57),("HTML",24),("CSS",11),("JavaScript",8)])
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
    return dict(current=current, name=u["name"] or USER, avatar=u["avatarUrl"], location=u["location"] or "",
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
           ".p,.f{opacity:0;animation:in .5s forwards}@keyframes in{to{opacity:1}}"
           "@media(prefers-reduced-motion:reduce){.p,.f{opacity:1;animation:none}}")
    head = "".join(f'<rect x="{20+i%3*7}" y="{19+i//3*7}" width="6" height="6" fill="{G[(i*2)%4]}"/>' for i in range(6)) if title else ""
    open(name,"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>'
        f'<rect width="{w}" height="{h}" rx="10" fill="#0b130d" stroke="#1d2b21"/>{head}'
        f'{text(52,31,title,size=15,extra="font-weight=\"bold\"")}{text(62+len(title)*9,31,sub,"#8b9e90",12)}{body}</svg>')

d = fetch()
rows = [("e4c13bf", BIO), ("5f3a826", "Writing " + ", ".join(k for k,_ in d["langs"][:3])),
        ("1124ab3", f'{d["total"]} contributions in the last year'), ("5765ef5", f'Longest streak: {d["streak"]} days')]
b = '<rect x="20" y="50" width="840" height="180" rx="6" fill="none" stroke="#1d2b21"/>' + text(36,76,"$ git log --graph --oneline --decorate","#8b9e90")
b += '<rect x="44" y="108" width="2" height="105" fill="#26a641"/>'
for i,(h,msg) in enumerate(rows):
    y = 108 + i*35
    g = sq(39,y-10,G[0 if i==0 else 1],i*.4) + text(66,y,h,"#26a641")
    x = 132
    if i == 0:
        g += text(x,y,"(HEAD -> main)",G[0],extra='font-weight="bold"'); x += 122
    b += f'<g class="f" style="animation-delay:{i*.4}s">{g}{text(x,y,msg)}</g>'
card("about.svg",880,250,"About","git log --graph",b)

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

# header: pixel avatar and dot-matrix name
FONT = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "2bed 6bae 3923 6b6e 79a7 79a4 396b 5bed 7497 126a 5bad 4927 5f6d 6b6d 2b6a 6ba4 2b73 6bad 388e 7492 5b6f 5b6a 5bfd 5aad 5a92 72a7".split()))
b = ""
if d["avatar"]:
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(urllib.request.urlopen(d["avatar"],timeout=30).read())).convert("L").resize((24,24))
    px = im.load()
else:
    px = None
for y in range(24):
    for x in range(24):
        v = px[x,y] if px else 255-int(math.hypot(x-12,y-12)*18)
        b += sq(20+x*8, 20+y*8, (G[::-1]+[G[0]])[max(0,min(3,v//64))], (x+y)*.02, 7)
name = d["name"].upper()[:22]
step = min(8, 600//(len(name)*4 or 1))
for i,ch in enumerate(name):
    bits = int(FONT.get(ch,"0"),16)
    for k in range(15):
        if bits >> (14-k) & 1:
            b += sq(240+(i*4+k%3)*step, 60+(k//3)*step, G[0], .5+i*.08, step-1)
b += text(240,45,f"~/{USER} $ whoami","#8b9e90") + text(240,145,BIO,size=15) + text(240,175,d["location"],"#8b9e90") + text(240,200,"@"+USER,G[1])
card("header.svg",880,232,"","",b)

# contributions
b = ""
for w,week in enumerate(d["weeks"][-53:]):
    for x in week["contributionDays"]:
        n = x["contributionCount"]
        b += sq(24+w*12, 60+x["weekday"]*12, "#152019" if not n else G[max(0,3-(n-1)//2)], w*.02, 10)
for i,(label,v) in enumerate([("Total contributions",d["total"]),("Current streak",f'{d["current"]} days'),("Longest streak",f'{d["streak"]} days')]):
    b += text(690,55+i*40,label,"#8b9e90",11) + text(690,74+i*40,v,size=18)
card("contributions.svg",880,170,"Contributions","last 12 months",b)

links = []
for i,r in enumerate(d["repos"][:3]):
    desc = (r["description"] or "")[:48]
    lang = (r["primaryLanguage"] or {}).get("name","")
    card(f"project{i}.svg",430,120,r["name"][:28],"",text(20,66,desc,size=12)+text(20,100,lang,G[0],11)+text(390,100,f'★ {r["stargazerCount"]}',"#8b9e90",11))
    links.append(f'<a href="{r["url"]}"><img src="./project{i}.svg" width="49%" alt="{escape(r["name"])}"></a>')

buttons = [("GitHub",f"https://github.com/{USER}")] + ([("Website",d["site"])] if d["site"] else []) + [(k,v) for k,v in SOCIAL.items() if v]
btn = []
for label,url in buttons:
    card(f"link-{label}.svg",300,60,label,"",text(265,36,"↗",G[0],20))
    btn.append(f'<a href="{escape(url if "://" in url or url.startswith("mailto:") else "https://"+url)}"><img src="./link-{label}.svg" width="32%" alt="{label}"></a>')

b = text(20,32,"$ git push origin main",G[0]) + "".join(sq(20+i*14,48,G[max(0,3-i//15)],i*.03) for i in range(60)) + text(20,85,"Everything up-to-date",G[1])
open("footer.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="105"><style>text{{font-family:monospace}}.p{{opacity:0;animation:in .5s forwards}}@keyframes in{{to{{opacity:1}}}}</style><rect width="880" height="105" rx="10" fill="#0b130d"/>{b}</svg>')

img = lambda f: f'<img src="./{f}.svg" width="100%" alt="{f}">'
half = '<img src="./stats.svg" width="49%" alt="Stats"> <img src="./languages.svg" width="49%" alt="Languages">'
open("README.md","w").write("\n\n".join(f'<p align="center">{x}</p>' for x in [img("header"),img("about"),half,img("contributions")," ".join(links)," ".join(btn),img("footer")]))
