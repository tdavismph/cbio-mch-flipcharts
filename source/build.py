import re,io,base64,html,os,json,sys
from PIL import Image
R='/home/claude/cbio-mch-flipcharts/';P='/home/claude/tdavismph/cbio-mch-register/pages/'
T=open('/home/claude/tdavismph/cbio-cmd-flipcharts/lesson-05-less-salt.html').read()
HEAD=T[:T.index('</head>')];FOOT=T[T.index('<footer class="foot">'):]
HEAD=HEAD[HEAD.index('<style>'):].replace('The yellow comes from the stripe painted on Accra trotros.','')
CSSX='''<style>.reading ol,.reading ul{margin:0}.pic{aspect-ratio:1024/571}.cover-art{aspect-ratio:1024/571}.chip.none{display:none}:root{--bar:#17433f;--accent:#e3a636}
:root[data-theme="dark"]{--bar:#0d2624}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bar:#0d2624}}</style>'''
esc=lambda s:html.escape(s,quote=False)
def ty(s):
    s=re.sub(r'(^|[\s(\[])"',r'\1“',s);s=s.replace('"','”');s=re.sub(r"(\w)'",r'\1’',s);return s.replace("'",'‘') if "'" in s else s
def t(s):
    s=esc(ty(s));return re.sub(r'(\[[^\]]+\])',r'<i>\1</i>',s)
def parse(f):
    L=[]
    for l in open(f):
        l=l.rstrip('\n')
        if not l.strip():continue
        if l.startswith('# '):
            n,ti,sl=l[2:].split('|');d=dict(n=n,title=ti,slug=sl,pages=[],bar=[],com=[],act=[],rem=[],intro=False,others='');L.append(d);cur=None;continue
        k,_,v=l.partition(' ')
        if k=='type:':d['intro']=v=='intro'
        elif k in('others:','key:'):d[k[:-1]]=v
        elif k=='mat:':d['mat']=[x.strip() for x in v.split(';')]
        elif k=='game:':
            a,b,c=v.split('|');d['game']=(a,[x.strip() for x in b.split(';;')],c)
        elif k=='story:':cur=dict(title=v,story=[],q=[],p=[],i=[]);d['pages'].append(cur)
        elif k=='page:':cur=dict(title=v,story=None,q=[],p=[],i=[]);d['pages'].append(cur)
        elif k=='>':cur['story'].append(v)
        elif k=='?':cur['q'].append(v)
        elif k=='p:':
            m=re.search(r' =(\w+)$',v);src=m and m.group(1);v=v[:m.start()] if m else v
            b=re.search(r' \{(no|yes)\}$',v);bd=b and b.group(1);v=v[:b.start()] if b else v
            cur['p'].append(dict(cap=v,src=src,badge=bd,pts=[]))
        elif k=='-':cur['p'][-1]['pts'].append(v)
        elif k=='i:':cur['i'].append(v.split('|',1))
        elif k=='act:':d['actt']=v
        elif k=='1':d['act'].append(v)
        elif k=='r:':d['rem'].append(v)
        elif k=='b:':x=v.split('|');assert len(x)==2,v;d['bar'].append(x)
        elif k=='c:':d['com'].append(v)
        else:raise SystemExit('?? '+l)
    return L
LS=parse('content/a.txt')+parse('content/b.txt')
AZ='ABC'
def pid(d,pi,j):return f"{d['n']}.{pi+1}{AZ[j]}"
cache={}
def jpg(i,src):
    k=src or i
    if k in cache:return cache[k]
    f=P+src+'.jpg' if src else f'raw/{i}.png'
    im=Image.open(f).convert('RGB')
    if src=='td':
        o=Image.new('RGB',(1024,571),im.getpixel((5,100)));o.paste(im,(171,0));im=o
    elif im.size!=(1024,571):im=im.resize((1024,571),Image.LANCZOS)
    b=io.BytesIO();im.save(b,'JPEG',quality=80,progressive=True);cache[k]=b.getvalue();return cache[k]
