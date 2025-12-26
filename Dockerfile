FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

COPY requirements.txt .


RUN pip install --no-cache-dir -r requirements.txt


COPY . .


RUN mkdir -p reports

CMD ["pytest", "-v", "--html=reports/report.html", "--self-contained-html"]

# Alternative entry points:
# Run specific tests: docker run <image> pytest -m basic_search
# Run with different browser: docker run <image> pytest --browser firefox
# Run headed (requires display): docker run <image> pytest --headed
