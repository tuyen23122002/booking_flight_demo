FROM python:3.10.6-buster
ENV APPLICATION_SERVICE=/va-cskh
ENV PYTHONPATH "${PYTHONPATH}:$APPLICATION_SERVICE"
ARG VAXIOM_EMAIL
ENV VAXIOM_EMAIL=${VAXIOM_EMAIL}
ARG VAXIOM_PASSWORD
ENV VAXIOM_PASSWORD=${VAXIOM_PASSWORD}

WORKDIR $APPLICATION_SERVICE
RUN export PYTHONPATH="$APPLICATION_SERVICE"

ENV POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    PYSETUP_PATH="/opt/pysetup" \
    PYTHON_HOME="/"
ENV PATH="$POETRY_HOME/bin:$PATH"


# Setup dependencies
WORKDIR /app
RUN apt update && apt install --no-install-recommends -y curl libmagic1
RUN curl -sSL https://install.python-poetry.org/ | python -
COPY pyproject.toml .

# Clone mindmesh
RUN pip --no-cache-dir  install http://minio.dev.ftech.ai/lib-packages/vaxiom_client-0.1.0rc8-py3-none-any.whl
RUN vaxiom login --email $VAXIOM_EMAIL --password $VAXIOM_PASSWORD
RUN vaxiom resource download --repo-id 60 --version 0.5.0rc4 --path ./package

# Install dependencies
RUN poetry install --no-root

COPY ./multi_agents ./multi_agents
COPY ./app ./app
COPY ./data ./data
COPY ./config ./config
CMD comet run --app app.main:app --port 8005