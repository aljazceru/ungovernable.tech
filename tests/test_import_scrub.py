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


def test_briefing_description_borrows_a_sentence_when_headline_is_short():
    body = '## TL;DR\n\n1. **No Apple 1.0.8.** Releases still top out at 1.0.7, published in June.\n'
    d = iv.briefing_description(body, None, '2026-10-28', [], 'pir')
    assert 70 <= len(d) <= 160 and d.endswith('.')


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
