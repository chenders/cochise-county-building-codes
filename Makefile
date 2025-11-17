# Cochise County Building Code - Professional Documentation
# Makefile for generating PDFs with automatic dependency detection

# Color output for better readability
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[0;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# Source files
MAIN_DOC := src/markdown/Cochise_County_Building_Code_2015_IBC_Professional.md
QUICK_REF := src/markdown/Quick_Reference_Guide.md
WEASYPRINT_CSS := src/styles/weasyprint_style.css
XELATEX_YAML := src/templates/xelatex_template.yaml

# Output files
OUTPUT_DIR := output
MAIN_WEASY := $(OUTPUT_DIR)/Cochise_County_Building_Code_2015_IBC_Professional_weasyprint.pdf
MAIN_XELATEX := $(OUTPUT_DIR)/Cochise_County_Building_Code_2015_IBC_Professional_xelatex.pdf
MAIN_HTML := $(OUTPUT_DIR)/Cochise_County_Building_Code_2015_IBC_Professional.html
QUICK_WEASY := $(OUTPUT_DIR)/Quick_Reference_Guide_weasyprint.pdf
QUICK_XELATEX := $(OUTPUT_DIR)/Quick_Reference_Guide_xelatex.pdf

# Check for required and optional tools
PANDOC := $(shell command -v pandoc 2> /dev/null)
PYTHON3 := $(shell command -v python3 2> /dev/null)
WEASYPRINT := $(shell python3 -c "import weasyprint" 2> /dev/null && echo "yes" || echo "no")
XELATEX := $(shell command -v xelatex 2> /dev/null)

# Detect OS for installation instructions
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Darwin)
    OS := macOS
    PKG_MGR := brew
else ifeq ($(UNAME_S),Linux)
    OS := Linux
    PKG_MGR := apt-get
else
    OS := Unknown
    PKG_MGR := your package manager
endif

# Check for Docker
DOCKER := $(shell command -v docker 2> /dev/null)
DOCKER_COMPOSE := $(shell command -v docker-compose 2> /dev/null)

.PHONY: all check help clean weasyprint xelatex html quick-ref install-help
.PHONY: docker docker-weasyprint docker-full docker-html docker-build docker-check
.PHONY: codes-html codes-pdf codes-zip codes-dist
.PHONY: irc-clean irc-links irc-html irc-pdf irc-all ibc-clean ibc-links ibc-html ibc-pdf ibc-all
.PHONY: codes-process codes-complete

# Default target - build what we can
all: check-deps
	@echo "$(GREEN)Building PDFs with available tools...$(NC)"
	@$(MAKE) --no-print-directory build-available

# Check dependencies and build accordingly
build-available:
ifeq ($(WEASYPRINT),yes)
	@echo "$(GREEN)✓ WeasyPrint found - generating WeasyPrint PDFs$(NC)"
	@$(MAKE) --no-print-directory weasyprint
else ifneq ($(XELATEX),)
	@echo "$(YELLOW)⚠ WeasyPrint not found, using XeLaTeX$(NC)"
	@$(MAKE) --no-print-directory xelatex
else
	@echo "$(RED)✗ No PDF engine found. Please install WeasyPrint or XeLaTeX.$(NC)"
	@$(MAKE) --no-print-directory install-help
	@exit 1
endif

# Check all dependencies
check-deps:
	@echo "$(BLUE)Checking dependencies...$(NC)"
ifndef PANDOC
	@echo "$(RED)✗ pandoc is NOT installed$(NC)"
	@echo "  Install: $(PKG_MGR) install pandoc"
	@exit 1
else
	@echo "$(GREEN)✓ pandoc found: $(PANDOC)$(NC)"
endif
ifndef PYTHON3
	@echo "$(RED)✗ python3 is NOT installed$(NC)"
	@echo "  Install: $(PKG_MGR) install python3"
	@exit 1
else
	@echo "$(GREEN)✓ python3 found: $(PYTHON3)$(NC)"
endif
ifeq ($(WEASYPRINT),yes)
	@echo "$(GREEN)✓ weasyprint found (Python module)$(NC)"
