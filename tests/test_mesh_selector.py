"""Scoring and page contract for the client-side mesh selector."""
import json
import os
import subprocess

from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = os.path.join(ROOT, 'public')
SITE = 'https://ungovernable.tech'


def _mod():
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'scripts'))
    import mesh_selector
    return mesh_selector


def run_build():
    r = subprocess.run(['python3', os.path.join(ROOT, 'scripts', 'build.py')],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-3000:]


def test_every_scenario_ranks_all_six_stacks():
    ms = _mod()
    n = 0
    for c in ms.CONNECTIVITY:
        for t in ms.THREATS:
            for r in ms.RANGES:
                for b in ms.BUDGETS:
                    ranked = ms.rank(c, t, r, b)
                    assert [row['id'] for row in ranked]
                    assert {row['id'] for row in ranked} == set(ms.STACK_BY_ID)
                    scores = [row['score'] for row in ranked]
                    assert scores == sorted(scores, reverse=True)
                    for row in ranked:
                        assert 0 <= row['score'] <= 100
                        assert row['fit'] in ('strong', 'partial', 'poor', 'unfit')
                    n += 1
    assert n == 3 * 4 * 3 * 3


def test_offgrid_marks_internet_stacks_unfit():
    ms = _mod()
    ranked = {row['id']: row for row in ms.rank('offgrid', 'griddown', 'local', 'phone')}
    assert ranked['nostr']['fit'] == 'unfit'
    assert ranked['simplex']['fit'] == 'unfit'
    assert ranked['briar']['fit'] != 'unfit'
    assert ranked['briar']['score'] > ranked['nostr']['score']


def test_phone_budget_marks_meshtastic_unfit():
    ms = _mod()
    ranked = {row['id']: row for row in ms.rank('offgrid', 'griddown', 'regional', 'phone')}
    assert ranked['meshtastic']['fit'] == 'unfit'
    assert any('LoRa' in b for b in ranked['meshtastic']['blockers'])


def test_regional_lora_budget_prefers_meshtastic_or_reticulum():
    ms = _mod()
    ranked = ms.rank('offgrid', 'griddown', 'regional', 'lora')
    assert ranked[0]['id'] in ('meshtastic', 'reticulum')
    assert ranked[0]['fit'] != 'unfit'


def test_metadata_phone_global_prefers_simplex_or_briar():
    ms = _mod()
    ranked = ms.rank('full', 'metadata', 'global', 'phone')
    assert ranked[0]['id'] in ('simplex', 'briar')
    atak = next(r for r in ranked if r['id'] == 'atak')
    assert atak['score'] < ranked[0]['score']


def test_tactical_pi_prefers_atak():
    ms = _mod()
    ranked = ms.rank('offgrid', 'tactical', 'local', 'pi')
    assert ranked[0]['id'] == 'atak'


def test_deplatform_full_internet_prefers_nostr_or_simplex():
    ms = _mod()
    ranked = ms.rank('full', 'deplatform', 'global', 'phone')
    assert ranked[0]['id'] in ('nostr', 'simplex')


def test_checklist_is_markdown_and_names_the_scenario():
    ms = _mod()
    md = ms.checklist_markdown('offgrid', 'griddown', 'local', 'phone')
    assert md.startswith('# Sovereign comms setup checklist')
    assert 'Zero internet, off-grid' in md
    assert 'Phone only' in md
    assert 'Briar' in md
    assert 'https://ungovernable.tech/' in md
    assert 'bitstonks' not in md.lower()
    assert 'codepnx' not in md.lower()


def test_unknown_constraint_raises():
    ms = _mod()
    try:
        ms.rank('satellite', 'metadata', 'local', 'phone')
    except ValueError:
        return
    raise AssertionError('expected ValueError')


def test_built_selector_page_and_json():
    run_build()
    page = os.path.join(PUBLIC, 'tools', 'mesh-selector', 'index.html')
    tools = os.path.join(PUBLIC, 'tools', 'index.html')
    assert os.path.isfile(page) and os.path.isfile(tools)
    html = open(page, encoding='utf-8').read()
    soup = BeautifulSoup(html, 'html.parser')
    assert soup.find('title').get_text() == (
        'Sovereign comms and mesh selector — ungovernable.tech')
    desc = soup.find('meta', attrs={'name': 'description'})['content']
    assert desc.endswith('.')
    assert soup.find('link', rel='canonical')['href'] == SITE + '/tools/mesh-selector/'
    assert soup.find('meta', attrs={'property': 'og:image'})['content'].endswith(
        '/assets/og/mesh-selector.png')
    assert soup.find('meta', attrs={'name': 'twitter:card'})['content'] == 'summary_large_image'
    types = {json.loads(sc.string).get('@type')
             for sc in soup.find_all('script', type='application/ld+json')}
    assert types >= {'WebApplication', 'FAQPage', 'BreadcrumbList'}
    assert soup.find('h1').get_text() == 'Sovereign comms and mesh selector'
    assert soup.select('.mesh-chip')
    assert len(soup.select('.mesh-card')) == 6
    assert 'Copy setup checklist' in html
    assert '/assets/js/mesh-selector.js' in html
    payload = json.load(open(os.path.join(PUBLIC, 'assets', 'mesh-selector.json'),
                             encoding='utf-8'))
    assert len(payload['results']) == 108
    assert payload['default']['connectivity'] == 'censored'
    sm = open(os.path.join(PUBLIC, 'sitemap.xml'), encoding='utf-8').read()
    assert SITE + '/tools/' in sm
    assert SITE + '/tools/mesh-selector/' in sm
    llms = open(os.path.join(PUBLIC, 'llms.txt'), encoding='utf-8').read()
    assert '/tools/mesh-selector/' in llms
    home = open(os.path.join(PUBLIC, 'index.html'), encoding='utf-8').read()
    assert 'href="/tools/mesh-selector/"' in home
    assert 'href="/tools/"' in home
