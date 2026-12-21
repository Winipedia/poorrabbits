#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

: "${BIND_IP:?}"
: "${DATABASE_PASSWORD:?}"
: "${SITE_ADDRESS:?}"

source scripts/host/connect.sh

umask 077
env_dir="$(mktemp --directory)"
trap 'rm --recursive "${env_dir}"' EXIT
cat >"${env_dir}/.env" <<EOF
BIND_IP=${BIND_IP}
DATABASE_PASSWORD=${DATABASE_PASSWORD}
SITE_ADDRESS=${SITE_ADDRESS}
EOF

(
  cd "${env_dir}"
  project_sync .env
)
