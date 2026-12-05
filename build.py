from pathlib import Path
import json,html,re,shutil
from urllib.parse import quote
ROOT=Path(__file__).parent
OUT=ROOT/'public'
OUT.mkdir(exist_ok=True)
BASE='https://meetmeonstraddie.strangebuttrue.xyz/'
BUSINESS_HOME='https://strangebuttrue.xyz/'
def clean(x):return str(x).replace('\u2014',', ').replace('\u2013','-')
def esc(x):return html.escape(clean(x),quote=True)
def para(xs):return ''.join('<p>'+esc(x)+'</p>' for x in xs if x)
def lis(xs,cls=''):return '<ul class="'+cls+'">'+''.join('<li>'+esc(x)+'</li>' for x in xs)+'</ul>'
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
CATS={'conversation':'Conversations','projects':'Project tours','workshop':'Workshops','music-film':'Music & film','shared-table':'Shared table','stay':'Island gatherings'}
NAV=[('index.html','Home'),('read.html','Read the invitation'),('meet-me.html','Visit Straddie'),('enquire.html','Enquire')]
content=json.loads((ROOT/'content.json').read_text(encoding='utf-8')) if (ROOT/'content.json').exists() else {'experiences':[],'themes':[]}
experiences=content.get('experiences',[])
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
audience_start=next(c['filename'] for c in chapters if c['title']=='To prospective university students')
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
def link(url,label,cls=''):return f'<a href="{esc(url)}" class="{esc(cls)}">{esc(label)}</a>'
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
def aside(title='Make a connection',text='Bring a question, a practical skill or a different way of seeing the subject. A first conversation can help identify a useful next step.',extra=''):return f'''<aside class="sidebar"><h2>{esc(title)}</h2><p>{esc(text)}</p>{button('enquire.html','Start a conversation')}{extra}</aside>'''
def cta(title='A question worth an afternoon.',text='Come meet me on Straddie, or invite a conversation into your own part of the world.',url='enquire.html',label='Start a conversation'):return f'''<section class="section"><div class="wrap"><div class="callout"><div><h2>{esc(title)}</h2><p>{esc(text)}</p></div><div class="actions">{button(url,label)}</div></div></div></section>'''
JOURNEY=[('index.html','Home'),('read.html','Read the invitation'),('ideas.html','Explore the ideas'),('meet-me.html','Visit Straddie'),('experiences.html','Island experiences'),('gatherings.html','Gatherings'),('stay.html','Plan your stay'),('enquire.html','Enquire')]
CAMP_OUT_PAGE = 'experience-straddie-camp-out.html'
VISIT_NAV = [
    ('meet-me.html', 'Start here'),
    ('experiences.html', 'Experiences'),
    ('gatherings.html', 'Gatherings'),
    (CAMP_OUT_PAGE, 'Camp-out'),
    ('stay.html', 'Stays & venues'),
    ('clubs.html', 'Clubs & community'),
]


def visit_nav(filename):
    destinations = dict(VISIT_NAV)
    current = filename
    if filename not in destinations and filename.startswith('experience-'):
        current = 'experiences.html'
    if current not in destinations:
        return ''
    links = []
    for url, label in VISIT_NAV:
        selected = ''
        if url == current:
            selected = ' aria-current="page"' if current == filename else ' aria-current="location"'
        links.append(f'<a href="{url}"{selected}>{esc(label)}</a>')
    return (
        '<nav class="visit-nav" aria-label="Visit Straddie"><div class="wrap">'
        '<span class="visit-nav-label">Visit Straddie</span>'
        f'<div class="visit-nav-links">{"".join(links)}</div></div></nav>'
    )


