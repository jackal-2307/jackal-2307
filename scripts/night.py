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
    rng=random.Random(2307)
    demo=values is None
    if demo:
        values=[rng.randrange(1,18) for _ in range(52)]
    status='CITY LIGHTS   /   ILLUSTRATION' if demo else f'{sum(values):,} CONTRIBUTIONS   /   {dates}'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="244" viewBox="0 0 1040 244">',
         '<defs><linearGradient id="s" x2="0%" y2="100%"><stop stop-color="#0c1029"/><stop offset=".8" stop-color="#493083"/><stop offset="1" stop-color="#fb86ae"/></linearGradient></defs>',
         '<rect width="1040" height="244" fill="url(#s)"/>']
    def rect(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{c}"/>')
    for i in range(145):
        rect(rng.randrange(1040),rng.randrange(56,204),2,2,rng.choice(['8473be','f2dfff','77dafe']))
    out.append(f'<g font-family="monospace" font-weight="bold" font-size="19"><text x="26" y="35" fill="#77f5ee">NIGHT SHIFT</text><text x="1014" text-anchor="end" y="35" fill="#eee6ff">{status}</text></g>')
    for i,n in enumerate(values):
        x=27+i*19
        h=round(160*(n/max(1,max(values)))**.5)
        y=222-h
        out.append(f'<g><title>Week {i+1}: {n}</title>')
        rect(x,y,17,h+4,'10132e')
        color=['73e9ff','c195ff','ff98c6','78f7dd'][i%4]
        rect(x,y,17,3,color if n else '56577a')
        for j in range(y+7,220,7):
            for k in (3,10):
                rect(x+k,j,4,3,color if rng.random()<.46 else '32305a')
        out.append('</g>')
    rect(0,225,1040,19,'0c1029')
    out.append('</svg>')
    return ''.join(out)

if __name__=='__main__':
    Path('assets/night.svg').write_text(render(*fetch()), encoding='utf8')