uri=lambda b:'data:image/jpeg;base64,'+base64.b64encode(b).decode()
ol=lambda x:'<ol>'+''.join(f'<li>{t(i)}</li>' for i in x)+'</ol>'
ul=lambda x:'<ul>'+''.join(f'<li>{t(i)}</li>' for i in x)+'</ul>'
def h4(s):return f'<h4>{t(s)}</h4>'
def pp(s,b=False):return f'<p>{"<b>" if b else ""}{t(s)}{"</b>" if b else ""}</p>'
def sections(d):
    pg=d['pages'];n=d['n'];it=d['intro'];np=len(pg)-1
    q='questions about the story and about your own experience' if it else 'questions about current practices'
    m=[('1. Game: '+d['game'][0],5),('2. Attendance and '+('introductions' if n=='A' else 'troubleshooting'),10),(f'3 and 4. Story: {pg[0]["title"]} (Picture {n}.1), and {q}',10)]
    mins=[7,7,6] if np==3 else [10,10]
    for k,p in enumerate(pg[1:]):m.append((f'{5+k}. Picture {n}.{k+2}: {p["title"]}',mins[k]))
    s=5+np;m+=[(f'{s}. Activity: {d["actt"]}',15),(f'{s+1}. Discuss barriers',10),(f'{s+2}. Practice and coaching in pairs',10),(f'{s+3}. Request commitments',10)]
    assert sum(x[1] for x in m)==90,(n,m);return m,s
def before(d,prev):
    n=d['n'];o='<h3>Before the pictures</h3>'+h4('Materials')
    o+=ol(d['mat'][:1]+[f'Mother and Child Health flipchart, Lesson {n} (Pictures {n}.1 to {n}.{len(d["pages"])})']+d['mat'][1:])
    g=d['game'];o+=h4('1. Game: '+g[0])+ol(g[1])+pp(f'Say: "{g[2]}"')
    if n=='A':
        o+=h4('2. Attendance and Introductions')+ol(['The CHW fills out the attendance sheet for each Volunteer.','Each Volunteer says her name, where the homes in her cohort are, and one reason she agreed to do this work.','The CHW explains that at every meeting she will ask about attendance, referrals, births, deaths and sick children.','The Volunteers choose an Activity Leader, who helps to gather the materials for each lesson.'])
        return o
    o+=h4('2. Attendance and Troubleshooting');pk=f'The CHW asks the Volunteers to recall the key messages from Lesson {prev["n"]}: {prev["key"]}.'
    o+=pp('When the CHW teaches the Volunteers:',1)+ol(['The CHW fills out the attendance sheet for each Volunteer.']+([] if n in 'B1' else ["Each Volunteer reports how many people came to her last group lesson, and important events: births, deaths, sick children, referrals and families who have moved."])+['The CHW asks whether any Volunteer had problems with her group or her home visits, and the group helps to solve them.',pk,'The CHW asks about the commitments from the last lesson: What was your commitment? Were you able to keep it? What made it hard? What helped?','The CHW thanks the Volunteers, and the Activity Leader explains what is needed for the next lesson.'])
    if not d['intro']:
        o+=pp('When a Volunteer teaches her Neighbor Group:',1)
        a=['The Volunteer takes attendance, and welcomes husbands, grandmothers and others who have come.','She asks about important events in each household. If anyone has a danger sign or is very sick, she helps that person to leave for the health facility before the lesson goes on.']
        a+=['Because this is the first lesson, there are no earlier commitments. She explains that the group will meet once a month, and that she will visit each home once a month.'] if n=='1' else [f'She asks the group to recall the key messages from Lesson {prev["n"]}.','She asks about the commitments from the last meeting and from the home visits, and follows up with those who had difficulty.']
        o+=ol(a)
    return o
