import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from location_seeker.contacts import (
    extract_all_contacts,
    extract_emails,
    extract_phone_numbers,
    find_contact_forms,
    extract_social_links,
)


def test_email_extraction():
    text = "Contact us at SALES@Example.com or info@example.com."
    emails = extract_emails(text)
    assert emails == {"sales@example.com", "info@example.com"}


def test_phone_extraction():
    text = "Call 555-123-4567 or (555) 987 6543"
    phones = extract_phone_numbers(text)
    assert "555-123-4567" in phones
    assert "(555) 987 6543" in phones


def test_social_links():
    text = "Follow us on https://facebook.com/testpage and instagram.com/testpage" \
           " plus linkedin.com/company/example"
    socials = extract_social_links(text)
    assert any("facebook.com/testpage" in link for link in socials)
    assert any("instagram.com/testpage" in link for link in socials)
    assert any("linkedin.com/company/example" in link for link in socials)


def test_contact_forms_discovery():
    html = """
    <html><body>
    <form action="/submit"></form>
    <a href="/contact">Contact</a>
    </body></html>
    """
    forms = find_contact_forms(html, base_url="https://example.com")
    assert "https://example.com/submit" in forms
    assert "https://example.com/contact" in forms


def test_extract_all_contacts():
    html = """
    <html><body>
    <a href="mailto:hello@example.com">Email</a>
    <p>Phone: 555 321 4321</p>
    <a href="https://facebook.com/abc">FB</a>
    <form action="/reach"></form>
    </body></html>
    """
    contacts = extract_all_contacts(html, base_url="https://example.com")
    assert contacts["emails"] == ["hello@example.com"]
    assert any("555 321 4321" in phone for phone in contacts["phones"])
    assert "https://example.com/reach" in contacts["forms"]
    assert any("facebook.com/abc" in s for s in contacts["socials"])
