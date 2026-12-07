from pathlib import Path
import json,html,re,shutil
from urllib.parse import quote
ROOT=Path(__file__).parent
OUT=ROOT/'public'
OUT.mkdir(exist_ok=True)
BASE='https://meetmeonstraddie.strangebuttrue.xyz/'
BUSINESS_HOME='https://strangebuttrue.xyz/'
def clean(x):return str(x).replace('\u2014',', ').replace('\u2013','-').replace('ready SET Co-op','Ready SET Co-op')
def esc(x):return html.escape(clean(x),quote=True)
def para(xs):return ''.join('<p>'+esc(x)+'</p>' for x in xs if x)
def lis(xs,cls=''):return '<ul class="'+cls+'">'+''.join('<li>'+esc(x)+'</li>' for x in xs)+'</ul>'
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
CATS={'conversation':'Conversations','projects':'Project explorations','workshop':'Working sessions','music-film':'Creative work','shared-table':'Around the table','stay':'Longer visits'}
NAV=[('index.html','Home'),('read.html','Read the invitation'),('meet-me.html','Visit Straddie'),('enquire.html','Request a date')]
content=json.loads((ROOT/'content.json').read_text(encoding='utf-8')) if (ROOT/'content.json').exists() else {'experiences':[],'themes':[]}
experiences=content.get('experiences',[])
visit_choices=content['visit_choices']
themes=content.get('themes',[])
project_directory = json.loads((ROOT / 'project-sites.json').read_text(encoding='utf-8'))
project_sites = {
    site['id']: site
    for group in project_directory['groups']
    for site in group['sites']
}
EXPERIENCE_SPRITE_SHEETS = {
    'visit-experience-sprites': (
        'one-good-question', 'shared-table', 'sunset-salon',
        'ferry-gateway', 'aura-workshop', 'play-and-belong',
    ),
    'experience-detail-sprites-a': (
        'ideas-salon', 'place-and-model', 'citizen-science',
        'ai-in-your-hands', 'evidence-clinic', 'community-wealth',
    ),
    'experience-detail-sprites-b': (
        'creative-lab', 'screen-and-discuss', 'game-design',
        'faculty-away-day', 'research-clinic', 'island-enquiry-retreat',
    ),
}
EXPERIENCE_SPRITES = {
    experience_slug: (sheet, index)
    for sheet, slugs in EXPERIENCE_SPRITE_SHEETS.items()
    for index, experience_slug in enumerate(slugs)
}
SUPPLEMENTARY_GUIDE_SPRITES = {
    'civic-evidence': 0, 'sensorium-science': 1, 'solar-system': 2,
    'island-futures': 3, 'creative-adventure': 4, 'global-garland': 5,
}
chapters=json.loads((ROOT/'chapters.json').read_text(encoding='utf-8')) if (ROOT/'chapters.json').exists() else []
if isinstance(chapters,dict):chapters=chapters.get('chapters',[])
chapter_count=sum(c.get('number',0)>0 for c in chapters)
audience_start=next(c['filename'] for c in chapters if c['title']=='To everyday people, neighbours and the quietly curious')
def sprite(cat):return f'<span class="sprite" data-sprite="{esc(cat)}" aria-hidden="true"><img src="assets/experience-sprites.webp" alt="" width="1536" height="1024" loading="lazy"></span>'
def theme_sprite(index):return f'<span class="sprite theme-sprite" data-theme="{index}" aria-hidden="true"><img src="assets/theme-sprites.webp" alt="" width="1536" height="1024" loading="lazy"></span>'
def atlas_sprite(sheet, index, extra_class=''):
    offset_x, offset_y = -(index % 3) * 100, -(index // 3) * 100
    classes = 'sprite atlas-sprite' + (' ' + extra_class if extra_class else '')
    return (
        f'<span class="{classes}" aria-hidden="true" '
        f'style="--sprite-x:{offset_x}%;--sprite-y:{offset_y}%">'
        f'<img src="assets/{sheet}.webp" alt="" width="1536" height="1024" loading="lazy">'
        '</span>'
    )


def standalone_sprite(asset):
    return (
        '<span class="sprite standalone-sprite" aria-hidden="true">'
        f'<img src="assets/{asset}.webp" alt="" width="512" height="512" loading="lazy">'
        '</span>'
    )


def experience_art(experience):
    if experience['slug'] == 'straddie-camp-out':
        return standalone_sprite('straddie-camp-out-sprite')
    tile = EXPERIENCE_SPRITES.get(experience['slug'])
    return atlas_sprite(*tile) if tile else sprite(experience.get('category', 'conversation'))


def card_visual(art):
    return f'<div class="card-visual">{art}</div>'


def chapter_visual(c):
 title=c['title'].lower()
 if any(t in title for t in ('film','music','documentary','screen')):return theme_sprite(4)
 part=str(c.get('part_number','begin'))
 return theme_sprite({'begin':0,'1':0,'2':0,'3':0,'4':1,'5':2,'6':2,'7':5,'8':3,'9':1,'10':0,'11':2,'12':3}.get(part,0))
def link(url,label,cls=''):
    if label.endswith(('→','↗','↓')):
        arrow=label[-1]
        return f'<a href="{esc(url)}" class="{esc(cls)} direction-link"><span class="link-label">{esc(label[:-1].rstrip())}</span> <span class="link-arrow" aria-hidden="true">{arrow}</span></a>'
    return f'<a href="{esc(url)}" class="{esc(cls)}">{esc(label)}</a>'
def button(url,label,secondary=False):return link(url,label,'button'+(' secondary' if secondary else ''))
def card(experience):
    category = experience.get('category', 'conversation')
    if category not in CATS:
        category = 'conversation'
    title = experience['title']
    url = 'experience-' + experience['slug'] + '.html'
    summary = experience.get('short', '')
    search = ' '.join([title, summary, *experience.get('topics', [])])
    art = experience_art(experience)
    return (
        f'<article class="card" data-filter-item data-category="{esc(category)}" data-search="{esc(search)}">'
        f'{card_visual(art)}<span class="tag">{esc(CATS[category])}</span>'
        f'<h3>{link(url, title)}</h3><p>{esc(summary)}</p>'
        f'<div class="card-foot">{link(url, "Explore this idea →")}'
        f'<button type="button" class="add-plan" data-add-plan="{esc(title)}">Add to my plan</button>'
        '</div></article>'
    )


def visit_choice_card(choice):
    art = experience_art({'slug': choice['art']})
    url = 'enquire.html?experience=' + quote(choice['title'])
    return (
        f'<article class="card day-choice" id="{esc(choice["id"])}">'
        f'{card_visual(art)}<h2>{esc(choice["title"])}</h2>'
        f'<p>{esc(choice["short"])}</p><div class="card-foot">'
        f'{link(url, "Request a date →", "button")}</div></article>'
    )


def theme_card(guide, number):
    title = guide['title']
    url = 'idea-' + guide['slug'] + '.html'
    summary = guide.get('short', '')
    index = SUPPLEMENTARY_GUIDE_SPRITES.get(guide['slug'])
    art = atlas_sprite('topic-guides-sprites', index) if index is not None else theme_sprite(number - 1)
    return (
        f'<article class="card" data-filter-item data-category="ideas" data-search="{esc(title + " " + summary)}">'
        f'{card_visual(art)}<div class="topic-number">{number:02d}</div>'
        f'<h3>{link(url, title)}</h3><p>{esc(summary)}</p>'
        f'<div class="card-foot">{link(url, "Read the guide →")}</div></article>'
    )


def related_project_links(page_id, existing=()):
    links = [project_sites[site_id] for site_id in project_directory['related'].get(page_id, [])]
    return [
        (site['url'], site['name'])
        for site in links
        if site['url'] not in existing
    ]


def project_section():
    groups = []
    for index, group in enumerate(project_directory['groups']):
        art = atlas_sprite('project-sprites', index, 'project-sprite')
        sites = ''.join(
            f'<li>{link(site["url"], site["name"] + " ↗")}</li>' for site in group['sites']
        )
        groups.append(
            f'<section class="project-group" id="projects-{esc(group["id"])}">'
            f'<header>{art}<h3>{esc(group["title"])}</h3></header><ul>{sites}</ul></section>'
        )
    return (
        '<section class="section project-sites" id="project-sites"><div class="wrap">'
        '<h2>Project websites</h2>'
        '<p class="project-sites-intro">Visit the homepages for projects connected with the invitation. '
        'The collection includes proposals, working tools and public research.</p>'
        f'<div class="project-groups">{"".join(groups)}</div>'
        f'{link("https://auraofintelligence.github.io/project-atlas/", "Browse more projects in Project Atlas ↗")}'
        '</div></section>'
    )


def head(title,lede,eyebrow='',image=None,art=None):return f'''<section class="page-head"><div class="wrap"><div class="{'split-head' if image else ''}"><div><p class="eyebrow">{esc(eyebrow)}</p><h1>{esc(title)}</h1><p class="lede">{esc(lede)}</p></div>{(art or sprite(image)) if image else ''}</div></div></section>'''
def aside(title='Make a connection',text='Bring your questions, ideas and interests. I’d like to hear what you have in mind.',extra=''):return f'''<aside class="sidebar"><h2>{esc(title)}</h2><p>{esc(text)}</p>{button('enquire.html','Request a date')}{extra}</aside>'''
def cta(title='Got questions? Shoot them through.',text='Tell me which part of the work interests you and what you’d like to explore together.',url='enquire.html',label='Request a date'):return f'''<section class="section"><div class="wrap"><div class="callout"><div><h2>{esc(title)}</h2><p>{esc(text)}</p></div><div class="actions">{button(url,label)}</div></div></div></section>'''
JOURNEY=[('index.html','Home'),('read.html','Read the invitation'),('ideas.html','Explore the ideas'),('meet-me.html','Visit Straddie'),('experiences.html','Island experiences'),('gatherings.html','Gatherings'),('stay.html','Plan your stay'),('enquire.html','Request a date')]
CAMP_OUT_PAGE = 'experience-straddie-camp-out.html'
VISIT_NAV = [('meet-me.html','1. The invitation'),('experiences.html','2. Go deeper'),('enquire.html','3. Make a plan')]
VISITOR_PAGES={'meet-me.html','experiences.html','gatherings.html','stay.html','clubs.html','enquire.html','privacy.html','join-in.html'}
def is_visitor_page(filename):return filename in VISITOR_PAGES or filename.startswith('experience-')
def visit_nav(filename):return ''


def footer_steps(filename,title):
 if filename=='404.html' or is_visitor_page(filename):return ''
 reading=next((i for i,c in enumerate(chapters) if c['filename']==filename),None)
 visit_index = next((i for i,(url,_) in enumerate(VISIT_NAV) if url == filename), None)
 if visit_index is not None:
  previous = VISIT_NAV[visit_index - 1] if visit_index else ('index.html','Home')
  following = VISIT_NAV[visit_index + 1] if visit_index + 1 < len(VISIT_NAV) else ('enquire.html','Enquire about your visit')
  current = 'Plan your visit'
 elif reading is not None:
  previous=(chapters[reading-1]['filename'],chapters[reading-1]['title']) if reading else ('read.html','All chapters')
  following=(chapters[reading+1]['filename'],chapters[reading+1]['title']) if reading+1<len(chapters) else ('enquire.html','Bring your question')
  current='Reading the invitation'
 else:
  details=[('ideas.html','idea-',themes),('experiences.html','experience-',experiences)]
  match=next(((hub,items,i) for hub,prefix,items in details for i,item in enumerate(items) if filename==prefix+item['slug']+'.html'),None)
  if match:
   hub,items,i=match;prefix='idea-' if hub=='ideas.html' else 'experience-'
   previous=(prefix+items[i-1]['slug']+'.html',items[i-1]['title']) if i else (hub,'All '+('ideas' if hub=='ideas.html' else 'experiences'))
   following=(prefix+items[i+1]['slug']+'.html',items[i+1]['title']) if i+1<len(items) else ('meet-me.html' if hub=='ideas.html' else 'gatherings.html','Visit Straddie' if hub=='ideas.html' else 'Gatherings')
   current='Exploring '+('ideas' if hub=='ideas.html' else 'experiences')
  else:
   i=next((i for i,(url,_) in enumerate(JOURNEY) if url==filename),None)
   if i is None:return ''
   previous=JOURNEY[i-1] if i else None
   following=JOURNEY[i+1] if i+1<len(JOURNEY) else None
   current='Your next step'
 def step(item,direction):return f'<a class="journey-step" href="{esc(item[0])}"><span>{direction}</span><strong>{esc(item[1])}</strong></a>' if item else '<span class="journey-spacer"></span>'
 return '<nav class="journey-nav" aria-label="Previous and next"><div class="wrap"><p class="eyebrow">'+current+'</p><div class="journey-steps">'+step(previous,'← Previous')+step(following,'Next →')+'</div></div></nav>'
def page(filename,title,description,body,active=None):
 visitor=is_visitor_page(filename)
 visit_navigation=''
 if visitor:
  body=re.sub(r'<aside class="sidebar">.*?</aside>','',body,flags=re.S)
 body=body+footer_steps(filename,title)
 navigation=VISIT_NAV if visitor else NAV
 nav=''.join(f'<a href="{url}"'+(' aria-current="page"' if url==('meet-me.html' if visit_navigation else (active or filename)) else '')+(' class="nav-enquire"' if url=='enquire.html' else '')+f'>{label}</a>' for url,label in navigation)
 brand_home='meet-me.html' if visitor else 'index.html'
 brand_title='Meet Me on Straddie' if visitor else 'A Fair Go'
 brand_subtitle='with Luke' if visitor else 'Meet Me on Straddie'
 visitor_footer=('<details class="footer-explore"><summary>More about the island and the ideas</summary>'+link('stay.html','Stays & camping')+link('clubs.html','Clubs & community')+link('gatherings.html','Gathering ideas')+link('about.html','About Luke')+'</details>') if visitor else ''
 booking_bar=''
 footer_markup=f'''<footer class="footer visitor-footer"><div class="wrap"><p class="footer-identity">Strange but True · Meet Me on Straddie<br>Minjerribah / North Stradbroke Island</p><details class="footer-practical"><summary>Practical information &amp; more</summary><nav aria-label="Practical information">{link('privacy.html','Your details & booking questions')}{link('join-in.html','Join in locally')}{link('stay.html','Longer visits & stays')}{link('clubs.html','Clubs & community')}{link('gatherings.html','Group sessions')}{link('read.html','Read the full invitation')}{link('https://strangebuttrue.xyz/','Strange but True')}</nav><p>We acknowledge the Quandamooka people as the Traditional Owners of Minjerribah and respect their continuing connection to Country. Cultural interpretation belongs with authorised Quandamooka people and organisations.</p><p>ABN 81 913 657 174. Hosted sessions are for adults aged 18 and over, by agreement. Developing projects are identified on their pages.</p></details><p class="footer-meta">© 2026 Luke Nathan Hayes / Strange but True</p></div></footer>''' if visitor else f'''<footer class="footer"><div class="wrap"><div class="footer-main"><div><h3>Strange but True</h3><p>A Fair Go in the Age of Superintelligence.<br>Connected systems, creative worlds and conversations with Luke Nathan Hayes.<br>Minjerribah / North Stradbroke Island, Queensland.</p><p>{link('https://strangebuttrue.xyz/','Explore Strange but True →')}</p></div>{visitor_footer if visitor else ('<nav aria-label="Explore"><h3>Read and explore</h3>'+link('read.html','Read the invitation')+link('ideas.html','Ideas & projects')+link('about.html','About Luke')+'</nav>')}<nav aria-label="Practical links"><h3>Visit Straddie</h3>{link('read.html','Read the full invitation')}{link('meet-me.html','Meet on Straddie')}{link('experiences.html','Ways to go deeper')}{link('enquire.html','Get in touch')}{link('privacy.html','Your details & booking questions')}</nav></div><p class="legal">We acknowledge the Quandamooka people as the Traditional Owners of Minjerribah and respect their continuing connection to Country. Cultural interpretation belongs with authorised Quandamooka people and organisations.<br>© 2026 Luke Nathan Hayes / Strange but True / Aura of Intelligence. ABN 81 913 657 174. Meet Me on Straddie gatherings are for adults aged 18 and over, arranged by agreement. Developing projects are identified on their pages. Original work uses the Strange But True Public Source Licence. Illustrations are AI-generated.</p></div></footer>'''
 markup=f'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Strange but True</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#101020"><link rel="canonical" href="{BASE}{esc(filename if filename!='index.html' else '')}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{BASE}{esc(filename)}"><meta property="og:image" content="{BASE}assets/strange-but-true-banner.webp"><link rel="icon" href="assets/sbt-icon.webp"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&amp;family=Nunito+Sans:wght@700;800;900&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="styles.css?v=20261205-proportions"><link rel="stylesheet" href="family.css?v=20261208-local-lane"><script src="app.js?v=20261208-local-lane" defer></script></head><body class="{'visitor-page' if visitor else 'reading-page'}{' has-booking-bar' if booking_bar else ''}"><a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap"><nav class="nav" aria-label="Main navigation"><a class="brand" href="{brand_home}" aria-label="{brand_title} home"><img src="assets/strange-but-true-banner.webp" alt="Strange but True" width="1600" height="1129"><span class="site-name">{brand_title}<br><small>{brand_subtitle}</small></span></a><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav">Menu</button><div class="navlinks" id="main-nav">{nav}</div></nav></div></header><main id="main">{body}</main><button type="button" class="back-to-top" aria-label="Back to top" hidden>↑ <span>Top</span></button>{footer_markup}{booking_bar}</body></html>'''
 (OUT/filename).write_text(clean(markup), encoding='utf-8')
 return filename

def filters(label,placeholder,categories):return f'''<div class="filters"><label>{esc(label)}<input type="search" data-search placeholder="{esc(placeholder)}" aria-label="{esc(label)}"></label><label>Browse by interest<select data-category><option value="all">All interests</option>{''.join('<option value="'+esc(v)+'">'+esc(t)+'</option>' for v,t in categories)}</select></label></div><p class="result-count" data-result-count aria-live="polite"></p>'''
def chapter_card(c,i):
 title=c.get('title','Chapter '+str(i));url=c.get('filename','chapter-'+str(c.get('number',i)).zfill(2)+'.html');part=c.get('part','University invitation');summary=c.get('summary') or re.sub('<[^>]+>','',((c.get('paragraphs') or c.get('content') or [''])[0].get('text','') if isinstance((c.get('paragraphs') or c.get('content') or [''])[0],dict) else str((c.get('paragraphs') or c.get('content') or [''])[0])))[:205]
 return f'''<article class="card" data-filter-item data-category="{esc(str(c.get('part_number','all')))}" data-search="{esc(title+' '+part+' '+summary)}"><span class="tag purple">{esc('Introduction' if c.get('number')==0 else ('Prologue' if c.get('number')==-1 else 'Chapter '+str(c.get('number',i))))}</span><h3>{link(url,title)}</h3><p>{esc(summary)}{'...' if len(summary)>=205 else ''}</p><div class="card-foot">{link(url,'Read chapter →')}</div></article>'''

home=f'''<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">An invitation to everyone</p><h1>A fair go.<br>A bigger <em>possibility.</em></h1><p class="lede">A Fair Go in the Age of Superintelligence explores how intelligence, ownership, creativity and community could give more people the freedom to shape what comes next.</p><div class="actions">{button('read.html','Read the invitation →')}{button('meet-me.html','Meet me on Straddie',True)}</div><div class="meta-line"><span>{chapter_count} chapters</span><span class="dot"></span><span>Connected ideas</span><span class="dot"></span><span>Real conversations</span></div></div><figure class="hero-art"><img src="assets/island-hero-luke.webp" alt="AI illustration of Luke Hayes, based on his supplied photographs, hosting an island conversation with a group of adults" width="1672" height="941"><figcaption class="caption">Minjerribah is a place to begin. AI-generated illustration.</figcaption></figure></div></section><section class="section"><div class="wrap"><div class="section-top"><div><p class="eyebrow gold">Choose your own doorway</p><h2>Bring your curiosity.</h2></div>{link('about.html','Meet Luke & the wider work →','text-link')}</div><div class="grid three"><article class="card"><div class="card-visual"><span class="sprite theme-sprite" data-theme="0" aria-hidden="true"><img src="assets/theme-sprites.webp" alt="" width="1536" height="1024" loading="lazy"></span></div><span class="tag purple">Read & question</span><h3>{link('read.html','An invitation for all of us')}</h3><p>From personal memory and AI to community ownership, scientific enquiry and the creative life. Read chapter by chapter, in your own order.</p><div class="card-foot">{link('read.html',f'Explore all {chapter_count} chapters →')}</div></article><article class="card"><div class="card-visual"><span class="sprite theme-sprite" data-theme="5" aria-hidden="true"><img src="assets/theme-sprites.webp" alt="" width="1536" height="1024" loading="lazy"></span></div><span class="tag">Find a connection</span><h3>{link('ideas.html','An interconnected world of ideas')}</h3><p>Find a subject you care about, follow the public projects and bring your own expertise to a useful question.</p><div class="card-foot">{link('ideas.html#project-sites','Browse project websites →')}</div></article><article class="card"><div class="card-visual">{sprite("conversation")}</div><span class="tag gold">Meet & make something</span><h3>{link('meet-me.html','Come meet me on Straddie')}</h3><p>Already drawn to the work? Meet me to explore its connections, dig into a system or develop a contribution together.</p><div class="card-foot">{link('meet-me.html','Go deeper with Luke →')}</div></article></div></div></section><section class="section soft"><div class="wrap"><div class="section-top"><div><p class="eyebrow">Life is more interesting together</p><h2>There is room for your question.</h2></div></div><div class="grid two"><div><p>Come with your lived experience, your questions and your sense of possibility. There’s room for locals, visitors, friends, makers and curious people from every walk of life.</p><p class="a11y-note">I’m Luke. I live in Amity, and I’m bringing my creative work, community projects and big ideas into conversations we can actually have together. Meet Me on Straddie gatherings are for adults aged 18 and over.</p></div><div><h3>Joyful Responsible Abundance</h3><p>Enjoy being here. Take care of each other and the place. Share ideas, skills and opportunities so more good things become possible. That’s Joyful Responsible Abundance, and it starts with how we spend time together.</p>{link('ideas.html','Explore the purpose behind the projects →','text-link')}</div></div></div></section>'''+cta()
page('index.html','A Fair Go in the Age of Superintelligence',f'An invitation for everyone. Explore {chapter_count} chapters about life, creativity and a fair go, or meet Luke on Straddie for adults-only gatherings.',home)


meet=head('Come meet me on Straddie.','If Aura, community ownership, scientific enquiry or the creative worlds have caught your imagination, let’s get together. Bring the connections you see and the work you’d love to pursue.','Step 1 of 3: The invitation / Adults 18+','conversation')
meet=meet.replace('</section>', '<div class="wrap actions">'+button('#the-vision','Find our connection ↓')+'</div></section>',1)
meet+='<section class="section" id="the-vision"><div class="wrap focused-story"><p class="eyebrow gold">The grand narrative</p><h2>A life worth imagining. The means to help create it.</h2><p>The horizon runs from a person’s memories and choices to community-owned capability, scientific discovery and long-term civilisation planning. Aura connects the personal story; the Missing Middle, Ready SET Co-op and civic projects explore the capabilities around it. GAJRA Earth brings the wider invitation towards Joyful Responsible Abundance.</p><p>The Build lane develops things we can test and use. The Screen lane explores possibilities through models, games, music and cinema. Discoveries and imagination can keep feeding one another.</p><details class="journey-background"><summary>Read the story behind the systems</summary><div class="list-links">'+link('introduction.html','The bigger picture →')+link('chapter-33.html','The grand narrative →')+link('ideas.html#project-sites','Connected projects →')+'</div></details><div class="journey-host"><img src="assets/luke-beach.webp" alt="Luke Hayes at the beach with his bodyboard" width="571" height="910" loading="lazy"><div><h2>I’m Luke. What part has stayed with you?</h2><p>These systems, songs and imagined futures are connected parts of my life’s work. Tell me what caught your attention and where our interests meet. Let’s get to know one another through work we’d enjoy pursuing together.</p><p>There’s room for a walk, a shared meal and a good laugh along the way.</p></div></div><div class="journey-next">'+button('experiences.html','Choose how we meet →')+'</div><p class="local-route">Living on the island? '+link('join-in.html','Join in locally →')+'</p></div></section>'
page('meet-me.html','Meet Me on Straddie','Meet Luke on Minjerribah to explore A Fair Go in the Age of Superintelligence, its connected systems and work you could develop together. Adults 18+.',meet)
exp=head('Let’s get into the work.','Choose a starting point. We’ll shape the session around the part of the work you want to pursue.','Step 2 of 3: Go deeper / Adults 18+')
exp+='<section class="section"><div class="wrap"><p class="local-route">Living on the island? '+link('join-in.html','Take the local path →')+'</p><form class="meeting-selection" action="enquire.html" method="get"><input type="hidden" name="flow" value="meeting"><fieldset><legend>How would you like to begin?</legend><div class="grid three">'
for choice in visit_choices:
 ident=choice['id']
 exp+=f'<label class="meeting-choice" id="{esc(ident)}"><input type="radio" name="experience" value="{esc(choice["title"])}" required aria-labelledby="{esc(ident)}-title" aria-describedby="{esc(ident)}-summary">{card_visual(experience_art({"slug":choice["art"]}))}<span class="meeting-choice-title" id="{esc(ident)}-title">{esc(choice["title"])}</span><span class="meeting-choice-summary" id="{esc(ident)}-summary">{esc(choice["short"])}</span></label>'
exp+='</div></fieldset><div class="journey-next"><button class="button" type="submit">Continue →</button></div><p class="session-note">We’ll agree the focus, hosted time and price before you book.</p></form><details class="journey-background"><summary>Need more time or background?</summary><p>You can arrange several sessions or stay overnight. You can also revisit the narrative before getting in touch.</p><div class="list-links">'+link('stay.html','Longer visits →')+link('read.html','Read the invitation →')+'</div></details></div></section>'
page('experiences.html','Go deeper with Luke','Meet on Straddie to explore the grand narrative, work through a connected system or develop something together. Adults 18+.',exp,'experiences.html')

# A second route into the same enquiry service, for island-based participation.
local=content['local_participation']
join=head('Live here? Let’s build something together.','Island local or working holiday maker living here? If the bigger story has caught your imagination, bring your skills, curiosity and a bit of time. Let’s find your place in the work.','Step 2 of 3: Join in locally / Adults 18+')
join+='<section class="section"><div class="wrap"><form class="meeting-selection" action="enquire.html" method="get"><input type="hidden" name="flow" value="local"><input type="hidden" name="intent" value="local"><input type="hidden" name="experience" value="Join in locally"><fieldset><legend>How would you like to join in?</legend><div class="grid three">'
for choice in local['choices']:
 ident='local-'+choice['value']
 join+=f'<label class="meeting-choice"><input type="radio" name="participation" value="{esc(choice["value"])}" required aria-labelledby="{ident}-title" aria-describedby="{ident}-summary">{card_visual(experience_art({"slug":choice["art"]}))}<span class="meeting-choice-title" id="{ident}-title">{esc(choice["title"])}</span><span class="meeting-choice-summary" id="{ident}-summary">{esc(choice["short"])}</span></label>'
join+='</div></fieldset><div class="local-understanding"><h2>Make it worthwhile for both of us.</h2>'+para([local['principle']])+'<p>Help test a tool, document an investigation, make a film or song, or get a gathering ready. We’ll choose work that fits your interests and experience, and agree any continuing commitment together.</p></div><div class="journey-next"><button type="submit" class="button">Introduce yourself →</button></div></form></div></section>'
page('join-in.html','Join in locally','Island residents and working holiday makers living on Minjerribah: join Luke’s connected work through volunteering, paid hosted sessions or an arrangement to discuss. Adults 18+.',join,'experiences.html')

for e in experiences:
 camp_out = e['slug'] == 'straddie-camp-out'
 camp_links = ''
 if camp_out:
  camp_links = (
      '<h2>Book and plan your stay</h2><div class="list-links">'
      + link('https://minjerribahcamping.com.au/camp-grounds/', 'Browse campgrounds and book with Minjerribah Camping ↗')
      + link('https://minjerribahcamping.com.au/camp-grounds/amity-point/', 'Check Amity Point facilities and site rules ↗')
      + link('https://parks.qld.gov.au/parks/minjerribah/camping', 'Check recreation area alerts ↗')
      + link('https://www.sealink.com.au/north-stradbroke-island/ferry-information/', 'Check ferry options ↗')
      + '</div><div class="actions">'
      + button('enquire.html?experience=' + quote(e['title']), 'Enquire about the camp-out →')
      + '</div>'
  )
 reading_links = [(f'chapter-{n:02d}.html', next(c['title'] for c in chapters if c.get('number') == n)) for n in e.get('reading_chapters', [])]
 project_links = related_project_links('experience-' + e['slug'])
 project_block = ''
 if project_links:
  project_block = '<h2>Related project websites</h2><div class="list-links">' + ''.join(
      link(url, name + ' ↗') for url, name in project_links
  ) + '</div>'
 cat=e.get('category','conversation');cat=cat if cat in CATS else 'conversation';title=e['title']
 contact_url='enquire.html?'+('intent=question&' if e['slug']=='one-good-question' else '')+'experience='+quote(title)
 contact_label='Shoot them through →' if e['slug']=='one-good-question' else 'Ask about this →'
 body=(head(title,e.get('short',''),CATS[cat]+' / Adults 18+',cat,experience_art(e)).replace('</section>','<div class="wrap actions">'+button(contact_url,contact_label)+'</div></section>',1)
       +'<div class="wrap article-layout"><article class="article">'+para(e.get('paragraphs',[]))
       +'<h2>What we could work through</h2>'+lis(e.get('activities',[]))
       +'<h2>Connections worth exploring</h2>'+lis(e.get('topics',[]))
       +'<h2>Who this is for</h2>'+para([e.get('audience','Curious adults aged 18 and over.')])
       +'<h2>The practical bits</h2>'+para([e.get('practical','We’ll agree the place, timing and cost together.')])
       +'<h2>Follow the thread in the invitation</h2><div class="list-links">'+''.join(link(url, label + ' →') for url, label in reading_links)+'</div>'+camp_links+project_block+'</article>'
       +aside('Got questions? Shoot them through.','Add anything you fancy to your list, or tell me what you have in mind.',
              f'<div class="inline-tools"><button type="button" class="add-plan" data-add-plan="{esc(title)}">Add to my plan</button></div><nav>{link("experiences.html","← More ideas for your visit")}{link("stay.html","Make a stay of it")}</nav>')+'</div>')
 if e.get('club_link'):body+=cta('Community life is part of the work.','Explore the club-building, creative and practical systems behind these connections.','clubs.html','Clubs & community →')
 page('experience-'+e['slug']+'.html',title,e.get('short',''),body,'experiences.html')

ideas=head('Follow the connections.','The invitation moves from the intimate to the planetary. These guides connect major themes with public project records and questions worth bringing to the conversation.','Ideas library')
ideas+=('<nav class="wrap project-jumps" aria-label="On this page">'+link('#project-sites','Project websites ↓')+link('#topic-guides','Topic guides ↓')+'</nav>')
ideas+=project_section()+'<section class="section" id="topic-guides"><div class="wrap"><h2>Topic guides</h2>'+filters('Search the ideas library','Try memory, ownership, education or space',[('ideas','All topic guides')])+'<div class="grid three story-grid">'+''.join(theme_card(t,i+1) for i,t in enumerate(themes))+'</div><p class="empty" data-empty hidden>No matching guide. Try another word, or browse the full chapter library.</p></div></section>'+cta('Read the complete argument.',f'The {chapter_count} chapters offer the full narrative, in short readable stages.','read.html','Open the reading library →')
page('ideas.html','Ideas library','Explore the connected themes of A Fair Go in the Age of Superintelligence, from personal intelligence to ownership, community, research and creativity.',ideas,'read.html')
for i,t in enumerate(themes):
 project_links = [(entry['url'], entry['label']) for entry in t.get('links', [])]
 project_links += related_project_links('idea-' + t['slug'], {url for url, _ in project_links})
 body=head(t['title'],t.get('short',''),'Connected ideas / Guide '+str(i+1))+'<div class="wrap article-layout"><article class="article"><h2>A doorway into the subject</h2>'+para(t.get('paragraphs',[]))+'<h2>Bring your own questions</h2>'+lis(t.get('questions',[]),'questions')+'<h2>Explore the public work</h2><div class="list-links">'+''.join(link(url, name + ' ↗') for url, name in project_links)+'</div><p class="source-credit">Based on the supplied university invitation and its linked public project records. A project website may include proposals or prototypes; follow its own status and supporting sources.</p></article>'+aside(extra='<nav>'+link('ideas.html','← All topic guides')+link('read.html','Read the complete invitation')+link('meet-me.html','Explore island conversations')+'</nav>')+'</div>'
 page('idea-'+t['slug']+'.html',t['title'],t.get('short',''),body,'read.html')

# Complete manuscript reading edition.
parts=[]
for c in chapters:
 part=c.get('part','');pnum=str(c.get('part_number','all'))
 if part and (pnum,part) not in parts:parts.append((pnum,part))
read=head('Read at your own pace.','Stories, ideas and possibilities for a fair go. Start where your curiosity takes you, or find the chapter that speaks to your life.','A Fair Go in the Age of Superintelligence')
read+='<section class="section"><div class="wrap"><div class="actions">'+button('introduction.html','Start at the introduction →')+button(audience_start,'Find the invitation for you',True)+'</div><p class="reading-hint">Choose a part below to see its chapters. You can return to this list from any chapter.</p><div class="reading-start">'+link('introduction.html','Introduction →')+link('prologue.html','Prologue →')+link('ideas.html#project-sites','Project websites →')+'</div><div class="part-list">'
for i,part in enumerate(parts):
 members=[c for c in chapters if str(c.get('part_number'))==part[0]]
 if not members or part[0]=='begin':continue
 read+='<details class="part-group"'+(' open' if i==1 else '')+'><summary><span>'+esc(part[1].replace('PART ','Part ').title())+'</span><small>'+str(len(members))+' chapters</small></summary><ol start="'+str(members[0]['number'])+'">'+''.join('<li>'+link(c['filename'],c['title'])+'</li>' for c in members)+'</ol></details>'
read+='</div></div></section>'
page('read.html','Read the invitation',f'Read the full {chapter_count}-chapter invitation by Luke Nathan Hayes. Find a starting point in life, creativity, community and possible futures.',read)
for i,c in enumerate(chapters):
 number=c.get('number',i);title=c.get('title','Chapter '+str(number));filename=c.get('filename','chapter-'+str(number).zfill(2)+'.html');paragraphs=c.get('paragraphs',c.get('content',[]));chbody=''
 for p in paragraphs:
  if isinstance(p,dict):
   val=p.get('html') or esc(p.get('text',''));chbody+='<p>'+clean(val)+'</p>'
  else:chbody+='<p>'+esc(p)+'</p>'
 if c.get('html'):chbody=clean(c['html'])
 prev=chapters[i-1] if i>0 else None;nxt=chapters[i+1] if i+1<len(chapters) else None
 def cu(ch):return ch.get('filename','chapter-'+str(ch.get('number',0)).zfill(2)+'.html')
 controls='' # Page footer supplies labelled previous and next links.
 intro=c.get('part','An invitation for all of us')
 body='<div class="wrap breadcrumb">'+link('read.html','Reading library')+' / '+esc('Introduction' if number==0 else ('Prologue' if number==-1 else 'Chapter '+str(number)))+'</div>'+head(title,'',intro)+'<div class="wrap article-layout"><article class="article">'+chbody+controls+'<p class="source-credit">A Fair Go in the Age of Superintelligence. Luke Nathan Hayes, Strange but True and Aura of Intelligence. December 2026 public reading edition, adapted from the supplied narration manuscript. The ideas and forecasts are the author\'s, with linked sources available for independent examination.</p></article>'+aside('Reading the invitation','Continue with the next chapter below, or return to the chapter list.', '<nav>'+link('read.html','All chapters')+'</nav><div class="inline-tools"><button class="add-plan" data-print type="button">Print this chapter</button></div>')+'</div>'
 page(filename,title,'Read '+title+' in A Fair Go in the Age of Superintelligence by Luke Nathan Hayes.',body,'read.html')

# Gathering formats.

gather=head('Bring people who want to go deeper.','Gather around the work you already care about. We can explore the wider architecture, investigate a system or develop a creative or practical contribution.','Shared work / Adults 18+','conversation')
gather+='<section class="section"><div class="wrap"><div class="grid three">'+''.join(visit_choice_card(choice) for choice in visit_choices)+'</div><h2>Give the gathering a purpose.</h2><p>Tell me what your group has explored, where your interests meet and what you’d like to work through. We’ll agree the focus, format, hosted time and price. A conversation, workshop, project exploration or shared meal can give the work the setting it needs.</p><p>Ongoing collaboration, credit, ownership and resources are agreed separately.</p></div></section>'+cta('Let’s find the connection.','Send a few lines about your group and the work that brings you together.','enquire.html','Get in touch →')
page('gatherings.html','Gather around the work','Conversations and working gatherings with Luke for adults interested in the connected systems of A Fair Go in the Age of Superintelligence.',gather)

stay=head('Give the work a little more room.','An afternoon can open a door. A few days gives us time to follow it: explore a system, develop an idea and get to know the people behind the work.','Straddie stays / Adults 18+','stay')
stay=stay.replace('</section>', '<div class="wrap actions">'+button('enquire.html','Ask about a stay →')+button('experience-straddie-camp-out.html','Bring your tent',True)+'</div></section>',1)
stay+='<div class="wrap article-layout"><article class="article"><h2>Stay with the thread.</h2><p>Come with a connection to the work and something you’d like to pursue. We can shape a few hosted sessions around it, with time between to reflect, walk, swim and enjoy Minjerribah.</p><h2>Your kind of stay</h2>'+lis(['An overnight conversation: explore the bigger picture, then return to the connections in the morning.','A creative working visit: develop a story, scene, song or world connected with the grand narrative.','A focused project visit: work through a design, investigation or prototype and agree the next step.'])+'<h2>A place to settle in</h2><p>Book a holiday rental through a local agent or accommodation provider, or bring your tent. Tell me your plans and I’ll help shape the hosted part of your visit. Any gathering at a rental needs the owner’s or managing agent’s approval.</p><h2>A little help behind the scenes</h2><p>Ask about setup, pack-down and cleaning. I’m developing Ready SET Co-op to connect local work and learning; it’s still a proposal. For your visit, we’ll agree the actual people, tasks and costs.</p><p>'+link('https://readysetco-op.com/','Explore Ready SET Co-op →')+'</p><h2>Make yourself comfortable</h2><p>Tell me what helps: seating, shade, a quieter setting, shorter walks or breaks. We’ll agree a suitable place and a weather alternative.</p><details><summary>Travel and local information</summary><p>Check your accommodation and ferry before booking. We’ll fit our sessions around your arrival and departure. Minjerribah is Quandamooka Country; care for the place and respect local permissions.</p><div class="list-links">'+link('https://www.sealink.com.au/north-stradbroke-island/ferry-information/timetable/','Ferry timetables ↗')+link('https://www.sealink.com.au/north-stradbroke-island/ferry-status/','Ferry service updates ↗')+link('https://minjerribahcamping.com.au/camp-grounds/','Campgrounds ↗')+link('https://parks.qld.gov.au/parks/naree-budjong-djara/visiting-safely','Parks visitor information ↗')+link('https://qyac.net.au/','Quandamooka Yoolooburrabee Aboriginal Corporation ↗')+'</div></details><details><summary>Have a venue, holiday property or local service?</summary><p>I’d like to hear from you. Tell me what you can offer and the kinds of gatherings that would suit your place or work.</p>'+link('enquire.html?experience=Accommodation%20or%20supplier%20collaboration','Let’s talk →')+'</details></article>'+aside('Catch the beginning.','The first gatherings will help shape what Meet Me on Straddie becomes. Tell me when you’re thinking of coming.','<nav>'+link('enquire.html','Ask about a stay →')+link('experience-straddie-camp-out.html','Bring your tent →')+'</nav>')+'</div>'
page('stay.html','A longer visit with the work','Give a connected project, creative contribution or investigation more time with Luke on Straddie. Hosted sessions for adults aged 18 and over.',stay)
about=head('Hello, I’m Luke.','I’m Luke. I live in Amity on Minjerribah, make music, explore ideas and work on ways for people to enjoy more freedom, creativity and opportunity. Come have a look around.','About Luke & the invitation')
about+='<section class="section"><div class="wrap profile"><div class="profile-photos"><figure class="profile-portrait"><img src="assets/luke-portrait.webp" alt="Portrait of Luke Nathan Hayes" width="1000" height="1250" loading="lazy"><figcaption class="caption">Luke Nathan Hayes, Strange but True.</figcaption></figure><div class="photo-gallery" aria-label="More photographs of Luke"><figure><img src="assets/luke-travel.webp" alt="Luke wearing glasses and a blue shirt while travelling" width="370" height="773" loading="lazy"><figcaption class="caption">A curious traveller.</figcaption></figure><figure><img src="assets/luke-creative.webp" alt="Luke in a patterned jacket and colourful shirt" width="457" height="508" loading="lazy"><figcaption class="caption">A creative streak.</figcaption></figure></div></div><article class="article"><h2>A fair go as a practical question</h2><p>I’m interested in what makes life worth living, and what would give more people a fair go at it. That takes me into music, personal technology, community ownership, science and plenty of conversations.</p><p>Straddie is home. It’s also a lovely place to meet, share interests and see what we might make possible together. Your everyday experience matters here.</p><h2>Several names, connected purposes</h2><p><strong>Strange but True</strong> names my sole trader business and creative work. <strong>Aura of Intelligence</strong> names the central personal cognitive and technical endeavour. <strong>i C. infinity</strong> is his musical identity. The projects connect through the purpose of Joyful Responsible Abundance.</p><h2>Bring your curiosity</h2><p>The manuscript is an account of Luke\'s work and an invitation to independent enquiry. A public record, a software prototype, an early proposal and an imagined future each offer different kinds of material. Questions and forecasts should be examined through appropriate evidence rather than treated as demonstrated results.</p><p>Some projects are working tools; others are proposals I’d like to explore with people who share an interest. Their pages explain where they’re up to.</p><h2>Meet Me on Straddie</h2><p>Come for a chat, a game, a film or a fresh perspective. My hosted island gatherings are for adults aged 18 and over, with the activities and practical details arranged together.</p><div class="actions">'+button('read.html','Read the invitation →')+button('meet-me.html','Explore island experiences',True)+'</div></article></div></section>'
page('about.html','About Luke & the invitation','Meet Luke Nathan Hayes and understand how Strange but True, Aura of Intelligence and Meet Me on Straddie connect.',about,'index.html')

# Local clubs are related communities, with their own decisions and arrangements.
clubdata=json.loads((ROOT/'clubs-content.json').read_text(encoding='utf-8'))
clubs=head(clubdata['title'],clubdata['short'],'Clubs & community / Meet Me visits 18+')
clubs+='<section class="section"><div class="wrap"><div class="grid two">'
for i,club in enumerate(clubdata['clubs']):
 clubs+='<article class="card"><div class="card-visual">'+atlas_sprite('visit-gathering-club-sprites', i + 2)+'</div><span class="tag">'+esc(club['tag'])+'</span><h2>'+esc(club['title'])+'</h2>'+para(club['paragraphs'])+'<div class="list-links">'+''.join(link(l['url'],l['label']+' ↗') for l in club.get('links',[]))+'</div><div class="card-foot">'+link(club['url'],club['label']+' ↗')+'</div></article>'
clubs+='</div><p class="intro-note">'+esc(clubdata['arrangements'])+'</p><p>'+link('chapter-17.html','How useful work, learning and continuity connect →','text-link')+'</p></div></section>'+cta('Got questions? Shoot them through.','Tell me where your interests meet the community and creative work.','enquire.html','Get in touch →')
page('clubs.html','Clubs & community','Explore the club-building, creative and practical systems connecting Sandy Sports and Luke’s local community work with the wider invitation. Adults 18+.',clubs,'meet-me.html')

# Direct enquiry form; preserve the existing service contract.


enq=head('Let’s make a plan.','Tell me which part of the work draws you in and what you’d like to explore or contribute. If we’re meeting on Straddie, I’ll reply with a proposed focus, time and cost.','Step 3 of 3: Make a plan / Adults 18+')
enq+='''<section class="section booking-section"><div class="wrap booking-layout"><form class="form-card booking-form" data-booking-form action="https://script.google.com/macros/s/AKfycbyhKWOuIHgi5LVLniO-_ZnMp0ITOufBBPR94PMImQXTt7GRu7Wt_hiHnk_gJJdDg-m_/exec" method="post"><input type="hidden" name="form_type" value="enquiry"><input type="hidden" name="topic" value="Meet Me on Straddie"><div class="honeypot" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div><fieldset class="intent-options"><legend>I’d like to...</legend><label><input type="radio" name="intent" value="booking" checked> Request a date</label><label><input type="radio" name="intent" value="question"> Ask questions or share ideas</label><label><input type="radio" name="intent" value="local"> Join in locally</label></fieldset><fieldset class="local-enquiry" data-local-fields disabled hidden><legend>Joining in locally</legend><div class="local-basis-options"><label><input type="radio" name="participation" value="volunteer" required> Contribute as a volunteer</label><label><input type="radio" name="participation" value="paid" required> Pay for hosted time</label><label><input type="radio" name="participation" value="mix" required> Find a mix that works</label></div><label for="local-timing">Your time on the island</label><p class="field-hint" id="local-timing-hint">Living here long term or here until a certain month? Tell me when you’re usually free.</p><textarea id="local-timing" name="local_timing" rows="2" maxlength="240" aria-describedby="local-timing-hint"></textarea><p class="field-hint">We’ll agree the contribution, hosted time and any cost before we begin.</p></fieldset><div class="selected-ideas" data-selected-ideas hidden><h2>Your picked ideas</h2><ul class="plan-list" data-plan-list></ul><button type="button" class="text-button" data-clear-plan>Clear my list</button></div><div class="form-grid"><div class="field"><label for="booking-name">Your name</label><input id="booking-name" name="name" autocomplete="name" maxlength="120" required></div><div class="field"><label for="booking-email">Email</label><input id="booking-email" name="reply_to" type="email" inputmode="email" autocomplete="email" maxlength="254" required></div><div class="field"><label for="booking-date">Preferred date</label><p class="field-hint" id="booking-date-hint">Flexible or just asking? Leave this open.</p><input id="booking-date" name="dates" type="date" aria-describedby="booking-date-hint"></div><div class="field"><label for="booking-group">How many adults?</label><input id="booking-group" name="group" type="number" min="1" step="1" value="1" inputmode="numeric"></div><div class="field full"><label for="booking-message">What draws you to the work?</label><p class="field-hint" id="booking-message-hint">Which project, chapter or creative work caught your attention? What would you like to understand, challenge or develop? A few lines is plenty.</p><textarea id="booking-message" name="message" rows="4" maxlength="1800" required aria-describedby="booking-message-hint"></textarea></div><details class="full planning-details"><summary>Stay or access details (optional)</summary><div class="form-grid"><div class="field full"><label for="booking-venue">Staying over?</label><p class="field-hint" id="booking-venue-hint">Already booked, looking for options or just visiting?</p><textarea class="compact-answer" id="booking-venue" name="venue" rows="2" maxlength="300" aria-describedby="booking-venue-hint"></textarea></div><div class="field full"><label for="booking-access">What would make it comfortable?</label><p class="field-hint" id="booking-access-hint">Seating, shade, a quieter spot, breaks or access needs.</p><textarea class="compact-answer" id="booking-access" name="access" rows="2" maxlength="300" aria-describedby="booking-access-hint"></textarea></div></div></details><label class="full check"><input type="checkbox" name="adults_only" required><span>I’m 18 or over, and everyone attending will be too.</span></label><p class="full form-error" data-booking-error role="alert" hidden></p><div class="full"><button type="submit" class="button" data-send-request>Send request →</button><p class="fine">Your request goes to my Strange but True inbox. I’ll reply to agree the next step, including any date, contribution or cost.</p><p class="fine"><a href="privacy.html">Your details & booking questions</a></p></div></div><noscript><p>Please include any dates, group size and stay details in your message.</p></noscript></form><div class="booking-help"><h2>From connection to a plan</h2><ol><li>Share what you’ve explored and where you’d like to go deeper.</li><li>We agree a useful session, time and price.</li><li>Meet, get into the work and decide what comes next.</li></ol><p><a href="read.html">Read the invitation</a> or <a href="ideas.html#project-sites">explore the project records</a> if you’re finding your starting point.</p><p>Got questions first? Shoot them through in the same form.</p></div></div></section>'''
enq=re.sub(r'<div class="booking-help">.*?</div>', '', enq, flags=re.S)
page('enquire.html','Request a date or get in touch','Request a date or send your questions to Luke in one short form. Meet Me on Straddie gatherings are for adults 18+.',enq)


privacy=head('Your details. Your choices.','Here’s what happens when you send a request, and how we’ll sort out a booking.','Useful information')
privacy+='''<div class="wrap privacy-content"><h2>When you send a request</h2><p>Your name, email and message go to my Strange but True inbox and a Google spreadsheet. I use them to reply, discuss the work and arrange any sessions we agree. Please send only what I need for that conversation.</p><h2>What happens next?</h2><p>I’ll reply with availability, cost and the proposed plan. Your booking is confirmed when we agree the details and any payment arrangement. We’ll cover weather changes and cancellation terms before you commit.</p><h2>Your saved ideas</h2><p>Your picked meeting ideas stay in this browser session. It is included if you send a request. Clearing the list here removes it from this browser; it doesn’t delete a message you’ve already sent.</p><button type="button" class="button secondary" data-clear-plan>Clear my saved ideas</button><p class="fine" data-clear-status role="status" aria-live="polite"></p><h2>Photos and recordings</h2><p>We’ll agree any filming or photography beforehand. Tell me if you prefer to stay out of the recording.</p><h2>Want to correct or remove a message?</h2><p>Email me from the address you used, with your request reference if you have it. Tell me what you’d like corrected or removed.</p><p><a href="mailto:sbt4183@gmail.com?subject=Meet%20Me%20on%20Straddie%20details">sbt4183@gmail.com</a></p><details><summary>Hosting, services and full terms</summary><p>Cloudflare hosts this site. Google provides the fonts and handles the enquiry service, spreadsheet and email. These providers process the information needed to deliver their services. This site adds no advertising trackers.</p><p><a href="https://strangebuttrue.xyz/privacy.html">Strange but True privacy information</a><br><a href="https://strangebuttrue.xyz/terms.html">Strange but True terms</a><br><a href="LICENCE.md">Public source licence</a></p></details><div class="actions"><a class="button" href="enquire.html">Request a date or send a question →</a></div></div>'''
page('privacy.html','Your details & booking questions','What happens to your request, how bookings are confirmed, and how to clear your saved ideas or ask Luke to correct a message.',privacy)
# No misleading single-page application fallback.
page('404.html','Page not found','Find the invitation, ideas library or island experiences. ',head('That path is still unexplored.','Choose a doorway below and pick up the conversation.','Page not found')+'<section class="section"><div class="wrap actions">'+button('index.html','Return to the invitation')+button('read.html','Browse the chapters',True)+button('meet-me.html','Meet Me on Straddie',True)+'</div></section>')
urls=[p.name for p in OUT.glob('*.html') if p.name not in ('404.html',)]
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n', encoding='utf-8')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+(u if u!='index.html' else '')+'</loc></url>' for u in sorted(urls))+'</urlset>', encoding='utf-8')
(OUT/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  X-Frame-Options: DENY\n', encoding='utf-8')
print('Built',len(urls),'pages,',len(chapters),'reading sections,',len(experiences),'experiences and',len(themes),'topic guides')
