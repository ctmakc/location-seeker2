"""Database models and helpers for leads, contacts, crawl pages, and audit logs."""
from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()


def generate_uuid() -> str:
    return str(uuid4())


class LeadStatus(str):
    NEW = "NEW"
    ENRICHED = "ENRICHED"
    NO_WEBSITE = "NO_WEBSITE"
    CRAWL_FAILED = "CRAWL_FAILED"
    DUPLICATE = "DUPLICATE"
    READY_FOR_OUTREACH = "READY_FOR_OUTREACH"
    DO_NOT_CONTACT = "DO_NOT_CONTACT"


class Lead(Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=generate_uuid)
    place_id = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    address_full = Column(String)
    city = Column(String)
    province = Column(String)
    postal_code = Column(String)
    country = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    google_maps_url = Column(String)
    primary_category = Column(String)
    types_json = Column(Text)
    rating = Column(Float)
    reviews_count = Column(Integer)
    phone_e164 = Column(String)
    phone_raw = Column(String)
    website_url = Column(String)
    hours_json = Column(Text)
    status = Column(String, default=LeadStatus.NEW, nullable=False)
    lead_quality_score = Column(Integer, default=0)
    contact_quality_grade = Column(String, default="D")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    source_campaign = Column(String)

    contacts = relationship("Contact", back_populates="lead", cascade="all, delete-orphan")
    crawl_pages = relationship("CrawlPage", back_populates="lead", cascade="all, delete-orphan")


class ContactType(str):
    EMAIL = "email"
    PHONE = "phone"
    FORM = "form"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"
    TIKTOK = "tiktok"
    OTHER = "other"


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(String, primary_key=True, default=generate_uuid)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=False)
    type = Column(String, nullable=False)
    value = Column(String, nullable=False)
    source_url = Column(String)
    confidence = Column(Float, default=0.5)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    lead = relationship("Lead", back_populates="contacts")


class CrawlPage(Base):
    __tablename__ = "crawl_pages"

    id = Column(String, primary_key=True, default=generate_uuid)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=False)
    url = Column(String, nullable=False)
    http_status = Column(Integer)
    content_hash = Column(String)
    title = Column(String)
    discovered_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    lead = relationship("Lead", back_populates="crawl_pages")


class AuditEventType(str):
    PLACE_FETCHED = "PLACE_FETCHED"
    DETAILS_FETCHED = "DETAILS_FETCHED"
    SITE_CRAWLED = "SITE_CRAWLED"
    CONTACT_FOUND = "CONTACT_FOUND"
    ERROR = "ERROR"


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(String, primary_key=True, default=generate_uuid)
    event_type = Column(String, nullable=False)
    lead_id = Column(String, ForeignKey("leads.id"))
    payload_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


SessionLocal = sessionmaker(autocommit=False, autoflush=False)


def init_sqlite(db_path: str = "sqlite:///leads.db"):
    engine = create_engine(db_path)
    SessionLocal.configure(bind=engine)
    Base.metadata.create_all(engine)
    return engine
