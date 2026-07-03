# SCOPE

- **Candidate name:** Pranav Kala
- **CASE_ID (assigned live):** CEDX-24607F
- **Industry chosen (from cedxsystems.com/workflows):** Finance / Invoice Approval
- **Tier:** Multi-Agent Approval Workflow
- **Stack / language:** Python, Pydantic, Docker, OpenAI SDK with fallback model router

## Project Summary

This project implements a governed multi-agent workflow for finance approval requests. Records pass through Intake, Orchestration, Worker generation, independent Verification, Approval, Delivery, and an append-only Audit system with replay support.

## Amendment (compute from your CASE_ID)

```
H = sha256(CASE_ID)
role R      = ["risk_officer","legal_counsel","compliance","finance_controller"][ int(H[0],16) % 4 ]
threshold T = 10000 + (int(H[1:3],16) % 50) * 1000
```

- **My role R:** finance_controller
- **My threshold T:** 53,000

## What I will build (the 5 governed stages)

- [x] Sources/Intake (parse feed.json + inbox PDF/email)
- [x] Orchestration (declarative normalize + exception queue, all reason codes)
- [x] Assembly (LLM structured output + abstain path)
- [x] Review (operator surface + approval state machine + my CASE_ID amendment)
- [x] Delivery (branded package + append-only audit + replay)

## What I will deliberately NOT build (and why)

- A production web frontend. The assessment focuses on the backend AI workflow.
- Distributed microservices. A single-process pipeline keeps execution deterministic and easier to audit.
- Mandatory external LLM dependency. The Worker supports a fallback implementation so the project can run reliably in offline grading environments.
