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
    if len(weeks)!=52: raise ValueError("Incomplete calendar")
    days=[w['contributionDays'] for w in weeks]
    if not all(days): raise ValueError("Empty calendar week")
    counts={d["date"]:d["contributionCount"] for week in days for d in week}
    return counts, [sum(d['contributionCount'] for d in week) for week in days], days[0][0]['date']+' / '+days[-1][-1]['date'], days[-1][-1]['contributionCount']

def mood(n):
    from bisect import bisect_right
    if type(n) is not int or n < 0:
        raise ValueError('Invalid contribution count')
    return ('sleep','watch','walk','yarn','chase','jump')[bisect_right([1,4,8,16,26],n)]

def promenade(n, prop=False):
    mode=mood(n)
    moving=mode in ('walk','chase')
    sleep=mode=='sleep'
    out=['''<style>
    @keyframes patrol{0%,100%{transform:translateX(-290px)}50%{transform:translateX(290px)}}
    @keyframes turn{0%,49.99%{transform:scaleX(1)}50%,99.99%{transform:scaleX(-1)}100%{transform:scaleX(1)}}
    @keyframes stride{0%,100%{transform:translate(-1px,0)}25%{transform:translate(0,-1.5px)}50%{transform:translate(1px,0)}}
    @keyframes swish{0%,100%{transform:rotate(-13deg)}50%{transform:rotate(17deg)}}
    @keyframes wink{0%,91%,96%,100%{opacity:1}92%,95%{opacity:0}}
    @keyframes sigh{0%,100%{transform:scaleY(1)}50%{transform:scaleY(1.09)}}
    @keyframes dream{0%{opacity:0;transform:translate(0,1px)}30%,65%{opacity:1}100%{opacity:0;transform:translate(4px,-6px)}}
    @keyframes look{0%,22%,76%,100%{transform:translateY(0)}30%,65%{transform:translateY(-1px) rotate(-6deg)}}
    @keyframes twitch{0%,70%,80%,100%{transform:translateY(0)}74%,78%{transform:translateY(1px)}}
    @keyframes roll{0%,14%,100%{transform:translateX(0) rotate(0)}52%{transform:translateX(17px) rotate(320deg)}}
    @keyframes tap{0%,6%,30%,100%{transform:translate(0,0)}14%,19%{transform:translate(4px,1px)}}
    @keyframes flutter{0%,100%{transform:translate(0,0)}35%{transform:translate(6px,-7px)}70%{transform:translate(4px,2px)}}
    @keyframes wings{50%{transform:scaleX(.35)}}
    @keyframes leap{0%,19%,66%,100%{transform:translateY(0)}14%,61%{transform:scaleY(.82)}39%,43%{transform:translateY(-12px)}}
    @keyframes burst{0%,24%,67%,100%{opacity:0}39%,48%{opacity:1;transform:translateY(-3px)}}
    @keyframes yawn{0%,17%,29%,100%{opacity:0}20%,26%{opacity:1}}
    .yawn{animation:yawn 9s ease-in-out infinite}
    @keyframes stretch{0%,12%,30%,100%{transform:scale(1)}20%{transform:scale(1.12,.90)}}
    .watch{animation:stretch 9s ease-in-out infinite}
    @keyframes groom{0%,42%,68%,100%{transform:translate(0,0)}48%,56%,64%{transform:translate(-2px,-5px)}52%,60%{transform:translate(-2px,-3px)}}
    .walk,.chase{animation:patrol 22s linear infinite}
    .walk .body,.chase .body{animation:turn 22s linear infinite}
    .chase,.chase .body{animation-duration:13s}
    .leg{animation:stride .52s steps(3) infinite}.chase .leg{animation-duration:.34s}
    .swish{animation:swish 2.6s ease-in-out infinite}
    .wink{animation:wink 4.3s linear infinite}.sleep{animation:sigh 3s ease-in-out infinite}
    .dream{animation:dream 3s linear infinite}.look{animation:look 7s ease-in-out infinite}
    .ear{animation:twitch 5s steps(2) infinite}
    .ball{animation:roll 3.6s ease-in-out infinite}.tap{animation:tap 3.6s ease-in-out infinite}
    .fly{animation:flutter 2.4s ease-in-out infinite}.wings{animation:wings .28s ease-in-out infinite}
    .jump{animation:leap 3.2s ease-in-out infinite}.burst{animation:burst 3.2s ease-out infinite}
    .groom{animation:groom 9s ease-in-out infinite}
    @media (prefers-reduced-motion:reduce){svg *{animation:none!important}}
    </style>
    <path fill="#111432" d="M0 240h1040v36H0Z"/>
    <path fill="#635992" d="M0 260h1040v2H0Z"/>
    <path fill="#080c22" d="M0 262h1040v12H0Z"/>''']
    def group(cls='',x=0,y=0,delay=0):
        out.append(f'<g transform="translate({x} {y})"><g class="{cls}" style="animation-delay:{delay}s">')
    def end():
        out.append('</g></g>')
    palette=dict(k='080922',v='48417a',l='a599ff',p='ff80af',c='68ffed',w='fffbe8',g='ffcf67')
    def box(x,y,w,h,c='k'):
        out.append(f'<path fill="#{palette[c]}" d="M{x} {y}h{w}v{h}h-{w}Z"/>')
    def star(x,y):
        box(x-2,y,5,1,'g'); box(x,y-2,1,5,'g'); box(x,y,1,1,'w')
    out.append(f'<g data-mood="{mode}" transform="translate(520 260)">')
    group(mode)
    group('body')
    out.append('<g transform="scale(3)" shape-rendering="crispEdges">')
    if not sleep:
        group('swish',-6 if moving else -4,-4)
        for x,y in [(0,0),(-2,0),(-4,-1),(-5,-3),(-5,-5),(-4,-6)]:
            box(x,y,2,2)
        box(-4,-6,2,1,'l')
        end()
    if moving:
        box(-7,-8,14,6); box(-6,-8,9,1,'v')
        for x,d in zip([-6,-3,2,5],[0,-.25,-.25,0]):
            group('leg',x,-3,d)
            box(0,-1,2,4); box(0,2,2,1,'l')
            end()
    elif sleep:
        box(-9,-5,14,5); box(-8,-7,10,3); box(-7,-7,7,1,'v')
        box(-10,-4,2,3); box(-9,-2,10,2,'v'); box(-1,-2,2,2,'l')
    else:
        box(-5,-8,9,8); box(-6,-5,3,5); box(-4,-10,8,4)
        box(-3,-1,2,1,'l'); box(2,-1,2,1,'l')
    group('look' if mode=='watch' else '',5 if moving else (4 if sleep else 0),-9 if sleep else (-14 if moving else -16))
    box(-5,2,10,6); box(-4,8,8,1); box(-4,2,8,1,'v')
    for x in (-5,2):
        group('ear',x,0)
        box(0,1,3,3); box(0 if x<0 else 1,0,2,2,'v'); box(1,2,1,1,'p')
        end()
    for x in (-3,2):
        box(x,6,2,1,'l')
        if not sleep:
            group('wink')
            box(x,5,2,2,'c'); box(x,5,1,1,'w')
            end()
    box(0,7,1,1,'p')
    if mode=='watch':
        group('yawn')
        box(0,8,1,2,'p')
        end()
    if not sleep:
        box(-3,9,6,1,'p'); box(1,10,1,1,'g')
    end()
    if sleep:
        for i in range(2):
            group('dream',7+4*i,-12-3*i,-1.5*i)
            box(0,0,3,1,'c'); box(1,1,1,1,'c'); box(0,2,3,1,'c')
            end()
    elif mode=='watch':
        group('groom',3,-4)
        box(0,0,2,4); box(0,0,2,1,'l')
        end()
        if not prop:
            group('fly',11,-14)
            star(0,0)
            end()
    elif mode=='yarn':
        group('tap',3,-5)
        box(0,0,4,2); box(3,0,2,2,'l')
        end()
        group('ball',14,-3)
        box(-3,-2,6,4,'p'); box(-2,-3,4,6,'p')
        for i in range(4):
            box(i-2,1-i,1,1,'w'); box(i-1,2-i,1,1,'v')
        end()
    elif mode=='chase':
        group('fly',19,-13)
        group('wings')
        for x in [-3,1]:
            box(x,-2,3,2,'p'); box(x+1,0,2,2,'l')
        end()
        box(0,-1,1,3,'g')
        end()
    elif mode=='jump':
        group('burst')
        for x,y in [(-13,-12),(11,-10),(5,-19)]:
            star(x,y)
        end()
    out.append('</g>')
    end(); end()
    return ''.join(out)+'</g>'

