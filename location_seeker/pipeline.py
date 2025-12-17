"""High-level pipeline orchestration placeholders.

The MVP orchestrates campaign execution by coordinating Google Places collection,
site crawling, and export. Network calls are not implemented here to keep the
example self-contained, but the module defines interfaces and logging hooks.
"""
from typing import Iterable, List

from .config import CampaignConfig
from .database import (
    AuditEventType,
    AuditLog,
    Contact,
    ContactType,
    Lead,
    LeadStatus,
    SessionLocal,
    init_sqlite,
)
from .scoring import compute_contact_grade, compute_lead_score


class CampaignOrchestrator:
    def __init__(self, config: CampaignConfig, database_url: str = "sqlite:///leads.db"):
        self.config = config
        self.engine = init_sqlite(database_url)
        self.session = SessionLocal()

    def record_event(self, lead: Lead, event_type: str, payload: dict | None = None) -> None:
        log = AuditLog(event_type=event_type, lead_id=lead.id, payload_json=str(payload or {}))
        self.session.add(log)
        self.session.commit()

    def ingest_places(self, places: Iterable[dict]) -> List[Lead]:
        leads: List[Lead] = []
        for place in places:
            lead = Lead(
                place_id=place["place_id"],
                name=place.get("name", ""),
                address_full=place.get("formatted_address"),
                lat=place.get("geometry", {}).get("location", {}).get("lat"),
                lng=place.get("geometry", {}).get("location", {}).get("lng"),
                google_maps_url=place.get("url"),
                primary_category=(place.get("types") or [None])[0],
                types_json=str(place.get("types")),
                rating=place.get("rating"),
                reviews_count=place.get("user_ratings_total"),
                phone_raw=place.get("formatted_phone_number"),
                website_url=place.get("website"),
                source_campaign=self.config.campaign_name,
            )
            self.session.merge(lead)
            leads.append(lead)
            self.record_event(lead, AuditEventType.PLACE_FETCHED, payload=place)
        self.session.commit()
        return leads

    def enrich_lead_contacts(self, lead: Lead, contacts: dict) -> Lead:
        contact_types = []
        for email in contacts.get("emails", []):
            self.session.add(
                Contact(lead_id=lead.id, type=ContactType.EMAIL, value=email, source_url=lead.website_url, confidence=0.9)
            )
            contact_types.append(ContactType.EMAIL)
        for phone in contacts.get("phones", []):
            self.session.add(Contact(lead_id=lead.id, type=ContactType.PHONE, value=phone, source_url=lead.website_url, confidence=0.6))
            contact_types.append(ContactType.PHONE)
        for form in contacts.get("forms", []):
            self.session.add(Contact(lead_id=lead.id, type=ContactType.FORM, value=form, source_url=lead.website_url, confidence=0.5))
            contact_types.append(ContactType.FORM)
        for social in contacts.get("socials", []):
            self.session.add(Contact(lead_id=lead.id, type=ContactType.OTHER, value=social, source_url=lead.website_url, confidence=0.5))
            contact_types.append(ContactType.OTHER)

        lead.contact_quality_grade = compute_contact_grade(contact_types)
        lead.lead_quality_score = compute_lead_score(
            category=lead.primary_category,
            rating=lead.rating,
            reviews_count=lead.reviews_count,
            has_website=bool(lead.website_url),
            contact_grade=lead.contact_quality_grade,
            excluded=False,
            permanently_closed=False,
        )
        lead.status = LeadStatus.ENRICHED if contacts else LeadStatus.NO_WEBSITE
        self.session.merge(lead)
        self.session.commit()
        self.record_event(lead, AuditEventType.CONTACT_FOUND, payload=contacts)
        return lead

    def export_leads(self) -> list[dict]:
        rows: list[dict] = []
        for lead in self.session.query(Lead).all():
            contact_values = {
                contact.type: [] for contact in lead.contacts
            }
            for contact in lead.contacts:
                contact_values.setdefault(contact.type, []).append(contact.value)
            rows.append(
                {
                    "name": lead.name,
                    "address": lead.address_full,
                    "city": lead.city,
                    "website": lead.website_url,
                    "phone": lead.phone_raw or lead.phone_e164,
                    "emails": ";".join(contact_values.get(ContactType.EMAIL, [])),
                    "forms": ";".join(contact_values.get(ContactType.FORM, [])),
                    "socials": ";".join(contact_values.get(ContactType.OTHER, [])),
                    "rating": lead.rating,
                    "reviews": lead.reviews_count,
                    "score": lead.lead_quality_score,
                    "grade": lead.contact_quality_grade,
                    "google_maps_url": lead.google_maps_url,
                }
            )
        return rows

    def close(self) -> None:
        self.session.close()
        self.engine.dispose()
