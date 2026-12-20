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

def render(values=None, dates=''):
    import math
    demo=values is None
    rng=random.Random(2307)
    if demo:
        values=[round((1.1+math.sin(i*.32))*rng.randrange(2,34)) for i in range(52)]
    if len(values)!=52 or any(n<0 for n in values):
        raise ValueError("Expected 52 weekly totals")
    status='DEMO' if demo else f'{sum(values):,} CONTRIBUTIONS'
    out=['''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="240" viewBox="0 0 1040 240">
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
    return ''.join(out)+'</svg>'

if __name__=='__main__':
    import sys
    svg=render() if '--demo' in sys.argv else render(*fetch())
    Path('assets/night.svg').write_text(svg,encoding='utf8')
