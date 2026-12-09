import re, sys, html, markdown

src, out = sys.argv[1], sys.argv[2]
md = open(src, encoding="utf-8").read()
md = md.replace('<div dir="rtl">', '').replace('</div>', '')
# drop H1 + intro blockquote + TOC; keep from section 1
intro = md.split('## فهرس')[0]
intro = intro.split('\n', 3)[-1]  # remove H1 line
body = '## 1.' + md.split('## 1.', 1)[1]

conv = lambda t: markdown.markdown(t, extensions=['tables', 'fenced_code', 'sane_lists'])
intro_html = conv(intro.replace('---', ''))
h = conv(body)

# section ids for h2
n = [0]
def h2(m):
    n[0] += 1
    return f'<h2 id="s{n[0]}">'
h = re.sub(r'<h2>', h2, h)
h = h.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
h = h.replace('<strong>متقولش:</strong>', '<strong class="no">متقولش:</strong>')
h = h.replace('<strong>الرد:</strong>', '<strong class="yes">الرد:</strong>')
h = re.sub(r'<strong>(الرد \([^<]*\):)</strong>', r'<strong class="yes">\1</strong>', h)
h = h.replace('<pre>', '<div class="pre"><button class="cp" type="button">نسخ</button><pre>').replace('</pre>', '</pre></div>')

# wrap Q&A blocks of section 5
a, rest = h.split('<h2 id="s5">', 1)
s5, after = rest.split('<h2 id="s6">', 1)
parts = re.split(r'(?=<h[34])', s5)
buf = []
for p in parts:
    if p.startswith('<h4'):
        buf.append('<article class="qa">' + p + '</article>')
    else:
        buf.append(p)
s5 = ''.join(buf)
cats = re.findall(r'<h3>(\([^<]*)</h3>', s5)
ci = [0]
def h3(m):
    ci[0] += 1
    return f'<h3 id="c{ci[0]}">'
s5 = re.sub(r'<h3>', h3, s5)
chips = ''.join(f'<a href="#c{i+1}">{c}</a>' for i, c in enumerate(cats))
tools = f'''<div class="finder"><label for="q">دوّر في الأسئلة</label>
<input id="q" type="search" placeholder="مثلًا: ضمان، غالي، الصفحة، ابني" autocomplete="off">
<p id="cnt" aria-live="polite"></p><nav class="chips">{chips}</nav></div>'''
first_h3 = s5.find('<h3 id="c1">')
s5 = s5[:first_h3] + tools + s5[first_h3:]
h = a + '<h2 id="s5">' + s5 + '<h2 id="s6">' + after

titles = re.findall(r'<h2 id="s(\d+)">([^<]*)</h2>', h)
nav = ''.join(f'<a href="#s{i}">{html.escape(t.split(". ",1)[-1].split(":")[0])}</a>' for i, t in titles)
qcount = len(re.findall(r'class="qa"', h))

steps = [(0,5,'سلام وشاي ومجاملة صادقة',0),(5,8,'تحديد شكل القعدة',0),(8,25,'الحكاية والبضاعة وأحسن زبون',0),
         (25,40,'الأرقام والتشغيل: المكسب، الطاقة، مين بيرد',0),(40,50,'الهدف: بعد 3 شهور إيه اللي حصل؟',0),
         (50,58,'تلخيص "فاهم قصدك" + هدية + حسبة التعادل',0),(58,65,'التجربة والسعر: الأتعاب لوحدها والإعلان لوحده',1),
         (65,70,'الخطوة الجاية: ميعاد يختاره هو',0)]
rows = ''.join(f'<li class="{"price" if p else ""}"><span class="t">{s}–{e}</span><span class="tr"><i style="inset-inline-start:{s/70*100:.2f}%;width:{(e-s)/70*100:.2f}%"></i></span><span class="l">{l}</span></li>' for s,e,l,p in steps)

