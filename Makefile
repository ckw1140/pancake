PYTHON ?= python3
XELATEX ?= xelatex
TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build

.PHONY: check finite formal check-notes docs paper notes clean

check: formal finite check-notes

check-notes:
	mkdir -p build
	$(PYTHON) transferable-lemmas/check.py > build/notes-check.txt
	diff -u transferable-lemmas/sample-output.txt build/notes-check.txt
	cat build/notes-check.txt

docs: paper notes

notes:
	mkdir -p build
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas transferable-lemmas/lemmas.tex
	$(XELATEX) $(TEXFLAGS) -jobname=transferable-lemmas transferable-lemmas/lemmas.tex
	cp build/transferable-lemmas.pdf transferable-lemmas/transferable-lemmas.pdf

formal:
	$(PYTHON) formal/check.py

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
