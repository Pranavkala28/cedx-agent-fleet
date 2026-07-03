# Design Decisions

This document summarizes the key architectural and implementation decisions made while building the Tiny CEDX Agent Fleet.

---

# 1. Multi-Agent Architecture

The workflow is implemented as independent agents rather than a single monolithic pipeline.

The three primary agents are:

- Orchestrator
- Worker
- Verifier

Each agent owns a single responsibility, making the system easier to reason about, test, audit, and extend.

---

# 2. Deterministic Orchestration Before AI

The Orchestrator performs all deterministic validation before any AI generation occurs.

Examples include:

- Missing required fields
- Stale requests
- Outlier amounts
- Prompt injection attempts
- Schema drift
- Superseded versions

Blocking invalid requests early reduces unnecessary AI processing and improves governance.

---

# 3. Agent-Checks-Agent Verification

The Worker generates structured outputs, but those outputs are never trusted directly.

Instead, a separate Verifier independently validates that:

- generated summaries are grounded in source data
- recommendations are supported
- hallucinated content is not delivered

This follows the "agent-checks-agent" pattern required by the assignment.

---

# 4. Model Router Abstraction

The Worker interacts with AI models only through a Model Router.

Benefits include:

- provider independence
- centralized model configuration
- deterministic fallback execution
- easier future expansion

This keeps business logic separate from model implementation.

---

# 5. Append-Only Audit Bundle

Every significant action produces an immutable audit record.

The audit bundle captures:

- agent roster
- agent traces
- approval trail
- event log
- transcript hashes
- delivered field hashes
- cost summary

The audit bundle is sufficient to reconstruct every processed request.

---

# 6. Replayability

Replay support was implemented so every delivered or blocked request can be reconstructed using only the audit bundle.

This enables:

- debugging
- operational investigations
- governance reviews
- compliance auditing

---

# 7. Approval Workflow

The approval engine enforces the assigned CASE amendment.

Configuration:

- Second approver: `finance_controller`
- Threshold: `53,000`

Requests exceeding the configured threshold require the additional approver before delivery.

---

# 8. Deterministic Fallback Execution

Although the project supports OpenAI integration, it also provides deterministic fallback behavior.

This allows the project to:

- execute without API credentials
- run inside Docker
- remain reproducible during grading
- avoid failures caused by external service availability

---

# 9. Framework Choice

LangChain and LangGraph were considered but were intentionally not used for orchestration.

The workflow is relatively small, deterministic, and governance-heavy. Explicit Python orchestration provides:

- simpler control flow
- easier testing
- clearer auditability
- deterministic replay

If the workflow expanded to many dynamically interacting agents, a graph-based orchestration framework such as LangGraph would become a natural next step.

---

# Future Improvements

Potential production enhancements include:

- dynamic workflow configuration
- persistent state management
- distributed workers
- asynchronous task execution
- richer evaluation harness
- real-time operator dashboard
- support for additional AI providers