def after(d,s):
    n=d['n'];it=d['intro'];o='<h3>After the pictures</h3>'+h4(f'{s}. Activity: {d["actt"]}')+ol(d['act'])+pp('Remind participants:')+ul(d['rem'])
    o+=h4(f'{s+1}. Discuss Barriers')+pp('Ask: "Is there anything that might prevent you from '+('teaching and visiting in this way' if n=='B' else 'doing this work' if n=='A' else 'doing what we have talked about today')+'?"')
    o+=pp('Ask participants to talk with the person sitting next to them for three minutes. They share their worries and try to find solutions together. Then ask them to share what they discussed.')+pp("If someone offers a good solution to another person's concern, praise her, and encourage others to consider it.")+pp('Possible concerns:',1)
    o+='<ul>'+''.join(f'<li>{t(chr(34)+a+chr(34))}<ul><li>{t(b)}</li></ul></li>' for a,b in d['bar'])+'</ul><p><i>'+('These concerns are common in Care Group work. Replace or confirm them after the first meetings with the Volunteers.' if it else 'These concerns are common ones. Replace or confirm them with the findings of the Barrier Analysis in the project area.')+'</i></p>'
    o+=h4(f'{s+2}. Practice and Coaching');last=len(d['pages'])
    if not it:o+=pp('For the Care Group (CHW with Volunteers):',1)
    o+=ol([f'Ask each Volunteer to teach the person sitting next to her, in the same way that the CHW taught her. She uses the story page and Picture {n}.2.',f'After five minutes, the pairs change roles. The second Volunteer teaches Picture {n}.3'+(f' and Picture {n}.4.' if last==4 else '.'),'The CHW watches, corrects, and helps Volunteers who are having difficulty.',"When everyone has finished, answer any questions about today's lesson."])
    if not it:o+=pp('For the Neighbor Group (Volunteer with neighbors):',1)+ol(['Ask each person to tell the person next to her the messages she will remember from the pictures, and who at home she will tell.','The Volunteer goes round and listens to each pair, to make sure that the messages were understood correctly.'])
    o+=h4(f'{s+3}. Request Commitments')+pp('Ask: "Based on what you have heard today, what will you commit to do?"')+pp('Ask each participant to say one commitment aloud. Each person chooses the one that matters most to her or to him. Do not press anyone who is not ready.')+pp('For example:')+ul(d['com'])
    return o
def page(d,pi,p):
    n=d['n'];num=f'{n}.{pi+1}';o=f'<section class="page" id="picture-{num.replace(".","-").lower()}" data-short="{num}" hidden><div class="side picture"><h2 class="ptitle"><span class="pnum">Picture {num}</span>{t(("Story: " if p["story"] else "")+p["title"])}</h2><div class="panels">'
    for j,x in enumerate(p['p']):
        b={'no':'<span class="badge no" aria-label="Do not do this">✗</span>','yes':'<span class="badge yes" aria-label="Do this">✓</span>',None:''}[x['badge']]
        c=html.escape(ty(x['cap']));o+=f'<figure class="panel"><button class="pic" type="button" aria-label="Enlarge picture {AZ[j]}"><img src="{uri(jpg(pid(d,pi,j),x["src"]))}" width="1024" height="571" alt="{c}">{b}</button><figcaption><span class="chip">{AZ[j]}</span><span>{t(x["cap"])}</span></figcaption></figure>'
    o+=f'</div></div><div class="side text" hidden><h2 class="ptitle"><span class="pnum">Picture {num} &middot; text side</span>{t(("Story: " if p["story"] else "")+p["title"])}</h2><div class="reading">'
    if p['story']:
        o+='<p class="do">Read the story aloud.</p><div class="story">'+''.join(pp(x) for x in p['story'])+'</div><p class="do">Ask the group.</p><ul class="ask">'+''.join(f'<li>{t(q)}</li>' for q in p['q'])+'</ul><p class="note">Encourage discussion. Do not correct “wrong” answers. Let everyone give an opinion. This page is for discussion, not for teaching.</p><p class="say"><span>Say</span> “Let us compare your ideas with the messages on the following pages.”</p>'
    else:
        o+='<p class="do">Ask: “What do you think these pictures mean?” Affirm the answers. Then share each message.</p>'
        for j,x in enumerate(p['p']):o+=f'<div class="msg"><span class="chip">{AZ[j]}</span><div><p class="key">{t(x["cap"])}</p>{ul(x["pts"]) if x["pts"] else ""}</div></div>'
        o+='<p class="do">Ask the group.</p><ul class="ask">'+''.join(f'<li>{t(q)}</li>' for q in p['q'])+'</ul>'
        if p['i']:o+='<details><summary>Additional information for the facilitator</summary>'+''.join(f'<p><b>{t(a)}</b> {t(b)}</p>' for a,b in p['i'])+'</details>'
    return o+'</div></div></section>'
