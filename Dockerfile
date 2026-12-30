FROM python:3.12-alpine
WORKDIR /app
COPY rss_monitor.py app.py ./
ENV RSS_STATE=/tmp/state.json RSS_LOG=/tmp/monitor.log
CMD ["python3", "app.py"]
