.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara986 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara986 demo

grafico:
	./bin/ara986 grafico assets/grafico.svg

serve:
	./bin/ara986 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara986 grafico /tmp/ara986-grafico-check.svg
	diff assets/grafico.svg /tmp/ara986-grafico-check.svg
	./bin/ara986 demo > /dev/null
	./bin/ara986 avaliar exemplo/politica.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