def footer_steps(filename,title):
 if filename=='404.html':return ''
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
 visit_navigation=visit_nav(filename)
 body=visit_navigation+body+footer_steps(filename,title)
 nav=''.join(f'<a href="{url}"'+(' aria-current="page"' if url==('meet-me.html' if visit_navigation else (active or filename)) else '')+(' class="nav-enquire"' if url=='enquire.html' else '')+f'>{label}</a>' for url,label in NAV)
 markup=f'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Strange but True</title><meta name="description" content="{esc(description)}"><meta name="theme-color" content="#101020"><link rel="canonical" href="{BASE}{esc(filename if filename!='index.html' else '')}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{BASE}{esc(filename)}"><meta property="og:image" content="{BASE}assets/strange-but-true-banner.webp"><link rel="icon" href="assets/sbt-icon.webp"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&amp;family=Nunito+Sans:wght@700;800;900&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="styles.css?v=20261205-proportions"><link rel="stylesheet" href="family.css?v=20261206-visit"><script src="app.js?v=20261206-visit" defer></script></head><body><a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap"><nav class="nav" aria-label="Main navigation"><a class="brand" href="index.html" aria-label="Invitation home"><img src="assets/strange-but-true-banner.webp" alt="Strange but True" width="1600" height="1129"><span class="site-name">University invitation<br><small>Meet Me on Straddie</small></span></a><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav">Menu</button><div class="navlinks" id="main-nav">{nav}</div></nav></div></header><main id="main">{body}</main><button type="button" class="back-to-top" aria-label="Back to top" hidden>↑ <span>Top</span></button><footer class="footer"><div class="wrap"><div class="footer-main"><div><h3>Strange but True</h3><p>A Fair Go in the Age of Superintelligence.<br>Ideas, conversations and island experiences with Luke Nathan Hayes.<br>Minjerribah / North Stradbroke Island, Queensland.</p><p>{link('https://strangebuttrue.xyz/','Explore Strange but True →')}</p></div><nav aria-label="Explore"><h3>Read and explore</h3>{link('read.html','Read the university invitation')}{link('ideas.html#topic-guides','Topic guides')}{link('ideas.html#project-sites','Project websites')}{link('meet-me.html','Meet Me on Straddie')}{link('about.html','About Luke & the invitation')}{link('clubs.html','Clubs & community')}</nav><nav aria-label="Practical links"><h3>Visit and enquire</h3>{link('experiences.html','Experiences & activities')}{link('gatherings.html','Meetings & events')}{link('stay.html','Stays, venues & local partners')}{link('enquire.html','Enquire')}{link('privacy.html','Privacy & terms')}</nav></div><p class="legal">We acknowledge the Quandamooka people as the Traditional Owners of Minjerribah and respect their continuing connection to Country. Cultural interpretation belongs with authorised Quandamooka people and organisations.<br>© 2026 Luke Nathan Hayes / Strange but True / Aura of Intelligence. ABN 81 913 657 174. Meet Me on Straddie is a developing tourism and events thread of Luke's sole trader business. Experiences are by enquiry and written agreement. Named universities, estate agents and community projects are invitations or proposals unless a specific arrangement is confirmed. Original material is covered by the Strange But True Public Source Licence. Illustrations are AI-generated concepts.</p></div></footer></body></html>'''
 (OUT/filename).write_text(clean(markup), encoding='utf-8')
 return filename

def filters(label,placeholder,categories):return f'''<div class="filters"><label>{esc(label)}<input type="search" data-search placeholder="{esc(placeholder)}" aria-label="{esc(label)}"></label><label>Browse by interest<select data-category><option value="all">All interests</option>{''.join('<option value="'+esc(v)+'">'+esc(t)+'</option>' for v,t in categories)}</select></label></div><p class="result-count" data-result-count aria-live="polite"></p>'''
def chapter_card(c,i):
 title=c.get('title','Chapter '+str(i));url=c.get('filename','chapter-'+str(c.get('number',i)).zfill(2)+'.html');part=c.get('part','University invitation');summary=c.get('summary') or re.sub('<[^>]+>','',((c.get('paragraphs') or c.get('content') or [''])[0].get('text','') if isinstance((c.get('paragraphs') or c.get('content') or [''])[0],dict) else str((c.get('paragraphs') or c.get('content') or [''])[0])))[:205]
 return f'''<article class="card" data-filter-item data-category="{esc(str(c.get('part_number','all')))}" data-search="{esc(title+' '+part+' '+summary)}"><span class="tag purple">{esc('Introduction' if c.get('number')==0 else ('Prologue' if c.get('number')==-1 else 'Chapter '+str(c.get('number',i))))}</span><h3>{link(url,title)}</h3><p>{esc(summary)}{'...' if len(summary)>=205 else ''}</p><div class="card-foot">{link(url,'Read chapter →')}</div></article>'''