def render(values=None, dates='', today=5):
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
    out.append(promenade(today))
    return ''.join(out)+'</svg>'

def daylight(svg):
    """Adapt the V4 scene without changing the graph geometry or the cat."""
    import re
    head, rest = svg.split('<g class="star"', 1)
    scene = rest[rest.index('<rect y="204"'):]
    city, cat = scene.split('<style>', 1)
    head = head.replace('Night Shift','Day Shift').replace('NIGHT SHIFT','DAY SHIFT')
    colors = {'0b1030':'90cedf','342577':'bcdfe4','dc75be':'ffe6bc',
              '312461':'6cbdc7','0c1030':'307f98','91fbff':'133448','fff2ff':'18384d',
              '101333':'294e64','302956':'48798a','72e7ff':'8be4db','a09cff':'c2e6f1',
              'ef98df':'ffc9a7','87f5ed':'98e4b8','fff3da':'fff5c1','48416f':'426278'}
    def tint(fragment):
        return re.sub(r'#([a-f0-9]{6})',lambda m:'#'+colors.get(m[1],m[1]),fragment)
    clouds=['''<style>
    @keyframes drift{0%,100%{transform:translateX(-24px)}50%{transform:translateX(24px)}}
    .cloud{animation:drift 36s ease-in-out infinite}
    @media (prefers-reduced-motion:reduce){.cloud{animation:none}}
    </style>
    <g fill="#ffeb96"><path d="M202 45h14v3h6v6h4v16h-4v6h-6v3h-14v-3h-6v-6h-4V54h4v-6h6Z"/>
    <path d="M207 40h4v3h-4zM185 60h4v4h-4zM229 60h4v4h-4zM207 82h4v4h-4z"/></g>''']
    for x,y,scale,delay in [(38,84,1,6),(255,79,.8,12),(420,59,1,4),(620,88,1.5,20),(841,68,1,15),(959,114,.7,2)]:
        clouds.append(f'''<g transform="translate({x} {y}) scale({scale})">
        <g class="cloud" style="animation-delay:-{delay}s">
        <path fill="#fffcf4" d="M0 0v-4h9v-5h13v-8h18v4h7v8h14v-3h9v4h12v4Z"/>
        <path fill="#e0f3f5" d="M5 0h70v3H5zM82 0h10v3H82z"/></g></g>''')
    cat=cat.replace('#111432','#82b3ba').replace('#635992','#ffebcb').replace('#080c22','#426479')
    return tint(head)+''.join(clouds)+tint(city)+'<style>'+cat

