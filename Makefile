PY ?= python3
CHROME ?= /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
DOCX ?= ../研发因子/W5/研发因子研究_整合报告.docx

.PHONY: all demo sample one-pager tables clean

all: demo

sample:
	$(PY) tools/make_sample_data.py

demo: sample
	$(PY) src/demo_deciles.py

one-pager:
	@mkdir -p build/chrome
	"$(CHROME)" --headless=new --disable-gpu --no-sandbox \
	  --user-data-dir="$(CURDIR)/build/chrome" \
	  --print-to-pdf=results/one_pager.pdf --no-pdf-header-footer \
	  "file://$(CURDIR)/results/one_pager.html"
	@echo "→ results/one_pager.pdf"

tables:
	$(PY) tools/export_tables.py "$(DOCX)"

clean:
	rm -rf build/chrome build/*.png
