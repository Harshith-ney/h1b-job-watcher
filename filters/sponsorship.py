"""Regex sponsorship hint. red = explicit restriction found, green = explicitly offered, yellow = unknown.

Two layers:
1. Explicit red/green flag patterns from config (citizens-only, clearance, ITAR, ...).
2. Sentence-scoped negation rule: a negation word (not/no/unable/cannot/ineligible/...)
   within 10 words of a sponsorship term, in a sentence with visa/immigration context,
   counts as a restriction. Catches "sponsorship is not available", "will not pursue visa
   sponsorship", "not able to sponsor ... now or in the future" without listing every phrase.
   Abbreviations ("U.S.", "e.g.") do not split sentences; non-visa uses such as
   "Sponsored Products" or "executive sponsors" never trigger it.
"""
from __future__ import annotations

import re

from filters._util import matches

_ABBREV = re.compile(r"\b(U\.S\.A|U\.S|e\.g|i\.e|etc|vs|Mr|Mrs|Ms|Dr|Inc|Corp|Ltd)\.", re.IGNORECASE)
_SENTENCE_SPLIT = re.compile(r"[.!?;\n]+")
_NEGATION = re.compile(
    r"\b(not|no|never|unable|cannot|can'?t|won'?t|ineligible|without|doesn'?t|don'?t|isn'?t|aren'?t)\b",
    re.IGNORECASE,
)
_SPONSOR = re.compile(r"\bsponsor(?:ship|ships|ed|ing|s)?\b", re.IGNORECASE)
_VISA_CONTEXT = re.compile(
    r"sponsorship|visa|immigration|h-?1b|employment[- ]based|work authori[sz]ation|\bopt\b|\bcpt\b|f-?1",
    re.IGNORECASE,
)
_NON_VISA = re.compile(
    r"sponsored (products?|brands?|display|ads?|content|listings?|search)"
    r"|executive sponsors?(hip)?|(event|corporate|project) sponsors?(hip)?",
    re.IGNORECASE,
)


def _sentences(text: str) -> list[str]:
    protected = _ABBREV.sub(lambda m: m.group(0).replace(".", "\x00"), text or "")
    return [s.replace("\x00", ".") for s in _SENTENCE_SPLIT.split(protected) if s.strip()]


def _sentence_negation_restriction(description: str, cfg: dict) -> bool:
    if not cfg.get("sentence_negation_rule", True):
        return False
    for sentence in _sentences(description):
        sponsor = _SPONSOR.search(sentence)
        if not sponsor or not _VISA_CONTEXT.search(sentence):
            continue
        if _NON_VISA.search(sentence) and "visa" not in sentence.lower():
            continue
        negations = list(_NEGATION.finditer(sentence))
        if not negations:
            continue
        sponsor_idx = len(sentence[: sponsor.start()].split())
        if any(abs(len(sentence[: n.start()].split()) - sponsor_idx) <= 10 for n in negations):
            return True
    return False


def sponsorship_status(description: str, cfg: dict) -> str:
    if matches(cfg.get("red_flags"), description):
        return "red"
    if _sentence_negation_restriction(description, cfg):
        return "red"
    if matches(cfg.get("green_flags"), description):
        return "green"
    return "yellow"
