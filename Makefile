# blood_navigator: native Hero Navigator in Blood on BloodHeroUI (PoraUI)
.DEFAULT_GOAL := help
BLOOD    ?= $(HOME)/.local/blood/blood
export PATH := $(dir $(BLOOD)):$(PATH)
ifeq ($(shell command -v clang >/dev/null 2>&1 || echo no),no)
  ifneq ($(wildcard $(HOME)/.local/blood-ui/bin/ui-clang),)
    export BLOOD_CC ?= $(HOME)/.local/blood-ui/bin/ui-clang
  endif
endif

include lib.mk

NAME     := hnav
PROGRAM  := $(CURDIR)/target/$(NAME)
BIN      := $(or $(PATH_BIN),$(HOME)/hero/bin)
# The pages that hero_router gives out
WWW      := $(HOME)/hero/var/www/blood_navigator
UI_HOME  ?= $(HOME)/.local/blood-ui
M        ?=
# What is written here: the app, and the libraries that lib.own names
OWN      := hnav app web $(addprefix lib/,$(shell cat lib.own))

.PHONY: help build web install-web install check lint test test-hflow test-happ test-live test-browser test-router test-app snap ui-qa run run-fg docs-check docs-build push

help: ## Show available targets
	@echo "$(NAME): $$(sed -n 's/^description *= *"\(.*\)"/\1/p' hero_repo.toml | head -1)"
	@awk 'BEGIN {FS = ":.*## "} \
	  /^##@ / {printf "\n%s\n", substr($$0, 5)} \
	  /^[a-z][a-z0-9-]*:.*## / {printf "  make %-17s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

##@ Build
build: libs ## Build the native Hero Navigator desktop binary (hnav)
	@$(BLOOD_LIB)/scripts/build_window.py hnav.main $(PROGRAM)

install: build ## Build and install hnav into ~/hero/bin, and the web version where that is installed
	@mkdir -p $(BIN)
	@cp $(PROGRAM) $(BIN)/$(NAME).new && mv -f $(BIN)/$(NAME).new $(BIN)/$(NAME)
# An older web version does not know all that the happs of today ask: both are always of the same source.
	@if [ -d $(WWW)/ui ]; then $(MAKE) --no-print-directory install-web; fi

web: libs ## Build the Navigator for a browser, as WebAssembly: target/web/ui
	@scripts/build_web.py

install-web: web ## Put it where hero_router gives it out: /local/blood_navigator/ui/
	@mkdir -p $(WWW)
	@rm -rf $(WWW)/ui.new && cp -r target/web/ui $(WWW)/ui.new
	@rm -rf $(WWW)/ui.prev; if [ -e $(WWW)/ui ]; then mv $(WWW)/ui $(WWW)/ui.prev; fi; mv $(WWW)/ui.new $(WWW)/ui
	@echo "ok: /local/blood_navigator/ui/ on the port of hero_router"

##@ Check and test
lint: libs ## Lint the app and our own libraries
	@for p in $(OWN); do $(BLOOD) lint $$p || exit 1; done

check: libs ## Type-check, lint, and test all packages
	@$(BLOOD) --all-errors check
	@$(MAKE) --no-print-directory lint
	@$(MAKE) --no-print-directory test

test: libs ## Run unit & hostless harness tests for all packages
	@$(BLOOD) test --guard $(OWN)

test-hflow: libs ## Test hflow_ui package
	@$(BLOOD) test --guard lib/hflow_ui

test-happ: libs ## Test the happ engine
	@$(BLOOD) test --guard lib/happ

