"""Draws my GitHub contributions as a living village: houses grow with busy months,
lanterns mark the streak, and the weather turns when I stop.
Run daily by .github/workflows/village.yml. Standard library only."""
import datetime, json, os, random, sys, urllib.request

LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
FONT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', '''
010/101/111/101/101 110/101/110/101/110 011/100/100/100/011 110/101/101/101/110 111/100/110/100/111
111/100/110/100/100 011/100/101/101/011 101/101/111/101/101 111/010/010/010/111 001/001/001/101/010
101/110/100/110/101 100/100/100/100/111 10001/11011/10101/10001/10001 1001/1101/1011/1001/1001 010/101/101/101/010
110/101/110/100/100 010/101/101/110/011 110/101/110/101/101 011/100/010/001/110 111/010/010/010/010
101/101/101/101/111 101/101/101/101/010 10001/10001/10101/11011/10001 101/101/010/101/101 101/101/010/010/010
111/001/010/100/111 111/101/101/101/111 010/110/010/010/111 110/001/010/100/111 110/001/010/001/110
101/101/111/001/001 111/100/110/001/110 011/100/111/101/111 111/001/010/010/010 111/101/111/101/111
111/101/111/001/110'''.split()))
out = []


def rect(x, y, w, h, c, extra=''):
    out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}" {extra}/>')


def width(s):
    return sum(len(FONT[c].split('/')[0]) + 1 if c in FONT else 3 for c in s.upper()) - 1


def text(x, y, s, c, k=1):
    d = ''
    for ch in s.upper():
        rows = FONT[ch].split('/') if ch in FONT else ['00']
        for j, row in enumerate(rows):
            for i, v in enumerate(row):
                if v == '1':
                    d += f'M{x + i * k:g} {y + j * k:g}h{k}v{k}h-{k}z'
        x += (len(rows[0]) + 1) * k
    out.append(f'<path d="{d}" fill="{c}"/>')


def fetch(user):
    q = '''query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
    totalContributions weeks{contributionDays{date contributionLevel}}}}}}'''
    req = urllib.request.Request('https://api.github.com/graphql',
                                 json.dumps({'query': q, 'variables': {'u': user}}).encode(),
                                 {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN']})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get('errors') or not data['data']['user']:
        sys.exit(f'GitHub API problem: {data}')
    cal = data['data']['user']['contributionsCollection']['contributionCalendar']
    return {'total': cal['totalContributions'],
            'weeks': [[{'date': d['date'], 'level': LEVELS.index(d['contributionLevel'])}
                       for d in w['contributionDays']] for w in cal['weeks']]}


W,H=260,96;D=datetime.date
CSS='''@keyframes tw{0%,100%{opacity:1}50%{opacity:.3}}@keyframes walk{0%{transform:translateX(0)}50%{transform:translateX(34px)}100%{transform:translateX(0)}}@keyframes smoke{0%{transform:translateY(0);opacity:0}25%{opacity:.7}100%{transform:translate(3px,-10px);opacity:0}}@keyframes rain{0%{transform:translate(0,-20px)}100%{transform:translate(-8px,70px)}}@keyframes boom{0%,55%{transform:scale(0);opacity:1}75%{transform:scale(1);opacity:1}100%{transform:scale(1.2);opacity:0}}@keyframes cl{0%{transform:translateX(-12px)}50%{transform:translateX(12px)}100%{transform:translateX(-12px)}}@keyframes flag{0%,49%{transform:scaleX(1)}50%,100%{transform:scaleX(.7)}}
.tw{animation:tw 3s steps(4) infinite}.walk{animation:walk 14s steps(68) infinite}.smoke{animation:smoke 4s steps(10) infinite;opacity:0}.rain{animation:rain 1s linear infinite}.boom{animation:boom 3.4s steps(9) infinite;transform-box:fill-box;transform-origin:center}.cl{animation:cl 40s linear infinite}.flag{animation:flag 1s infinite;transform-box:fill-box}@media (prefers-reduced-motion:reduce){*{animation:none!important}}'''
def stats(cal):
    d=[x for w in cal['weeks'] for x in w];t=D.fromisoformat(d[-1]['date'])
    idle=next((i for i,x in enumerate(reversed(d)) if x['level']),365)
    s=0
    for x in reversed(d[:-1] if not d[-1]['level'] else d):
        if not x['level']:break
        s+=1
    m={}
    for x in d: m.setdefault(x['date'][:7],[]).append(x['level'])
    return dict(idle=idle,streak=s,recent=sum(x['level']>0 for x in d[-30:]),months=list(m.items())[-12:])
def tier(s): return sum(s>=k for k in (1,5,10,18,28))
def house(x,G,t,lit,r,n,dim):
    g=['#ffcb5c','#ffe39a'] if not dim else ['#8a6a3a','#7a5c34']
    wall=['#c9b79a','#b59f86','#d1bfa6','#a99482'][n%4]
    def win(xs,ys):
        nonlocal lit
        for y in ys:
            for a in xs:
                on=lit>0;lit-=1
                rect(x+a,y,2,3,r.choice(g) if on else '#1b2036',f'class="tw" style="animation-duration:{r.randint(5,11)}s"' if on and r.random()<.35 else '')
    def roof(a,w,y,h):
        for j in range(h):
            i=round((h-1-j)*(w/2-1)/h);rect(x+a+i,y+j,w-2*i,1,'#b5452f' if j%2 else '#d05a3c')
    def smoke(a,y):
        rect(x+a,y,2,5,'#6b5a52')
        if not dim: rect(x+a,y-2,2,2,'#cfd2e0',f'class="smoke" style="animation-delay:-{r.random()*4:.1f}s"')
    if t==0:
        rect(x+2,G-1,16,1,'#4e6b3c');rect(x+4,G-4,1,3,'#58a04a');rect(x+3,G-5,3,2,'#6fbf5a');rect(x+13,G-6,1,6,'#6b4b38');rect(x+10,G-9,7,4,'#8a6248')
    elif t==1:
        for j in range(9): rect(x+9-j*.8//1,G-9+j,2+2*(j*.8//1),1,'#c98a4a' if j%3 else '#e0a86a')
        rect(x+8,G-5,4,5,'#3a2418');rect(x+9,G-4,2,3,g[0]);rect(x+9,G-11,1,2,'#6b4b38')
    elif t==2:
        smoke(13,G-19);rect(x+3,G-11,14,11,wall);roof(1,18,G-16,5);rect(x+8,G-6,4,6,'#5b3927');win([4,14],[G-8])
    elif t==3:
        smoke(14,G-27);rect(x+2,G-20,16,20,wall);roof(0,20,G-25,5);rect(x+8,G-6,4,6,'#5b3927');win([4,9,14],[G-17]);win([4,14],[G-9]);rect(x+2,G-12,16,1,'#00000033')
    elif t==4:
        smoke(14,G-37);rect(x+2,G-30,16,30,wall);roof(0,20,G-36,6);rect(x+8,G-6,4,6,'#5b3927');win([4,9,14],[G-27,G-21,G-15]);win([4,14],[G-9]);rect(x+3,G-11,14,1,'#5b3927')
    else:
        s1,s2='#8d90a8','#74778f'
        rect(x+3,G-38,14,38,s1);rect(x+15,G-38,2,38,s2);rect(x+1,G-42,18,5,s1)
        for q in (1,6,11,16): rect(x+q,G-45,3,3,s1)
        rect(x+9,G-55,1,10,'#c9a45c');rect(x+10,G-55,8,5,'#ece7da','class="flag"');rect(x+12,G-54,1,3,'#111','class="flag"');rect(x+14,G-54,1,3,'#111','class="flag"')
        rect(x+7,G-8,6,8,'#5b3927');rect(x+8,G-9,4,1,'#5b3927');win([5,9,13],[G-34,G-28,G-22,G-16])
def draw(cal):
    st=stats(cal);r=random.Random(9);G=78;idle=st['idle'];dim=idle>=10
    sky=['#1a1c28','#1f2130','#252838','#2b2e40','#323548','#383b50'] if dim else ['#0b1030','#10163c','#161d49','#202757','#2e3265','#453d70']
    for i,c in enumerate(sky): rect(0,i*12,W,12 if i<5 else 40,c)
    if not dim:
        for i in range(60): rect(r.randrange(W),r.randint(4,40),1,1,r.choice(['#fff','#cfd6ff','#ffe9b0']),f'class="tw" style="animation-delay:-{r.random()*3:.1f}s"' if i%2 else '')
        for y,a,b in [(0,2,4),(1,1,6),(2,0,8),(3,0,8),(4,0,8),(5,0,8),(6,1,6),(7,2,4)]: rect(150+a,8+y,b,1,'#f4ecd0')
    pk=[(0,48),(30,38),(62,50),(100,34),(140,47),(178,36),(216,48),(260,40)]
    for (a,ya),(b,yb) in zip(pk,pk[1:]):
        for x in range(a,b,2): y=round(ya+(yb-ya)*(x-a)/(b-a));rect(x,y,2,G-y,'#2b2e44' if dim else '#333a68')
    if idle>=4:
        for i in range(9 if dim else 4):
            x,y=r.randrange(-10,240),r.randint(22,36);out.append(f'<g class="cl" style="animation-delay:-{r.randrange(40)}s">')
            for a,b,w in [(0,3,24),(4,0,12),(13,1,8)]: rect(x+a,y+b,w,5,'#4d5068' if dim else '#6a70a0')
            out.append('</g>')
    if idle==0:
        for i,(x,y,c) in enumerate([(178,24,'#ff7aa2'),(214,32,'#ffd75e'),(60,32,'#7de0ff')]):
            out.append(f'<g class="boom" style="animation-delay:-{i*1.1}s">')
            for a,b in [(0,-7),(0,7),(-7,0),(7,0),(-5,-5),(5,5),(5,-5),(-5,5),(0,-4),(0,4),(4,0),(-4,0)]: rect(x+a,y+b,1,1,c)
            out.append('</g>')
    rect(0,G,W,W,'#2a2438');rect(0,G,W,1,'#4e6b3c' if not dim else '#3c4a38')
    for n,(m,lv) in enumerate(st['months']):
        x=8+n*21-1;house(x,G,tier(sum(lv)),sum(l>0 for l in lv),r,n,dim)
        a=D.fromisoformat(m+'-01').strftime('%b');text(x+(20-width(a))//2,G+6,a,'#ffd27a' if n==11 else '#b9b6d6')
    if st['streak']>1:
        k=min(st['streak'],30)
        for i in range(k):
            x=250-i*8;y=G-14+[0,1,2,2,1,0][i%6];rect(x-4,y-1,8,.5,'#6b4b38');rect(x,y,3,3,['#ff5c5c','#ffd75e','#6dff9c','#59c8ff'][i%4],f'class="tw" style="animation-delay:-{i%5*.6}s"')
    for i in range(min(round(st['recent']/2),12)):
        x=r.randrange(4,222);out.append(f'<g class="walk" style="animation-delay:-{r.randrange(14)}s">')
        rect(x,G-5,3,2,r.choice(['#edb98f','#c98a5e','#f2cfa8']));rect(x,G-6,3,1,r.choice(['#1a1410','#6b3a1e','#3a2a5a']));rect(x,G-3,3,2,r.choice(['#2f9e5b','#c94f5e','#3a6ea5','#e9b872','#8f4fd6']));rect(x,G-1,1,1,'#222');rect(x+2,G-1,1,1,'#222');out.append('</g>')
    if dim:
        for i in range(70): rect(r.randrange(0,W+8),r.randint(0,60),1,3,'#8fa0c8',f'opacity=".55" class="rain" style="animation-delay:-{r.random():.2f}s"')
    def sign(x,s,c):
        rect(x,7,width(s)+9,13,'#4b3428');rect(x+1,8,width(s)+7,11,'#2c1f21');text(x+5,11,s,c)
    sign(6,f"{cal['total']} contributions",'#ffd27a')
    s=f"{st['streak']} day streak" if st['streak']>1 else ('quiet lately' if idle>=4 else 'keep going')
    sign(W-15-width(s),s,'#6dff9c' if st['streak']>1 else '#b9b6d6')
    for y in (0,92): rect(0,y,W,4,'#6b4b38');rect(0,y,W,1,'#8a6248')
    z=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1040" height="384" role="img" aria-label="{cal['total']} contributions, drawn as a pixel-art village" shape-rendering="crispEdges"><style>{CSS}</style><clipPath id="k"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#k)">'+''.join(out)+'</g></svg>';out.clear();return z,st

if __name__ == '__main__':
    cal = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch(os.environ['PROFILE_USER'])
    if not cal['total']:
        # A private profile hides the numbers from the default token: keep the last picture.
        print('::warning::GitHub returned 0 contributions, keeping the current village. Is the PROFILE_TOKEN secret set?')
        sys.exit(0)
    svg, info = draw(cal)
    open('village.svg', 'w').write(svg)
    print(cal['total'], 'contributions,', info['streak'], 'day streak')
