# How to Genderfluid — build system
#
# make            build everything into dist/
# make web        HTML only (fast; use while editing copy)
# make pdf        reading PDF (half-letter, sequential pages)
# make booklet    imposed PDF, ready to print duplex and staple
# make verify     staleness report — which sections need re-checking
# make links      check every URL in sources/sources.yml
# make pages      what the page count is and what it costs to change it
# make single     emit one concatenated markdown file
# make clean

PY := python3
DIST := dist

.PHONY: all full web pdf booklet verify links pages single clean install check check-deps

all: full booklet
	@echo
	@echo "dist/ contents:"
	@ls -lh $(DIST) | tail -n +2 | awk '{printf "  %-24s %s\n", $$9, $$5}'

# Everything except imposition, in one build.py invocation.
full: check-deps
	@$(PY) build/build.py

web: check-deps
	@$(PY) build/build.py --web

pdf: check-deps
	@$(PY) build/build.py --pdf

single:
	@$(PY) build/build.py --md

booklet: full
	@$(PY) build/impose.py $(DIST)/zine-reading.pdf $(DIST)/zine-booklet.pdf

verify:
	@$(PY) build/verify.py --report

# Fails on stale sections. This is what CI runs.
check:
	@$(PY) build/verify.py

links:
	@$(PY) build/linkcheck.py

pages: pdf
	@$(PY) build/impose.py --check $(DIST)/zine-reading.pdf

install:
	@$(PY) -m pip install --user -r requirements.txt
	@echo "Also required: pandoc (apt install pandoc / brew install pandoc)"

check-deps:
	@command -v pandoc >/dev/null 2>&1 || { \
		echo "Missing dependency: pandoc"; \
		echo "Install it with: brew install pandoc"; \
		exit 1; \
	}

clean:
	@rm -rf $(DIST)
	@echo "cleaned"
