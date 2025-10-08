FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

COPY requirements.txt .

RUN pip install -r requirements.txt --no-cache-dir

COPY . .

VOLUME [ "/azairtechv" ]

ENTRYPOINT [ "gunicorn" ]

CMD ["--workers=8", "src.main:app", "--bind=0.0.0.0:80"]