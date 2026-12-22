"""Regression tests for real-world sponsorship wording we've seen in postings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config_loader import load_filters
from filters.sponsorship import sponsorship_status

S = load_filters()["sponsorship"]
RED = [
    "the Company may not be able to employ candidates for this role who have United States work authorization "
    "related to certain U.S. visa categories, or support future H-1B sponsorship at this time.",          # Roblox
    "Fidelity will not provide immigration sponsorship for this position.",                               # Fidelity
    "This candidate must be a U.S. citizen (U.S. born or naturalized).",                                  # Salesforce
    "This position requires a USA TS/SCI with Polygraph security access level.",                          # clearance
    "Applicants must be authorized to work in the U.S. without sponsorship now or in the future.",
    # Dec 15 2026 evidenced-check quotes (real posting language)
    "We are not able to sponsor visa candidates for this role now or in the future.",
    "American Express will not pursue visa sponsorship for this position.",
    "Visa sponsorship is not available for this position.",
    "Immigration Sponsorship support will NOT be available for this position.",
    "Qualified Applicants will not require employer sponsored work authorization now or in the future.",
    "This role is not eligible for employment-based sponsorship.",
    "This position is not eligible for F1 and J1 students. It is not available for any work sponsorship.",
    "We are unable to sponsor or take over sponsorship of an employment visa at this time.",
]
NOT_RED = [
    "We are an equal opportunity employer. Join our team in Boston.",
    "We consider all applicants regardless of national origin or citizenship status.",
    "Candidates may not be able to relocate. We support H-1B sponsorship for this role.",
    "We do sponsor and take over sponsorship of employment visas for this role.",
    "Visa sponsorship is available for this position. We are an equal opportunity employer.",
    "We are an equal opportunity employer and do not discriminate on the basis of race, color, religion, sex, national origin, disability, or veteran status.",
    "Candidates must be authorized to work in the U.S. Sponsorship may be available for exceptional candidates.",
    "You will build Sponsored Products features that do not add latency to ad serving.",
    "Partner with executive sponsors who are not technical to define the roadmap.",
    "Get executive sponsorship that is not optional for the launch.",
]


def test_red_cases():
    for t in RED:
        assert sponsorship_status(t, S) == "red", t


def test_not_red_cases():
    for t in NOT_RED:
        assert sponsorship_status(t, S) != "red", t
