FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Copy only the files required to build and install the package.
COPY pyproject.toml README.md ./
COPY src ./src
COPY examples ./examples

RUN python -m pip install --no-cache-dir --upgrade pip && \
    python -m pip install --no-cache-dir .

# The console script is installed into /usr/local/bin by pip.
ENTRYPOINT ["wordcounter"]
CMD ["--help"]