# V6: one shared simulated forecast per Vietnam calendar date.
WEATHER=('clear','rain','storm','mist','meteor','snow')

def forecast(date):
    block,index=divmod(date.toordinal(),6)
    order=list(WEATHER)
    random.Random(2307+block).shuffle(order)
    return order[index]

def effects(kind,day):
    rng=random.Random(602)
    out=['''<defs><clipPath id="weather-area"><rect y="41" width="1040" height="219"/></clipPath></defs>
    <style>
    @keyframes fall{from{transform:translate(24px,-230px)}to{transform:translate(-24px,230px)}}
    @keyframes haze{0%,100%{transform:translateX(-38px)}50%{transform:translateX(38px)}}
    @keyframes glint{0%,100%{opacity:.12}50%{opacity:.96}}
    @keyframes thunder{0%,68%,80%,100%{opacity:0}72%{opacity:.75}}
    @keyframes sniff{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
    @keyframes trace{0%{transform:translate(0,0);opacity:0}6%{opacity:1}30%,100%{transform:translate(-225px,75px);opacity:0}}
    @keyframes visit{0%,32%,100%{opacity:1}35%,97%{opacity:0}}
    @keyframes normal{0%,35%,97%,100%{opacity:0}38%,94%{opacity:1}}
    .visit{animation:visit 24s linear infinite}
    .normal{opacity:0;animation:normal 24s linear infinite}
    .bolt{opacity:0;animation:thunder 9s ease infinite}
    .sniff{animation:sniff 3s ease-in-out infinite}
    .trace{opacity:0;animation:trace 7s linear infinite}
    @media (prefers-reduced-motion:reduce){svg *{animation:none!important}.normal{opacity:1}.visit{opacity:0}}
    </style><g clip-path="url(#weather-area)">''']
    def add(s):out.append(s)
    if kind in ('storm','mist','rain','snow'):
        add('<rect width="1040" height="242" fill="#435a83" opacity=".24"/>')
    if kind in ('rain','storm','snow'):
        snow=kind=='snow'
        for i in range(18):
            dur=(10+i%5 if snow else (1.25 if kind=='storm' else 2.1))
            add(f'<g fill="#f6ffff" opacity="{.42+.1*(i%4)}" style="animation:fall {dur}s linear -{dur*i/18:.3f}s infinite">')
            for _ in range(25 if kind=='storm' else 15):
                x,y=rng.randrange(-20,1060),rng.randrange(-205,500)
                shape='h3v3h-3Z' if snow else 'h1l-1 10h-1Z'
                if snow and rng.random()<.2:shape='h3v-3h2v3h3v2h-3v3h-2v-3h-3Z'
                add(f'<path d="M{x} {y}{shape}"/>')
            add('</g>')
        if not snow:
            for i in range(21):
                x,y=rng.randrange(1030),rng.randrange(211,234)
                add(f'<path d="M{x} {y}h10v2h-10Z" fill="#d4ffff" style="animation:glint 1.4s ease -{i*.21:.2f}s infinite"/>')
        if kind=='storm':
            add('<path class="bolt" fill="#fff9bd" d="M768 44h12l-22 23h15l-39 38 18-30h-13Z"/>')
    if kind=='mist':
        for i in range(5):
            add(f'<g fill="#d9e9ef" opacity=".21" style="animation:haze {14+i}s ease-in-out -{3*i}s infinite">')
            for j in range(5):
                x,y=j*265-115,92+i*26+rng.randrange(14)
                add(f'<path d="M{x} {y}h58v-5h110v5h75v5h-40v4h-143v-4h-60Z"/>')
            add('</g>')
    if kind=='meteor':
        for i in range(6):
            add(f'<g class="trace" style="animation-delay:-{i*1.17:.2f}s"><path d="M{220+145*i} {60+i%3*15}l64 -16 -61 20Z" fill="#ffae60"/><path d="M{220+145*i} {60+i%3*15}h5v5h-5Z" fill="#fffad1"/></g>')
    if kind=='clear':
        for i in range(15):
            x,y=rng.randrange(1020),rng.randrange(150,238)
            add(f'<path fill="#fff695" d="M{x} {y}h4v4h-4Z" style="animation:glint 3s ease -{.31*i:.2f}s infinite"/>')
    return ''.join(out)+'</g>'

