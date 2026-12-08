#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

source scripts/host/connect.sh

run_file scripts/host/dependencies.sh

run_file scripts/host/forward-ports.sh

run_file scripts/host/allow-ports.sh

run "loginctl enable-linger"

run "systemctl --user enable --now podman-restart.service"

bash scripts/host/sync-files.sh

bash scripts/host/env.sh
