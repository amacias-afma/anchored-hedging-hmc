# Article skeleton. Figures/tables are copied from ../results/ by `make sync`, never by hand.
RESULTS := ../results
.PHONY: all sync pdf clean
all: sync pdf
sync:
	@mkdir -p figures tables
	@for f in $(RESULTS)/figures/*.pdf; do [ -e "$$f" ] && cp "$$f" figures/ || true; done
	@for f in $(RESULTS)/tables/*.tex;  do [ -e "$$f" ] && cp "$$f" tables/  || true; done
pdf:
	latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
clean:
	latexmk -c