page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>دليل قعدة البادجت</title>
<meta name="claude:search" content="دليل عملي بالعامية المصرية لمسوّق رايح يقعد مع صاحب محل أو مشروع تقليدي عمره ما عمل تسويق، عشان ياخد منه ميزانية عادلة. فيه بنك {qcount} سؤال وإجابة بقصد كل سؤال واللي متقولوش، وأسئلة الكشف، وشكل القعدة دقيقة بدقيقة، وحسبة نقطة التعادل، والتسعير وشروط الاتفاق. شكله زي دفتر حسابات التاجر، وفيه بحث في الأسئلة.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&family=Reem+Kufi:wght@700&display=swap" rel="stylesheet">
<style>
/* VOICE work: a reference document to prep and use in a real sit-down
   IDEA the merchant's ruled ledger (دفتر الحسابات): ink rules, red margin, figures in columns
   PICTURE the 70-minute meeting drawn to true time scale, price arriving at minute 58
   COLOUR white paper, deep ledger ink blue band, ledger-margin red for warnings and price
   TYPE Reem Kufi (shop-sign lettering) + IBM Plex Sans Arabic
   LAYOUT laptop: title+thesis right, timeline left in one ink band; phone: title, timeline, figures */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0f1218);--ink:light-dark(#16203a,#e8e6e1);--soft:light-dark(#5a6275,#a3a8b4);--band:light-dark(#16244a,#141c33);--rule:light-dark(#d9dde6,#2a3040);--red:light-dark(#c8371e,#ff7a5f);--say:light-dark(#f1f4fa,#18203a);--panel:light-dark(#f7f8fb,#151a26)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:72px;scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.75 "IBM Plex Sans Arabic",Tahoma,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(28px,4vw,64px);padding-inline:max(5vw,16px)}}
.wrap{{max-width:1240px;margin-inline:auto}}
.hero{{background:var(--band);color:#f4f2ec}}
.hero .wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:clamp(24px,4vw,56px);align-items:start}}
h1,h2,h3{{font-family:"Reem Kufi","IBM Plex Sans Arabic",sans-serif;line-height:1.25;text-wrap:balance}}
h1{{font-size:clamp(32px,4.4vw,50px);margin:0 0 16px}}
.lede{{font-size:19px;margin:0 0 20px;color:#dfe3ee}}
.lede b{{color:#fff}}
.figs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(7.5em,1fr));gap:0;border-top:1px solid #ffffff40;margin-top:8px}}
.figs div{{padding:12px 0 4px;border-bottom:1px solid #ffffff40}}
.figs b{{display:block;font:700 clamp(28px,3vw,38px)/1.1 "Reem Kufi",sans-serif;color:#fff}}
.figs span{{font-size:14px;color:#c9cfdd}}
.open{{margin-top:22px;padding:16px 18px;background:#ffffff12;border-radius:4px}}
.open span{{font-size:14px;color:#ffb4a3;font-weight:600}}
.open p{{margin:4px 0 0;font-size:17px;color:#fff}}
.tl{{background:#ffffff0d;border:1px solid #ffffff30;padding:18px 18px 12px}}
.tl h2{{font-size:20px;margin:0 0 4px;color:#fff}}
.tl p{{margin:0 0 12px;font-size:15px;color:#c9cfdd}}
.tl ol{{list-style:none;margin:0;padding:0}}
.tl li{{display:grid;grid-template-columns:4.2em minmax(0,1fr);grid-template-areas:"t tr" ". l";column-gap:10px;padding:7px 0;border-top:1px solid #ffffff1f}}
.tl .t{{grid-area:t;font-size:14px;white-space:nowrap;color:#c9cfdd;font-variant-numeric:tabular-nums}}
.tl .tr{{grid-area:tr;position:relative;height:12px;margin-top:7px;background:repeating-linear-gradient(to left,#ffffff1a 0 1px,transparent 1px 14.2857%)}}
.tl .tr i{{position:absolute;top:0;bottom:0;background:#9fb4ff}}
.tl .price .tr i{{background:#ff7a5f}}
.tl .price .l{{color:#ffb4a3;font-weight:600}}
.tl .l{{grid-area:l;font-size:15px;line-height:1.45}}
.tl .ax{{display:flex;justify-content:space-between;font-size:13px;color:#9aa3b8;margin:8px 0 0 0;padding-inline-start:calc(4.2em + 10px)}}
.toc{{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--rule)}}
.toc .wrap{{display:flex;gap:4px;overflow-x:auto;padding:8px max(5vw,16px);scrollbar-width:thin}}
.toc a{{flex:none;color:var(--ink);text-decoration:none;font-size:14px;padding:8px 12px;border-radius:999px;border:1px solid var(--rule);white-space:nowrap}}
.toc a:hover,.toc a:focus-visible{{border-color:var(--ink);outline:none}}
@media(max-width:900px){{.toc{{position:static}}}}
.doc{{max-width:900px;margin-inline:auto}}
.intro{{color:var(--soft);font-size:15px;border-bottom:1px solid var(--rule);padding-bottom:12px}}
.intro blockquote{{margin:0}}
.doc h2{{font-size:clamp(26px,3vw,34px);margin:56px 0 12px;padding-top:12px;border-top:3px double var(--ink)}}
.doc h3{{font-size:21px;margin:36px 0 8px}}
.doc h4{{font-size:18px;margin:0 0 6px;font-weight:700;line-height:1.5}}
.doc p,.doc li{{max-width:70ch}}
a{{color:inherit}}
.scroll{{overflow-x:auto;margin:14px 0}}
table{{border-collapse:collapse;width:100%;font-size:15px;line-height:1.55}}
th{{text-align:start;font-weight:700;border-bottom:2px solid var(--ink);padding:8px 10px;vertical-align:bottom}}
td{{border-bottom:1px solid var(--rule);padding:8px 10px;vertical-align:top}}
tbody tr:hover{{background:var(--panel)}}
blockquote{{margin:10px 0;padding:12px 16px;background:var(--say);border-radius:4px}}
blockquote p{{margin:0}}
.qa{{border-top:1px solid var(--rule);padding:18px 0 8px}}
.qa ul{{padding-inline-start:20px;margin:0}}
.qa li{{margin:4px 0}}
.qa blockquote{{font-size:17.5px}}
strong.no{{color:var(--red)}}
strong.yes{{color:var(--ink)}}
.finder{{background:var(--panel);border:1px solid var(--rule);padding:16px;margin:20px 0}}
.finder label{{display:block;font-weight:700;margin-bottom:6px}}
.finder input{{width:100%;font:16px "IBM Plex Sans Arabic",sans-serif;padding:11px 12px;min-height:44px;border:1px solid var(--soft);border-radius:4px;background:var(--bg);color:var(--ink)}}
.finder input:focus-visible{{outline:2px solid var(--red);outline-offset:1px}}
#cnt{{margin:8px 0;font-size:14px;color:var(--soft)}}
.chips{{display:flex;flex-wrap:wrap;gap:6px}}
.chips a{{font-size:14px;text-decoration:none;padding:6px 10px;border:1px solid var(--rule);border-radius:999px;background:var(--bg)}}
.hide{{display:none}}
.pre{{position:relative;margin:12px 0}}
pre{{overflow-x:auto;background:var(--panel);border:1px solid var(--rule);padding:16px;padding-top:40px;font:15px/1.7 "IBM Plex Sans Arabic",monospace;white-space:pre-wrap;direction:rtl}}
code{{font-family:inherit;overflow-wrap:anywhere}}
.cp{{position:absolute;top:8px;inset-inline-end:8px;font:600 14px "IBM Plex Sans Arabic",sans-serif;min-height:32px;padding:4px 14px;border:1px solid var(--ink);background:var(--bg);color:var(--ink);border-radius:4px;cursor:pointer}}
.cp:focus-visible{{outline:2px solid var(--red)}}
hr{{border:0;border-top:1px solid var(--rule);margin:28px 0}}
footer{{color:var(--soft);font-size:14px}}
@media(max-width:820px){{.hero .wrap{{grid-template-columns:minmax(0,1fr)}}}}
@media(max-width:600px){{body{{font-size:16px}}table{{font-size:13.5px}}th,td{{padding:6px 5px}}.tl{{padding:14px 12px 10px}}}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
</style></head><body>
<header class="hero band"><div class="wrap">
<div>
<h1>قعدة البادجت مع صاحب شغل عمره ما عمل تسويق</h1>
<p class="lede">التاجر التقليدي مش بيشتري تسويق، بيشتري <b>راجل أمين يعرف يحسب</b>. اكشف الأول، واحسب معاه بأرقامه هو، ومتضمنش بيع. اضمن طريقة شغل: تجربة 90 يوم والاتفاق شهري، وكل حاجة باسمه، وأتعابك في سطر وفلوس الإعلان في سطر تاني.</p>
<div class="figs">
<div><b>{qcount}</b><span>سؤال هيسألهولك، وردّه</span></div>
<div><b>31</b><span>سؤال انت تسألهوله</span></div>
<div><b>90</b><span>يوم تجربة، والاتفاق شهري</span></div>
<div><b>14%</b><span>ضريبة على الإعلان، احسبها</span></div>
</div>
<div class="open"><span>أول جملة تقولها</span><p>"يا حاج، أنا النهارده مش جاي أبيعلك، أنا جاي أفهم. هسألك أسئلة كتير، وفي الآخر هقولك بصراحة أقدر أفيدك ولا لأ. ولو أقدر، هقولك رينج السعر، والرقم النهائي مكتوب في ورقة خلال يومين."</p></div>
</div>
<section class="tl" aria-label="شكل القعدة">
<h2>القعدة على مقياس الوقت</h2>
<p>70 دقيقة. السعر ميتقالش قبل الدقيقة 58.</p>
<ol>{rows}</ol>
<div class="ax" aria-hidden="true"><span>0 د</span><span>35</span><span>70 د</span></div>
</section>
</div></header>
<nav class="toc" aria-label="أقسام الدليل"><div class="wrap">{nav}</div></nav>
<main class="band"><div class="doc">
<div class="intro">{intro_html}</div>
{h}
<hr><footer>الأرقام المكتوب جنبها "تقدير" أو "ثقة ضعيفة" لازم تتراجع قبل القعدة (القسم 11.2). اتجمع الدليل من بحث على الإنترنت في ديسمبر 2026.</footer>
</div></main>
<script>
{{
const q=document.getElementById('q'),cnt=document.getElementById('cnt');
const items=[...document.querySelectorAll('.qa')];
const norm=s=>s.replace(/[\\u064B-\\u0652\\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه');
const txt=items.map(e=>norm(e.textContent));
const run=()=>{{const v=norm(q.value.trim());let k=0;items.forEach((e,i)=>{{const ok=!v||txt[i].includes(v);e.classList.toggle('hide',!ok);if(ok)k++}});cnt.textContent=v?(k?k+' سؤال فيه "'+q.value.trim()+'"':'مفيش سؤال فيه الكلمة دي، جرّب كلمة تانية'):items.length+' سؤال'}};
q.addEventListener('input',run);run();
document.querySelectorAll('.cp').forEach(b=>b.addEventListener('click',async()=>{{const t=b.nextElementSibling.textContent;try{{await navigator.clipboard.writeText(t);b.textContent='اتنسخ'}}catch(e){{b.textContent='النسخ مش متاح هنا'}}setTimeout(()=>b.textContent='نسخ',1800)}}));
}}
</script>
</body></html>'''
open(out, 'w', encoding='utf-8').write(page)
print('ok', qcount, len(page), [t for _, t in titles])
