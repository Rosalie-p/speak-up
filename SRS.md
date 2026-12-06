# Software Requirements Specification: Speak Up

## 1. Introduction
**1.1 Purpose.** This document specifies the requirements of Speak Up, a web platform for reporting and tracking concerns about corruption, abuse of power and poor public service.
**1.2 Scope.** Citizens submit reports; officers triage them; the public sees aggregate transparency statistics. Case investigation itself happens outside the system.
**1.3 Definitions.** *Report*: a submitted concern. *Tracking code*: unique code (`SU-` + 8 characters) identifying a report. *Officer*: staff member who triages reports. *SDG 16*: UN Sustainable Development Goal 16.

## 2. Overall description
**2.1 Users.** Citizen (anonymous or registered), Officer, Admin.
**2.2 Assumptions.** Users have a web browser and internet access. Anonymous users keep their own tracking code.
**2.3 Constraints.** Python/FastAPI backend, PostgreSQL, React client, JWT authentication, deployment on free tiers.

## 3. Functional requirements
- FR-1: The system shall allow anyone to submit a report with title, description, category and county.
- FR-2: The system shall generate a unique tracking code for every report.
- FR-3: The system shall not store the reporter's identity when a report is anonymous or the submitter is not logged in.
- FR-4: The system shall allow anyone to view a report's status and history using its tracking code, without exposing reporter or description.
- FR-5: The system shall allow users to register (as citizens) and log in.
- FR-6: The system shall allow a logged-in citizen to list the non-anonymous reports they filed.
- FR-7: The system shall allow officers and admins to list reports, filtered by status, category and county.
- FR-8: The system shall allow officers and admins to change a report's status only along the allowed lifecycle: SUBMITTED to UNDER_REVIEW or DISMISSED; UNDER_REVIEW to INVESTIGATING or DISMISSED; INVESTIGATING to RESOLVED or DISMISSED. RESOLVED and DISMISSED are final.
- FR-9: The system shall record every status change (from, to, note, officer, time) in a history.
- FR-10: The system shall record the resolution time when a report becomes RESOLVED.
- FR-11: The system shall publish statistics: total reports, counts by status and category, resolution rate and average days to resolve.

## 4. Non-functional requirements
- NFR-1 Security: passwords hashed with bcrypt; JWT tokens expire after 60 minutes; role checks enforced on the server; secrets only in environment variables.
- NFR-2 Privacy: anonymous reports hold no reporter reference; public views exclude reporter and description.
- NFR-3 Validation: all input validated on the server (types, lengths, enums).
- NFR-4 Performance: list and stats endpoints respond in under 2 seconds for up to 10,000 reports.
- NFR-5 Usability: works on mobile and desktop screens; plain-language forms.
- NFR-6 Maintainability: database migrations with Alembic; automated tests with pytest.

## 5. Data model
- **users**(id, email unique, name, password_hash, role, created_at)
- **reports**(id, tracking_code unique, title, description, category, county, anonymous, status, reporter_id nullable, created_at, updated_at, resolved_at)
- **status_history**(id, report_id, from_status, to_status, note, changed_by, changed_at)

## 6. API summary
See the table in README.md. Interactive documentation is served at `/docs`.

## 7. SDG alignment
- 16.5 Substantially reduce corruption and bribery: a safe, anonymous channel to report it.
- 16.6 Effective, accountable and transparent institutions: status history is an audit trail, and the public dashboard exposes how fast reports are resolved.
- 16.10 Public access to information: anyone can look up a report's progress by code and see aggregate statistics.

## 8. Testing approach
Unit tests for lifecycle rules and average resolution days; API tests for authentication, role enforcement, anonymity and the full lifecycle.
