FROM python:3.12-slim
WORKDIR /srv
COPY api/requirements.txt /srv/api/requirements.txt
RUN pip install --no-cache-dir -r /srv/api/requirements.txt
COPY worker /srv/worker
COPY api /srv/api
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin kogaion
USER 10001
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD ["python", "-c", "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=4).status == 200 else 1)"]
CMD ["uvicorn", "api.app:app", "--factory", "--host", "0.0.0.0", "--port", "8080"]