DR='Draft, December 2026. Needs clinical review. Not yet pre-tested. Do not use with Neighbor Groups.'
def fname(d):return f"lesson-{d['n'].lower() if d['intro'] else d['n'].zfill(2)}-{d['slug']}.html"
def lesson(k):
    d=LS[k];n=d['n'];m,s=sections(d);prev=LS[k-1] if k else None
    dek='90 minutes. For Care Group Volunteers only. Taught by the Community Health Worker (CHW).' if d['intro'] else f'90 minutes. Others in the household to reach: {d["others"]}.'
    o=f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes">\n<title>Lesson {n}: {t(d["title"])} (flipchart)</title>\n<!-- Offline copy. Pictures, fonts and script are all inside this one file. Fonts: Atkinson Hyperlegible and Bricolage Grotesque, SIL Open Font Licence 1.1. -->\n'+HEAD+CSSX+'</head><body>\n<div class="app">\n'
    o+=f'<header class="bar"><div class="brand"><span class="stripe" aria-hidden="true"></span><div><p class="b1">Lesson {n}</p><p class="b2">{t(d["title"])}</p></div></div><nav class="tabs" aria-label="Flipchart pages"><button type="button" class="tab" data-go="0">Cover</button>'+''.join(f'<button type="button" class="tab" data-go="{i+1}">{n}.{i+1}</button>' for i in range(len(d['pages'])))+'</nav><div class="seg" role="group" aria-label="Side of the page"><button type="button" id="btn-picture" aria-pressed="true">Picture</button><button type="button" id="btn-text" aria-pressed="false">Text</button></div></header>\n<main class="stage" id="stage">'
    o+=f'<section class="page" id="cover" data-short="Cover" hidden><div class="side picture"><div class="cover"><div class="cover-text"><p class="eyebrow">Mother and Child Health &middot; Lesson {n}</p><h1>{t(d["title"])}</h1><p class="draft">{DR}</p><p class="lede">A flipchart for {"Care Group meetings, for Volunteers only" if d["intro"] else "Care Group and Neighbor Group meetings"}. Show the picture side to the group. Turn to the text side to read the story, the questions and the messages.</p><ul class="how"><li><b>Next</b> and <b>Back</b>, or a swipe, turn the page.</li><li><b>Tap a picture</b> to make it fill the screen.</li><li><b>Text</b> shows what the facilitator reads. <b>Picture</b> goes back.</li></ul></div><figure class="cover-fig"><div class="cover-art"><img src="{uri(jpg("cast",None))}" width="1024" height="571" alt="The people in the stories"></div><figcaption class="cast">{CAST}</figcaption></figure></div></div>'
    o+=f'<div class="side text" hidden><div class="reading"><h2>Lesson {n} at a glance</h2><p class="dek">{t(dek)}</p><div class="tablewrap"><table><thead><tr><th scope="col">Section</th><th scope="col" class="num">Minutes</th></tr></thead><tbody>'+''.join(f'<tr><td>{t(a)}</td><td class="num">{b}</td></tr>' for a,b in m)+'</tbody><tfoot><tr><th scope="row">Total</th><td class="num">90</td></tr></tfoot></table></div>'+before(d,prev)+after(d,s)+'</div></div></section>'
    o+=''.join(page(d,i,p) for i,p in enumerate(d['pages']))+'</main>\n'+FOOT
    open(R+fname(d),'w').write(o);return len(o)
CAST=open('castcap.txt').read().strip() if os.path.exists('castcap.txt') else ''
if __name__=='__main__':
    miss=[pid(d,i,j) for d in LS for i,p in enumerate(d['pages']) for j,x in enumerate(p['p']) if not x['src'] and not os.path.exists(f'raw/{pid(d,i,j)}.png')]
    n=[(bool(x['src'])) for d in LS for p in d['pages'] for x in p['p']];print(len(LS),'lessons',len(n),'pictures',sum(n),'reused; missing',miss)
    used={pid(d,i,j) for d in LS for i,p in enumerate(d['pages']) for j,x in enumerate(p['p']) if not x['src']}
    print('unused',[f[:-4] for f in os.listdir('raw') if f[:-4] not in used and f!='cast.png'])
    print('register not used',[f for f in os.listdir(P) if f[:-4] not in {x['src'] for d in LS for p in d['pages'] for x in p['p']}])
    if not miss and os.path.exists('raw/cast.png'):
        for k in range(len(LS)):print(fname(LS[k]),round(lesson(k)/1e6,2))
