#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

: "${PASSWORD:?}"
: "${USERNAME:?}"

source scripts/host/connect.sh

run "printf '%s' $(printf '%q' "${PASSWORD}") | podman login ghcr.io --username=$(printf '%q' "${USERNAME}") --password-stdin"

project_run "bash scripts/compose-up.sh pull"
