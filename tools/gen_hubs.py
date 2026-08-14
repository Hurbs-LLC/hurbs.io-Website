"""Build the guide hubs: public/guides/index.html, public/<hub>/index.html,
and public/<hub>/<slug>.html from tools/hubs/<hub>/*.html fragments plus
hub_data.py. Same pattern as gen_blog.py: spokes missing a fragment are
skipped, so hubs can ship section by section."""
import os
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hub_data import HUBS, SPOKES, HUBS_BY_SLUG, HUB_DATE, HUB_DATE_ISO
from blog_data import POSTS, LANES
from common import head, nav, cta_band, blog_cards, FOOTER, e

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAG_DIR = os.path.join(REPO, 'tools', 'hubs')
POSTS_BY_SLUG = {p['slug']: p for p in POSTS}


def fragment_path(spoke):
    return os.path.join(FRAG_DIR, spoke['hub'], spoke['slug'] + '.html')


def live_spokes():
    return [s for s in SPOKES if os.path.exists(fragment_path(s))]


def other_hubs(current_slug):
    rows = '\n'.join(
        f'''    <a href="/{h['slug']}/" class="other-row">
      <div class="ledger-sq sq-{h['color']}"></div>
      <span class="other-title">{e(h['title'])}</span>
      <span class="other-arrow">→</span>
    </a>''' for h in HUBS if h['slug'] != current_slug)
    return f'''  <section class="others">
    <div class="others-head"><span>MORE GUIDES</span></div>
{rows}
  </section>'''


def spoke_page(spoke, live_by_slug):
    hub = HUBS_BY_SLUG[spoke['hub']]
    color = hub['color']
    lane_title = LANES[hub['lane']][2]
    body = open(fragment_path(spoke), encoding='utf-8').read().strip()
    mailto = 'mailto:mason@hurbs.io?subject=' + quote('Question about ' + hub['title'])

    related_rows = []
    for slug in spoke['related']:
        q = live_by_slug.get(slug)
        if not q:
            continue
        q_hub = HUBS_BY_SLUG[q['hub']]
        related_rows.append(f'''    <a href="/{q['hub']}/{q['slug']}" class="other-row">
      <div class="ledger-sq sq-{q_hub['color']}"></div>
      <span class="other-title">{e(q['title'])}</span>
      <span class="ledger-hint">{e(q_hub['title'])}</span>
      <span class="other-arrow">→</span>
    </a>''')
    related_rows.append(f'''    <a href="/{hub['slug']}/" class="other-row">
      <div class="ledger-sq sq-{color}"></div>
      <span class="other-title">The whole {e(hub['title'])} guide</span>
      <span class="ledger-hint">Pillar</span>
      <span class="other-arrow">→</span>
    </a>''')
    related_section = '  <section class="others">\n    <div class="others-head"><span>RELATED READING</span></div>\n' \
        + '\n'.join(related_rows) + '\n  </section>\n'

    cards = ''
    if spoke.get('posts'):
        cards = blog_cards(spoke['posts'], POSTS_BY_SLUG, LANES, heading='From the blog') + '\n'

    jsonld = [{
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': spoke['title'],
        'description': spoke['description'],
        'datePublished': HUB_DATE_ISO,
        'dateModified': HUB_DATE_ISO,
        'url': f"https://hurbs.io/{hub['slug']}/{spoke['slug']}",
        'mainEntityOfPage': f"https://hurbs.io/{hub['slug']}/{spoke['slug']}",
        'image': 'https://hurbs.io/img/og.png',
        'articleSection': hub['title'],
        'author': {'@type': 'Organization', 'name': 'Hurbs LLC', 'url': 'https://hurbs.io'},
        'publisher': {'@type': 'Organization', 'name': 'Hurbs LLC', 'url': 'https://hurbs.io',
                      'logo': {'@type': 'ImageObject', 'url': 'https://hurbs.io/img/hurbs.svg'}},
    }, {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Guides', 'item': 'https://hurbs.io/guides/'},
            {'@type': 'ListItem', 'position': 2, 'name': hub['title'], 'item': f"https://hurbs.io/{hub['slug']}/"},
            {'@type': 'ListItem', 'position': 3, 'name': spoke['title'], 'item': f"https://hurbs.io/{hub['slug']}/{spoke['slug']}"},
        ],
    }]

    return head(f"{spoke['title']} | Hurbs LLC", spoke['description'],
                canonical=f"/{hub['slug']}/{spoke['slug']}", og_type='article', jsonld=jsonld) + f'''
<div class="page">
{nav('guides')}

  <header class="post-hero">
    <a href="/{hub['slug']}/" class="svc-breadcrumb">← {e(hub['title'].upper())} GUIDE</a>
    <div class="post-lane">
      <div class="svc-sq sq-{color}"></div>
      <a href="/{hub['slug']}/" class="post-lane-link">{e(hub['title'].upper())}</a>
      <span class="post-type">GUIDE</span>
    </div>
    <h1>{e(spoke['title'])}</h1>
    <div class="post-meta">{HUB_DATE} · by the Hurbs crew</div>
  </header>

  <article class="post">
{body}
    <div class="post-cta">
      <p>Want this handled instead of homeworked? That's the job.</p>
      <a href="{mailto}" class="btn btn--sm">Email us →</a>
    </div>
  </article>

{related_section}{cards}{cta_band()}

{FOOTER}
'''


