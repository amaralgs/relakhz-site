"""Guarda de alegações médicas (copy do site, EN e PT) e exceções vindas do tracker."""
from conftest import RELAKZ
from relsite import catalog, claims

TRACKER = RELAKZ / "catalog_tracker.csv"


def test_find_claims_catches_banned_terms_in_both_languages():
    assert claims.find_claims("This cures insomnia and heals you", "en") == ["cures", "insomnia", "heals"]
    assert claims.find_claims("Anxiety Relief for everyone", "en") == ["anxiety relief"]
    assert claims.find_claims("Healthy sleep habits and a wellness routine", "en") == []
    assert claims.find_claims("Alivia a ansiedade e trata a insônia", "pt") == ["alivia", "trata", "insônia"]
    assert claims.find_claims("Curadoria de sons para o dia", "pt") == []


def test_disclaimers_say_it_is_not_a_substitute_for_medical_advice():
    assert "medical" in claims.DISCLAIMER["en"].lower()
    assert "médic" in claims.DISCLAIMER["pt"].lower()
    for lang, text in claims.DISCLAIMER.items():
        assert claims.find_claims(text, lang) == [], lang


def test_tracker_strings_with_claim_terms_are_exactly_the_named_exceptions(tmp_path):
    links = tmp_path / "links.json"
    links.write_text("{}", encoding="utf-8")
    strings = set()
    for album in catalog.load_albums(TRACKER, links):
        strings.add(album.title)
        strings.update(t.title for t in album.tracks)
    flagged = {s for s in strings if claims.find_claims(s, "en")}
    assert flagged == set(claims.TRACKER_CLAIM_EXCEPTIONS)
