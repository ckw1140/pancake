PYTHON ?= python3
XELATEX ?= xelatex
PDFLATEX ?= pdflatex
TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build
PANCAKE_DIR := pancake-sorting
NOTES_DIR := transferable-lemmas
SWITCH_DIR := $(NOTES_DIR)/switch_blocks
PACKING_DIR := cover-extrema/diagonal-packing
DIVISIBILITY_DIR := transversal-divisibility
ERDOS811_DIR := erdos-811

.PHONY: check check-pancake finite formal check-notes check-cover check-cover-update check-rectangular
.PHONY: check-switch-core check-switches check-packing check-divisibility check-811
.PHONY: docs paper notes cover cover-update rectangular switches packing divisibility rainbow-cycles nearly-balanced clean

check: check-pancake check-notes check-cover check-cover-update check-divisibility check-811

check-pancake: formal finite

check-notes: check-switch-core
	mkdir -p build
	$(PYTHON) $(NOTES_DIR)/check.py > build/notes-check.txt
	diff -u $(NOTES_DIR)/sample-output.txt build/notes-check.txt
	cat build/notes-check.txt

check-switch-core:
	mkdir -p build
	PYTHONPATH=$(NOTES_DIR) $(PYTHON) -B -m switch_blocks.check > build/switch-blocks-check.txt
	diff -u $(SWITCH_DIR)/checked.txt build/switch-blocks-check.txt
	cat build/switch-blocks-check.txt

check-switches: check-switch-core
	PYTHONPATH=$(NOTES_DIR) $(PYTHON) -B cover-extrema/check_switches.py > build/cover-switches-check.txt
	diff -u cover-extrema/switches.txt build/cover-switches-check.txt
	cat build/cover-switches-check.txt

check-divisibility:
	mkdir -p build
	PYTHONPATH=$(NOTES_DIR) $(PYTHON) -B $(DIVISIBILITY_DIR)/check.py > build/divisibility-check.txt
	diff -u $(DIVISIBILITY_DIR)/checked.txt build/divisibility-check.txt
	cat build/divisibility-check.txt

check-811:
	mkdir -p build
	$(PYTHON) -I -B $(ERDOS811_DIR)/verify_811_c3_c4.py > build/erdos-811-check.txt
	$(PYTHON) -I -B $(ERDOS811_DIR)/check_bounds.py >> build/erdos-811-check.txt
	diff -u $(ERDOS811_DIR)/checked.txt build/erdos-811-check.txt
	cat build/erdos-811-check.txt
	$(PYTHON) -B $(ERDOS811_DIR)/verify_811_fan_59.py > build/erdos-811-cycles.txt
	$(PYTHON) -I -B $(ERDOS811_DIR)/replay.py >> build/erdos-811-cycles.txt
	$(PYTHON) -I -B $(ERDOS811_DIR)/check_cycles.py >> build/erdos-811-cycles.txt
	diff -u $(ERDOS811_DIR)/cycles-checked.txt build/erdos-811-cycles.txt
	cat build/erdos-811-cycles.txt

check-packing:
	mkdir -p build
	PYTHONPATH=$(NOTES_DIR):cover-extrema $(PYTHON) -B $(PACKING_DIR)/check.py > build/packing-check.txt
	diff -u $(PACKING_DIR)/checked.txt build/packing-check.txt
	cat build/packing-check.txt

check-cover: check-rectangular check-switches check-packing
	mkdir -p build
	@set -e; for test in coloring diagonal latin lists; do \
		printf '== check_%s.py ==\n' "$$test"; \
		$(PYTHON) -B "cover-extrema/check_$$test.py"; \
	done > build/cover-extrema-check.txt
	diff -u cover-extrema/checked.txt build/cover-extrema-check.txt
	cat build/cover-extrema-check.txt

check-rectangular:
	mkdir -p build
	@set -e; for test in check_rectangular check_tensor \
		anc/check_rectangular anc/rect_checks anc/threshold_checks; do \
		printf '== %s.py ==\n' "$$test"; \
		$(PYTHON) -B "rectangular-permanents/$$test.py"; \
	done > build/rectangular-check.txt
	diff -u rectangular-permanents/checked.txt build/rectangular-check.txt
	cat build/rectangular-check.txt

check-cover-update:
	mkdir -p build
	$(PYTHON) -B cover-extrema/addendum/check.py > build/cover-update-check.txt
	diff -u cover-extrema/addendum/results.txt build/cover-update-check.txt
	cat build/cover-update-check.txt

docs: paper notes cover cover-update rectangular packing divisibility rainbow-cycles nearly-balanced

rainbow-cycles nearly-balanced:
	mkdir -p build
	$(PDFLATEX) $(TEXFLAGS) $(ERDOS811_DIR)/$@.tex
	$(PDFLATEX) $(TEXFLAGS) $(ERDOS811_DIR)/$@.tex
	cp build/$@.pdf $(ERDOS811_DIR)/$@.pdf

divisibility:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=$(DIVISIBILITY_DIR) $(DIVISIBILITY_DIR)/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=$(DIVISIBILITY_DIR) $(DIVISIBILITY_DIR)/main.tex
	cp build/$(DIVISIBILITY_DIR).pdf $(DIVISIBILITY_DIR)/$(DIVISIBILITY_DIR).pdf

packing:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=diagonal-packing $(PACKING_DIR)/packing.tex
	$(XELATEX) $(TEXFLAGS) -jobname=diagonal-packing $(PACKING_DIR)/packing.tex
	cp build/diagonal-packing.pdf $(PACKING_DIR)/diagonal-packing.pdf

switches:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=switch-blocks $(SWITCH_DIR)/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=switch-blocks $(SWITCH_DIR)/main.tex
	cp build/switch-blocks.pdf $(SWITCH_DIR)/switch-blocks.pdf

# Keep the PDF deposited with Hexagon v1 intact when rebuilding locally.
rectangular:
	mkdir -p build
	$(PDFLATEX) $(TEXFLAGS) -jobname=rectangular-permanents rectangular-permanents/main.tex
	$(PDFLATEX) $(TEXFLAGS) -jobname=rectangular-permanents rectangular-permanents/main.tex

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

notes: switches
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas $(NOTES_DIR)/lemmas.tex
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas $(NOTES_DIR)/lemmas.tex
	cp build/transferable-lemmas.pdf $(NOTES_DIR)/transferable-lemmas.pdf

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
