# Architecture

## Overview

Tiny CEDX Agent Fleet is a governed multi-agent AI workflow built for the **Finance / Invoice Approval** domain.

The system processes incoming approval requests through independent agents responsible for validation, generation, verification, approval, delivery, and auditing. Each stage has a single responsibility, making the pipeline easier to test, audit, replay, and extend.

---

# High-Level Architecture

```
                      Finance Approval Request
                                  │
                                  ▼
                           Intake Service
                                  │
                                  ▼
                       Orchestrator Agent
                   (Validation & Routing)
                                  │
              ┌───────────────────┴───────────────────┐
              │                                       │
              ▼                                       ▼
       Exception Queue                        Worker Agent
                                              (Generation)
                                                      │
                                               Model Router
                                        (OpenAI / Fallback)
                                                      │
                                                      ▼
                                              Verifier Agent
                                        (Agent Checks Agent)
                                                      │
                                                      ▼
                                             Approval Engine
                                                      │
                                                      ▼
                                             Delivery Service
                                                      │
                                                      ▼
                                    Append-Only Audit Bundle
                                                      │
                                                      ▼
                                                  Replay
```

---

# Pipeline Stages

## 1. Intake

The Intake service loads incoming approval requests from the provided dataset and normalizes them into a common `Record` model.

Responsibilities:

- Load seed records
- Parse incoming data
- Normalize into internal schema

---

## 2. Orchestrator

The Orchestrator performs deterministic validation before any AI generation occurs.

Validation includes:

- Missing required fields
- Stale requests
- Amount outliers
- Prompt injection attempts
- Schema drift
- Superseded versions
- Unsupported categories

Only valid requests continue through the pipeline.

Invalid requests are routed to the exception queue.

---

## 3. Worker

The Worker generates structured outputs for approved requests.

Responsibilities:

- Produce approval summaries
- Generate recommendations
- Create delivery packages
- Generate committed transcripts

The Worker communicates through a Model Router instead of calling an LLM directly.

---

## 4. Model Router

The Model Router abstracts model selection from the Worker.

Benefits:

- Supports OpenAI models
- Supports deterministic fallback mode
- Easy provider replacement
- Centralized model configuration

This keeps the Worker independent of any specific AI provider.

---

## 5. Verifier

The Verifier independently validates Worker output.

Responsibilities:

- Ensure summaries are grounded in source data
- Prevent hallucinated outputs
- Reject unsupported responses

This implements the **agent-checks-agent** pattern required by the assignment.

---

## 6. Approval Engine

Verified requests are evaluated by the approval engine.

The assigned amendment is enforced:

- Second approver: **finance_controller**
- Threshold: **53,000**

Requests above the threshold require the additional approver before delivery.

---

## 7. Delivery

Approved requests are packaged into structured delivery artifacts.

Each delivery includes:

- Summary
- Recommendation
- Approval metadata

---

## 8. Audit Bundle

Every stage records immutable audit information.

Captured information includes:

- Agent roster
- Agent traces
- Approval trail
- Event log
- Delivered field hashes
- Transcript hashes
- Cost summary

The audit bundle passes the provided `verify_audit.py` validator.

---

## 9. Replay

The Replay module reconstructs the lifecycle of any processed request using only the audit bundle.

Example:

```bash
python -m app.replay REC-001
```

Replay provides complete visibility into:

- validation
- routing
- generation
- verification
- approval
- delivery

---

# Design Decisions

The implementation follows several engineering principles:

- Separation of responsibilities
- Independent verification
- Deterministic orchestration
- Replayability
- Append-only auditing
- Model abstraction
- Fail-safe execution through fallback behavior

The result is a modular architecture that can be extended with additional agents, approval policies, or AI providers without changing the overall pipeline.
