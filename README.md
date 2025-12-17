# Location Seeker

MVP scaffolding for the FastCoffee location acquisition pipeline described in the PRD. It includes:

- Dataclasses for campaign configuration and rate limits
- SQLAlchemy models for leads, contacts, crawl pages, and audit logs
- Scoring helpers that reproduce the contact/lead quality logic
- Contact extraction utilities (emails, phones, socials, forms)
- A lightweight campaign orchestrator that ingests Places responses and enriches leads
- Pytest coverage for the HTML/contact parsing helpers

## Running tests

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```