def reaction(kind,day):
    # Reuse the original pixel rig. Layer props behind and in front of the cat.
    n={'clear':16,'rain':1,'storm':0,'mist':1,'meteor':1,'snow':26}[kind]
    body=promenade(n,prop=True).split('<g data-mood=',1)[1]
    body='<g data-reaction='+body
    back=front=''
    if kind=='clear':
        body=body.replace('ff80af','ffe478').replace('a599ff','fff3a5')
        body=body.replace('class="wings"','class="wings" opacity=".7"')
    if kind=='rain':
        back='''<path fill="#263452" d="M458 199h6v61h-6ZM576 199h6v61h-6Z"/>
        <path fill="#fa929f" d="M462 178h116v5h6v6h6v10H450v-10h6v-6h6Z"/>
        <path fill="#fff0c6" d="M469 179h13v20h-16v-10h3ZM502 179h14v20h-14ZM536 179h14v20h-14ZM566 179h10v5h5v15h-15Z"/>
        <path fill="#513457" d="M449 199h142v4H449Z"/>'''
    if kind=='storm':
        body='<g transform="translate(0 -10)">'+body+'</g>'
        back='<path fill="#9a573b" d="M483 229h74v31h-74Z"/>'
        front='''<path fill="#e09359" d="M482 245h76v15h-76Z"/><path fill="#ffd18f" d="M479 242h82v5h-82ZM514 247h12v13h-12Z"/>'''
    if kind=='mist':
        front='''<g class="sniff"><path fill="#ff9864" d="M545 235h14v10h-14Z"/><path fill="#fff2b2" d="M548 237h8v6h-8Z"/><path fill="#273459" d="M547 232h10v3h-10ZM546 245h12v3h-12Z"/></g>'''
    if kind=='meteor':
        body=body.replace('class="look"','class="look" transform="rotate(-8)"')
        front='<path class="sniff" fill="#ffe886" d="M552 207h4v6h6v4h-6v6h-4v-6h-6v-4h6Z"/>'
    if kind=='snow':
        body=body.replace('<g class="jump" style="animation-delay:0s">','<g class="jump" style="animation-delay:0s"><path fill="#ec5769" d="M-15 -46h30v-8H9v-6H0v-5h-11v11h-4Z"/><path fill="#fff7dc" d="M-18 -48h36v6h-36ZM-16 -68h8v8h-8Z"/>')
    return '<g class="visit">'+back+body+front+'</g>'

