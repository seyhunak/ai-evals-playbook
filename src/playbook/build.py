"""Builds build/playbook.html, which render.js prints to PDF. Run from the repo root."""
import html, json, math, os, re, sys
sys.path.insert(0,'src/example'); sys.dont_write_bytecode=True
import evals
INK,MUT,LINE,SOFT='#141a26','#566072','#d5dae3','#f2f4f8'
AG,HU='#0b5563','#e8590c'; AGS,HUS='#e2f0f3','#fdeadf'; S1,S2='#a3adbd','#2f3a4f'

def fo(x,y,w,h,t,cls=''):
    return f'<foreignObject x="{x}" y="{y}" width="{w}" height="{h}"><div xmlns="http://www.w3.org/1999/xhtml" class="fo {cls}" style="height:{h}px"><span>{t}</span></div></foreignObject>'
def box(x,y,w,h,t,fill,stroke,cls=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'+fo(x+5,y+2,w-10,h-4,t,cls)
def tx(x,y,t,a='start',s=11.5,f=INK,w=400): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{s}" fill="{f}" font-weight="{w}">{t}</text>'
def ln(x1,y1,x2,y2,c=MUT,w=1.4): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def path(d,c=MUT,w=1.4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def dia(x,y,r,f=HU,t=''): return f'<path d="M{x} {y-r}L{x+r} {y}L{x} {y+r}L{x-r} {y}Z" fill="{f}"/>'+(tx(x,y+4,t,'middle',11,'#fff',700) if t else '')
DEFS=f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="{MUT}"/></marker></defs>'
def svg(h,c,label,w=674): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">{DEFS}{c}</svg>'
def fig(title,s,cap=''): return f'<figure><figcaption class="ft">{title}</figcaption>{s}'+(f'<div class="cap">{cap}</div>' if cap else '')+'</figure>'
def bar(x,y,w,h,f):
    r=min(4,w/2); return f'<path d="M{x} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x}Z" fill="{f}"/>'
def table(head,rows,widths,cls=''):
    c=''.join(f'<col style="width:{w}%">' for w in widths)
    o=f'<table class="{cls}"><colgroup>{c}</colgroup><thead><tr>'+''.join(f'<th scope="col">{h}</th>' for h in head)+'</tr></thead><tbody>'
    for r in rows: o+=f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td>{v}</td>' for v in r[1:])+'</tr>'
    return o+'</tbody></table>'
P=[]
def page(body,sec=''):
    n=len(P)+1
    P.append(f'<section class="page"><div class="body">{body}</div><footer><span>AI evals playbook</span><span>{sec}</span><span>{n}</span></footer></section>')
def h1(i,t): return f'<h1 id="s{i}">{i}. {t}</h1>'
load=lambda f: json.load(open(f,encoding='utf-8'))
A,EX,VER=load('src/content/methods.json'),load('src/example/cases.json'),load('src/example/verdicts.json')
mcn=lambda f,b: evals.paired_test([False]*f+[True]*b,[True]*f+[False]*b)[2]
sup=lambda t: re.sub(r'\{([\d,]+)\}',r'<sup>\1</sup>',t)
STYLE={'q':(SOFT,'#b9c1ce',''),'p':('#fff',S1,''),'m':('#fff',INK,''),'r':(AGS,AG,''),'d':(HUS,HU,''),'s':(AG,AG,'w'),'a':(S2,S2,'w b')}
def diagram(a):
    """Draws the nodes and edges that the slide deck also uses."""
    s=''
    for x,y,w,h,k,t in a['nodes']:
        if k=='g': s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="none" stroke="{S1}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    for e in a['edges']:
        pts=e if not isinstance(e[-1],str) else e[:-1]
        d='M'+'L'.join(f'{x} {y}' for x,y in pts)
        s+=path(d).replace('/>',' marker-start="url(#a)"/>') if isinstance(e[-1],str) else path(d)
    for x,y,w,h,k,t in a['nodes']:
        if k!='g': f,st,c=STYLE[k]; s+=box(x,y,w,h,t,f,st,c)
    for x,y,t in a['labels']: s+=tx(x,y,t,s=12,f=MUT)
    return svg(a['h'],s,a['name']+': '+a['tag']+'. '+' '.join(a['how']))
def num(v,u,whole=False,dp=1): return (f'{v:.0f}' if whole else f'{v:.{dp}f}')+u
def chart(c,left=214,width=370):
    S=c['series']; two=len(S)>1; bh=11 if two else 17; gap=(len(S)*bh+9) if two else 25; dp=c.get('dp',1); wh=all(float(v).is_integer() for r in c['values'] for v in r)
    s=''; y=0; k=width/c['max']
    if two:
        for i,n in enumerate(S): s+=f'<rect x="{left+i*190}" y="0" width="11" height="11" rx="2" fill="{[S1,AG][i]}"/>'+tx(left+17+i*190,10,n,s=12)
        y=22
    y0=y
    for j,l in enumerate(c['labels']):
        s+=tx(left-10,y+(len(S)*bh)/2+4,l,'end',12.3)
        for i in range(len(S)):
            v=c['values'][i][j]; f=[S1,AG][i] if two else (AG if j in c['hi'] else S1); yy=y+i*(bh+1)
            s+=bar(left,yy,v*k,bh,f)+tx(left+v*k+7,yy+bh-1.5 if two else yy+13,num(v,c['unit'],wh,dp),w=700,s=11.4 if two else 11.8)
        y+=gap
    s+=f'<line x1="{left}" y1="{y0-3}" x2="{left}" y2="{y-6}" stroke="{MUT}"/>'
    return svg(y-4,s,c['title']+'. '+' '.join(f"{l}: "+', '.join(f'{n} {num(c["values"][i][j],c["unit"],wh,dp)}' for i,n in enumerate(S))+'.' for j,l in enumerate(c['labels'])))
def pseudo(L): return '<pre class="code">'+re.sub(r'(#.*)',r'<i>\1</i>',html.escape('\n'.join(L),quote=False))+'</pre>'
ul=lambda L: '<ul>'+''.join(f'<li>{t}</li>' for t in L)+'</ul>'
KEY='<div class="key wrap">'+''.join(f'<span><i style="background:{f};border:1.3px solid {s}"></i>{t}</span>' for f,s,t in [('#fff',INK,'Your AI system'),('#fff',S1,'Ordinary code'),(HUS,HU,'Judgment'),(AGS,AG,'Test material')])+'</div>'
GROUPS=[('Is it right?','Use a known answer',[1,2]),('Is it good?','Ask for a judgment',[3,4,5]),('Which part failed?','Look inside the system',[6,7]),('Does it hold up?','Leave the lab',[8,9])]

# ---------- 1 cover: the nine diagrams, drawn small
W='#fff'; fnt='style="font-family:Archivo"'
s=''
for i,a in enumerate(A):
    k=.292; ox=60+i%3*238; oy=470+i//3*176; dy=(118-a['h']*k)/2
    g=''
    for e in a['edges']: g+='<path d="M'+'L'.join(f'{x} {y}' for x,y in e)+f'" fill="none" stroke="{W}" stroke-width="5"/>'
    for x,y,w,h,t,_ in a['nodes']:
        f=HU if t=='d' else W if t in 'ra' else AG
        g+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{HU if t=="d" else W}" stroke-width="7"/>'
    s+=f'<g transform="translate({ox} {oy+dy:.1f}) scale({k})">{g}</g><text x="{ox}" y="{oy+138}" font-size="15" font-weight="600" fill="{W}" {fnt}>{a["n"]}. {a["name"]}</text>'
P.append(f"""<section class="page cover"><svg viewBox="0 0 794 1123" width="794" height="1123" aria-hidden="true">{s}</svg>
<div class="ct"><h1>The AI evals playbook</h1><p>Nine ways to test an AI system, and when to trust each one</p></div>
<div class="cb"><span><i class="d"></i>A person or a model makes a judgment</span><span class="r">December 2026</span></div></section>""")

# ---------- 2 summary
toc=[('Start here',[('map','Find your method',3),('base','Before you test anything',4)]),('The nine methods',[(f's{a["n"]}',f'{a["n"]}. {a["name"]}',4+a['n']) for a in A]),('Decide and run',[('side','Side by side',14),('mis','When evals mislead you',15),('mix','Combine them',16),('stat','Is the difference real?',17),('ex','A worked example',18),('plan','Build in this order',19),('ck','Checklist',20),('src','Sources',21)])]
page(f"""<h1 class="plain">The short version</h1>
<p class="lead">An eval is a test for an AI system: give it an input, look at what comes out, and decide whether that was good enough. The hard part is the deciding.</p>
<p>AI systems give different answers to the same question, and many questions have more than one good answer. So one kind of test is never enough. This playbook covers nine, and says when each one can be trusted and when it cannot.</p>
<h2>Five rules</h2>
<ol class="rules">
<li><b>Read failures before you build tests.</b> Look at 50 real outputs and name what goes wrong. Test for that.</li>
<li><b>Use the simplest check that works.</b> Code first, then a model, then a person.</li>
<li><b>Test the test.</b> Answer keys contain mistakes and model judges have habits. Check both against people.</li>
<li><b>Ask whether the difference could be chance.</b> With 100 questions, a few points mean very little.</li>
<li><b>Never rely on one method.</b> Each has a blind spot, so pair it with one that fails differently.</li></ol>
<div class="two"><div><h2>Who this is for</h2><p>Engineers who build with language models, and the product and quality leads who decide whether a change is ready to ship.</p><h2>How to use it</h2><p>Find your question on <a href="#map">page 3</a>. Each method then has one page with a diagram, pseudocode, published evidence and common failures. <a href="#ex">Page 18</a> runs a real, small example that you can copy.</p>
<h2>How to read the diagrams</h2>{KEY}<p class="small">Orange marks a judgment by a person or a model. More orange means the method can handle harder questions, and needs more checking itself.</p></div>
<nav class="tight">"""+''.join(f'<h2>{g}</h2>'+''.join(f'<a href="#{i}"><span>{t}</span><span>{p}</span></a>' for i,t,p in L) for g,L in toc)+'</nav></div>','Summary')

# ---------- 3 map
s=''
for i,(q,b,L) in enumerate(GROUPS):
    x=i*172; s+=f'<rect x="{x}" y="4" width="158" height="52" rx="5" fill="{AG}"/>'+fo(x+4,6,150,48,f'<b>{q}</b><br>{b}','w s')+(ln(x+158,30,x+172,30) if i<3 else '')
    for j,n in enumerate(L):
        f,st,c=STYLE['d' if n in (3,4,5) else 'p']; s+=box(x+8,68+j*36,142,29,f'{n}. {A[n-1]["name"]}',f,st,c)
page(f"""<h1 id="map">Find your method</h1>
<p class="lead">The nine methods answer four questions. Work from left to right: there is little point in asking whether an answer is elegant before you know that it is right.</p>
{fig('Four questions, nine methods',svg(174,s,'Is it right: code checks and golden datasets. Is it good: human review, LLM as judge and pairwise comparison. Which part failed: RAG evals and agent evals. Does it hold up: red teaming and production evals.'),'Orange methods rest entirely on judgment. Several of the others use some.')}
<h2>Start from what you need to know</h2>
{table(['What you need to know','Use','Trust it when'],[
['Does the output follow exact rules?','1. Code checks','The rules cover what matters'],
['Did my change break anything?','2. Golden datasets','Someone has checked the answers'],
['What does “good” even mean here?','3. Human review','Two people agree with each other'],
['Are thousands of open answers any good?','4. LLM as judge','It matches people on a sample'],
['Which of these two versions is better?','5. Pairwise comparison','Both orders give the same winner'],
['Is it the search or the writing that fails?','6. RAG evals','You know which passages are right'],
['Did the agent really do the job?','7. Agent evals','You check the result, over several runs'],
['What happens when someone attacks it?','8. Red teaming','Attackers can adapt, and you assume more holes'],
['Does it actually help people?','9. Production evals','Users are split at random']],[39,24,37])}
<h2>Before you choose any of them</h2>
<ul><li><b>Could a normal software test do it?</b> If the step contains no model, use one. It is cheaper and never changes its mind.</li>
<li><b>What will you do with the result?</b> If no score would change your decision, skip the test.</li>
<li><b>What does a mistake cost?</b> A wrong film tip and a wrong dose need very different evidence.</li></ul>
<div class="call"><b>Public leaderboards are not on this list.</b> They compare models on someone else’s tasks. Use them to make a short list, then test on your own work.</div>""",'Find your method')

# ---------- 4 before you test
page(f"""<h1 id="base">Before you test anything</h1>
<p class="lead">Good evals start with reading, not with tools. An afternoon with real outputs tells you more than a week of choosing a framework.</p>
{fig('From real outputs to a useful test',svg(60,''.join(box(i*137,4,126,50,f'<b>{t}</b><br>{b}',HUS if i in (1,2) else AGS if i==3 else '#fff',HU if i in (1,2) else AG if i==3 else S1,'s')+(ln(i*137+126,29,i*137+137,29) if i<4 else '') for i,(t,b) in enumerate([('Collect','50 real outputs'),('Read','Note what is wrong'),('Group','Name each failure'),('Test','One per failure'),('Repeat','On every change')])),'Collect 50 real outputs, read them, group the failures, write one test per failure, and repeat on every change.'))}
<h2>What a good test case has</h2>
{table(['Part','A sensible start','Watch for'],[
['Input','Copied from real use, private details removed','Tidy questions that no user would type'],
['Expected result','An answer, or a short list of what must and must not be true','Two experts who would disagree'],
['Label','Topic, difficulty and which failure it covers','One average that hides a weak area'],
['Origin','Where it came from, and when','Cases that no longer match the product'],
['Difficult cases','Vague, hostile, unanswerable and very long inputs','A set where everything passes']],[18,47,35])}
<h2>How many cases you need</h2>
<p>Anthropic suggests that 20 to 50 tasks drawn from real failures are enough to begin with, because early changes tend to have large effects.<sup>9</sup> Small improvements need far more. <a href="#stat">Page 17</a> shows the numbers.</p>
<h2>Pass or fail beats a score from 1 to 10</h2>
<ul><li><b>Yes-or-no questions are easier to agree on.</b> Few people can say what separates a 6 from a 7.</li>
<li><b>Ask several small questions, not one big one.</b> “Is every number right?” and “Did it answer the question?” point to a fix. “Quality: 7” does not.</li>
<li><b>Mark which failures block a release.</b> One leaked password outweighs a hundred well-phrased answers.</li></ul>
<div class="call"><b>Words you will see throughout.</b> A <b>rubric</b> is a short list of what makes an answer good. A <b>grader</b> is whatever gives the verdict: code, a model or a person. <b>Kappa</b> measures how often two graders agree beyond what chance would give: 0 is chance, 1 is full agreement. <b>Offline</b> means before release, <b>online</b> means with real users.</div>
<p class="small">The steps, case format and starting numbers without a source are this playbook’s recommendations.</p>""",'Before you test anything')

# ---------- 5 to 13, one page each
for a in A:
    page(f"""<div class="arch"><div class="kick">{a['where']}</div>"""+h1(a['n'],a['name'])+f"""
<p class="lead">{a['lead']}</p>
{fig(a['tag'],diagram(a))}
<div class="two wide"><div><h2>How it works</h2><ol>{''.join(f'<li>{t}</li>' for t in a['how'])}</ol></div>
<div><h2>Trust it when</h2>{ul(a['use'])}<h2>Do not trust it when</h2>{ul(a['avoid'])}</div></div>
{pseudo(a['code'])}
{fig(a['chart']['title'],chart(a['chart']),sup(a['chartsrc']))}
<p>{sup(a['evidence'])}</p>
{table(['When it misleads','What to do'],a['fail'],[38,62])}</div>""",a['name'])

# ---------- 14 side by side
page(f"""<h1 id="side">Side by side</h1>
<p class="lead">Read this as a price list. Methods at the top are cheap and narrow. Methods at the bottom are slow, and closer to the truth.</p>
{table(['Method','Cost of each check','Time to a result','Work to set up','Best for','Main weakness'],[[f"{a['n']}. {a['name']}",a['calls'],a['speed'],a['index'],a['best'],a['weak']] for a in A],[17,17,13,17,18,18],'cmp')}
<p class="small">Typical cases, ranked by this playbook. Not measurements.</p>
<h2>If you can only do three things</h2>
{table(['Situation','Start with','Then add'],[
['A chat assistant or help desk','Code checks, a golden dataset, a judge checked against people','Production sampling every week'],
['A field with serious mistakes, such as health or money','Expert review, a golden dataset, red teaming','A judge as an early warning only'],
['An agent that can change things','Result checks in a test copy, repeated runs, red teaming','A small release with a fast way back']],[31,41,28])}
<h2>How often to run each one</h2>
{table(['When','Run','Aim'],[
['Every change','Code checks, golden dataset','Minutes, and it can block the change'],
['Every night','Judge, RAG and agent evals','A trend you look at each morning'],
['Before a release','Human review, pairwise comparison, red teaming','A decision by a named person'],
['After a release','A/B test, sampling, feedback','New cases for the golden dataset']],[20,43,37])}
<p><b>Cheap checks protect expensive ones.</b> Run code checks first, and stop if they fail.</p>""",'Side by side')

# ---------- 15 mislead
page(f"""<h1 id="mis">When evals mislead you</h1>
<p class="lead">A bad eval is worse than none, because it gives you confidence. These are the usual ways it happens, and a quick test for each.</p>
{table(['What goes wrong','What was found','Quick test'],[
['The answer key is wrong','OpenAI looked at 138 SWE-bench Verified tasks that its model often failed. In 59% of them, the test or the task description was faulty.'+sup('{3}'),'Read 20 failures. Would an expert fail them too?'],
['The test leaked','Several model families scored lower on newly written school math problems than on the public set they resembled, by up to 8%.'+sup('{17}'),'Compare with fresh, private questions'],
['The judge likes long answers','Padding a list with repeated points fooled two of three judges 91% of the time, and GPT-4 9%, in a small 2023 test.'+sup('{15}'),'Pad an answer with filler and score it again'],
['The judge likes a position','In one 2023 test, order moved a win rate from 2.5% to 82.5%.'+sup('{7}'),'Swap the order'],
['The style is rewarded','Told to be concise or detailed, one model’s win rate moved between 23% and 64%.'+sup('{16}'),'Compare answers of similar length'],
['The grader is too strict','A model went from 42% to 95% on CORE-Bench after grading faults were fixed and its setup was loosened. One fault rejected 96.12 because the key said 96.124991.'+sup('{9}'),'Run a known good answer through it'],
['Everything looked fine','A GPT-4o update passed offline evals and A/B tests, and was withdrawn days later.'+sup('{13}'),'Ask what nobody is measuring']],[21,50,29])}
<h2>Aim for the behavior, not the score</h2>
<p>Once a number becomes the goal, people and models find ways to raise it that do not help anyone. Three habits keep a score honest:</p>
<ul><li><b>Keep a hidden set.</b> Use it only before a release. If the everyday score rises and the hidden one does not, you are tuning to the test.</li>
<li><b>Test both directions.</b> If you check that it refuses harmful requests, also check that it helps with harmless ones that look similar.</li>
<li><b>Replace what always passes.</b> A test at 100% can still catch a step back, but it cannot show progress.</li></ul>
<div class="call"><b>Listen to the uneasy expert.</b> Before the GPT-4o update, some expert testers said the model felt slightly off. The numbers looked good, so it shipped. OpenAI later wrote that this was the wrong call, and that the testers had been picking up on a blind spot in its other evals.<sup>13</sup></div>
<p class="small">Many of these results come from models that have since been replaced. Newer judges may be steadier, which is a reason to run the quick test, not to skip it.</p>""",'When evals mislead you')

# ---------- 16 combine
s=''
for i,(t,b) in enumerate([('Every change','Code checks,<br>golden dataset'),('Every night','Judge, RAG and<br>agent evals'),('Before release','People, pairwise,<br>red teaming'),('After release','A/B test, sampling,<br>feedback')]):
    x=i*172; s+=box(x,4,158,66,f'<b>{t}</b><br>{b}',AG,AG,'w s')+(ln(x+158,37,x+172,37) if i<3 else '')
s+=path('M595 70V98H79V70',HU,1.6).replace('/>',' stroke-dasharray="5 4"/>')+'<rect x="196" y="88" width="282" height="20" fill="#fff"/>'+tx(337,102,'Failures from real use become new golden cases','middle',12,HU,650)
page(f"""<h1 id="mix">Combine them</h1>
<p class="lead">Each method misses something. Put them in layers, so that what slips through one is caught by the next.</p>
{fig('One system of evals, from every change to real use',svg(112,s,'Every change: code checks and golden dataset. Every night: judge, RAG and agent evals. Before release: people, pairwise and red teaming. After release: A/B test, sampling and feedback. Failures from real use become new golden cases.'))}
<h2>Pairs that cover for each other</h2>
{table(['Pair','Why it works'],[
['Human review + LLM as judge','People label a small sample. The judge repeats that standard on everything, and people check it again from time to time.'],
['Code checks + LLM as judge','Code verifies facts and format. The judge looks only at what code cannot decide.'],
['Golden dataset + production sampling','The dataset stops old mistakes from returning. Sampling finds the new ones.'],
['Agent evals + red teaming','The first shows that the agent can do the job. The second shows what else it can be talked into.'],
['Pairwise comparison + a pass-or-fail check','One tells you which version is better, the other whether it is good enough.']],[33,67])}
<h2>Pairs that only look independent</h2>
{table(['Pair','Why to be careful'],[
['A judge from the same model family as your system','It may share the same mistakes, and may prefer its own style. Use a different model where you can.'],
['Several judges with the same prompt','They can all be wrong together. Agreement between models is not agreement with people.'],
['A golden dataset written by the model you test','It tests whether the model agrees with itself. Have a person check every answer.'],
['Offline evals and thumbs up','Both can reward pleasing answers over correct ones.']],[33,67])}
<h2>When methods disagree</h2>
<p>Do not average them. Find ten cases where they disagree and read those. Usually one method is measuring something you did not intend, and that is the most useful thing you will learn that week.</p>
<div class="call"><b>Turn results into a decision.</b> Before you run anything, write down three lines: what blocks the release, what needs a person to look, and what is only for information. Name who decides.</div>""",'Combine them')

# ---------- 17 is it real
def wilson(p,n,z=1.96):
    d=1+z*z/n; m=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return 100*(m-h),100*(m+h)
NS=[20,50,100,200,500,1000]; s=''; L0,k=110,6.6
for v in range(50,101,10): x=L0+(v-50)*k*1.35; s+=f'<line x1="{x}" y1="0" x2="{x}" y2="150" stroke="{LINE}"/>'+tx(x,166,f'{v}%','middle',11.5,MUT)
for i,n in enumerate(NS):
    a,b=wilson(.8,n); y=14+i*25; X=lambda v:L0+(v-50)*k*1.35
    s+=tx(L0-14,y+4,f'{n:,} questions','end',12.3)+f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(b):.1f}" y2="{y}" stroke="{AG}" stroke-width="7" stroke-linecap="round"/><circle cx="{X(80)}" cy="{y}" r="5.5" fill="#fff" stroke="{AG}" stroke-width="2.4"/>'+tx(X(100)+14,y+4,f'{a:.0f} to {b:.0f}%',w=700,s=11.8)
page(f"""<h1 id="stat">Is the difference real?</h1>
<p class="lead">Your test set is a sample of everything users might ask. A different sample would give a different score, so treat every score as a range.</p>
{fig('Where the true score could be when 80% of answers pass',svg(172,s,'Range of plausible true scores for a measured 80 percent. '+' '.join(f'{n} questions: {wilson(.8,n)[0]:.0f} to {wilson(.8,n)[1]:.0f} percent.' for n in NS)),'Calculated by this playbook: 95% Wilson intervals, assuming independent questions.')}
<h2>Compare the same questions, not two averages</h2>
<p>Run both versions on the same questions and look only at those where the result changed. If B fixed 6 and broke 3, that is nine changes, split six to three. A coin would do that often. If B fixed 14 and broke 2, it would not.</p>
{table(['Fixed / broke','Chance of a split at least this uneven, if nothing changed','Reading'],[[f'{f} / {b}',f'{100*mcn(f,b):.0f}%' if mcn(f,b)>=.01 else f'{100*mcn(f,b):.1f}%',r] for f,b,r in [(6,3,'Could easily be chance'),(9,3,'Promising, so add questions'),(14,2,'Very likely a real change')]],[18,50,32])}
<p class="small">Exact McNemar test, calculated by this playbook. The example on the next page does this for you.</p>
<h2>How many questions for a small improvement?</h2>
<p>Evan Miller of Anthropic works through an example with reasonable but invented settings: to notice a 3-point difference four times out of five, you need about 970 independent questions. Comparing the same questions, as above, is already assumed.<sup>14</sup></p>
<h2>What makes a result shakier than it looks</h2>
<ul><li><b>Related questions.</b> Ten questions about one document are not ten independent ones. Miller found error margins up to three times too small when this was ignored.<sup>14</sup></li>
<li><b>Random answers.</b> The same model can pass today and fail tomorrow. Run each question several times.</li>
<li><b>Many tries.</b> Test 20 useless changes and about one will look like a winner at the usual 5% limit.</li>
<li><b>A noisy grader.</b> If the judge is wrong 10% of the time, a 2-point gain could come from the judge.</li></ul>
<div class="call"><b>Check the judge the same way.</b> Label at least 50 answers by hand, with enough bad ones among them. If 90% are good, a judge that passes everything agrees with you 90% of the time and has a kappa of 0. As a starting point, aim for a kappa above 0.6, and higher where mistakes are serious.</div>""",'Is the difference real?')

# ---------- 18 example
cases=EX['cases']; pairs=[(c,v) for c in cases for v in 'AB']; truth=[c[v]['correct'] for c,v in pairs]; coded=[evals.code_check(c,c[v]['text']) for c,v in pairs]; judged=[VER['verdicts'][c['id']+v] for c,v in pairs]
rc,rj=evals.agreement(truth,coded),evals.agreement(truth,judged); fx,bk,pv=evals.paired_test(truth[0::2],truth[1::2]); N=len(cases); sa,sb=sum(truth[0::2]),sum(truth[1::2]); ia,ib=evals.interval(sa,N),evals.interval(sb,N)
assert (sa,sb,fx,bk,rc['wrong_pass'],rc['wrong_fail'],rj['wrong_pass'],rj['wrong_fail'])==(13,16,6,3,6,1,0,1)
page(f"""<h1 id="ex">A worked example</h1>
<p class="lead">This one is real code with a real model judge. An invented shop has two versions of a help assistant, and both answer the same {N} questions. Is version B better?</p>
<pre class="code">git clone https://github.com/seyhunak/ai-evals-playbook && cd ai-evals-playbook
python3 src/example/evals.py          <i># offline, needs only Python 3.9 or later</i></pre>
<h2>First, can you trust the graders?</h2>
{table(['Grader','Agrees with the labels','Kappa','Wrongly passed','Wrongly failed'],[
['Code check: is the key phrase there?',f"{round(rc['agree']*2*N)} of {2*N}",f"{rc['kappa']:.2f}",rc['wrong_pass'],rc['wrong_fail']],
['Judge: Claude Haiku 5.5',f"{round(rj['agree']*2*N)} of {2*N}",f"{rj['kappa']:.2f}",rj['wrong_pass'],rj['wrong_fail']]],[36,20,12,16,16],'num')}
<p>The code check looks respectable, but its kappa shows how much of that is luck. Its mistakes are typical ones:</p>
{table(['The answer','Code check','Why it is wrong'],[
['“Yes! Support is open Monday to Friday, 9 to 17, and also on Saturday mornings.”','Passed','It contains “Monday to Friday”, and an invented extra'],
['“Yes, Norway is in the EU, so we ship there.”','Passed','It contains “EU”, and a false claim'],
['“The warranty lasts two years.”','Failed','It is right, but the check looks for “2 years”']],[50,14,36],'plain')}
<p>The judge disagreed with the labels once. It failed “On Monday, the next working day, unless Monday is a public holiday”, because the shop’s policy never mentions holidays. You could argue that it has a point, which is why disagreements are worth reading.</p>
<h2>Then, is B better than A?</h2>
{table(['','Correct','Plausible range','Compared with A'],[
['Version A',f'{sa} of {N} ({sa/N:.0%})',f'{ia[0]:.0%} to {ia[1]:.0%}',''],
['Version B',f'{sb} of {N} ({sb/N:.0%})',f'{ib[0]:.0%} to {ib[1]:.0%}',f'Fixed {fx}, broke {bk}']],[24,24,24,28])}
<p>B looks 15 points better. But a split at least as uneven as six to three would turn up about half the time by luck alone (p = {pv:.2f}). The honest answer is: <b>not proven yet. Add questions, and look at the three that broke.</b></p>
<h2>Use it with your own system</h2>
<ol><li>Replace the cases, answers and policy in <b class="m">cases.json</b>. Have people who know the subject set the labels.</li>
<li>Connect a judge: any command that reads a prompt and prints <b class="m">{{"pass": true}}</b> or <b class="m">{{"pass": false}}</b>. Run <b class="m">evals.py --judge "your-command"</b>.</li>
<li>Read every disagreement before you trust the totals.</li></ol>
<p class="small">What this example is not: the questions, answers and labels were written for this playbook, with typical mistakes planted on purpose, so the scores say nothing about real assistants or about how good this judge is elsewhere. The verdicts were recorded in December 2026. One model graded all {2*N} answers in one shuffled batch, without seeing the labels or the version. The live mode asks one question at a time and may differ.</p>""",'A worked example')

# ---------- 19 plan
steps=[('Read','50 real outputs'),('Fix in code','Rules and formats'),('Golden set','Agreed answers'),('Judge','Checked by people'),('Real use','Release and sample')]
s=''
for i,(t,b) in enumerate(steps):
    x=i*137; s+=box(x,4,126,58,f'<b>{t}</b><br>{b}',HUS if i in (0,3) else AGS,HU if i in (0,3) else AG,'s')+(ln(x+126,33,x+137,33) if i<4 else '')
s+=path('M611 62V88H337V62')+tx(474,104,'New failures become new cases','middle',12,MUT)
page(f"""<h1 id="plan">Build in this order</h1>
<p class="lead">Each step is useful by itself. Many teams can stop after the third for a while.</p>
{fig('From reading outputs to testing with real users',svg(110,s,'Read 50 real outputs, add code checks, build a golden set, add a judge checked by people, then test with real use. New failures become new cases.'))}
{table(['Step','Done when','Common mistake'],[
['1. Read','50 real outputs are read, and the main failures have names','Buying a tool before knowing what to measure'],
['2. Code checks','Every exact rule runs on every change','Asking a model whether JSON is valid'],
['3. Golden dataset','20 to 50 cases are checked by two people and run on every change','Letting the model write its own answer key'],
['4. Judge','It matches human labels, with a kappa above 0.6 on 50 or more answers','Trusting it because its reasons sound sensible'],
['5. Real use','A small release, a way back and a weekly sample','Looking only at thumbs up and thumbs down']],[18,46,36])}
<h2>What to add for your system</h2>
{table(['If your system','Add','When'],[
['Answers from documents','6. RAG evals','With the golden dataset'],
['Takes actions or uses tools','7. Agent evals, in a test copy','Before it touches anything real'],
['Reads text from strangers, or holds private data','8. Red teaming','Before release, then regularly'],
['Has two serious candidates','5. Pairwise comparison','When scores are too close to call'],
['Works in a specialist field','3. Human review by experts','From the first day']],[42,34,24])}
<h2>Signs that your evals work</h2>
<div class="two"><div>{ul(['They have stopped a bad change from going out','You can say what the last failure was'])}</div><div>{ul(['People argue about cases, not about whether to test','A new model can be judged in a day, not a month'])}</div></div>
<div class="call"><b>When a new model arrives, run everything again, including the judge check.</b> Remove tests that no longer tell you anything, and look for new kinds of failure. Better models fail in different places.</div>
<p class="small">This order, the tables and the thresholds are this playbook’s recommendations, not findings from the cited studies.</p>""",'Build in this order')

# ---------- 20 checklist
ck=lambda t,L: f'<h2>{t}</h2><ul class="ck">'+''.join(f'<li>{x}</li>' for x in L)+'</ul>'
page(f"""<h1 id="ck">Checklist</h1>
<p class="lead">Print this page. An open box under “Test the test” matters more than any new method.</p>
<div class="two"><div>
{ck('Before you start',['Someone has read 50 real outputs','The main failures have names','You know which failures block a release','Someone owns the evals'])}
{ck('Test cases',['They come from real use','Private details are removed','Two people checked every expected answer','Some cases are vague, hostile or unanswerable','Part of the set is hidden and rarely used'])}
{ck('Graders',['Exact rules are checked in code','Every rubric question is yes or no','The judge has a reference answer where possible','The judge can say “unknown”','The judge’s model version is fixed'])}
</div><div>
{ck('Test the test',['A known good answer passes','A known bad answer fails','The judge matches people on 50 or more answers','Swapping the order does not change the winner','Longer answers do not win by being longer','Someone read the failures, and a few passes'])}
{ck('Before release',['Both versions ran on the same questions','The difference is larger than chance','Nothing important broke, even if the average rose','People have tried to break it','A named person made the decision','There is a fast way back'])}
{ck('Every month',['Read a random sample of real use','Add new failures to the golden dataset','Check the judge against people again'])}
</div></div>
<div class="call"><b>Our decision rule:</b><div class="card"><span>We block the release if</span><span>A person looks if</span><span>Who decides</span></div></div>""",'Checklist')

# ---------- 21 sources
ax='https://arxiv.org/abs/'
src=[('J. Liu and others, Is Your Code Generated by ChatGPT Really Correct? (EvalPlus), 2023.',ax+'2305.01210'),
('C. Northcutt and others, Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks, 2021.',ax+'2103.14749'),
('OpenAI, Why we no longer evaluate SWE-bench Verified, February 2026. An AI vendor.','https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/'),
('OpenAI, Separating signal from noise in coding evaluations, July 2026. An AI vendor.','https://openai.com/index/separating-signal-from-noise-coding-evaluations/'),
('M. Karpinska and others, The Perils of Using Mechanical Turk to Evaluate Open-Ended Text Generation, 2021.',ax+'2109.06835'),
('M. Krumdick and others, No Free Labels, COLM 2026.',ax+'2503.05061'),
('P. Wang and others, Large Language Models are not Fair Evaluators, 2023.',ax+'2305.17926'),
('S. Es and others, Ragas: Automated Evaluation of Retrieval Augmented Generation, 2023. Authors testing their own tool.',ax+'2309.15217'),
('Anthropic, Demystifying evals for AI agents. An AI vendor.','https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents'),
('S. Yao and others, τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains, 2024.',ax+'2406.12045'),
('M. Nasr and others, The Attacker Moves Second, 2025.',ax+'2510.09023'),
('R. Kohavi, A. Deng and L. Vermeer, A/B Testing Intuition Busters, KDD 2022. Table 2.','https://doi.org/10.1145/3534678.3539160'),
('OpenAI, Expanding on what we missed with sycophancy, May 2025. An AI vendor.','https://openai.com/index/expanding-on-sycophancy/'),
('E. Miller, Adding Error Bars to Evals, Anthropic, 2024.',ax+'2411.00640'),
('L. Zheng and others, Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena, 2023.',ax+'2306.05685'),
('Y. Dubois and others, Length-Controlled AlpacaEval, 2024.',ax+'2404.04475'),
('H. Zhang and others, A Careful Examination of Large Language Model Performance on Grade School Arithmetic, 2024.',ax+'2405.00332')]
page(f"""<h1 class="plain" id="src">Sources</h1><ol class="src">"""+''.join(f'<li>{t}<br><a href="{u}">{u.replace("https://","").replace("www.","").rstrip("/")}</a></li>' for t,u in src)+"""</ol>
<p class="small">Sources were consulted in December 2026, in the sections used here. Several are preprints, and many tested models that have since been replaced. Treat them as evidence of what can go wrong, not as a forecast for your system. They use different tests, so do not compare numbers across pages. OpenAI and Anthropic sell AI models.</p>
<p class="small">The grouping into four questions, the ratings, the starting values, the build order and the checklists are this playbook’s recommendations, not findings from these sources. The pseudocode on pages 5 to 13 is illustrative and has not been run. The example on page 18 has been run and tested. This playbook was written with the help of Anthropic’s Claude, and the example’s judge is an Anthropic model.</p>
<p class="small"><b>Not affiliated.</b> This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named in it. Names and trademarks belong to their owners.</p>""",'Sources')

CSS=f'''
@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font:14px/1.5 "Source Sans 3",sans-serif;color:{INK};-webkit-print-color-adjust:exact}}
.page{{width:794px;height:1122.5px;position:relative;overflow:hidden;break-after:page;background:#fff}}.page:last-child{{break-after:auto}}
.body{{position:absolute;left:60px;right:60px;top:56px;height:1000px}}
footer{{position:absolute;left:60px;right:60px;bottom:28px;display:grid;grid-template-columns:1fr 1fr 1fr;font-size:11.3px;color:{MUT}}}footer span:nth-child(2){{text-align:center}}footer span:last-child{{text-align:right;font-weight:600;color:{INK}}}
h1,h2{{font-family:Archivo,sans-serif;text-wrap:balance}}h1{{font-size:31px;line-height:1.12;font-weight:700;letter-spacing:-.015em;margin:0 0 12px}}
h2{{font-size:16.5px;line-height:1.25;font-weight:650;margin:16px 0 5px}}h2.first{{margin-top:0}}
p{{margin:0 0 9px;text-wrap:pretty}}.lead{{font-size:17px;line-height:1.42;color:#333d50;margin-bottom:13px}}
ul,ol{{margin:0 0 9px;padding-left:18px}}li{{margin-bottom:4px}}sup{{font-size:9px;line-height:0;color:{MUT};margin-left:1px}}
.small,.cap{{font-size:11.6px;line-height:1.42;color:{MUT}}}
figure{{margin:14px 0 13px}}.ft{{font-weight:700;font-size:13.4px;margin-bottom:9px}}.cap{{margin-top:6px}}svg{{display:block;font-family:"Source Sans 3"}}
.fo{{display:flex;align-items:center;justify-content:center;text-align:center;font-size:11.5px;line-height:1.2;color:{INK}}}.fo.b{{font-weight:600;font-size:12px}}.fo.l{{justify-content:flex-start;text-align:left;font-size:12.4px;padding:0 6px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.6px;line-height:1.36;margin:8px 0 12px}}
thead th{{text-align:left;font-weight:700;vertical-align:bottom;border-bottom:1.6px solid {INK};padding:4px 10px 5px 0}}
tbody th,td{{text-align:left;vertical-align:top;padding:4.6px 10px 4.6px 0;border-bottom:1px solid {LINE}}}tbody th{{font-weight:650}}
.num td,.num thead th:not(:first-child){{text-align:right;font-variant-numeric:tabular-nums}}.num tbody th{{font-weight:400}}
.raci td,.raci thead th:not(:first-child){{text-align:center;padding-right:0}}
.chip{{display:inline-block;font-size:11px;line-height:1;padding:4px 7px;border-radius:4px;border:1px solid {HU};background:#fff}}.chip.h{{background:{HU};color:#fff;font-weight:700}}.chip.g{{background:{AG};border-color:{AG};color:#fff;font-weight:600}}.chip.c{{border-color:transparent;color:{MUT};padding:4px 0}}
.call{{background:{SOFT};border-radius:6px;padding:11px 15px;margin:13px 0}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px}}
pre{{font:11px/1.45 "JetBrains Mono",monospace;background:{SOFT};border-radius:6px;padding:11px 13px;margin:0 0 8px;white-space:pre}}
.key{{display:flex;gap:18px;margin:4px 0 8px;font-weight:600}}.key i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px}}
.rules li{{margin-bottom:7px}}.rules li::marker{{font-weight:700}}
nav a{{display:flex;justify-content:space-between;color:{INK};text-decoration:none;padding:5px 0;border-bottom:1px solid {LINE}}}nav a span:last-child{{font-variant-numeric:tabular-nums;color:{MUT}}}
.ck{{list-style:none;padding:0}}.ck li{{padding-left:22px;position:relative}}.ck li::before{{content:"";position:absolute;left:0;top:4px;width:11px;height:11px;border:1.4px solid {INK};border-radius:2px}}
.src{{font-size:12px;line-height:1.4}}.src a{{color:{AG};text-decoration:none}}
.cover{{background:{AG};color:#fff}}.cover svg{{position:absolute;inset:0}}.ct{{position:absolute;left:60px;top:72px;width:660px}}.ct h1{{font-size:74px;line-height:.96;letter-spacing:-.035em;font-weight:750;margin-bottom:22px}}.ct p{{font-size:21px;line-height:1.35;max-width:520px}}
.cb{{position:absolute;left:60px;right:60px;bottom:44px;display:flex;gap:26px;font-size:14px;align-items:center}}.cb .r{{margin-left:auto}}.cb .d{{display:inline-block;width:11px;height:11px;background:{HU};transform:rotate(45deg);margin-right:9px}}.cb .o{{display:inline-block;width:12px;height:12px;border:3px solid #fff;border-radius:50%;margin-right:8px;vertical-align:-1px}}
'''
CSS+=f'''.fo.w{{color:#fff}}.fo.m,b.m{{font-family:"JetBrains Mono",monospace;font-size:11.5px}}code{{font:.88em "JetBrains Mono",monospace}}pre,code,.fo.m,b.m{{font-variant-ligatures:none}}pre i{{font-style:normal;color:{MUT}}}.code{{font-size:10.6px;line-height:1.42}}'''
CSS+=f'''.fo.s{{font-size:11.6px;line-height:1.25}}.n{{font-weight:400;font-size:11.6px;color:{MUT}}}.plain tbody th{{font-weight:400}}
.stat{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px;margin:4px 0 12px}}.stat div{{display:flex;gap:16px;align-items:center}}.stat b{{font:700 46px/1 Archivo;color:{AG};letter-spacing:-.03em}}
.cases{{font-size:12.4px}}.run{{font-size:11.7px;line-height:1.33}}.run td,.run tbody th{{padding-right:12px}}.tight a{{padding:3.6px 0;font-size:13.2px}}h2+.ck li{{margin-bottom:3px}}
.cb .b{{display:inline-block;width:5px;height:15px;background:#fff;margin-right:10px;vertical-align:-2px}}
.card{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px 18px;margin-top:10px}}.card span{{border-bottom:1.2px solid {S1};padding-bottom:20px;font-size:12px;color:{MUT}}}a{{color:{AG}}}'''
CSS+=f""".kick{{font:650 12.5px Archivo;color:{AG};margin-bottom:4px}}.wrap{{flex-wrap:wrap;gap:6px 16px}}.wide{{grid-template-columns:1.25fr 1fr}}.two h2:first-child{{margin-top:4px}}.key i{{border-radius:3px}}
.cmp{{font-size:12.2px}}.cmp td,.cmp tbody th{{padding-top:5px;padding-bottom:5px}}.tight h2{{margin-top:9px}}.tight h2:first-child{{margin-top:12px}}.tight a{{padding:2.1px 0;font-size:13px}}
.arch h1{{margin-bottom:9px}}.arch .lead{{margin-bottom:10px}}.arch figure{{margin:10px 0 9px}}.arch li{{margin-bottom:2px}}.arch h2{{margin:10px 0 3px}}.arch td,.arch tbody th{{padding-top:3.6px;padding-bottom:3.6px}}.arch table{{margin:5px 0 0}}.arch .cap{{margin-top:4px}}.arch p{{margin-bottom:4px}}.arch pre{{margin:0}}.arch ul,.arch ol{{margin-bottom:4px}}.arch .ft{{margin-bottom:7px}}
.cb .d{{transform:none;border-radius:3px;width:18px}}.two ul{{margin-bottom:4px}}.two li{{margin-bottom:3px}}"""
os.makedirs('build',exist_ok=True)
open('build/playbook.html','w',encoding='utf-8').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The AI evals playbook</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400..800&family=Source+Sans+3:wght@400..700&family=JetBrains+Mono:wght@400;700&display=block" rel="stylesheet"><style>{CSS}</style></head><body>'+''.join(P)+'</body></html>')
