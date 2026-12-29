# blood_navigator: native Hero Navigator in Blood on BloodHeroUI (PoraUI)
.DEFAULT_GOAL := help
BLOOD    ?= $(HOME)/.local/blood/blood
export PATH := $(dir $(BLOOD)):$(PATH)

include lib.mk

NAME     := hnav
PROGRAM  := $(CURDIR)/target/$(NAME)
BIN      := $(or $(PATH_BIN),$(HOME)/hero/bin)
UI_HOME  ?= $(HOME)/.local/blood-ui
M        ?=

.PHONY: help build install check lint test test-hflow test-happ test-live test-books test-browser test-router test-app snap run run-fg docs-check push

help: ## Show available targets
	@echo "$(NAME): $$(sed -n 's/^description *= *"\(.*\)"/\1/p' hero_repo.toml | head -1)"
	@awk 'BEGIN {FS = ":.*## "} \
	  /^##@ / {printf "\n%s\n", substr($$0, 5)} \
	  /^[a-z][a-z0-9-]*:.*## / {printf "  make %-17s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

##@ Build
build: libs ## Build the native Hero Navigator desktop binary (hnav)
	@$(BLOOD_LIB)/scripts/build_window.py navigator.main $(PROGRAM)

install: build ## Build and install hnav into ~/hero/bin
	@mkdir -p $(BIN)
	@cp $(PROGRAM) $(BIN)/$(NAME).new && mv -f $(BIN)/$(NAME).new $(BIN)/$(NAME)

##@ Check and test
lint: libs ## Lint all workspace packages
	@$(BLOOD) lint code_color
	@$(BLOOD) lint widgets
	@$(BLOOD) lint hflow_ui
	@$(BLOOD) lint happ
	@$(BLOOD) lint books
	@$(BLOOD) lint browser
	@$(BLOOD) lint router_client
	@$(BLOOD) lint app

check: libs ## Type-check, lint, and test all packages
	@$(BLOOD) --all-errors check
	@$(MAKE) --no-print-directory lint
	@$(MAKE) --no-print-directory test

test: libs ## Run unit & hostless harness tests for all packages
	@$(BLOOD) test --guard code_color widgets hflow_ui happ books browser router_client app

test-hflow: libs ## Test hflow_ui package
	@$(BLOOD) test --guard hflow_ui

test-happ: libs ## Test the happ engine
	@$(BLOOD) test --guard happ

test-live: build ## Use the happs in the running programs of this Hero. HAPPS2=disk: from the repos beside this one
	@python3 examples/test/tour_test.py --hnav $(PROGRAM)
	@python3 examples/test/walk_test.py $(PROGRAM)
	@python3 examples/test/control_test.py $(PROGRAM)
	@python3 examples/test/use_test.py $(PROGRAM)
	@python3 examples/test/terminal_test.py $(PROGRAM)
	@python3 examples/test/planner_test.py $(PROGRAM)
	@python3 examples/test/desktop_test.py $(PROGRAM)

test-books: libs ## Test books package
	@$(BLOOD) test --guard books

test-browser: libs ## Test browser package
	@$(BLOOD) test --guard browser

test-router: libs ## Test router_client package
	@$(BLOOD) test --guard router_client

test-app: libs ## Test app package (including hostless UI workflows)
	@$(BLOOD) test --guard app

##@ Visual & Docs
snap: build ## Capture headless PNG screenshots of key workflows
	@mkdir -p target/snaps
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene desktop --theme dark --snap target/snaps/desktop_dark.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene studio --theme light --snap target/snaps/studio_light.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene books --theme dark --snap target/snaps/books_dark.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene browser --theme light --snap target/snaps/browser_light.png

docs-check: ## Validate ebook specifications with hdocs
	@hdocs check docs/blood_navigator_specs

##@ Run
run: build ## Build and launch Blood Navigator
	@exec $(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM)

run-fg: ## Run built Blood Navigator in foreground
	@exec $(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM)

##@ Repo
push: libs-pin ## Commit and push via lab
	@lab repo push -m "$(or $(M),Update blood_navigator)"
