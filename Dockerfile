FROM python:3.10-slim

WORKDIR /app

COPY ./backend/config /app/config/
COPY ./backend/credit_app /app/credit_app/
COPY ./backend/manage.py /app/
COPY ./backend/requirements.txt /app/

RUN pip install --no-cache-dir -r requirements.txt

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