else
	@echo "$(YELLOW)⚠ weasyprint is NOT installed$(NC)"
	@echo "  Install: pip3 install weasyprint"
endif
ifneq ($(XELATEX),)
	@echo "$(GREEN)✓ xelatex found: $(XELATEX)$(NC)"
else
	@echo "$(YELLOW)⚠ xelatex is NOT installed (optional)$(NC)"
ifeq ($(OS),macOS)
	@echo "  Install: brew install --cask basictex"
	@echo "  Then: sudo tlmgr update --self"
	@echo "  Then: sudo tlmgr install lastpage fancyhdr xcolor colortbl mdframed tabularx booktabs longtable titlesec pgf zref"
else ifeq ($(OS),Linux)
	@echo "  Install: sudo apt-get install texlive-xetex texlive-latex-extra"
endif
endif
	@echo ""

# Detailed status check
check:
	@echo "$(BLUE)=== Dependency Status ===$(NC)"
	@echo ""
	@$(MAKE) --no-print-directory check-deps
	@echo "$(BLUE)=== Capabilities ===$(NC)"
ifeq ($(WEASYPRINT),yes)
	@echo "$(GREEN)✓ Can generate WeasyPrint PDFs (recommended)$(NC)"
else
	@echo "$(RED)✗ Cannot generate WeasyPrint PDFs$(NC)"
endif
ifneq ($(XELATEX),)
	@echo "$(GREEN)✓ Can generate XeLaTeX PDFs (advanced typography)$(NC)"
else
	@echo "$(RED)✗ Cannot generate XeLaTeX PDFs$(NC)"
endif
ifdef PANDOC
	@echo "$(GREEN)✓ Can generate HTML$(NC)"
endif
	@echo ""

# WeasyPrint PDFs (recommended)
weasyprint: check-deps-weasyprint $(MAIN_WEASY) $(QUICK_WEASY)
	@echo "$(GREEN)✓ WeasyPrint PDFs generated successfully!$(NC)"

check-deps-weasyprint:
ifndef PANDOC
	@echo "$(RED)Error: pandoc not found$(NC)"
	@exit 1
endif
ifneq ($(WEASYPRINT),yes)
	@echo "$(RED)Error: weasyprint not found$(NC)"
	@echo "Install with: pip3 install weasyprint"
	@exit 1
endif

$(MAIN_WEASY): $(MAIN_DOC) $(WEASYPRINT_CSS)
	@echo "$(BLUE)Generating $(MAIN_WEASY) using memory-efficient split-markdown build...$(NC)"
	@python3 -u scripts/build_pdf_split_markdown.py
	@echo "$(GREEN)✓ $(MAIN_WEASY) created ($(shell ls -lh $(MAIN_WEASY) | awk '{print $$5}'))$(NC)"

$(QUICK_WEASY): $(QUICK_REF) $(WEASYPRINT_CSS)
	@echo "$(BLUE)Generating $(QUICK_WEASY)...$(NC)"
	@pandoc $(QUICK_REF) \
		-o $(QUICK_WEASY) \
		--css=$(WEASYPRINT_CSS) \
		--pdf-engine=weasyprint
	@echo "$(GREEN)✓ $(QUICK_WEASY) created ($(shell ls -lh $(QUICK_WEASY) | awk '{print $$5}'))$(NC)"

# XeLaTeX PDFs (advanced typography)
xelatex: check-deps-xelatex $(MAIN_XELATEX) $(QUICK_XELATEX)
	@echo "$(GREEN)✓ XeLaTeX PDFs generated successfully!$(NC)"

check-deps-xelatex:
ifndef PANDOC
	@echo "$(RED)Error: pandoc not found$(NC)"
	@exit 1
endif
ifndef XELATEX
	@echo "$(RED)Error: xelatex not found$(NC)"
ifeq ($(OS),macOS)
	@echo "Install with: brew install --cask basictex"
	@echo "Then install packages: sudo tlmgr install lastpage fancyhdr xcolor colortbl mdframed tabularx booktabs longtable titlesec pgf zref"
