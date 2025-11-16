# Multi-stage Dockerfile for Cochise County Building Code PDF Generation
# Stage 1: Full build environment with XeLaTeX (large but complete)
FROM ubuntu:22.04 AS builder-full

# Prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=America/Phoenix

# Install all dependencies
RUN apt-get update && apt-get install -y \
    # Required tools
    pandoc \
    python3 \
    python3-pip \
    # XeLaTeX and required packages
    texlive-xetex \
    texlive-latex-extra \
    texlive-fonts-recommended \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip3 install --no-cache-dir \
    weasyprint \
    pypdf \
    playwright

# Install Playwright browsers (if needed for full build)
# RUN python3 -m playwright install chromium

# Set working directory
WORKDIR /workspace

# Copy source files with new structure
COPY src/ ./src/
COPY data/ ./data/
COPY scripts/ ./scripts/
COPY Makefile ./

# Default command: build using make
CMD ["make", "everything"]

# Stage 2: Lightweight WeasyPrint-only image (recommended)
FROM ubuntu:22.04 AS builder-weasyprint

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=America/Phoenix

# Install minimal dependencies for WeasyPrint
RUN apt-get update && apt-get install -y \
    pandoc \
    python3 \
    python3-pip \
    # WeasyPrint system dependencies
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install WeasyPrint and pypdf for PDF merging
RUN pip3 install --no-cache-dir weasyprint pypdf

WORKDIR /workspace

# Copy source files with new structure
COPY src/ ./src/
COPY data/ ./data/
COPY scripts/ ./scripts/
COPY Makefile ./

# Default command: build with WeasyPrint
CMD ["make", "weasyprint"]

# Default to lightweight image
FROM builder-weasyprint AS default