def pillar_page(hub, live_by_slug):
    color = hub['color']
    lane = hub['lane']
    lane_title = LANES[lane][2]

    sections = []
    for heading, slugs in hub['sections']:
        rows = []
        for slug in slugs:
            s = live_by_slug.get(slug)
            if not s:
                continue
            rows.append(f'''    <a href="/{hub['slug']}/{s['slug']}" class="ledger-row ledger-row--blog">
      <div class="ledger-sq sq-{color}"></div>
      <span class="ledger-title ledger-title--blog">{e(s['title'])}</span>
      <span class="ledger-hint">{e(s['hint'])}</span>
      <span class="ledger-arrow">→</span>
    </a>''')
        if not rows:
            continue
        sections.append(f'''  <section class="blog-lane">
    <div class="section-head">
      <h2>{e(heading)}</h2>
      <a href="/services/{lane}" class="section-head-hint" style="text-decoration:none">THE SERVICE →</a>
    </div>
{chr(10).join(rows)}
  </section>''')
    sections_html = '\n\n'.join(sections)

    live = [live_by_slug[slug] for _, slugs in hub['sections'] for slug in slugs if slug in live_by_slug]
    jsonld = [{
        '@context': 'https://schema.org',
        '@type': 'CollectionPage',
        'name': f"{hub['title']} guide",
        'description': hub['description'],
        'url': f"https://hurbs.io/{hub['slug']}/",
        'publisher': {'@type': 'Organization', 'name': 'Hurbs LLC', 'url': 'https://hurbs.io',
                      'logo': {'@type': 'ImageObject', 'url': 'https://hurbs.io/img/hurbs.svg'}},
        'hasPart': [
            {'@type': 'Article', 'headline': s['title'], 'description': s['description'],
             'url': f"https://hurbs.io/{hub['slug']}/{s['slug']}"} for s in live
        ],
    }, {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Guides', 'item': 'https://hurbs.io/guides/'},
            {'@type': 'ListItem', 'position': 2, 'name': hub['title'], 'item': f"https://hurbs.io/{hub['slug']}/"},
        ],
    }]

    cards = blog_cards(hub['featured_posts'], POSTS_BY_SLUG, LANES, heading='From the blog')
    mailto = 'mailto:mason@hurbs.io?subject=' + quote('Question about ' + hub['title'])

    return head(f"{hub['title']}: the Hurbs guide | Hurbs LLC", hub['description'],
                canonical=f"/{hub['slug']}/", jsonld=jsonld) + f'''
<div class="page">
{nav('guides')}

  <header class="about-hero">
    <a href="/guides/" class="svc-breadcrumb">← ALL GUIDES</a>
    <div class="post-lane">
      <div class="svc-sq sq-{color}"></div>
      <a href="/services/{lane}" class="post-lane-link">{e(lane_title.upper())}</a>
    </div>
    <h1>{e(hub['h1'])}</h1>
    <p class="about-intro">{e(hub['intro'])}</p>
    <a href="{mailto}" class="btn btn--sm">Ask us about this →</a>
  </header>

{sections_html}

{cards}

{other_hubs(hub['slug'])}

{cta_band()}

{FOOTER}
'''