else ifeq ($(OS),Linux)
	@echo "Install with: sudo apt-get install texlive-xetex texlive-latex-extra"
endif
	@exit 1
endif

$(MAIN_XELATEX): $(MAIN_DOC) $(XELATEX_YAML)
	@echo "$(BLUE)Generating $(MAIN_XELATEX)...$(NC)"
	@echo "$(YELLOW)Note: XeLaTeX may take several minutes and show emoji warnings (these are harmless)$(NC)"
	@pandoc $(MAIN_DOC) \
		-o $(MAIN_XELATEX) \
		--metadata-file=$(XELATEX_YAML) \
		--pdf-engine=xelatex \
		--toc \
		--toc-depth=3
	@echo "$(GREEN)✓ $(MAIN_XELATEX) created ($(shell ls -lh $(MAIN_XELATEX) | awk '{print $$5}'))$(NC)"

$(QUICK_XELATEX): $(QUICK_REF)
	@echo "$(BLUE)Generating $(QUICK_XELATEX)...$(NC)"
	@pandoc $(QUICK_REF) \
		-o $(QUICK_XELATEX) \
		--pdf-engine=xelatex
	@echo "$(GREEN)✓ $(QUICK_XELATEX) created ($(shell ls -lh $(QUICK_XELATEX) | awk '{print $$5}'))$(NC)"

# HTML output
html: check-deps-html $(MAIN_HTML)
	@echo "$(GREEN)✓ HTML generated successfully!$(NC)"

check-deps-html:
ifndef PANDOC
	@echo "$(RED)Error: pandoc not found$(NC)"
	@exit 1
endif

$(MAIN_HTML): $(MAIN_DOC) $(WEASYPRINT_CSS)
	@echo "$(BLUE)Generating $(MAIN_HTML)...$(NC)"
	@pandoc $(MAIN_DOC) \
		-o $(MAIN_HTML) \
		--css=$(WEASYPRINT_CSS) \
		--embed-resources \
		--standalone \
		--toc \
		--toc-depth=3 \
		--metadata title="Cochise County Building Code"
	@echo "$(GREEN)✓ $(MAIN_HTML) created ($(shell ls -lh $(MAIN_HTML) | awk '{print $$5}'))$(NC)"

# Quick reference only
quick-ref: check-deps
ifeq ($(WEASYPRINT),yes)
	@$(MAKE) --no-print-directory $(QUICK_WEASY)
else ifneq ($(XELATEX),)
	@$(MAKE) --no-print-directory $(QUICK_XELATEX)
else
	@echo "$(RED)No PDF engine available$(NC)"
	@exit 1
endif

# Generate all possible outputs
everything: check-deps
	@echo "$(BLUE)Generating all possible outputs...$(NC)"
ifeq ($(WEASYPRINT),yes)
	@$(MAKE) --no-print-directory weasyprint
else
	@echo "$(YELLOW)⚠ Skipping WeasyPrint (not installed)$(NC)"
endif
ifneq ($(XELATEX),)
	@$(MAKE) --no-print-directory xelatex
else
	@echo "$(YELLOW)⚠ Skipping XeLaTeX (not installed)$(NC)"
endif
ifdef PANDOC
	@$(MAKE) --no-print-directory html
endif
	@echo "$(GREEN)✓ All available outputs generated!$(NC)"

# Installation help
install-help:
	@echo "$(BLUE)=== Installation Instructions for $(OS) ===$(NC)"
	@echo ""
	@echo "$(YELLOW)Required:$(NC)"
	@echo "  1. Pandoc (document converter)"
ifeq ($(OS),macOS)
	@echo "     brew install pandoc"
else ifeq ($(OS),Linux)
	@echo "     sudo apt-get install pandoc"
else
	@echo "     Visit: https://pandoc.org/installing.html"
endif
	@echo ""
	@echo "$(YELLOW)Recommended (for WeasyPrint PDFs):$(NC)"
	@echo "  2. Python 3 + WeasyPrint"
ifeq ($(OS),macOS)
	@echo "     brew install python3"