home=f'''<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">An invitation to the university community & beyond</p><h1>A fair go.<br>A bigger <em>possibility.</em></h1><p class="lede">A Fair Go in the Age of Superintelligence explores how intelligence, ownership, creativity and community could give more people the freedom to shape what comes next.</p><div class="actions">{button('read.html','Read the invitation →')}{button('meet-me.html','Meet me on Straddie',True)}</div><div class="meta-line"><span>{chapter_count} chapters</span><span class="dot"></span><span>Connected ideas</span><span class="dot"></span><span>Real conversations</span></div></div><figure class="hero-art"><img src="assets/island-hero-luke.webp" alt="AI illustration of Luke Hayes, based on his supplied photographs, hosting an island conversation with university and community visitors" width="1672" height="941"><figcaption class="caption">Minjerribah is a place to begin. AI-generated illustration.</figcaption></figure></div></section><section class="section"><div class="wrap"><div class="section-top"><div><p class="eyebrow gold">Choose your own doorway</p><h2>Bring your curiosity.</h2></div>{link('about.html','Meet Luke & the wider work →','text-link')}</div><div class="grid three"><article class="card"><div class="card-visual"><span class="sprite theme-sprite" data-theme="0" aria-hidden="true"><img src="assets/theme-sprites.webp" alt="" width="1536" height="1024" loading="lazy"></span></div><span class="tag purple">Read & question</span><h3>{link('read.html','The university invitation')}</h3><p>From personal memory and AI to community ownership, scientific enquiry and the creative life. Read chapter by chapter, in your own order.</p><div class="card-foot">{link('read.html',f'Explore all {chapter_count} chapters →')}</div></article><article class="card"><div class="card-visual"><span class="sprite theme-sprite" data-theme="5" aria-hidden="true"><img src="assets/theme-sprites.webp" alt="" width="1536" height="1024" loading="lazy"></span></div><span class="tag">Find a connection</span><h3>{link('ideas.html','An interconnected world of ideas')}</h3><p>Find a subject you care about, follow the public projects and bring your own expertise to a useful question.</p><div class="card-foot">{link('ideas.html#project-sites','Browse project websites →')}</div></article><article class="card"><div class="card-visual">{sprite("conversation")}</div><span class="tag gold">Meet & make something</span><h3>{link('meet-me.html','Come meet me on Straddie')}</h3><p>A conversation, project tour, creative workshop or gathering shaped around your group. A good day can become the start of something larger.</p><div class="card-foot">{link('meet-me.html','Explore island experiences →')}</div></article></div></div></section><section class="section soft"><div class="wrap"><div class="section-top"><div><p class="eyebrow">From prospective students to professors</p><h2>There is room for your question.</h2></div></div><div class="grid two"><div><p>Students, graduates, teachers, researchers, university leaders, alumni and lifelong learners can each find a different starting point. You can examine a prototype, question an assumption, develop a project or simply explore a subject together.</p><p class="a11y-note">This is Luke's invitation and account of his work. The chapters distinguish existing records and software from proposed organisations, research ambitions and imagined futures.</p></div><div><h3>Joyful Responsible Abundance</h3><p>Joy in being alive. Responsibility for the consequences of our choices. Abundance in the capabilities, resources and opportunities that make worthwhile lives possible.</p>{link('ideas.html','Explore the purpose behind the projects →','text-link')}</div></div></div></section>'''+cta()
page('index.html','A Fair Go in the Age of Superintelligence',f'An invitation to students, researchers, university leaders, alumni and curious communities. Read {chapter_count} chapters, explore connected projects and meet Luke on Straddie.',home)

meet=head('Come meet me on Straddie.','Bring a question, a few good people and a little room for the unexpected. We can shape a conversation, workshop, project tour or island gathering around what interests you.','Minjerribah / North Stradbroke Island','conversation')
meet+='''<section class="section"><div class="wrap"><div class="section-top"><div><p class="eyebrow gold">Six ways to begin</p><h2>Make a day of an idea.</h2></div>'''+link('experiences.html','Explore all experiences →','text-link')+'''</div><div class="category-grid">'''+''.join(f'<a class="category" href="experiences.html?category={cat}">{sprite(cat)}<strong>{esc(label)}</strong></a>' for cat,label in CATS.items())+'''</div><p class="caption">AI-generated concept sprites. Activities, venues, pricing and access are agreed for each enquiry.</p></div></section><section class="section soft"><div class="wrap"><div class="section-top"><div><p class="eyebrow">Your people, your questions</p><h2>Ideas travel better with company.</h2></div></div><div class="grid three">'''+''.join(card(e) for e in experiences[:3])+'''</div></div></section><section class="section"><div class="wrap host-invitation"><figure class="island-host-photo"><img src="assets/luke-beach.webp" alt="Luke Nathan Hayes at the beach with his bodyboard and fins" width="571" height="910" loading="lazy"><figcaption class="caption">Luke, at home by the water.</figcaption></figure><div class="host-invitation-copy"><p class="eyebrow gold">A personal invitation</p><h2>From a shared meal to a shared project.</h2><p>The university invitation is deliberately wide. So are the ways to meet. An informal discussion can sit alongside a creative afternoon, a practical demonstration or a carefully planned group event.</p><p>Luke brings the connections among his projects, his creative work and an appetite for questions. You bring the interests, experience and different perspectives that make the meeting worthwhile.</p>'''+link('gatherings.html','Find a gathering format →','text-link')+'''<div class="season-note host-planning-note"><h3>Let's arrange it properly.</h3><p>Tell Luke who is coming, what you would enjoy and what would make participation comfortable. We will agree the date, venue, activities, price and responsibilities before anything is confirmed.</p><p>Local holiday accommodation and event support can be explored with willing estate agents, owners and suppliers. The proposed ready SET Co-op could help coordinate setup and cleanup as those arrangements develop.</p>'''+link('stay.html','Explore stays & local arrangements →','text-link')+'''</div></div></div></section>'''+cta('Make room for a proper conversation.','Choose a few interests, or start with a blank page. We can work out the shape together.','enquire.html','Plan an enquiry →')
meet+=cta('A little play. A wider circle.','Explore possible links with the Sandy Sports Club Luke is starting, its developing Film Club and Point Lookout Fishing Club, where he is secretary.','clubs.html','Explore clubs & community →')
meet+=cta('Stay a night on Straddie','Bring your own tent and make time for an evening conversation and a short morning session.','experience-straddie-camp-out.html','See the camp-out →')
meet+=cta('Explore local projects','Visit the homepages for island clubs, tools and community proposals.','ideas.html#projects-island','Minjerribah project websites →')
page('meet-me.html','Meet Me on Straddie','Conversations, project tours, workshops, music, shared meals and group gatherings on Minjerribah with Luke Hayes.',meet)

