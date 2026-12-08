#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

: "${SSH_HOST:?}"
: "${SSH_PRIVATE_KEY:?}"
: "${SSH_USER:?}"

ssh_target="${SSH_USER}@${SSH_HOST}"
known_hosts="$(mktemp)"
ssh-keyscan "${SSH_HOST}" >"${known_hosts}"

run() {
  ssh -T -i "${SSH_PRIVATE_KEY}" -o StrictHostKeyChecking=yes -o UserKnownHostsFile="${known_hosts}" "${ssh_target}" bash <<<"$1"
}

run_file() {
  run "$(<"$1")"
}

project_run() {
  run "cd poorrabbits && $1"
}

sync() {
  rsync --archive --relative --delete --rsh="ssh -i ${SSH_PRIVATE_KEY} -o StrictHostKeyChecking=yes -o UserKnownHostsFile=${known_hosts}" -- "${@:2}" "${ssh_target}:$1"
}

project_sync() {
  sync "poorrabbits/" "$@"
}