def decorate(svg,kind,day):
    head,cat=svg.split('<g data-mood=',1)
    head=head.replace('<svg ',f'<svg data-weather="{kind}" ',1)
    if kind in ('storm','rain','mist','snow'):
        import re
        head=re.sub(r'<g class="(?:star|tail)"[^>]*>.*?</g>','',head)
        if day:
            head=head.replace('<g fill="#ffeb96">','<g fill="#ffeb96" opacity="0">')
    return (head+effects(kind,day)+reaction(kind,day)+'<g class="normal"><g data-mood='
            +cat.removesuffix('</svg>')+'</g></svg>')

def scenes(args,kind):
    import xml.etree.ElementTree as ET
    base=render(*args)
    result={'night':decorate(base,kind,False),'day':decorate(daylight(base),kind,True)}
    for s in result.values():
        ET.fromstring(s)
    return result

# Vietnamese lunar New Year dates. Source: https://amlichvn.net/en/festivals/tet-nguyen-dan/
from datetime import datetime, timezone, timedelta, date
TET=dict(enumerate('01-29 02-17 02-06 01-26 02-13 02-02 01-23 02-11 01-31 02-19 02-08 01-28 02-15 02-04 01-24'.split(),2025))
EVENTS=('tet','halloween','christmas','newyear','birthday')

def calendar_event(d,birthday=''):
    if birthday.strip():
        try:
            b=datetime.strptime(birthday.strip()+'/2000','%d/%m/%Y')
            if (b.month,b.day)==(d.month,d.day):return 'birthday'
        except ValueError:
            print('::warning::Check CAT_BIRTHDAY format DD/MM')
    if d.year in TET:
        first=date.fromisoformat(f'{d.year}-{TET[d.year]}')
        if -1 <= (d-first).days <= 2:return 'tet'
    if (d.month,d.day) in ((12,31),(1,1)):return 'newyear'
    if d.month==12 and 20<=d.day<=26:return 'christmas'
    if d.month==10 and 29<=d.day<=31:return 'halloween'
    return 'none'