endif
	@echo "     pip3 install weasyprint"
	@echo ""
	@echo "$(YELLOW)Optional (for XeLaTeX PDFs with advanced typography):$(NC)"
	@echo "  3. XeLaTeX + LaTeX packages"
ifeq ($(OS),macOS)
	@echo "     brew install --cask basictex"
	@echo "     sudo tlmgr update --self"
	@echo "     sudo tlmgr install lastpage fancyhdr xcolor colortbl mdframed \\"
	@echo "                        tabularx booktabs longtable titlesec pgf zref"
else ifeq ($(OS),Linux)
	@echo "     sudo apt-get install texlive-xetex texlive-latex-extra"
else
	@echo "     Visit: https://www.latex-project.org/get/"
endif
	@echo ""
	@echo "After installation, run '$(GREEN)make check$(NC)' to verify."
	@echo ""

# Help
help:
	@echo "$(BLUE)Cochise County Building Code - Makefile Help$(NC)"
	@echo ""
	@echo "$(YELLOW)Quick Start:$(NC)"
	@echo "  make              - Build PDFs using best available method"
	@echo "  make check        - Check what tools are installed"
	@echo "  make install-help - Show installation instructions"
	@echo ""
	@echo "$(YELLOW)Specific Targets:$(NC)"
	@echo "  make weasyprint   - Generate PDFs using WeasyPrint (recommended)"
	@echo "  make xelatex      - Generate PDFs using XeLaTeX (advanced typography)"
	@echo "  make html         - Generate HTML version"
	@echo "  make quick-ref    - Generate Quick Reference Guide only"
	@echo "  make everything   - Generate all possible formats"
	@echo ""
	@echo "$(YELLOW)IRC/IBC Code Processing (with cross-references and TOC):$(NC)"
	@echo "  make irc-all      - Full IRC pipeline: clean -> links -> HTML -> PDF"
	@echo "  make ibc-all      - Full IBC pipeline: clean -> links -> HTML -> PDF"
	@echo "  make codes-process - Process both IRC and IBC documents"
	@echo "  make codes-complete - Full build with tests"
	@echo ""
	@echo "  Individual steps:"
	@echo "  make irc-clean    - Remove INSIGHTS, breadcrumbs, and other artifacts"
	@echo "  make irc-links    - Add bold section headers and cross-reference links"
	@echo "  make irc-html     - Generate HTML with TOC and embedded CSS"
	@echo "  make irc-pdf      - Generate PDF via WeasyPrint"
	@echo "  (same targets available for IBC: ibc-clean, ibc-links, ibc-html, ibc-pdf)"
	@echo ""
	@echo "$(YELLOW)Combined Codes Reference:$(NC)"
	@echo "  make codes-html   - Generate HTML for all code reference docs"
	@echo "  make codes-pdf    - Generate PDF for complete reference bundle (~44KB)"
	@echo "  make codes-zip    - Create distribution ZIP (~164KB)"
	@echo "  make codes-dist   - Generate HTML + PDF + ZIP distribution package"
	@echo ""
	@echo "$(YELLOW)Maintenance:$(NC)"
	@echo "  make clean        - Remove generated PDF and HTML files"
	@echo "  make help         - Show this help message"
	@echo ""
	@echo "$(YELLOW)Output Files:$(NC)"
	@echo "  WeasyPrint:  $(MAIN_WEASY)"
	@echo "               $(QUICK_WEASY)"
	@echo "  XeLaTeX:     $(MAIN_XELATEX)"
	@echo "               $(QUICK_XELATEX)"
	@echo "  HTML:        $(MAIN_HTML)"
	@echo "  IRC:         $(IRC_HTML), $(IRC_PDF)"
	@echo "  IBC:         $(IBC_HTML), $(IBC_PDF)"
	@echo ""
	@echo "$(YELLOW)Docker (no local installation required):$(NC)"
	@echo "  make docker           - Build PDFs using Docker (WeasyPrint)"
	@echo "  make docker-full      - Build all formats using Docker (includes XeLaTeX)"
	@echo "  make docker-check     - Check if Docker is installed"
	@echo ""

# ============================================================================
# Docker Targets - Build without installing dependencies locally
# ============================================================================

