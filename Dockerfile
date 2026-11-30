FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install -r requirements.txt 'gunicorn>=23,<26'
COPY . .
RUN mkdir -p /opt/weblab-seed /app/data /app/staticfiles /app/media && cp -a /app/media/videos /opt/weblab-seed/ && chmod +x /app/deploy/start.sh
EXPOSE 8000
CMD ["/app/deploy/start.sh"]