exp=head('An island of possibilities.','Mix a subject you care about with an activity you enjoy. These are starting ideas for a tailored enquiry, with dates, suitability, venues and inclusions agreed together.','Experiences & activities')
exp+='<section class="section"><div class="wrap">'+filters('Search experiences','Try AI, music, ownership or walking',list(CATS.items()))+'<div class="grid three">'+''.join(card(e) for e in experiences)+'</div><p class="empty" data-empty hidden>No matching experiences yet. Try a different word or choose all interests.</p><p class="notice">Plans stay in this browser tab for the session. No personal details are saved here.</p></div></section>'+cta('Something else in mind?','Tell Luke what you would enjoy, or suggest a subject that deserves a gathering.')
page('experiences.html','Experiences & activities','Explore varied island conversations, project tours, workshops, shared meals and creative activities. Build an enquiry around your interests.',exp,'meet-me.html')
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
 project_links = related_project_links('experience-' + e['slug'])
 project_block = ''
 if project_links:
  project_block = '<h2>Related project websites</h2><div class="list-links">' + ''.join(
      link(url, name + ' ↗') for url, name in project_links
  ) + '</div>'
 cat=e.get('category','conversation');cat=cat if cat in CATS else 'conversation';title=e['title']
 body=head(title,e.get('short',''),CATS[cat],cat,experience_art(e))+'<div class="wrap article-layout"><article class="article"><h2>The idea</h2>'+para(e.get('paragraphs',[]))+'<h2>What we could do</h2>'+lis(e.get('activities',[]))+'<h2>Questions we could explore</h2>'+lis(e.get('topics',[]),'questions')+project_block+'<h2>Who might enjoy it</h2>'+para([e.get('audience','Curious visitors, university groups, community collaborators and creative people.')])+'<h2>Making the day work</h2>'+para([e.get('practical','Date, venue, price, group size, access and any permissions are agreed for each enquiry.')])+camp_links+'<p class="source-credit">An experience concept connected with Luke\'s university invitation. This is an invitation to arrange a suitable activity, with a written scope and any required venue or supplier permissions.</p></article>'+aside('Shape your own visit','Add this idea to a short list, then tell Luke about your group.',f'<div class="inline-tools"><button type="button" class="add-plan" data-add-plan="{esc(title)}">Add to my plan</button></div><nav>{link("experiences.html","← All experiences")}{link("stay.html","Stays, access & planning")}{link("read.html","Read the wider invitation")}</nav>')+'</div>'
 if e.get('club_link'):body+=cta('Follow the community connection.','See how Sandy Sports, its developing Film Club and suitable club introductions could influence a programme.','clubs.html','Clubs & community →')
 page('experience-'+e['slug']+'.html',title,e.get('short',''),body,'meet-me.html')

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
read=head('Read at your own pace.','The complete university invitation, from the life behind the work to the occasions through which we can meet. Begin at the start, follow a subject, or find the invitation addressed to you.','A Fair Go in the Age of Superintelligence')
read+='<section class="section"><div class="wrap"><div class="actions">'+button('introduction.html','Start at the introduction →')+button(audience_start,'Find the invitation for you',True)+'</div><p class="reading-hint">Choose a part below to see its chapters. You can return to this list from any chapter.</p><div class="reading-start">'+link('introduction.html','Introduction →')+link('prologue.html','Prologue →')+link('ideas.html#project-sites','Project websites →')+'</div><div class="part-list">'
for i,part in enumerate(parts):
 members=[c for c in chapters if str(c.get('part_number'))==part[0]]
 if not members or part[0]=='begin':continue
 read+='<details class="part-group"'+(' open' if i==1 else '')+'><summary><span>'+esc(part[1].replace('PART ','Part ').title())+'</span><small>'+str(len(members))+' chapters</small></summary><ol start="'+str(members[0]['number'])+'">'+''.join('<li>'+link(c['filename'],c['title'])+'</li>' for c in members)+'</ol></details>'
read+='</div></div></section>'
page('read.html','Read the university invitation',f'Read the full {chapter_count} chapter university invitation by Luke Nathan Hayes, organised into twelve parts with search and chapter navigation.',read)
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
 intro=c.get('part','The university invitation')
 body='<div class="wrap breadcrumb">'+link('read.html','Reading library')+' / '+esc('Introduction' if number==0 else ('Prologue' if number==-1 else 'Chapter '+str(number)))+'</div>'+head(title,'',intro)+'<div class="wrap article-layout"><article class="article">'+chbody+controls+'<p class="source-credit">A Fair Go in the Age of Superintelligence. Luke Nathan Hayes, Strange but True and Aura of Intelligence. December 2026 public reading edition, adapted from the supplied narration manuscript. The ideas and forecasts are the author\'s, with linked sources available for independent examination.</p></article>'+aside('Reading the invitation','Continue with the next chapter below, or return to the chapter list.', '<nav>'+link('read.html','All chapters')+'</nav><div class="inline-tools"><button class="add-plan" data-print type="button">Print this chapter</button></div>')+'</div>'
 page(filename,title,'Read '+title+' in A Fair Go in the Age of Superintelligence by Luke Nathan Hayes.',body,'read.html')

