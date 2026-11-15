all: build render

build:
	python3 src/build.py

render:
	node src/render.mjs

setup:
	pip install -r requirements.txt
	npm install
	npx playwright install chromium

clean:
	rm -rf build

.PHONY: all build render setup clean
