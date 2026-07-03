# Tiny CEDX Agent Fleet

A production-inspired multi-agent AI workflow built for the **CEDX AI Full-Stack Automation Engineer Assessment**.

This implementation demonstrates a **Finance / Invoice Approval** workflow. Incoming approval requests are validated by an **Orchestrator** agent, processed by a **Worker** agent, independently verified by a **Verifier** agent, routed through an approval engine, delivered as structured output packages, and recorded in an append-only audit bundle for replay and governance.

The project is fully Dockerized, supports deterministic offline execution through a fallback model router, and successfully passes the provided `verify_audit.py` governance verifier.

---

## Selected Workflow

**Industry:** Finance / Invoice Approval

This project demonstrates how governed AI agents can automate finance approval requests while maintaining validation, approval controls, auditability, replayability, and exception handling.

---

## Architecture

```
                Feed / Inbox
                     │
                     ▼
              Intake Service
                     │
                     ▼
          Orchestrator Agent
       (Validation & Routing)
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
 Exception Queue           Worker Agent
                                  │
                           Model Router
                         (OpenAI / Fallback)
                                  │
                                  ▼
                           Verifier Agent
                                  │
                           Approval Engine
                                  │
                                  ▼
                           Delivery Service
                                  │
                                  ▼
                     Audit Bundle + Replay
```

---

# Agent Responsibilities

## Orchestrator

Responsible for deterministic governance before any AI generation.

- Validates incoming approval requests
- Detects stale requests
- Detects missing required fields
- Detects prompt injection attempts
- Detects schema drift
- Detects superseded versions
- Routes accepted requests to the Worker
- Sends invalid requests to the exception queue

---

## Worker

Responsible for generating structured outputs.

- Produces approval summaries
- Generates approval recommendations
- Uses a model router (OpenAI or deterministic fallback)
- Creates delivery packages
- Generates committed transcripts

---

## Verifier

Responsible for agent-checks-agent validation.

- Independently validates Worker output
- Ensures generated content is grounded in the source request
- Prevents hallucinated or unsupported responses
- Approves only verified outputs

---

# Key Features

- Multi-agent architecture
- Rule-based orchestration
- Independent Worker and Verifier agents
- Exception queue
- Approval state machine
- Replay engine
- Transcript generation
- SHA-256 integrity verification
- Append-only audit bundle
- Dockerized execution
- Deterministic fallback model router

---

# Project Structure

```
app/
├── agents/
│   ├── orchestrator.py
│   ├── worker.py
│   └── verifier.py
│
├── services/
├── models/
├── pipeline.py
├── replay.py
└── probes.py

seed/
out/
transcripts/

README.md
ARCHITECTURE.md
DECISIONS.md
SCOPE.md
Makefile
docker-compose.yml
```

---

# Quick Start

Run the complete pipeline:

```bash
make demo
```

Verify the generated audit bundle:

```bash
make verify
```

Run the Docker version:

```bash
docker compose up
```

---

# Running Individual Commands

### Local Pipeline

```bash
python -m app.main
```

### Replay a Record

```bash
python -m app.replay REC-001
```

### Verify Governance

```bash
make verify
```

### Docker

```bash
docker compose up
```

---

# Audit Bundle

The generated audit bundle contains:

- Agent roster
- Agent traces
- Approval history
- Exception records
- Delivered packages
- Cost summary
- Replay information
- Transcript hashes
- Delivered field hashes
- Append-only event log

The implementation successfully passes the provided CEDX governance verifier:

```bash
python verify_audit.py --audit out/audit.json --transcripts transcripts --schema audit.schema.json
```

---

# Technologies

- Python
- Pydantic
- Docker
- OpenAI SDK (with deterministic fallback model router)
- SHA-256 Integrity Hashing
- JSON Schema Validation

---

# Case Information

**CASE_ID:** CEDX-24607F

**Assigned Second Approver:** finance_controller

**Approval Threshold:** 53,000

---

# Validation

The implementation has been validated using the provided CEDX governance verifier and supports replay of every processed record.

Supported commands:

```bash
make demo
make verify
python -m app.replay REC-001
docker compose up
```