test-live: build ## Use the happs in the running programs of this Hero. HAPPS2=disk: from the repos beside this one
	@! $(PROGRAM) --check $(wildcard ../blood_*/services/*/happs2/*) | grep -v "ADVICE\|^ok"
	@python3 examples/test/tour_test.py --hnav $(PROGRAM)
	@python3 examples/test/walk_test.py $(PROGRAM)
	@python3 examples/test/control_test.py $(PROGRAM)
	@python3 examples/test/use_test.py $(PROGRAM)
	@python3 examples/test/terminal_test.py $(PROGRAM)
	@python3 examples/test/planner_test.py $(PROGRAM)
	@python3 examples/test/desktop_test.py $(PROGRAM)
	@python3 examples/test/books_test.py $(PROGRAM)
	@python3 examples/test/reader_test.py $(PROGRAM)
	@python3 examples/test/apps_test.py $(PROGRAM)
	@python3 examples/test/folder_test.py $(PROGRAM)

test-browser: libs ## Test browser package
	@$(BLOOD) test --guard lib/browser

test-router: libs ## Test router_client package
	@$(BLOOD) test --guard lib/router_client

test-app: libs ## Test app package (including hostless UI workflows)
	@$(BLOOD) test --guard app

##@ Visual & Docs
snap: build ## Capture headless PNG screenshots of key workflows
	@mkdir -p target/snaps
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene desktop --theme dark --snap target/snaps/desktop_dark.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene studio --theme light --snap target/snaps/studio_light.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene books --theme dark --snap target/snaps/books_dark.png

ui-qa: build ## Capture light and dark Settings + Ask AI QA PNGs and strips and validate each PNG
	@mkdir -p target/snaps
	@scenes="$$($(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --list-scenes)"; \
	for s in desktop welcome desktop_drawer files books market_multiselect market_install_modal settings_empty settings_loading settings_connected settings_error settings_reply settings_custom ask_ai_empty ask_ai_tool_call ask_ai_voice_talk ask_ai_error ask_ai_markdown happ_business happ_drawer; do \
	  echo "$$scenes" | grep -qx "$$s" || { echo "Missing scene: $$s" >&2; exit 1; }; \
	done
	@for s in desktop welcome desktop_drawer files books market_multiselect market_install_modal settings_empty settings_loading settings_connected settings_error settings_reply settings_custom ask_ai_empty ask_ai_tool_call ask_ai_voice_talk ask_ai_error ask_ai_markdown happ_business happ_drawer; do \
	  for th in light dark; do \
	    $(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene $$s --theme $$th --size 1280x820 --snap target/snaps/$${s}_$${th}.png || exit 1; \
	  done; \
	done
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene settings_loading --theme light --size 1280x820 --frames 24 --strip target/snaps/settings_loading_light_strip.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene settings_loading --theme dark --size 1280x820 --frames 24 --strip target/snaps/settings_loading_dark_strip.png
	@$(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM) --scene ask_ai_voice_talk --theme dark --size 1280x820 --frames 24 --strip target/snaps/ask_ai_voice_talk_dark_strip.png
	@python3 -c 'import pathlib, struct; files = [f"target/snaps/{s}_{t}.png" for s in ("desktop","welcome","desktop_drawer","files","books","market_multiselect","market_install_modal","settings_empty","settings_loading","settings_connected","settings_error","settings_reply","settings_custom","ask_ai_empty","ask_ai_tool_call","ask_ai_voice_talk","ask_ai_error","ask_ai_markdown","happ_business","happ_drawer") for t in ("light","dark")] + ["target/snaps/settings_loading_light_strip.png", "target/snaps/settings_loading_dark_strip.png", "target/snaps/ask_ai_voice_talk_dark_strip.png"]; bad = [f for f in files if not pathlib.Path(f).read_bytes().startswith(b"\x89PNG\r\n\x1a\n") or len(pathlib.Path(f).read_bytes()) <= 2048 or struct.unpack(">II", pathlib.Path(f).read_bytes()[16:24])[0] < 1280]; assert not bad, f"invalid pngs: {bad}"; print(f"OK: verified {len(files)} PNG captures in target/snaps/")'

docs-check: ## Validate ebook specifications and user manual with hdocs
	@hdocs check docs/blood_navigator_specs
	@hdocs check docs/blood_navigator_manual

docs-build: ## Build the Blood Navigator Manual (PDF + ebook) with hdocs
	@hdocs build docs/blood_navigator_manual --strict

##@ Run
run: build ## Build and launch Blood Navigator
	@exec $(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM)

run-fg: ## Run built Blood Navigator in foreground
	@exec $(wildcard $(UI_HOME)/bin/ui-run) $(PROGRAM)

##@ Repo
push: libs-pushed ## Commit and push via lab
	@lab repo push -m "$(or $(M),Update blood_navigator)"