# Check if Docker is available
docker-check:
ifndef DOCKER
	@echo "$(RED)✗ Docker is not installed$(NC)"
	@echo ""
	@echo "Docker allows you to build PDFs without installing pandoc, weasyprint, or xelatex."
	@echo ""
	@echo "$(YELLOW)Install Docker:$(NC)"
ifeq ($(OS),macOS)
	@echo "  brew install --cask docker"
	@echo "  Or download from: https://www.docker.com/products/docker-desktop"
else ifeq ($(OS),Linux)
	@echo "  sudo apt-get install docker.io docker-compose"
	@echo "  Or visit: https://docs.docker.com/engine/install/"
else
	@echo "  Visit: https://docs.docker.com/get-docker/"
endif
	@echo ""
	@exit 1
else
	@echo "$(GREEN)✓ Docker found: $(DOCKER)$(NC)"
ifneq ($(DOCKER_COMPOSE),)
	@echo "$(GREEN)✓ Docker Compose found: $(DOCKER_COMPOSE)$(NC)"
else
	@echo "$(YELLOW)⚠ Docker Compose not found (optional)$(NC)"
endif
endif

# Build using Docker with WeasyPrint (recommended, fast, small image)
docker: docker-check
	@echo "$(BLUE)Building PDFs using Docker (WeasyPrint)...$(NC)"
	@echo "$(YELLOW)Note: First build may take a few minutes to download the image$(NC)"
	@docker build --target builder-weasyprint -t building-codes:weasyprint .
	@docker run --rm -v "$(PWD):/workspace" building-codes:weasyprint make weasyprint
	@echo "$(GREEN)✓ Docker build complete!$(NC)"

# Quick alias for docker
docker-weasyprint: docker

# Build all formats using Docker with full environment (includes XeLaTeX)
docker-full: docker-check
	@echo "$(BLUE)Building all formats using Docker (WeasyPrint + XeLaTeX)...$(NC)"
	@echo "$(YELLOW)Note: First build may take 10-15 minutes due to XeLaTeX packages$(NC)"
	@docker build --target builder-full -t building-codes:full .
	@docker run --rm -v "$(PWD):/workspace" building-codes:full make everything
	@echo "$(GREEN)✓ Docker build complete!$(NC)"

# Build HTML using Docker
docker-html: docker-check
	@echo "$(BLUE)Building HTML using Docker...$(NC)"
	@docker build --target builder-weasyprint -t building-codes:weasyprint .
	@docker run --rm -v "$(PWD):/workspace" building-codes:weasyprint make html
	@echo "$(GREEN)✓ Docker build complete!$(NC)"

# Build Docker image only (for testing)
docker-build: docker-check
	@echo "$(BLUE)Building Docker image...$(NC)"
	@docker build --target builder-weasyprint -t building-codes:weasyprint .
	@echo "$(GREEN)✓ Docker image built$(NC)"

# Alternative: Use docker-compose
docker-compose-weasyprint:
ifneq ($(DOCKER_COMPOSE),)
	@echo "$(BLUE)Building with Docker Compose (WeasyPrint)...$(NC)"
	@docker-compose run --rm build-weasyprint
	@echo "$(GREEN)✓ Docker Compose build complete!$(NC)"
else
	@echo "$(RED)Docker Compose not found. Using docker directly...$(NC)"
	@$(MAKE) docker
endif

docker-compose-full:
ifneq ($(DOCKER_COMPOSE),)
	@echo "$(BLUE)Building with Docker Compose (Full)...$(NC)"
	@docker-compose run --rm build-full
	@echo "$(GREEN)✓ Docker Compose build complete!$(NC)"
else
	@echo "$(RED)Docker Compose not found. Using docker directly...$(NC)"
	@$(MAKE) docker-full
endif

# ============================================================================
# Combined Codes Reference Documents
# ============================================================================

# Directory for combined code documents
CODES_DIR := output/combined_codes
DIST_ZIP := output/Cochise_County_Building_Codes.zip

