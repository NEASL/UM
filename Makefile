# Road to Utrecht · every command an agent or a person needs. Run: make help
PYTHON ?= python3
RUFF_VERSION := 0.17.7
RUN ?=
PAGE ?=
OUT ?=

.PHONY: help anything-new start setup serve look check next status push

help: ## Show the commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-13s %s\n", $$1, $$2}'

anything-new: ## Is there work for this run? YES or NO. On NO, stop. RUN=coach, data or maintain
	@cd scripts && $(PYTHON) start.py $(RUN) --anything-new

start: setup ## Start a run: newest main, changes since the last run, checks, next tasks. RUN=coach, data or maintain
	@cd scripts && $(PYTHON) start.py $(RUN)

setup: ## Install the check tool (ruff). Run once per session
	@PIP_ROOT_USER_ACTION=ignore $(PYTHON) -m pip install --quiet --disable-pip-version-check "ruff==$(RUFF_VERSION)"
	@echo "ruff $(RUFF_VERSION) is installed."

serve: ## Preview the site at http://localhost:8000
	cd site && $(PYTHON) -m http.server 8000

look: ## Screenshots of one address, iPhone and desktop, outside the repo: PAGE=plan or PAGE=lesson-05
	@cd scripts && $(PYTHON) browser.py look "$(PAGE)" "$(OUT)"

check: ## Run every check. The deploy runs the same checks
	@$(PYTHON) -m ruff --version >/dev/null 2>&1 || { echo "ruff is missing. Run: make setup"; exit 1; }
	@echo "Python code:"
	@$(PYTHON) -m ruff check --quiet scripts
	@$(PYTHON) -m ruff format --check --quiet scripts
	@echo "  ruff               ok"
	@echo "Repository:"
	@cd scripts && $(PYTHON) validate.py

next: ## Show the next tasks again: RUN=coach, data or maintain
	@cd scripts && $(PYTHON) next.py $(RUN)

status: ## Rewrite docs/STATUS.md
	@cd scripts && $(PYTHON) status.py

push: ## Check, refresh the status and push to main
	@cd scripts && $(PYTHON) push.py
