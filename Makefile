PYTHON ?= python3
XELATEX ?= xelatex
TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build

.PHONY: check check-pancake finite formal check-notes check-cover docs paper notes cover clean

check: check-pancake check-notes check-cover

check-pancake: formal finite

check-notes:
	mkdir -p build
	$(PYTHON) transferable-lemmas/check.py > build/notes-check.txt
	diff -u transferable-lemmas/sample-output.txt build/notes-check.txt
	cat build/notes-check.txt

check-cover:
	mkdir -p build
	@set -e; for test in coloring diagonal latin rectangular tensor; do \
		printf '== check_%s.py ==\n' "$$test"; \
		$(PYTHON) -B "cover-extrema/check_$$test.py"; \
	done > build/cover-extrema-check.txt
	diff -u cover-extrema/checked.txt build/cover-extrema-check.txt
	cat build/cover-extrema-check.txt

docs: paper notes cover

cover:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=cover-extrema cover-extrema/note.tex
	$(XELATEX) $(TEXFLAGS) -jobname=cover-extrema cover-extrema/note.tex
	cp build/cover-extrema.pdf cover-extrema/cover-extrema.pdf

notes:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas transferable-lemmas/lemmas.tex
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas transferable-lemmas/lemmas.tex
	cp build/transferable-lemmas.pdf transferable-lemmas/transferable-lemmas.pdf

formal:
	$(PYTHON) formal/check.py

# Some Apple Command Line Tools installations omit the SDK's libc++ headers
# from the default search path. Leave custom compilers and include paths alone.
ifeq ($(shell uname -s),Darwin)
ifeq ($(origin CXX):$(shell command -v g++),default:/usr/bin/g++)
finite: export CPLUS_INCLUDE_PATH ?= $(shell xcrun --show-sdk-path)/usr/include/c++/v1
endif
endif

finite:
	$(PYTHON) verification/check.py

paper:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=pancake-bound paper/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=pancake-bound paper/main.tex
	$(XELATEX) $(TEXFLAGS) -jobname=pancake-bound paper/main.tex
	cp build/pancake-bound.pdf paper/pancake-bound.pdf

clean:
	rm -rf build
