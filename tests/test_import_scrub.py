"""Vault process language must never reach the site; the importer scrubs and guards it."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import import_vault as iv


def scrub(text):
    for a, b in iv.PRE_SCRUB:
        text = text.replace(a, b)
    for a, b in iv.VAULT_LANG:
        text = text.replace(a, b)
    for rx, rep in iv.INTERNAL_PROSE:
        text = re.sub(rx, rep, text)
    return iv.scrub_run(text)


def test_gap_and_backlog_language_is_removed():
    out = scrub('The gap this note fills explicitly asked for a **data** switch. No backlog row is discharged.')
    assert not iv.LEAK_GUARD.search(out)
    assert out.startswith('This section covers a **data** switch.')


def test_this_run_becomes_this_update():
    assert scrub('This run did not parse it; as for this run, no.') == \
        'This update did not parse it; as for this update, no.'


def test_the_vault_that_is_not_the_site_is_preserved():
    out = scrub('the vault is app-level, not OS-level; Once an SSH key exists in the vault, it fails.')
    assert "Tella's vault is app-level" in out
    assert 'Keep vault' in out
    assert 'this library' not in out


def test_tidy_dek_drops_authoring_notes_and_caps_length():
    dek = ('A real subtitle. Facts below were read on 2026-11-15 from BIP 78 and BIP 77. '
           'Versions below were read on 2026-11-15.')
    assert iv.tidy_dek(dek, '') == 'A real subtitle.'


def test_guard_flags_surviving_internal_language():
    for bad in ('gap G26 explainer', 'the gap row flagged', 'earlier vault claim', "the vault's read"):
        assert iv.LEAK_GUARD.search(bad), bad


def test_capitalised_vault_leaks_are_scrubbed_and_guarded():
    out = scrub('## Integration Points in the Vault')
    assert out == '## How it connects to other topics'
    assert iv.LEAK_GUARD.search('see the notes in the Vault for details')
    assert iv.LEAK_GUARD.search('a Vault note covers it')


def test_legitimate_vault_uses_are_not_flagged():
    for ok in ('Azure Key Vault Secure Key Release', 'HashiCorp Vault plugin for SGX',
               'OCI Vault', 'Bitcoin Vaults without changing consensus rules',
               'High Availability Vault for Events on Nostr', 'Cobo Vault'):
        assert not iv.LEAK_GUARD.search(ok), ok
        assert scrub(ok) == ok


def test_briefing_pointers_are_stripped_from_entries():
    link = '[PIR Wednesday \u2014 October 21 2026 Weekly Update](/briefings/pir/2026-10-21/)'
    text = ('Keep this sentence. See %s. Keep this too.\n'
            '- %s \u2014 the refutation week\n'
            'A claim (see the [Aug 6](/briefings/web-of-trust/2026-08-06/)) stands.\n'
            '| Row | Detail: [x](/briefings/pir/2026-10-21/) |\n'
            'Words in [the August 22 update](/briefings/post-quantum/2026-08-22/) stay.\n'
            'Fact **A** (full timeline in the [August 22 update](/briefings/post-quantum/2026-08-22/) \u00a71): B.\n'
            'Full citations are in %s. Next point.' % (link, link, link))
    out = iv.strip_briefing_links(text)
    assert '/briefings/' not in out
    assert 'Keep this sentence. Keep this too.' in out
    assert 'the refutation week' not in out
    assert 'A claim stands.' in out
    assert 'Words in the August 22 update stay.' in out
    assert 'Fact **A**: B.' in out
    assert 'Full citations' not in out and 'Next point.' in out
    mixed = iv.strip_briefing_links(
        'Top.\n\nSee [MTC](/kb/mtc/) and [PQS \u2014 August 01 2026 Weekly Update](/briefings/post-quantum/2026-08-01/) for full details.\n\n'
        'See %s.\n\nEnd.' % link)
    assert 'See [MTC](/kb/mtc/) for full details.' in mixed      # real link survives
    assert '\n\n\n' not in mixed and 'Weekly Update' not in mixed


def test_entry_text_without_briefing_links_is_unchanged():
    text = 'See [Tor](/kb/tor/) for more.\n\n| a | b |\n'
    assert iv.strip_briefing_links(text) == text


def test_changelog_groups_briefings_by_iso_week_and_ranks_entries():
    class Idx:
        brief_specs = [{'series': 'pir', 'name': 'PIR Wednesday'},
                       {'series': 'naming', 'name': 'Decentralized DNS Monday'}]
    seen = {('pir', '2026-10-28'): {'n': 2, 'links': ['/kb/a/', '/kb/b/']},
            ('naming', '2026-10-26'): {'n': 1, 'links': ['/kb/a/']},
            ('pir', '2026-10-21'): {'n': 1, 'links': ['/kb/c/']}}
    out = iv.changelog_from_briefings(Idx, seen)
    assert [x['date'] for x in out] == ['2026-10-28', '2026-10-21']
    assert out[0]['series'] == ['Decentralized DNS', 'PIR']
    assert out[0]['most_cited'] == ['/kb/a/', '/kb/b/'] and out[0]['cited_total'] == 2


def test_verb_phrase_this_run_is_left_alone():
    assert scrub('Always ask "can this run locally?" before a TEE.') == 'Always ask "can this run locally?" before a TEE.'
    assert not iv.LEAK_GUARD.search('can this run locally?')


def test_fetched_this_run_drops_the_phrase():
    assert scrub('fetched this run (100 papers)') == 'fetched (100 papers)'


def test_weekly_contract_vocabulary_is_rewritten():
    out = scrub('- **W45 contract \u2014 PR #2519 has a reply.**\n\n## Contract discharge\n\nthis sweep')
    assert out.startswith('- **PR #2519') and '## Open items resolved' in out and 'this update' in out


def test_provenance_notes_do_not_stay_in_body():
    # exercised through the transform in the full import; guard that the pattern exists
    assert iv.DEK_PROCESS.search('Facts below were read on 2026-11-24 from lnbits.com')


def test_iso_week_labels_and_window_jargon_are_rewritten():
    assert scrub('unchanged through W41; no -02 in W42') == 'unchanged through week 41; no -02 in week 42'
    assert scrub('shipped in-window; no release this window') == 'shipped in the period; no release this period'
    assert scrub('no release in this window') == 'no release in this period'
    assert iv.LEAK_GUARD.search('the Oct 16 weekly confirmed')
    assert iv.LEAK_GUARD.search('W41 cycle')
