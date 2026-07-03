SEED_DIR ?= seed
ID ?= REC-001

.PHONY: demo verify trace eval replay probe-approval probe-agent-failure probe-budget \
        probe-append-only probe-idempotency probe-crash clean

demo:
	python -m app.main

verify:
	python verify_audit.py --audit out/audit.json --transcripts transcripts --schema audit.schema.json

trace:
	python -m app.replay $(ID)

replay:
	python -m app.replay $(ID)

eval:
	python -m app.probes eval

probe-approval:
	python -m app.probes approval

probe-agent-failure:
	python -m app.probes agent-failure

probe-budget:
	python -m app.probes budget

probe-append-only:
	python -m app.probes append-only

probe-idempotency:
	python -m app.probes idempotency

probe-crash:
	@echo "Crash recovery probe is documented as bonus and not implemented."
	@exit 0

clean:
	rm -rf out transcripts