def festival(event,day):
    if event=='none':return ''
    import math
    ink='#153146' if day else '#ffefbe'
    gold='#faac35' if day else '#ffdd74'
    colors=[gold,'#ff6987','#42dfd3','#c9a0ff']
    out=['''<style>
    @keyframes festDisplay{0%,22%,100%{opacity:1}25%,97%{opacity:0}}
    @keyframes weatherDisplay{0%,25%,52%,100%{opacity:0}28%,49%{opacity:1}}
    @keyframes catDisplay{0%,52%,97%,100%{opacity:0}55%,94%{opacity:1}}
    @keyframes pop7{0%,62%,100%{opacity:0;transform:scale(.15)}18%{opacity:1;transform:scale(.82)}60%{opacity:0;transform:scale(1.3)}}
    @keyframes float7{0%,100%{transform:translateY(-3px)}50%{transform:translateY(4px)}}
    @keyframes flick7{50%{opacity:.38}}
    @keyframes roll7{0%,100%{transform:translateX(0)}50%{transform:translateX(24px)}}
    .festival{animation:festDisplay 32s linear infinite}
    .visit{opacity:0;animation:weatherDisplay 32s linear infinite}
    .normal{animation:catDisplay 32s linear infinite}
    .pop7{opacity:0;animation:pop7 4.8s ease-out infinite}
    .float7{animation:float7 3s ease-in-out infinite}
    .flick7{animation:flick7 1.8s ease-in-out infinite}
    .roll7{animation:roll7 3.6s ease-in-out infinite}
    @media(prefers-reduced-motion:reduce){svg *{animation:none!important}.festival,.visit{opacity:0}.normal{opacity:1}.pop7{opacity:.65}}
    </style>''']
    add=out.append
    def r(x,y,w,h,c):
        add(f'<path fill="{c}" d="M{x} {y}h{w}v{h}h-{w}Z"/>')
    def spark(x,y,c):
        r(x-4,y,10,2,c);r(x,y-4,2,10,c)
    def gift(x,y,c):
        r(x,y,24,18,c);r(x-2,y,28,5,'#ffcb69');r(x+10,y,4,18,'#fff3aa')
        r(x+4,y-5,6,5,'#ff8759');r(x+14,y-5,6,5,'#ff8759')
    def lantern(x,y):
        r(x-1,42,2,y-42,ink);r(x-8,y,16,4,gold);r(x-12,y+4,24,18,'#c32a4b')
        r(x-8,y+4,16,18,'#ff5545');r(x-3,y+4,6,18,'#ff9156')
        r(x-8,y+22,16,4,gold);r(x-2,y+26,4,8,'#ec4932')
    def pumpkin(x,y):
        r(x-2,y-14,5,7,'#65823d');r(x-12,y-6,24,12,'#e56228');r(x-9,y-9,18,18,'#ff972f')
        for i in (-6,3):r(x+i,y-4,4,4,'#35172d')
        r(x-5,y+3,10,2,'#421735');r(x-1,y+2,3,2,'#ffc952')
    label={'tet':'TẾT','christmas':'CHRISTMAS','newyear':'HAPPY NEW YEAR','halloween':'HALLOWEEN','birthday':'HAPPY BIRTHDAY'}[event]
    add(f'<text x="520" y="34" text-anchor="middle" fill="{ink}" font-family="monospace" font-weight="bold" font-size="18">{label}</text>')
    if event in ('tet','newyear'):
        for j,x in enumerate((115,372,657,894)):
            add(f'<g transform="translate({x} {78+17*(j%2)})"><g class="pop7" style="animation-delay:-{1.2*j}s">')
            for k in range(12):
                a=k*math.pi/6
                for radius in (16,25):
                    r(round(radius*math.cos(a)),round(radius*math.sin(a)),4,4,colors[(j+k%2)%4])
            spark(0,0,gold);add('</g></g>')
    if event=='tet':
        for x in (54,986):
            lantern(x,55);lantern(x+ (37 if x<100 else -37),43)
            for j in range(5):
                xx=x+j*9; yy=239-j%3*7
                r(xx,yy,3,260-yy,'#734044');spark(xx,yy,'#ffd548');r(xx,yy,2,2,'#e85522')
    if event=='christmas':
        for x in (72,962):
            r(x-4,245,8,15,'#965b39')
            for j in range(6):
                r(x-4-j*4,200+j*8,8+j*8,9,'#12635e' if j%2 else '#20807b')
                r(x-4-j*4,200+j*8,8+j*8,2,'#eeffff')
                r(x+(-1)**j*2*j,203+j*8,4,4,colors[j%4])
            spark(x,195,gold);gift(x-32,242,'#ba3151')
    if event=='halloween':
        for x in (63,99,940,976):pumpkin(x,251)
        for x in (120,367,765,938):
            add(f'<g transform="translate({x} {52+x%22})"><g class="float7">')
            add('<path fill="#211832" d="M-16 0h8v3h6v-4h4v4h6V0h8v4h-6v4H5v4H-5V8h-5V4h-6Z"/>')
            add('</g></g>')
    if event in ('birthday','newyear'):
        for i in range(22):
            x=34+i*46
            add(f'<g class="float7" style="animation-delay:-{i*.34:.2f}s">')
            r(x,51+(i*37)%42,4,7,colors[i%4]);add('</g>')
        if event=='birthday':
            for x in (65,960):
                for i in range(3):
                    xx=x+i*14;yy=202-i%2*17
                    r(xx,yy,1,260-yy,ink);r(xx-8,yy-12,16,18,colors[i]);r(xx-5,yy-15,10,4,colors[i])
                    r(xx-4,yy-10,3,5,'#ffffff')
                gift(x,242,'#e36fbb')
    add('<g class="festival">')
    n={'christmas':1,'newyear':26,'tet':4,'birthday':1,'halloween':8}[event]
    body='<g data-fest-pose='+promenade(n,prop=True).split('<g data-mood=',1)[1]
    if event=='tet':
        body=body.replace('<g class="body" style="animation-delay:0s">','''<g class="body" style="animation-delay:0s"><path fill="#ff384b" d="M0 -17h15v6H-6v5h-18v-6H0Z"/>''')
        for x in (93,926):gift(x,242,'#eb4147')
    if event=='christmas':
        body=body.replace('<g class="watch" style="animation-delay:0s">','''<g class="watch" style="animation-delay:0s"><path fill="#ed415d" d="M-15 -47h30v-7H8v-6H0v-5h-10v11h-5Z"/><path fill="#fff" d="M-18 -49h36v6h-36ZM-16 -68h8v8h-8Z"/>''')
        add('<g class="float7">');gift(549,238,'#19ae9c');add('</g>')
    if event=='halloween':
        body=body.split('<g transform="translate(14 -3)">')[0]+'</g></g></g></g></g></g>'
        add('<g class="roll7">');pumpkin(561,251);add('</g>')
    if event=='birthday':
        r(548,242,40,18,'#fc86b8');r(548,248,40,4,'#fff1cf');r(546,239,44,6,'#fff7eb')
        for x in (555,567,579):
            r(x,229,3,10,'#84ffee');add('<g class="flick7">');r(x,222,4,6,gold);add('</g>')
        body=body.replace('<g class="watch" style="animation-delay:0s">','''<g class="watch" style="animation-delay:0s"><path fill="#ffb339" d="M-12 -46v-14l7 6 5-9 5 9 7-6v14Z"/>''')
    if event=='newyear':
        for x in (464,573):
            add('<g class="flick7">');spark(x,202,gold);spark(x+8,220,'#ff74a1');add('</g>')
    add(body+'</g>')
    return ''.join(out)

