# Article draft. Every number, table and figure is generated, never typed:
#   make assets  run the RiO deck generator (reads results/ and notebooks/) and copy its
#                figures, tables and numbers.tex here; then build_extra.py for paper-only items
#   make pdf     build main.pdf
# Needs: the Python packages of ../requirements.txt, and a TeX distribution with latexmk,
# pdflatex and bibtex. Git is optional: without history the commit printed in the Disclosure
# is read from results-commit.txt.
SLIDES := ../talk/rio2026/slides
.PHONY: all assets pdf clean
all: assets pdf
assets:
	cd $(SLIDES) && python3 build_assets.py
	@mkdir -p figures tables
	cp $(SLIDES)/figures/*.pdf figures/
	cp $(SLIDES)/tables/*.tex tables/
	cp $(SLIDES)/numbers.tex numbers.tex
	python3 build_extra.py
pdf:
	latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
clean:
	latexmk -c