# Gathering formats.
gather=head('Gather around a good question.','A conversation can be public or private, practical or philosophical, an hour together or part of a longer stay. Choose a format, then shape the details around the people.','Meetings, events & small group programmes','stay')
gather_sprites = {
    'A conversation by the water': atlas_sprite('visit-gathering-club-sprites', 0),
    'A creative evening': atlas_sprite('visit-gathering-club-sprites', 1),
}
gather_sprites.update({
    title: atlas_sprite('gathering-sprites', index)
    for index, title in enumerate((
        'A university field day', 'A project roundtable', 'A workshop with something to make',
        'A shared table & listening session', 'An island mini-conference', 'A gathering at a holiday rental',
    ))
})
formats=[('A conversation by the water','A small informal meeting for people who want to understand the work, ask a question or talk through a possible connection. Agree a suitable public meeting place, pace and length.','An introduction, a shared question and a practical next step.'),('A university field day','Bring a class, lab, student society or multidisciplinary group. Pair a prepared discussion with a project briefing, observation exercise or creative activity that suits the group.','A shared focus, accessible materials and a useful reflection afterwards.'),('A project roundtable','Bring a specific question about an Aura, local compute, learning, ownership, community media or another connected proposal. Participants compare assumptions, evidence and possible next investigations.','A question to investigate and an agreed record of what was learned.'),('A workshop with something to make','Turn an idea into a small output: a concept map, story, prototype, research question, event outline or memory structure. Agree the tools and level beforehand.','A tangible draft participants can take away.'),('A shared table & listening session','Bring food and conversation into a suitable permitted venue. A theme, short talk or musical listening session can give the gathering a shape without filling every minute.','A welcoming table, time to listen and plenty of room for conversation.'),('A creative evening','Explore songs, documentary ideas, storytelling or an outdoor screening concept. The programme, venue permissions, equipment, noise limits and any screening rights need to be settled in advance.','A thoughtful creative programme and a clearly agreed event plan.'),('An island mini-conference','Combine several short sessions around a shared enquiry. A university team, alumni group or circle of collaborators might explore multiple connected topics across a day or a stay.','A programme sized for the people and the place.'),('A gathering at a holiday rental','Explore a small private gathering at accommodation approved by its owner and managing agent. Guest numbers, visitors, hours, noise, supplier access and cleanup must fit the property rules.','A clear venue agreement and a comfortable, well organised gathering.')]
gather+='<section class="section"><div class="wrap"><div class="grid two">'+''.join('<article class="card">'+card_visual(gather_sprites[t])+'<span class="tag">By enquiry</span><h3>'+esc(t)+'</h3><p>'+esc(p)+'</p><p><strong>'+esc(o)+'</strong></p><div class="card-foot">'+link('enquire.html?experience='+__import__('urllib.parse',fromlist=['quote']).quote(t),'Discuss this format →')+'</div></article>' for t,p,o in formats)+'</div></div></section><section class="section soft"><div class="wrap"><h2>A programme we agree together.</h2><div class="grid three"><div><h3>Before the day</h3><p>Discuss the purpose, people, preferred timing, venue, access and budget. Agree the responsibilities, inclusions, weather alternative and any supplier arrangements in writing.</p></div><div><h3>During the gathering</h3><p>Leave room for introductions, breaks, participation and the island setting. Recording and photography need clear consent and an agreed purpose.</p></div><div><h3>Afterwards</h3><p>Share any promised notes or outputs, settle agreed arrangements and decide whether there is a useful next conversation. Further collaboration has its own scope.</p></div></div></div></section>'+cta('An occasion that fits your people.','Tell Luke the kind of gathering you have in mind and the question you would like it to open.')
gather+=cta('An island gathering can connect with club life.','Beach activities, film conversations and suitable community introductions can help shape a programme, with each club involved by agreement.','clubs.html','Explore club-linked ideas →')
page('gatherings.html','Meetings, events & gatherings','Explore conversation circles, university field days, workshops, creative evenings, project roundtables and private island gatherings.',gather)

