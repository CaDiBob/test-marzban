ARG PYTHON_VERSION=3.12

FROM python:$PYTHON_VERSION-slim AS build

ENV PYTHONUNBUFFERED=1

WORKDIR /code

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential curl unzip gcc python3-dev libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY ./requirements.txt /code/
RUN python3 -m pip install --upgrade pip setuptools \
    && pip install --no-cache-dir --upgrade -r /code/requirements.txt

FROM python:$PYTHON_VERSION-slim

ENV PYTHON_LIB_PATH=/usr/local/lib/python${PYTHON_VERSION%.*}/site-packages
WORKDIR /code

RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm \
    && rm -rf /var/lib/apt/lists/*


RUN rm -rf $PYTHON_LIB_PATH/*

COPY --from=build $PYTHON_LIB_PATH $PYTHON_LIB_PATH
COPY --from=build /usr/local/bin /usr/local/bin

# Xray
COPY ./xray /usr/local/bin/xray
RUN chmod +x /usr/local/bin/xray

# .dat 
COPY ./geoip.dat /usr/local/share/xray/geoip.dat
COPY ./geosite.dat /usr/local/share/xray/geosite.dat

# Front
COPY app/dashboard/package*.json app/dashboard/
WORKDIR /code/app/dashboard

RUN npm install --legacy-peer-deps

WORKDIR /code
COPY . /code


RUN ln -s /code/marzban-cli.py /usr/bin/marzban-cli \
    && chmod +x /usr/bin/marzban-cli

CMD ["bash", "-c", "alembic upgrade head; uvicorn main:app --host 0.0.0.0 --port 8000"]
