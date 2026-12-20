"""Draw the last 52 GitHub calendar weeks as a pixel skyline."""
import json, os, random, urllib.request
from pathlib import Path

def fetch():
    query = """query($login:String!){user(login:$login){
    contributionsCollection{contributionCalendar{weeks{
    contributionDays{date contributionCount}}}}}}"""
    data = json.dumps(dict(query=query, variables=dict(login=os.environ['GITHUB_REPOSITORY_OWNER']))).encode()
    request = urllib.request.Request('https://api.github.com/graphql', data, {
        'Authorization':'Bearer '+os.environ['GH_TOKEN'], 'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=30) as response:
        result=json.load(response)
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    weeks=result['data']['user']['contributionsCollection']['contributionCalendar']['weeks'][-52:]
    assert len(weeks)==52
    days=[w['contributionDays'] for w in weeks]
    return [sum(d['contributionCount'] for d in week) for week in days], days[0][0]['date']+' / '+days[-1][-1]['date']

def promenade():
    parts=['''<style>
    @keyframes stroll{0%,12%,92%,100%{transform:translateX(178px)}46%,58%{transform:translateX(858px)}}
    @keyframes face{0%,51.99%,96%,100%{transform:scaleX(1)}52%,95.99%{transform:scaleX(-1)}}
    @keyframes sitting{0%,11.99%,46%,57.99%,92%,100%{opacity:1}12%,45.99%,58%,91.99%{opacity:0}}
    @keyframes walking{0%,11.99%,46%,57.99%,92%,100%{opacity:0}12%,45.99%,58%,91.99%{opacity:1}}
    @keyframes blink{0%,93%,98%,100%{opacity:1}94%,97%{opacity:0}}
    @keyframes flick{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(18deg)}}
    @keyframes paw{0%,100%{transform:translate(-1px,0)}25%{transform:translate(0,-1px)}50%{transform:translate(1px,0)}75%{transform:translate(0,0)}}
    .cat{transform:translateX(178px);animation:stroll 32s linear infinite}
    .face{animation:face 32s linear infinite}
    .sit{animation:sitting 32s linear infinite}
    .walk{opacity:0;animation:walking 32s linear infinite}
    .eyes{animation:blink 4.7s linear infinite}
    .tailtip{animation:flick 2.3s ease-in-out infinite}
    .paw{animation:paw .56s steps(2) infinite}
    @media (prefers-reduced-motion:reduce){.cat,.face,.sit,.walk,.eyes,.tailtip,.paw{animation:none}}
    </style>
    <rect y="240" width="1040" height="34" fill="#111532"/>
    <path fill="#625390" d="M0 260h1040v2H0Z"/>
    <path fill="#080c22" d="M0 262h1040v12H0Z"/>
    <g class="cat"><g transform="translate(0 260) scale(3)" shape-rendering="crispEdges">
    <path fill="#070820" d="M-10 0h20v1h-20Z"/>
    <g class="face">''']
    def pixel(x,y,w,h,c='08091e'):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{c}"/>')
    for sit in (True, False):
        parts.append('<g class="sit">' if sit else '<g class="walk">')
        x,y=(0,-14) if sit else (4,-12)
        a,b=(-4,-2) if sit else (-6,-5)
        parts.append(f'<g transform="translate({a} {b})"><g class="tailtip">')
        for dx,dy in [(0,-1),(-2,-1),(-4,-2),(-5,-4),(-5,-6),(-4,-7)]:
            pixel(dx,dy,2,2)
        pixel(-4,-7,2,1,'a49afa')
        parts.append('</g></g>')
        if sit:
            pixel(-4,-7,8,7)
            pixel(-5,-4,2,4)
        else:
            pixel(-7,-7,13,5)
            pixel(-6,-7,8,1,'524887')
            for k,p in enumerate([-6,-3,2,5]):
                parts.append(f'<g class="paw" style="animation-delay:-{[0,.28,.28,0][k]}s">')
                pixel(p,-3,2,3)
                pixel(p,-1,2,1,'bdb6ff')
                parts.append('</g>')
        parts.append(f'<g transform="translate({x} {y})">')
        pixel(-5,2,10,5)
        pixel(-4,7,8,1)
        pixel(-4,2,8,1,'605597')
        for i in [-5,2]:
            pixel(i,1,3,2)
            pixel(i if i<0 else i+1,0,2,2,'8778d2')
            pixel(i+1,2,1,1,'fc8ebc')
        parts.append('<g class="eyes">')
        for i in [-3,2]:
            pixel(i,4,2,2,'7affed')
            pixel(i,4,1,1,'ffffff')
        parts.append('</g>')
        pixel(0,6,1,1,'ff98cc')
        pixel(-3,8,6,1,'ee689e')
        pixel(1,9,1,1,'ffdf85')
        parts.append('</g></g>')
    return ''.join(parts)+'</g></g></g>'

def render(values=None, dates=''):
    import math
    demo=values is None
    rng=random.Random(2307)
    if demo:
        values=[round((1.1+math.sin(i*.32))*rng.randrange(2,34)) for i in range(52)]
    if len(values)!=52 or any(n<0 for n in values):
        raise ValueError("Expected 52 weekly totals")
    status='DEMO' if demo else f'{sum(values):,} CONTRIBUTIONS'
    out=['''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="274" viewBox="0 0 1040 274">
    <defs><linearGradient id="sky" x2="0%" y2="100%"><stop stop-color="#0b1030"/><stop offset=".52" stop-color="#342577"/><stop offset=".91" stop-color="#dc75be"/></linearGradient>
    <linearGradient id="water" x2="0%" y2="100%"><stop stop-color="#312461"/><stop offset="1" stop-color="#0c1030"/></linearGradient></defs>
    <style>
    @keyframes glow{0%,100%{opacity:.3}50%{opacity:1}}
    @keyframes wave{0%,100%{transform:translateX(-3px);opacity:.35}50%{transform:translateX(3px);opacity:.85}}
    @keyframes comet{0%{transform:translate(0,0);opacity:0}5%{opacity:1}22%,100%{transform:translate(-214px,60px);opacity:0}}
    .star{animation:glow 4s ease-in-out infinite}
    .light{animation:glow 6s ease-in-out infinite}
    .river{animation:wave 4s ease-in-out infinite}
    .tail{opacity:0;animation:comet 11s linear infinite}
    @media (prefers-reduced-motion:reduce){.star,.river,.light,.tail{animation:none}}
    </style><rect width="1040" height="240" fill="url(#sky)"/>''']
    def rect(x,y,w,h,c):
        out.append(f'<path fill="#{c}" d="M{x} {y}h{w}v{h}h-{w}Z"/>')
    def group(cls,delay):
        out.append(f'<g class="{cls}" style="animation-delay:-{delay}s">')
    out.append(f'<title>Night Shift {dates}</title><g font-family="monospace" font-size="21" font-weight="bold"><text x="26" y="35" fill="#91fbff">NIGHT SHIFT</text><text x="1014" y="35" text-anchor="end" fill="#fff2ff">{status} · 52 WEEKS</text></g>')
    for i in range(92):
        x,y=rng.randrange(1020),rng.randrange(48,172)
        group('star',i%17*.23)
        rect(x,y,2,2,'dbd6ff')
        if i%10==0:
            rect(x-3,y,8,2,'e3deff')
            rect(x,y-3,2,8,'e3deff')
        out.append('</g>')
    for start,delay in [(815,0),(492,5)]:
        group('tail',delay)
        for k in range(15):
            rect(start+k*4,53-k,4,3 if k<4 else 1,['ffffff','9bfaff','a7a2ff','8178ce','6558ab'][k//3])
        out.append('</g>')
    for i in range(12):
        s=round(math.sqrt(36-(i-5.5)**2)*2)
        rect(205-s,53+i*2,2*s,2,'ffeada')
        rect(209-s,53+i*2,2*s,2,'211c57')
    out.append('<rect y="204" width="1040" height="36" fill="url(#water)"/>')
    for i,n in enumerate(values):
        x=27+i*19
        h=round(141*math.sqrt(n/max(1,max(values))))
        y=201-h
        color=['72e7ff','a09cff','ef98df','87f5ed'][i%4]
        out.append(f'<g><title>Week {i+1}: {n}</title>')
        rect(x,y,17,h+3,'101333')
        rect(x,y,17,3,color if n else '48416f')
        for j in range(y+7,199,7):
            for k in (3,10):
                rect(x+k,j,4,3,color if rng.random()<.32 else '302956')
        if h>13:
            group('light',round(i*.24,2))
            for j in range(y+7,199,21):
                rect(x+3,j,4,3,'fff3da')
            out.append('</g>')
        if n:
            group('river',round(i*.28,2))
            for k in range(1,2+h//30):
                rect(x+rng.randrange(7),204+5*k,13-2*k,2,color)
            out.append('</g>')
        out.append('</g>')
    out.append(promenade())
    return ''.join(out)+'</svg>'

if __name__=='__main__':
    import sys
    svg=render() if '--demo' in sys.argv else render(*fetch())
    Path('assets/night.svg').write_text(svg,encoding='utf8')
