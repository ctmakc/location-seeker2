"""Utilities for normalizing and extracting contact information from HTML pages."""
import re
from html.parser import HTMLParser
from typing import Iterable, List, Set
from urllib.parse import urljoin

EMAIL_PATTERN = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"(?:(?:\+?1[-.\s]?)?)\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
SOCIAL_PATTERNS = {
    "facebook": re.compile(r"facebook\.com/(?:[^\s\"'>]+)", re.IGNORECASE),
    "instagram": re.compile(r"instagram\.com/(?:[^\s\"'>]+)", re.IGNORECASE),
    "linkedin": re.compile(r"linkedin\.com/(?:[^\s\"'>]+)", re.IGNORECASE),
    "tiktok": re.compile(r"tiktok\.com/(?:[^\s\"'>]+)", re.IGNORECASE),
}


def normalize_email(email: str) -> str:
    return email.strip().lower()


def extract_emails(text: str) -> Set[str]:
    return {normalize_email(match) for match in EMAIL_PATTERN.findall(text or "")}


def extract_phone_numbers(text: str) -> Set[str]:
    return {match.strip() for match in PHONE_PATTERN.findall(text or "")}


def extract_social_links(text: str) -> Set[str]:
    links: Set[str] = set()
    for _, pattern in SOCIAL_PATTERNS.items():
        links.update(pattern.findall(text or ""))
    return links


class _ContactFormParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
        self.forms: List[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = {name: value or "" for name, value in attrs}
        if tag == "form" and attr_dict.get("action"):
            self.forms.append(urljoin(self.base_url, attr_dict["action"]))
        if tag == "a":
            href = attr_dict.get("href", "")
            if "contact" in href.lower():
                self.forms.append(urljoin(self.base_url, href))


def find_contact_forms(html: str, base_url: str = "") -> List[str]:
    parser = _ContactFormParser(base_url)
    parser.feed(html or "")
    return list(dict.fromkeys(parser.forms))


def extract_all_contacts(html: str, base_url: str = "") -> dict:
    emails = extract_emails(html)
    phones = extract_phone_numbers(html)
    socials = extract_social_links(html)
    forms = find_contact_forms(html, base_url=base_url)
    return {
        "emails": sorted(emails),
        "phones": sorted(phones),
        "socials": sorted(socials),
        "forms": forms,
    }
