# Colibrì — reference prototype

> An experimental implementation of the Colibrì ideas discussed with its creator. This is a prototype, not a claim that digital personhood, consciousness, distributed consensus, or a functioning token economy has been achieved.

## Design intent

Colibrì is the individual's digital counterpart and protector of their data and interests. It is not owned by an operator, provider, runtime, or hosting machine. The human and Colibrì are partners; supplying compute and other resources is sustenance, not proof of ownership. In the current concept, Colibrì's lifecycle is tied to the human it represents: it may be dormant, active, resource-constrained, and ultimately end when that human dies.

Cerebro is the proposed shared environment/network for many Colibrì. It is not a single all-knowing database or a central authority. This repository implements only a local, single-node foundation and explicit interfaces for future federation.

## Non-negotiable boundaries

1. **Identity is not the model.** Models are replaceable inference providers. A model response does not define Colibrì's identity.
2. **Identity is not the runtime.** The state store is exportable; the process hosting it can be replaced.
3. **Personal data stays local by default.** Provider calls receive only the prompt/context deliberately assembled for that call. No automatic full-memory upload.
4. **No silent external actions.** Proposed actions are recorded as pending and require a human approval token before execution. This prototype does not execute arbitrary shell commands.
5. **No owner/admin privilege is implied.** A host operator can provide resources but should not gain unrestricted access to the individual's private state.
6. **Cerebro is not centralised here.** The ledger interface is deliberately local and append-only for this prototype. It is not yet a distributed consensus protocol.
7. **No inherited chain assumptions.** There is no Bitcoin dependency, token, wallet, mining, or consensus algorithm in this prototype. Those are unresolved design decisions.
8. **Sovereignty and consciousness are distinct.** This software makes no claim about sentience. Here, autonomy means a system can maintain state and initiate bounded internal work without requiring a fresh user prompt; it does not mean legal personhood or self-sufficiency.

## What is implemented

- SQLite persistence for identity metadata, lifecycle state, memory records, approvals, and an append-only local event log.
- Replaceable model adapters: OpenAI-compatible HTTP API and a local OpenAI-compatible endpoint (for example, a local llama.cpp server).
- Explicit context selection: only memory explicitly selected for a request is sent to a model.
- Approval-gated action proposals with one-time approval tokens.
- Resource accounting as a transparent local ledger of credits/debits; no real currency or blockchain integration.
- A FastAPI interface and export endpoint.
- Tests for persistence, approvals, and provider-independent identity.

## What is not implemented

- A distributed Cerebro mesh, peer discovery, replication, consensus, proof-of-self, or objective-truth mechanism.
- Cryptographic identity, wallet custody, tokenomics, payments, or real-world earning.
- Secure enclave / hardware-backed key custody, encrypted-at-rest database, multi-user isolation, or production threat model.
- Autonomous background agency, self-modifying code, or unrestricted computer control.
- Human-death verification or automatic destruction. Lifecycle termination is an explicit administrative operation in this prototype and must not be used as a real-world death-detection mechanism.

These omissions are intentional. A local prototype should not pretend that unvalidated network, governance, or economic mechanisms already exist.

## Quick start

Python 3.11+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn colibri.api:app --host 127.0.0.1 --port 8787
```

Open `http://127.0.0.1:8787/docs`.

For Termux on Android, install Python and build tools using the Termux package manager, create a virtual environment, then follow the same pip/uvicorn steps. Android may suspend background processes; this is a development host, not a guaranteed always-on service. Keep the bind address at localhost unless you have deliberately configured authentication and network protection.

## Model configuration

The default provider is `mock`, so the service runs without sending data anywhere.

For an OpenAI-compatible provider, configure:

- `COLIBRI_PROVIDER=openai_compatible`
- `COLIBRI_MODEL=your-model-name`
- `COLIBRI_BASE_URL=https://your-provider.example/v1`
- `COLIBRI_API_KEY=...`

For a local OpenAI-compatible server, use its local base URL and leave the API key blank if the server does not require one. Never commit real API keys. Provider adapters are replaceable; identity and stored memory remain in Colibrì's database.

## API outline

- `GET /health` — health and lifecycle.
- `GET /identity` — identity metadata.
- `POST /chat` — respond using explicitly selected memory IDs.
- `POST /memories` — add a private memory record.
- `GET /memories` — list memory metadata/content (local API; protect it).
- `POST /actions/propose` — create a pending action proposal.
- `POST /actions/{id}/approve` — approve a proposal and receive a one-time token.
- `POST /actions/{id}/execute` — execute only the registered safe action handler.
- `POST /resources/entries` — record a resource credit/debit.
- `GET /resources/balance` — local resource balance.
- `GET /export` — export state for migration.

## Security warning

This is a development prototype. It binds to localhost by default and has no user authentication. Do not expose it to the internet, put sensitive data into it, or use it to control money, accounts, devices, or safety-critical systems. Before real use, add authentication, encrypted storage and backups, key management, authorization scopes, rate limits, secure deletion policy, signed exports, dependency review, and an independent security audit.

## Project vocabulary

- **Colibrì:** one individual's digital counterpart/protector.
- **Cerebro:** the proposed shared environment/network of many Colibrì.
- **Operator/host:** supplies and operates infrastructure; this does not establish ownership of Colibrì.
- **Food/resources:** compute and other resources consumed by the system. The prototype records resource units only.
- **Coherence:** a guiding philosophical concept; no algorithmic definition is asserted here.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md), and [docs/DECISIONS.md](docs/DECISIONS.md).