stay=head('Time on the island, well arranged.','A worthwhile visit begins with a practical plan. Bring your interests; we can explore the venue, timing, local services and access that would make the experience work.','Stays, venues & local arrangements','stay')
stay+='<div class="wrap article-layout"><article class="article"><h2>A proposed local collaboration</h2><p>Meet Me on Straddie is being developed as a tourism and events thread of Strange but True. The idea is to connect purposeful gatherings with local accommodation and event services, working with willing people who know the island.</p><p>For an overnight visit, guests could book suitable holiday accommodation through a participating local estate agent or accommodation manager. A separate agreement with Strange but True would set out the conversation, workshop or event being arranged. No accommodation agency or property partnership is currently claimed by this website.</p><h2>Holiday rentals as gathering spaces</h2><p>A rental booking does not automatically permit an event. Before a gathering is proposed at a property, the owner or managing agent would need to approve the intended use. The plan should cover guest numbers, external visitors, vehicle access, noise, hours, furniture, equipment, food, cleaning and neighbour considerations.</p><p>Guests remain responsible for their accommodation booking and its conditions. Accommodation availability, rates, deposits and cancellation terms are confirmed by the accommodation provider. Strange but True would confirm its own service scope and terms separately.</p><h2>Setup, cleanup & ready SET Co-op</h2><p>Luke proposes to outsource suitable setup and cleanup tasks through the developing ready SET Co-op network. That could create a practical link between local work, training, event support and the visitor experience.</p><p>ready SET Co-op is a proposal supported by developing software and project work. A staffed event service, recruitment arrangement or trained crew should only be described as available when willing people and the necessary working arrangements are in place. A quote would name the actual supplier, tasks, responsibilities and costs.</p><div class="actions">'+button('https://readysetco-op.com/','Explore ready SET Co-op',True)+button('https://ready-setco.auraofintelligence.workers.dev/index.html','View the member portal',True)+'</div><h2>What a local agent could help arrange</h2>'+lis(['Suitable accommodation options and clear property rules.','Owner approval for a proposed private meeting or gathering.','Check-in, check-out and approved supplier access.','A single agreed account of guest numbers, visitor arrangements and cleanup requirements.','Separate accommodation and experience terms so everyone knows their responsibilities.'])+'<h2>Plan the journey independently</h2><p>Check current ferry or water-taxi services, connections, public transport, weather and any access advice directly with the relevant providers before travelling. The programme can be shaped around an agreed arrival and departure window. Transport is included only if a quote explicitly names the provider and service.</p><div class="list-links"><a href="https://www.sealink.com.au/north-stradbroke-island/ferry-information/timetable/">SeaLink ferry information and timetables ↗</a><a href="https://www.sealink.com.au/north-stradbroke-island/ferry-status/">Current ferry service status ↗</a><a href="https://parks.qld.gov.au/parks/naree-budjong-djara/visiting-safely">Queensland Parks visitor safety information ↗</a><a href="https://parks.qld.gov.au/before-you-visit/permits-and-fees">Queensland Parks permits and fees ↗</a><a href="https://www.redland.qld.gov.au/Parks-venues-and-sport/Leasing-and-commercial-activities/Temporary-commercial-activity-in-a-park-or-public-open-space">Redland City Council commercial activity guidance ↗</a><a href="https://qyac.net.au/">Quandamooka Yoolooburrabee Aboriginal Corporation ↗</a></div><h3>Comfortable participation</h3><p>Tell Luke about mobility, sensory or other access preferences early. Meeting places differ in surfaces, shade, seating, toilets, noise and transport access. A comfortable seated session may be the best fit for some groups.</p><h2>Respect the place</h2><p>Minjerribah is Quandamooka Country and a living community. A project conversation does not grant access to private property, restricted sites, cultural knowledge or proposed facilities. Cultural experiences should be developed and delivered by people with the relevant authority.</p><h2>For accommodation managers & local suppliers</h2><p>If you would like to explore the model, start with the kind of guests or gatherings you could accommodate and the practical limits of your properties or services. Any referral, hosting, event-support or commercial arrangement needs to be agreed directly before it is offered to visitors.</p></article>'+aside('Make the visit workable','Share your group size, preferred timing, accommodation plans and access needs. A suitable scope can then be discussed.', '<nav>'+link('enquire.html','Discuss a visitor enquiry')+link('enquire.html?experience=Accommodation%20or%20supplier%20collaboration','Explore a local collaboration')+link('gatherings.html','Browse gathering formats')+'</nav>')+'</div>'
stay+=cta('Prefer to camp?','Bring your tent, book your own campground and meet Luke for two short sessions.','experience-straddie-camp-out.html','Explore the Straddie camp-out →')
page('stay.html','Stays, venues & local arrangements','Plan a visit to Minjerribah and explore proposed accommodation-agent collaboration and ready SET Co-op setup and cleanup support.',stay)

