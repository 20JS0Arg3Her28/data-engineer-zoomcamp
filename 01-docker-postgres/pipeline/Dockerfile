# Start with slim python 3.13 image for smaller size
FROM python:3.13.11-slim
# Copy uv binary from official uv image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

# Set working directory inside container
WORKDIR /code
# Add virtual environment to PATH
ENV PATH="/code/.venv/bin:$PATH"

# Copy dependency files first (better caching)
COPY pyproject.toml .python-version uv.lock ./
# Install all dependencies from lock file (ensure reproducible builds)
RUN uv sync --locked

# Copy ingestion script
COPY pipeline/ingest_data.py .

# Set entry point to run the ingestion script
ENTRYPOINT ["uv", "run", "python", "ingest_data.py"]
