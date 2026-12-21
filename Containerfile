FROM python:3.15-slim
WORKDIR /poorrabbits

COPY --from=docker.io/oven/bun:slim /usr/local/bin/bun /usr/local/bin/bun
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY .gitignore LICENSE README.md alembic.ini pyproject.toml rxconfig.py uv.lock ./
COPY assets assets
COPY migrations migrations
COPY src/poorrabbits src/poorrabbits

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENV PATH=.venv/bin:${PATH} UV_COMPILE_BYTECODE=1 UV_LOCKED=1 UV_NO_EDITABLE=1 UV_NO_GROUP=dev UV_NO_SYNC=1

RUN uv sync

RUN useradd --create-home --uid=1000 appuser \
    && chown appuser:appuser .
USER 1000

ENTRYPOINT ["reflex"]
CMD ["run", "--env=prod"]