# Generate HTML for all combined code markdown files
codes-html: check-deps-html
	@echo "$(BLUE)Generating HTML for all combined code documents...$(NC)"
	@count=0; \
	for f in $(CODES_DIR)/*.md; do \
		if [ -f "$$f" ]; then \
			name=$$(basename "$$f" .md); \
			echo "  Converting $$name.md to HTML..."; \
			pandoc "$$f" -o "$(CODES_DIR)/$$name.html" --standalone --toc --toc-depth=2 2>/dev/null; \
			count=$$((count + 1)); \
		fi; \
	done; \
	echo "$(GREEN)✓ Generated $$count HTML files$(NC)"

# Generate PDF for the complete reference bundle
codes-pdf: check-deps-weasyprint
	@echo "$(BLUE)Generating PDF for complete reference bundle...$(NC)"
	@pandoc $(CODES_DIR)/COMPLETE_REFERENCE_BUNDLE.md \
		-o $(CODES_DIR)/COMPLETE_REFERENCE_BUNDLE.pdf \
		--pdf-engine=weasyprint \
		--toc \
		--toc-depth=2 2>&1 | grep -v "^WARNING:" || true
	@size=$$(ls -lh $(CODES_DIR)/COMPLETE_REFERENCE_BUNDLE.pdf | awk '{print $$5}'); \
	echo "$(GREEN)✓ Created COMPLETE_REFERENCE_BUNDLE.pdf ($$size)$(NC)"

# Create distribution ZIP with all reference documents
codes-zip: codes-html
	@echo "$(BLUE)Creating distribution ZIP...$(NC)"
	@cd output && zip -r Cochise_County_Building_Codes.zip combined_codes/*.html combined_codes/*.md -x "*/.DS_Store" 2>/dev/null
	@size=$$(ls -lh $(DIST_ZIP) | awk '{print $$5}'); \
	echo "$(GREEN)✓ Created $(DIST_ZIP) ($$size)$(NC)"

# Full distribution: regenerate combined docs + HTML + PDF + ZIP
codes-dist: codes-html codes-pdf codes-zip
	@echo "$(GREEN)✓ Distribution package ready!$(NC)"
	@echo "  ZIP: $(DIST_ZIP)"
	@echo "  PDF: $(CODES_DIR)/COMPLETE_REFERENCE_BUNDLE.pdf"
	@echo "  HTML files: $$(ls $(CODES_DIR)/*.html 2>/dev/null | wc -l | tr -d ' ') files"
	@echo "  Markdown sources: $$(ls $(CODES_DIR)/*.md 2>/dev/null | wc -l | tr -d ' ') files"

# ============================================================================
# IRC/IBC Code Processing Targets
# ============================================================================

# IRC/IBC source and output files
IRC_MD := output/Cochise_County_IRC_2015.md
IBC_MD := output/Cochise_County_IBC_2015.md
IRC_HTML := output/Cochise_County_IRC_2015.html
IBC_HTML := output/Cochise_County_IBC_2015.html
IRC_PDF := output/Cochise_County_IRC_2015.pdf
IBC_PDF := output/Cochise_County_IBC_2015.pdf

# Clean ICC artifacts from IRC markdown (INSIGHTS, breadcrumbs, etc.)
irc-clean:
	@echo "$(BLUE)Cleaning ICC artifacts from IRC document...$(NC)"
	@python3 scripts/clean_historical_prompts.py $(IRC_MD)
	@echo "$(GREEN)✓ IRC cleanup complete$(NC)"

# Clean ICC artifacts from IBC markdown
ibc-clean:
	@echo "$(BLUE)Cleaning ICC artifacts from IBC document...$(NC)"
	@python3 scripts/clean_historical_prompts.py $(IBC_MD)
	@echo "$(GREEN)✓ IBC cleanup complete$(NC)"

# Add cross-reference links to IRC document (requires cleanup first)
irc-links: irc-clean
	@echo "$(BLUE)Adding cross-reference links to IRC document...$(NC)"
	@python3 scripts/add_section_links.py $(IRC_MD)
	@echo "$(GREEN)✓ IRC cross-references complete$(NC)"

