# Roadmap

## Phase 0 — local reference prototype (this commit)

- [x] Persistent local identity and lifecycle marker
- [x] Private memory with explicit context selection
- [x] Replaceable inference provider
- [x] Human approval gate for the one registered safe action
- [x] Abstract resource accounting
- [x] Export endpoint and tests

## Phase 1 — personal data protection

- [ ] Authenticated local API and per-device authorization
- [ ] Encryption at rest and encrypted backups
- [ ] Signed, versioned exports and tested restore/migration
- [ ] Data classification, purpose limitation, retention and deletion controls
- [ ] Threat model and independent security review

## Phase 2 — autonomy with bounded authority

- [ ] Scheduler and event-driven internal work loop
- [ ] Explicit capability manifest and least-privilege tool broker
- [ ] Human-readable approval screen showing exact action, target, cost, and reversibility
- [ ] Revocation, expiry, and emergency stop
- [ ] Resource budgets and starvation/dormancy policy

## Phase 3 — runtime portability and OpenClaw experiment

- [ ] Define runtime adapter protocol
- [ ] Prototype OpenClaw as an external execution provider only
- [ ] Demonstrate disconnect/replacement without identity loss
- [ ] Keep Colibrì's memory and approval authority outside the runtime

## Phase 4 — Cerebro research

- [ ] Specify peer identity and Sybil resistance
- [ ] Specify event/record formats and provenance
- [ ] Research replication and conflict resolution
- [ ] Formalize proof-of-self consensus proposal
- [ ] Governance, voting, upgrade and fork design
- [ ] Evaluate privacy-preserving distributed memory
- [ ] Evaluate crypto-agility and post-quantum migration

## Phase 5 — resource economy research

- [ ] Define resource units and measurable costs
- [ ] Define contribution and accounting rules
- [ ] Model incentives and failure modes
- [ ] Separate economic participation from ownership/control of Colibrì
- [ ] Only then consider wallets, payments, or a token