def seasonal(args,kind,event):
    import xml.etree.ElementTree as ET
    pair=scenes(args,kind)
    for name,s in pair.items():
        extra=festival(event,name=='day')
        s=s.replace('<svg ',f'<svg data-event="{event}" ',1).replace('<g class="visit">',extra+'<g class="visit">',1)
        ET.fromstring(s)
        pair[name]=s
    return pair

# V8. Accumulate observed daily peaks; retain only the active calendar window.
STEPS=(0,100,250,500,1000,2000)
RANKS=('Rookie','First Steps','Night Coder','Code Explorer','Neural Architect','Legendary Developer')

def level(xp):
    from bisect import bisect_right
    return bisect_right(STEPS,xp)

def progress(counts,previous=None):
    if not counts or any(type(v)!=int or v<0 for v in counts.values()):
        raise ValueError('Invalid contribution history')
    dates=sorted(map(date.fromisoformat,counts))
    if (dates[-1]-dates[0]).days+1!=len(counts):
        raise ValueError('Incomplete daily history')
    if previous is None:
        previous={'version':1,'xp':0,'daily':{}}
    if previous['version']!=1 or previous['xp']<sum(previous['daily'].values()):
        raise ValueError('Invalid progress file')
    old=previous['daily']
    if old and (min(counts)<min(old) or max(counts)<max(old)):
        raise ValueError('Stale calendar; preserving saved progress')
    peaks={k:max(old.get(k,0),v) for k,v in counts.items()}
    xp=previous['xp']+sum(v-old.get(k,0) for k,v in peaks.items())
    return {'version':1,'xp':xp,'daily':peaks}

