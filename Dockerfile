FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN useradd -u 10001 appuser && mkdir /data && chown appuser /data
USER 10001
ENV DB_PATH=/data/tickets.db
EXPOSE 8000
CMD ["gunicorn","-b","0.0.0.0:8000","-w","1","--threads","4","app:app"]