def guides_index(live_by_slug):
    rows = []
    for h in HUBS:
        count = sum(1 for _, slugs in h['sections'] for slug in slugs if slug in live_by_slug)
        rows.append(f'''    <a href="/{h['slug']}/" class="ledger-row ledger-row--blog">
      <div class="ledger-sq sq-{h['color']}"></div>
      <span class="ledger-title ledger-title--blog">{e(h['title'])}</span>
      <span class="ledger-hint">{count} guides</span>
      <span class="ledger-arrow">→</span>
    </a>''')
    jsonld = {
        '@context': 'https://schema.org',
        '@type': 'CollectionPage',
        'name': 'Guides',
        'description': 'Topic guides for owners making IT decisions: managed IT, business continuity, cloud migration, and AI at work.',
        'url': 'https://hurbs.io/guides/',
        'publisher': {'@type': 'Organization', 'name': 'Hurbs LLC', 'url': 'https://hurbs.io',
                      'logo': {'@type': 'ImageObject', 'url': 'https://hurbs.io/img/hurbs.svg'}},
        'hasPart': [
            {'@type': 'CollectionPage', 'name': f"{h['title']} guide",
             'url': f"https://hurbs.io/{h['slug']}/"} for h in HUBS
        ],
    }
    return head('Guides | Hurbs LLC',
                'Topic guides for owners making IT decisions: managed IT costs and contracts, business continuity, cloud migration, and putting AI to work. No fluff, no gate.',
                canonical='/guides/', jsonld=jsonld) + f'''
<div class="page">
{nav('guides')}

  <header class="about-hero">
    <div class="kicker">THE GUIDES</div>
    <h1>Read up before you buy.</h1>
    <p class="about-intro">The blog answers how-to questions. These guides answer buying questions: what things cost, which option fits, and what good looks like. Each one is a topic walked end to end, written by the people who do the work.</p>
  </header>

  <section class="blog-lane">
    <div class="section-head">
      <h2>Pick a topic</h2>
      <a href="/blog/" class="section-head-hint" style="text-decoration:none">THE BLOG →</a>
    </div>
{chr(10).join(rows)}
  </section>

{cta_band()}

{FOOTER}
'''


def main():
    live = live_spokes()
    live_by_slug = {s['slug']: s for s in live}
    missing = [s['slug'] for s in SPOKES if s['slug'] not in live_by_slug]

    os.makedirs(os.path.join(REPO, 'public', 'guides'), exist_ok=True)
    with open(os.path.join(REPO, 'public', 'guides', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(guides_index(live_by_slug))

    for hub in HUBS:
        out_dir = os.path.join(REPO, 'public', hub['slug'])
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(pillar_page(hub, live_by_slug))

    for s in live:
        out_dir = os.path.join(REPO, 'public', s['hub'])
        with open(os.path.join(out_dir, s['slug'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(spoke_page(s, live_by_slug))

    print(f'built {len(HUBS)} hubs + guides index; {len(live)} spokes; missing fragments: {len(missing)}')
    if missing:
        print('  ' + ', '.join(missing))


if __name__ == '__main__':
    main()
