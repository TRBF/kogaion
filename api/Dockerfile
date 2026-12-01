FROM python:3.12-slim
WORKDIR /srv
COPY api/requirements.txt /srv/api/requirements.txt
RUN pip install --no-cache-dir -r /srv/api/requirements.txt
COPY api /srv/api
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["uvicorn", "api.app:app", "--factory", "--host", "0.0.0.0", "--port", "8080"]
