# アプリをコンテナで動かすための手順（Day 4・5 で使う）
FROM python:3.14-slim
WORKDIR /srv/bihin
COPY requirements.txt requirements-db.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements-db.txt
COPY start.py ./
COPY bihin ./bihin
CMD ["python", "-u", "start.py"]
