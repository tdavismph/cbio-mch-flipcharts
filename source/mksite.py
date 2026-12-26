import re,os,json
from build import *
C='/home/claude/tdavismph/cbio-cmd-flipcharts/'
s=open(C+'index.html').read()
a=s.index('<header>');css=s[:a].replace('CMD Care Group Flipcharts','CBIO+ MCH Care Group Flipcharts').replace('--navy:#1f2a4d','--navy:#17433f').replace('--navy:#0e1326','--navy:#0d2624')
W={2:'Two',3:'Three',4:'Four'}
li=lambda d:f'<li><span class="n">{d["n"]}</span><span class="t"><a href="{fname(d)}">{t(d["title"])}</a><span>{W[len(d["pages"])]} picture pages</span></span><span class="tag">Draft</span></li>'
G=[('Lessons on pregnancy',range(2,6)),('Lessons on birth and the first month',range(6,9)),('Lessons on the infant from one to five months',range(9,14)),('Lessons on the child from six to 23 months',range(14,19))]
o=css+f'''<header><div class="wrap"><p class="eyebrow">CBIO+ Mother and Child Health</p><h1>Mother and Child Health: Care Group Flipcharts</h1><p class="sub">Tablet flipcharts for the two introductory lessons and the 17 monthly group lessons, in the order in which a family needs them: from early pregnancy to the child's second birthday. Each lesson opens as one file that works offline once loaded.</p></div></header>
<main class="wrap"><p class="draft">{DR}</p>
<h2>Introductory lessons (for Care Group Volunteers only)</h2><ol>{''.join(li(d) for d in LS[:2])}</ol>
'''+'\n'.join(f'<h2>{g}</h2><ol>{"".join(li(LS[k]) for k in r)}</ol>' for g,r in G)+'''
<h2>Picture review</h2><p class="note"><a href="review/index.html">All 156 pictures for every lesson on one page, at full size</a>, with their captions, for checking.</p>
<p class="note">The home visits that go with these lessons run in the CBIO+ MCH Register, which carries its own counseling pages.</p></main>
<script>try{if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js").catch(function(){});}catch(e){}</script>
</body></html>
'''
open(R+'index.html','w').write(o)
sw=open(C+'sw.js').read()
i=sw.index('const FILES');j=sw.index('];',i)+2
sw=sw[:i]+'const FILES = '+json.dumps(['index.html']+[fname(d) for d in LS],indent=1)+';'+sw[j:]
sw=sw.replace('cmd-flipcharts-','mch-flipcharts-').replace('or by the CMD Register (same web address), which\n// registers it while the tablet has a connection.','or by the MCH Register (same web address), if it is\n// later set to register it while the tablet has a connection.')
open(R+'sw.js','w').write(sw)
rv=open(C+'review/index.html').read();rc=rv[:rv.index('</head>')]
os.makedirs(R+'review/pics',exist_ok=True);b='';nav=''
for d in LS:
    n=d['n'];nav+=f'<a href="#l{n}">{n}</a>';b+=f'<section id="l{n}"><h2>Lesson {n}: {t(d["title"])}</h2>'
    for pi,p in enumerate(d['pages']):
        for k,x in enumerate(p['p']):
            i=pid(d,pi,k);open(R+f'review/pics/{i}.jpg','wb').write(jpg(i,x['src']))
            bd={'no':'<span class="badge no">✗</span>','yes':'<span class="badge yes">✓</span>',None:''}[x['badge']]
            b+=f'<figure><a class="pic" href="pics/{i}.jpg" target="_blank" rel="noopener"><img loading="lazy" src="pics/{i}.jpg" width="1024" height="571" alt="Picture {i}">{bd}</a><figcaption><b>{i}</b>{t(x["cap"])}{" <span class=pend>(from the MCH Register)</span>" if x["src"] else ""}</figcaption></figure>'
    b+='</section>'
open(R+'review/index.html','w').write(rc+f'</head><body><header><h1>MCH flipchart pictures for review</h1><nav>{nav}</nav><p class="note">{DR} Tap a picture to open it on its own.</p></header><main>{b}</main></body></html>')
open(R+'README.md','w').write(f'''# CBIO+ MCH Care Group Flipcharts

Tablet flipcharts for the CBIO+ mother and child health Care Group lessons: two introductory lessons for Care Group Volunteers (A and B) and 17 monthly group lessons, from early pregnancy to the child's second birthday.

**Status:** {DR} Text in square brackets marks what must be adapted or reviewed for the project area.

- `index.html`: list of lessons.
- `lesson-*.html`: one self-contained flipchart per lesson, with the full 90-minute lesson plan on the text side of the cover. Pictures, fonts and script are embedded, so each file works offline once opened.
- `review/`: every picture with its caption, for checking. `review/cast.jpg` is the reference sheet used to keep the characters the same.
- `source/`: the lesson text (`lessons-a-to-8.txt`, `lessons-9-to-17.txt`) and the scripts that build the flipcharts from it.

Pictures: 30 are from the CBIO+ MCH Register and 126 were drawn for these lessons in December 2026 with an AI image model (ElevenLabs, Gemini Nano Banana 2.1). The lesson format follows the CBIO+ CMD flipcharts.

**Offline use.** `sw.js` stores the index and all lessons on the tablet the first time any page of this site is opened with a connection. If a lesson file is added or renamed, add it to the list in `sw.js` and raise `VERSION`.
''')
import shutil
os.makedirs(R+'source',exist_ok=True)
for a,c in (('content/a.txt','lessons-a-to-8.txt'),('content/b.txt','lessons-9-to-17.txt'),('build.py','build.py'),('mksite.py','mksite.py'),('castcap.txt','castcap.txt')):shutil.copy(a,R+'source/'+c)