# Add cross-reference links to IBC document (requires cleanup first)
ibc-links: ibc-clean
	@echo "$(BLUE)Adding cross-reference links to IBC document...$(NC)"
	@python3 scripts/add_section_links.py $(IBC_MD)
	@echo "$(GREEN)✓ IBC cross-references complete$(NC)"

# Generate IRC HTML with TOC and embedded resources
irc-html: irc-links
	@echo "$(BLUE)Generating IRC HTML with TOC...$(NC)"
	@pandoc $(IRC_MD) \
		-o $(IRC_HTML) \
		--css=$(WEASYPRINT_CSS) \
		--embed-resources \
		--standalone \
		--toc \
		--toc-depth=3 \
		--metadata title="Cochise County IRC 2015"
	@echo "$(GREEN)✓ IRC HTML created ($(shell ls -lh $(IRC_HTML) | awk '{print $$5}'))$(NC)"

# Generate IBC HTML with TOC and embedded resources
ibc-html: ibc-links
	@echo "$(BLUE)Generating IBC HTML with TOC...$(NC)"
	@pandoc $(IBC_MD) \
		-o $(IBC_HTML) \
		--css=$(WEASYPRINT_CSS) \
		--embed-resources \
		--standalone \
		--toc \
		--toc-depth=3 \
		--metadata title="Cochise County IBC 2015"
	@echo "$(GREEN)✓ IBC HTML created ($(shell ls -lh $(IBC_HTML) | awk '{print $$5}'))$(NC)"

# Generate IRC PDF via WeasyPrint (requires HTML first)
irc-pdf: irc-html
	@echo "$(BLUE)Generating IRC PDF via WeasyPrint...$(NC)"
	@weasyprint $(IRC_HTML) $(IRC_PDF) --presentational-hints 2>&1 | head -20 || true
	@echo "$(GREEN)✓ IRC PDF created ($(shell ls -lh $(IRC_PDF) | awk '{print $$5}'))$(NC)"

# Generate IBC PDF via WeasyPrint (requires HTML first)
ibc-pdf: ibc-html
	@echo "$(BLUE)Generating IBC PDF via WeasyPrint...$(NC)"
	@weasyprint $(IBC_HTML) $(IBC_PDF) --presentational-hints 2>&1 | head -20 || true
	@echo "$(GREEN)✓ IBC PDF created ($(shell ls -lh $(IBC_PDF) | awk '{print $$5}'))$(NC)"

# Full IRC pipeline: clean -> links -> HTML -> PDF
irc-all: irc-pdf
	@echo "$(GREEN)✓ IRC processing complete!$(NC)"
	@echo "  Markdown: $(IRC_MD)"
	@echo "  HTML: $(IRC_HTML)"
	@echo "  PDF: $(IRC_PDF)"

# Full IBC pipeline: clean -> links -> HTML -> PDF
ibc-all: ibc-pdf
	@echo "$(GREEN)✓ IBC processing complete!$(NC)"
	@echo "  Markdown: $(IBC_MD)"
	@echo "  HTML: $(IBC_HTML)"
	@echo "  PDF: $(IBC_PDF)"

# Process both IRC and IBC documents (full pipeline)
codes-process: irc-all ibc-all
	@echo "$(GREEN)✓ All code documents processed!$(NC)"

# Complete build: both codes + tests
codes-complete: codes-process
	@echo "$(BLUE)Running tests...$(NC)"
	@python3 -m pytest tests/test_section_links.py -v --tb=short
	@echo "$(GREEN)✓ Complete build successful!$(NC)"

# ============================================================================
# Maintenance
# ============================================================================

# Clean generated files
clean:
	@echo "$(BLUE)Cleaning generated files...$(NC)"
	@rm -f $(MAIN_WEASY) $(MAIN_XELATEX) $(MAIN_HTML) $(QUICK_WEASY) $(QUICK_XELATEX)
	@rm -f $(CODES_DIR)/*.html $(DIST_ZIP)
	@rm -f $(IRC_HTML) $(IRC_PDF) $(IBC_HTML) $(IBC_PDF)
	@echo "$(GREEN)✓ Clean complete$(NC)"
