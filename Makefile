PYTHON ?= python3
XELATEX ?= xelatex
TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build
PANCAKE_DIR := pancake-sorting

.PHONY: check check-pancake finite formal check-notes check-cover check-cover-update check-rectangular
.PHONY: docs paper notes cover cover-update rectangular clean

check: check-pancake check-notes check-cover check-cover-update

check-pancake: formal finite

check-notes:
	mkdir -p build
	$(PYTHON) transferable-lemmas/check.py > build/notes-check.txt
	diff -u transferable-lemmas/sample-output.txt build/notes-check.txt
	cat build/notes-check.txt

check-cover: check-rectangular
	mkdir -p build
	@set -e; for test in coloring diagonal latin lists; do \
		printf '== check_%s.py ==\n' "$$test"; \
		$(PYTHON) -B "cover-extrema/check_$$test.py"; \
	done > build/cover-extrema-check.txt
	diff -u cover-extrema/checked.txt build/cover-extrema-check.txt
	cat build/cover-extrema-check.txt

check-rectangular:
	mkdir -p build
	@set -e; for test in rectangular tensor; do \
		printf '== check_%s.py ==\n' "$$test"; \
		$(PYTHON) -B "rectangular-permanents/check_$$test.py"; \
	done > build/rectangular-check.txt
	diff -u rectangular-permanents/checked.txt build/rectangular-check.txt
	cat build/rectangular-check.txt

check-cover-update:
	mkdir -p build
	$(PYTHON) -B cover-extrema/addendum/check.py > build/cover-update-check.txt
	diff -u cover-extrema/addendum/results.txt build/cover-update-check.txt
	cat build/cover-update-check.txt

docs: paper notes cover cover-update rectangular

rectangular:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=rectangular-permanents rectangular-permanents/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=rectangular-permanents rectangular-permanents/main.tex
	cp build/rectangular-permanents.pdf rectangular-permanents/rectangular-permanents.pdf

cover:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=cover-extrema cover-extrema/note.tex
	$(XELATEX) $(TEXFLAGS) -jobname=cover-extrema cover-extrema/note.tex
	cp build/cover-extrema.pdf cover-extrema/cover-extrema.pdf

cover-update:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=cover-update cover-extrema/addendum/addendum.tex
	$(XELATEX) $(TEXFLAGS) -jobname=cover-update cover-extrema/addendum/addendum.tex
	cp build/cover-update.pdf cover-extrema/addendum/cover-update.pdf

notes:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas transferable-lemmas/lemmas.tex
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas transferable-lemmas/lemmas.tex
	cp build/transferable-lemmas.pdf transferable-lemmas/transferable-lemmas.pdf

formal:
	$(PYTHON) $(PANCAKE_DIR)/formal/check.py

# Some Apple Command Line Tools installations omit the SDK's libc++ headers
# from the default search path. Leave custom compilers and include paths alone.
ifeq ($(shell uname -s),Darwin)
ifeq ($(origin CXX):$(shell command -v g++),default:/usr/bin/g++)
finite: export CPLUS_INCLUDE_PATH ?= $(shell xcrun --show-sdk-path)/usr/include/c++/v1
endif
endif

finite:
	$(PYTHON) $(PANCAKE_DIR)/verification/check.py

paper:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=pancake-bound $(PANCAKE_DIR)/paper/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=pancake-bound $(PANCAKE_DIR)/paper/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=pancake-bound $(PANCAKE_DIR)/paper/main.tex
	cp build/pancake-bound.pdf $(PANCAKE_DIR)/paper/pancake-bound.pdf

clean:
	rm -rf build
