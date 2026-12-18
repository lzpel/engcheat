generate:
	uv run main.py
	typst compile paper.typ paper.pdf
	install -t ../out paper.pdf
%:
	@echo "No target $*"