def rewards(xp,day):
    lv=level(xp)
    fg,muted,bg,accent=('#14354a','#b3d2d6','#e8f5f4','#12777a') if day else ('#e8eaff','#33345c','#0e122d','#78f2da')
    out=[f'<g shape-rendering="crispEdges"><path fill="{bg}" d="M0 270h1040v48H0Z"/>']
    def rect(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def text(x,y,word,c,anchor="start"):
        out.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{anchor}" font-family="monospace" font-size="18" font-weight="bold">{word}</text>')
    text(23,300,f'LV.{lv:02}',accent)
    text(98,300,RANKS[lv-1],fg)
    full=lv==len(STEPS)
    frac=1 if full else (xp-STEPS[lv-1])/(STEPS[lv]-STEPS[lv-1])
    for j in range(22):
        rect(328+13*j,289,10,10,muted)
        width=round(10*min(1,max(0,frac*22-j)))
        if width:rect(328+13*j,289,width,10,accent)
    text(630,300,f'{xp:,} XP'+('  MAX' if full else f' / {STEPS[lv]:,}'),fg)
    # The five pixel icons double as a compact inventory.
    sprites=[('..xxxx..','.x....x.','x......x','xxxxxxxx','...xx...','..xxxx..','...xx...'),
             ('........','...xxx.x','..xxxxxx','.xxxx.xx','..xxxxxx','...xxx.x','........'),
             ('...xx...','.xxxxxx.','xxxxxxxx','xxx..xxx','xxx..xxx','xxxxxxxx','xxxxxxxx'),
             ('...xx...','x..xx..x','xxxxxxxx','xxxxxxxx','.xxxxxx.','.xxxxxx.','........'),
             ('...xx...','...xx...','..xxxx..','xxxxxxxx','..xxxx..','...xx...','...xx...')]
    for j,sprite in enumerate(sprites):
        c=(['#e45077','#27889b','#bb7028','#b87b00','#8754cb'] if day else ['#ff88a7','#75e5ff','#ffc283','#ffda68','#ca9aff'])[j] if j+1<lv else muted
        for y,row in enumerate(sprite):
            for x,v in enumerate(row):
                if v=='x':rect(838+38*j+x*3,284+y*3,3,3,c)
    out.append('</g>')
    # Permanent scenery in the margins, clear of seasonal decorations.
    if lv>=3:
        out.append('<g class="river"><path fill="#6cebe6" d="M169 224h12v-3h-8v-3h-6v3h-6v6h6v3h6v-3h8v-3Z M181 224l7 -6v12Z"/><path fill="#142440" d="M165 222h3v3h-3Z"/></g>')
    if lv>=4:
        rect(846,240,37,20,'#c67e45');rect(842,237,45,6,'#ffce8c');rect(861,243,7,7,'#ffe3a7')
        rect(853,252,8,2,'#754526');rect(853,255,12,2,'#754526')
    return ''.join(out)

def equip(cat,xp):
    lv=level(xp)
    if lv<2:return cat
    # Attach accessories to the head transform so they follow the gait.
    import re
    match=re.search(r'<g transform="translate\((?:0 -16|4 -9|5 -14)\)"><g [^>]+>',cat)
    if not match:raise ValueError('Missing cat head')
    gear='<path fill="#ff607e" d="M-4 8h8v1h-8ZM3 9h3v1H3Z"/><path fill="#ffe384" d="M-1 9h2v2h-2Z"/>'
    if lv>=5:
        gear+='<path fill="#ffca46" d="M-4 1v-4l2 2 2-3 2 3 2-2v4Z"/><path fill="#fff2a4" d="M-4 0h8v1h-8Z"/>'
    if lv>=6:
        gear+='<g class="light" fill="#ffdf71"><path d="M-8 -6h16v1H-8ZM-10 -5h2v2h-2ZM8 -5h2v2H8ZM-8 -3h4v1h-4ZM4 -3h4v1H4Z"/></g>'
    return cat[:match.end()]+gear+cat[match.end():]

def upgrade(svg,xp,day):
    head,cat=svg.split('<g data-mood=',1)
    head=head.replace('height="274" viewBox="0 0 1040 274"','height="318" viewBox="0 0 1040 318"')
    head=head.replace('<svg ',f'<svg data-xp="{xp}" data-level="{level(xp)}" ',1)
    return head+'<g data-mood='+equip(cat.removesuffix('</svg>'),xp)+rewards(xp,day)+'</svg>'

def main():
    import xml.etree.ElementTree as ET
    d=datetime.now(timezone(timedelta(hours=7))).date()
    event=calendar_event(d,os.environ.get('CAT_BIRTHDAY',''))
    state=Path('assets/progress.json')
    old=json.loads(state.read_text(encoding='utf8')) if state.exists() else None
    counts,*args=fetch()
    if len(counts)<358:raise ValueError('Incomplete calendar')
    now=progress(counts,old)
    pair=seasonal(args,forecast(d),event)
    for name in pair:
        pair[name]=upgrade(pair[name],now['xp'],name=='day')
        ET.fromstring(pair[name])
    for name,svg in pair.items():
        Path('assets',name+'.svg').write_text(svg,encoding='utf8')
    state.write_text(json.dumps(now,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print('LV',level(now['xp']),'XP',now['xp'])

if __name__=='__main__':
    main()
