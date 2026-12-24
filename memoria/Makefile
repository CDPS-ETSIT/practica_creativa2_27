# Makefile — Plantillas de Memoria Final CDPS-PRAXIS (LaTeX)
# Uso:
#   make           -> Compila todos los .tex de esta carpeta (LuaLaTeX)
#   make clean     -> Elimina archivos auxiliares (.aux, .log, .toc, .out, ...)
#   make distclean -> Elimina archivos auxiliares y los PDFs generados

TEXS     := $(wildcard *.tex)
PDFS     := $(TEXS:.tex=.pdf)
LATEXMK  := latexmk
LUALATEX := lualatex
PANDOC   := pandoc

.PHONY: all pdf docx clean distclean help

all: pdf

pdf: $(PDFS)

docx: memoria_cdps_praxis_v2.docx

%.docx: %.tex
	$(PANDOC) $< -o $@ --from=latex --to=docx --toc --toc-depth=2

%.pdf: %.tex
	@if command -v $(LATEXMK) >/dev/null 2>&1; then \
		$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error $<; \
	else \
		$(LUALATEX) -interaction=nonstopmode -halt-on-error $<; \
		$(LUALATEX) -interaction=nonstopmode -halt-on-error $<; \
	fi

clean:
	@rm -f *.aux *.log *.out *.toc *.lof *.lot *.fls *.fdb_latexmk *.synctex.gz *.bbl *.blg

distclean: clean
	@rm -f $(PDFS)

help:
	@echo "Objetivos disponibles:"
	@echo "  make           - Genera $(PDFS)"
	@echo "  make clean     - Limpia archivos temporales de LaTeX"
	@echo "  make distclean - Limpia temporales y PDFs"
