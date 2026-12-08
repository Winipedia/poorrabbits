#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

message="${1}"

export REFLEX_DB_URL="sqlite:///migrations.db"

uv run reflex db migrate
uv run reflex db makemigrations --message "${message}"
uv run reflex db migrate
