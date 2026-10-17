# Slides for Research in Options 2026.
#   make        sync figures/tables from results/, then build main.pdf
#   make sync   only copy from results/
#   make clean  remove build products (keeps synced files)
# figures/ and tables/ are filled ONLY from ../../../results/; they are git-ignored.
# A figure or table that does not exist yet is drawn as a placeholder box by main.tex.

RESULTS := ../../../results

.PHONY: all sync pdf clean distclean

all: sync pdf

sync:
	@mkdir -p figures tables
	@for f in $(RESULTS)/figures/*.pdf; do [ -e "$$f" ] && cp "$$f" figures/ || true; done
	@for f in $(RESULTS)/tables/*.tex;  do [ -e "$$f" ] && cp "$$f" tables/  || true; done
	@echo "synced from $(RESULTS) (missing files stay placeholders)"

pdf:
	latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	latexmk -c

distclean:
	latexmk -C