about=head('A connected enquiry, with a person behind it.','Luke Nathan Hayes brings together the technical, creative and community projects in this invitation. Strange but True is the business and creative home for conversations, services and the developing Meet Me on Straddie thread.','About Luke & the invitation')
about+='<section class="section"><div class="wrap profile"><div class="profile-photos"><figure class="profile-portrait"><img src="assets/luke-portrait.webp" alt="Portrait of Luke Nathan Hayes" width="1000" height="1250" loading="lazy"><figcaption class="caption">Luke Nathan Hayes, Strange but True.</figcaption></figure><div class="photo-gallery" aria-label="More photographs of Luke"><figure><img src="assets/luke-travel.webp" alt="Luke wearing glasses and a blue shirt while travelling" width="370" height="773" loading="lazy"><figcaption class="caption">A curious traveller.</figcaption></figure><figure><img src="assets/luke-creative.webp" alt="Luke in a patterned jacket and colourful shirt" width="457" height="508" loading="lazy"><figcaption class="caption">A creative streak.</figcaption></figure></div></div><article class="article"><h2>A fair go as a practical question</h2><p>The invitation asks what would give more people the freedom, knowledge, relationships and productive capabilities to shape lives they value. It connects personal experience with ideas about AI, memory, ownership, learning, scientific enquiry, music and community life.</p><p>Luke lives in Amity on Minjerribah / North Stradbroke Island. His work moves between everyday assistance, creative media, public project records and wider research ambitions. The island is one place where those questions can become a conversation among people with different experiences.</p><h2>Several names, connected purposes</h2><p><strong>Strange but True</strong> names Luke\'s sole trader business and creative work. <strong>Aura of Intelligence</strong> names the central personal cognitive and technical endeavour. <strong>i C. infinity</strong> is his musical identity. The projects connect through the purpose of Joyful Responsible Abundance.</p><h2>An invitation to examine</h2><p>The manuscript is an account of Luke\'s work and an invitation to independent enquiry. A public record, a software prototype, an early proposal and an imagined future each offer different kinds of material. Questions and forecasts should be examined through appropriate evidence rather than treated as demonstrated results.</p><p>Universities and organisations named in the invitation are potential participants. Their inclusion does not imply endorsement, funding, affiliation or an agreed partnership.</p><h2>Meet Me on Straddie</h2><p>This developing business thread gives the wider invitation a practical meeting place. Conversations, tours about projects, creative activities and small gatherings can be discussed by enquiry. Facilities that appear in a proposal are not presented as places that visitors can currently tour.</p><div class="actions">'+button('read.html','Read the invitation →')+button('meet-me.html','Explore island experiences',True)+'</div></article></div></section>'
page('about.html','About Luke & the invitation','Meet Luke Nathan Hayes and understand how Strange but True, Aura of Intelligence and Meet Me on Straddie connect.',about,'index.html')

# Local clubs are related communities, with their own decisions and arrangements.
clubdata=json.loads((ROOT/'clubs-content.json').read_text(encoding='utf-8'))
clubs=head(clubdata['title'],clubdata['short'],'Clubs & community')
clubs+='<section class="section"><div class="wrap"><div class="grid two">'
for i,club in enumerate(clubdata['clubs']):
 clubs+='<article class="card"><div class="card-visual">'+atlas_sprite('visit-gathering-club-sprites', i + 2)+'</div><span class="tag">'+esc(club['tag'])+'</span><h2>'+esc(club['title'])+'</h2>'+para(club['paragraphs'])+'<div class="list-links">'+''.join(link(l['url'],l['label']+' ↗') for l in club.get('links',[]))+'</div><div class="card-foot">'+link(club['url'],club['label']+' ↗')+'</div></article>'
clubs+='</div></div></section><section class="section soft"><div class="wrap"><div class="section-top"><div><p class="eyebrow gold">Possible programme shapes</p><h2>Find the right mix for your group.</h2></div></div><div class="grid three">'
for i,programme in enumerate(clubdata['programmes']):
 clubs+='<article class="card">'+card_visual(atlas_sprite('visit-gathering-club-sprites', i + 4) if i < 2 else standalone_sprite('community-programme-sprite'))+'<span class="tag purple">By enquiry & agreement</span><h3>'+esc(programme['title'])+'</h3><p>'+esc(programme['short'])+'</p>'+lis(programme['activities'])+'<div class="list-links">'+''.join(link(l['url'],l['label']+' →') for l in programme['links'])+'</div></article>'
clubs+='</div><p class="intro-note">'+esc(clubdata['arrangements'])+'</p></div></section>'+cta('Tell Luke what your group would enjoy.','A programme can bring together conversation, recreation and creative work. We can explore suitable club involvement and agree the practical details.','enquire.html','Shape an enquiry →')
page('clubs.html','Clubs & community','Explore possible island programmes connected with the proposed Sandy Sports Club, its Film Club and suitable Point Lookout Fishing Club introductions.',clubs,'meet-me.html')

