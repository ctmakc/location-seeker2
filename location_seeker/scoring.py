"""Lead and contact scoring helpers derived from the PRD."""
from typing import Iterable, Optional

from .database import ContactType


def compute_contact_grade(contacts: Iterable[ContactType]) -> str:
    """Return A/B/C/D grade based on contact mix.

    A: email present or form + social
    B: form + phone but no email
    C: only phone or only social
    D: no contacts
    """

    contact_types = set(contacts)
    has_email = ContactType.EMAIL in contact_types
    has_form = ContactType.FORM in contact_types
    has_phone = ContactType.PHONE in contact_types
    social_types = {ContactType.FACEBOOK, ContactType.INSTAGRAM, ContactType.LINKEDIN, ContactType.TIKTOK}
    has_social = bool(contact_types.intersection(social_types))

    if has_email or (has_form and has_social):
        return "A"
    if has_form and has_phone:
        return "B"
    if has_phone or has_social:
        return "C"
    return "D"


def compute_lead_score(
    category: Optional[str],
    rating: Optional[float],
    reviews_count: Optional[int],
    has_website: bool,
    contact_grade: str,
    excluded: bool = False,
    permanently_closed: bool = False,
) -> int:
    score = 0
    whitelist_categories = {"gym", "kids center", "office", "coworking", "clinic"}

    if category and category.lower() in whitelist_categories:
        score += 20
    if reviews_count is not None and reviews_count >= 50:
        score += 10
    if rating is not None and rating >= 4.2:
        score += 10
    if has_website:
        score += 10
    if contact_grade == "A":
        score += 20
    if excluded:
        score -= 30
    if permanently_closed:
        score -= 20

    return max(0, min(100, score))
