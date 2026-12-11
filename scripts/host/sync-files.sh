#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

source scripts/host/connect.sh

paths=(
  caddy
  scripts/compose-up.sh
  compose.yml
  compose-modes/pull.yml
)

project_sync "${paths[@]}"