# Visitor-owned brief builder: no messages are sent from this page.
enq=head('Start with what interests you.','Tell Luke what you would like to explore. Build a short brief here, review it, then send it through the existing Strange but True enquiry form.','A conversation is a good beginning')
enq+='''<div class="wrap article-layout"><article><div class="form-card"><h2>Your shortlist</h2><p class="a11y-note" data-plan-empty>You have no activities on your shortlist yet. You can still enquire, or browse the experiences first.</p><ul class="plan-list" data-plan-list></ul><p>'''+link('experiences.html','Browse experiences →','text-link')+'''</p></div><form class="form-card" data-enquiry-builder style="margin-top:1.3rem"><h2>Shape the enquiry</h2><p class="fine">This page prepares a brief. It does not submit or confirm a booking. You will add your contact details on the Strange but True form when you are ready to send.</p><div class="form-grid"><label class="full">What would you like to explore?<select name="kind"><option>Meet Me on Straddie experience</option><option>University or research conversation</option><option>Group gathering or event</option><option>Accommodation or local supplier collaboration</option><option>Speaking, workshop or creative session</option><option>A question about the invitation</option></select></label><label>Preferred date or timing<input name="dates" placeholder="A date, season or flexible timing" maxlength="200"></label><label>Who is coming?<input name="group" placeholder="Approximate group size and interests" maxlength="250"></label><label class="full">Subjects or activities<input name="interests" placeholder="AI, music, a project question, a shared meal..." maxlength="500"></label><label class="full">Venue or accommodation plans<input name="venue" placeholder="Booked independently, exploring options, or not needed" maxlength="400"></label><label class="full">Access or participation preferences<input name="access" placeholder="Seating, step-free access, quiet setting, breaks..." maxlength="500"><span class="fine">Share practical preferences only. Medical details are not needed.</span></label><label class="full">Anything else Luke should know?<textarea name="message" rows="5" maxlength="2500" placeholder="Your question, the purpose of the gathering or a rough budget if you have one."></textarea></label><label class="full check"><input type="checkbox" required><span>I understand that this is an enquiry. Dates, activities, venue, prices and inclusions need to be agreed before a booking is confirmed.</span></label><div class="full"><button type="submit" class="button">Review my enquiry brief →</button></div></div></form><section class="form-card" data-brief-review hidden style="margin-top:1.3rem"><h2>Review, then send.</h2><p class="fine">Your brief will be carried into the existing Strange but True enquiry form. Check the details there and submit that form to send the enquiry. You can also copy the brief if needed.</p><label>Your prepared brief<textarea data-brief-text rows="12" readonly></textarea></label><div class="actions"><a class="button" data-open-contact href="https://strangebuttrue.xyz/contact.html?topic=Meet%20Me%20on%20Straddie">Open the enquiry form →</a><button class="button secondary" data-copy-brief type="button">Copy brief</button></div></section></article>'''+aside('What happens next?','Luke can reply to discuss a suitable format, availability, venue, price and any local supplier arrangements.', '<nav>'+link('https://strangebuttrue.xyz/contact.html?topic=Meet%20Me%20on%20Straddie','Go straight to the existing form')+link('stay.html','Stays & local arrangements')+link('privacy.html','Privacy & booking notes')+'</nav><p class="notice">No payment is taken here. This page does not reserve dates or accommodation.</p>')+'</div>'
page('enquire.html','Start a conversation','Build an enquiry about the university invitation, an island experience, group event, accommodation collaboration or workshop.',enq)

privacy=head('Clear arrangements, from the start.','A few practical notes about enquiries, information, permissions and the developing services described on this website.','Privacy & terms')
privacy+='<div class="wrap article-layout"><article class="article"><h2>Your information</h2><p>This static website does not operate visitor accounts or take payments. The experience shortlist is stored in your current browser session. The enquiry builder prepares a brief on your device and opens the existing Strange but True contact form with the brief in the link. That link may remain in your browser history, so keep the content brief and avoid sensitive information.</p><p>Your name, reply details and message are submitted only when you send the existing contact form. Its handling is covered by the Strange but True privacy notice. You can instead open that form directly and write a fresh message.</p><h2>External links & hosting</h2><p>Pages link to public project websites and independent providers. Those services have their own privacy practices. Hosting providers may process ordinary network information needed to serve the website securely. This site does not add advertising trackers or analytics scripts.</p><h2>Enquiry, quote & confirmation</h2><p>An activity concept, shortlist or submitted enquiry is not a confirmed booking. A written quote or agreement should identify the service provider, date, venue, activities, inclusions, price, supplier responsibilities, access arrangements and any weather or cancellation terms. Accommodation, travel and third-party services are separately arranged unless the agreement explicitly includes them.</p><h2>Proposals & participation</h2><p>ready SET Co-op, proposed facilities and other developing initiatives are presented as proposals where applicable. Their appearance on this website does not establish staffing, availability, approvals, funding or a partnership. Cultural interpretation and access require the relevant authority.</p><h2>Creative & research material</h2><p>Original material is published under the Strange But True Public Source Licence. Read the terms before reusing it, particularly for institutional, government or commercial purposes. Third-party material retains its own rights. AI-generated illustrations represent concepts and are not evidence that an activity or facility exists.</p><div class="list-links">'+link('https://strangebuttrue.xyz/privacy.html','Strange but True privacy notice ↗')+link('https://strangebuttrue.xyz/terms.html','Strange but True terms ↗')+link('LICENCE.md','Public source licence ↗')+'</div></article>'+aside()+'</div>'
page('privacy.html','Privacy & terms','Practical privacy, enquiry and booking notes for the university invitation and Meet Me on Straddie.',privacy)
# No misleading single-page application fallback.
page('404.html','Page not found','Find the university invitation, ideas library or island experiences. ',head('That path is still unexplored.','Choose a doorway below and pick up the conversation.','Page not found')+'<section class="section"><div class="wrap actions">'+button('index.html','Return to the invitation')+button('read.html','Browse the chapters',True)+button('meet-me.html','Meet Me on Straddie',True)+'</div></section>')
urls=[p.name for p in OUT.glob('*.html') if p.name not in ('404.html',)]
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n', encoding='utf-8')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+(u if u!='index.html' else '')+'</loc></url>' for u in sorted(urls))+'</urlset>', encoding='utf-8')
(OUT/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  X-Frame-Options: DENY\n', encoding='utf-8')
print('Built',len(urls),'pages,',len(chapters),'reading sections,',len(experiences),'experiences and',len(themes),'topic guides')
