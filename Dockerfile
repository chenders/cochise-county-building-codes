# Dockerfile for Cochise County Building Code PDF Generation
# Uses WeasyPrint for PDF generation (lightweight and fast)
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
    libharfbuzz-subset0 \
    && rm -rf /var/lib/apt/lists/*

# Install WeasyPrint and pypdf for PDF merging
RUN pip3 install --no-cache-dir weasyprint pypdf beautifulsoup4 markdown requests

WORKDIR /workspace

# Copy source files
COPY src/ ./src/
COPY data/ ./data/
COPY scripts/ ./scripts/
COPY Makefile ./

# Create output directory
RUN mkdir -p output

# Default command: build with WeasyPrint
CMD ["make", "weasyprint"]

# Default target
FROM builder-weasyprint AS default
