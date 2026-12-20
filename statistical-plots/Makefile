# Rebuild the poster: R draws the plots, Python writes the page, Playwright renders it.
all: dist/statistical-plots-24x36.pdf

build/cards.json: src/plots.R
	Rscript src/plots.R

dist/statistical-plots-24x36.html: build/cards.json src/build.py
	python3 src/build.py

dist/statistical-plots-24x36.pdf: dist/statistical-plots-24x36.html src/render.mjs
	node src/render.mjs

clean:
	rm -rf build

.PHONY: all clean
