# Seoul Outing Plan

A personal software engineering project for discovering things to do in Seoul and building personalized outings with AI. The goal is to make it easier to find timely pop-up stores, exhibitions, festivals and other activities without relying on manual event submissions or organizer partnerships.

> Status: Early development — the discovery engine is the first milestone. A small Python event-import prototype is available; the other features below remain planned.\n\nSee [Phase 1: event import](EVENT_IMPORT.md) for instructions, tests and source limitations.

## Planned features

- Automated event discovery from permitted public APIs, feeds and web sources
- Structured event extraction, duplicate detection, date validation and automatic expiry
- Source links and last-checked timestamps for transparency
- Personalized itineraries based on location, interests, group size, budget and availability
- Cross-platform mobile experience for iOS and Android

## Proposed architecture

| Layer | Proposed technology |
| --- | --- |
| Mobile app | React Native / Expo |
| Discovery and extraction | Python |
| Event database | PostgreSQL |
| Scheduling | GitHub Actions or a suitable hosted scheduler |
| AI | Low-cost language model for structured extraction and itinerary planning |

## Development roadmap

- [ ] Phase 1 — Validate permitted Seoul event data sources and build a discovery prototype
- [ ] Phase 2 — Normalize, validate, deduplicate and store events
- [ ] Phase 3 — Automate refreshes and event expiry
- [ ] Phase 4 — Build an event browsing API and mobile interface
- [ ] Phase 5 — Add personalized itinerary planning and mapping

## Data and privacy principles

Use only sources with appropriate access and reuse permissions. Store factual event details and source links rather than republishing copyrighted content. Avoid collecting unnecessary personal information. Community submissions may supplement automated discovery, but are not required for the app to function.

The project aims to prioritize free or low-cost infrastructure during prototyping. Source coverage and operating costs will be validated before expanding scope.
