FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y gcc libpq-dev

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# делаем run.sh исполняемым
RUN chmod +x storage/run.sh

ENTRYPOINT ["./storage/run.sh"]