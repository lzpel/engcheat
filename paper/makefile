generate:
	uv run main.py
	typst compile paper.typ paper.pdf
	install -D -t ../out paper.pdf
%:
	@echo "No target $*"
