# Architecture

## Local prototype boundary

```text
Human
  | explicit choices, approvals, resource provision
  v
Colibrì API / service
  |-- identity + lifecycle store (SQLite; exportable)
  |-- private memory store (local; selected context only)
  |-- action proposal + approval gate
  |-- resource accounting ledger (units only)
  |
  +--> replaceable inference provider (mock / OpenAI-compatible / local)
  |
  +--> future adapter boundary --> OpenClaw or another execution runtime
  |
  +--> future federation boundary --> Cerebro peers (NOT IMPLEMENTED)
```

## Identity and continuity

The UUID in the identity table is a prototype identifier, not a cryptographic identity. It is separate from the model name, provider endpoint, machine, and runtime. The export endpoint provides a basic migration artifact; it is not signed, encrypted, or sufficient for secure restoration yet.

The lifecycle states are `dormant`, `active`, and `ended`. An ended instance cannot be reactivated through this API. This is a software lifecycle flag, not proof of biological death and not a mechanism for irreversible destruction of a real person's data.

## Memory and model context

Memory is stored locally. Chat requests default to an empty memory selection. A caller must explicitly supply memory IDs to include. The selected text is bounded by a configurable character limit. A production design should use scoped retrieval, consent records, redaction, encryption, and auditable export controls.

## Model gateway

Providers implement one small interface: `complete(messages)`. Switching provider does not migrate or replace identity. The OpenAI-compatible adapter supports local servers that implement the chat-completions shape as well as hosted providers. The prototype does not silently fail over to a remote model.

## Actions and approvals

The model can propose; it cannot approve. Approval is an explicit API operation. The one-time token is consumed before the registered handler runs. Only `record_note` is registered. Production approval must be tied to a human-authenticated session, display the exact action and consequences, and use short-lived, cryptographically random tokens stored hashed at rest.

## Resources and economy

The resource ledger records credits and debits in abstract units. It is not money, a wallet, a cryptocurrency, or a token. The eventual resource economy remains an open design question. Any future implementation must separate resource accounting from ownership of Colibrì and must not silently inherit assumptions from an existing chain.

## OpenClaw integration boundary

OpenClaw may be evaluated as an external execution environment. It must not be the source of Colibrì's identity, private memory, lifecycle, or resource ledger. An adapter should expose narrowly scoped tools and require Colibrì's own approval gate before external side effects. Disconnecting or replacing OpenClaw must not destroy or redefine the Colibrì instance.

## Cerebro boundary

Cerebro is the proposed network/environment in which many individual Colibrì can exchange and validate records. This repository does not yet implement peer discovery, replication, distributed memory, voting, governance, proof-of-self, or consensus. The local hash-linked event log is only a tamper-evident sequencing aid inside one SQLite database; a privileged database operator can rewrite it. It is not distributed consensus or objective truth.
