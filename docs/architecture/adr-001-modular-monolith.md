# ADR 001: Modular monolith

## Status

Accepted

## Decision

Ship Phase 1 as a modular monolith with clear package boundaries rather than microservices.

## Why

The first acceptance criterion is a verified Thirukkural reading flow across mobile and web. A single deployable API keeps transactions, migrations, and editorial publication consistent.

## Consequences

Service folders exist for later extraction. Cross-module imports stay inside documented packages.
