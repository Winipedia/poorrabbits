#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

sudo apt-get update
sudo apt-get upgrade --yes
sudo apt-get autoremove --purge --yes
sudo \
  apt-get \
  install \
  --yes \
  curl \
  iptables \
  nftables \
  pipx \
  podman \
  rsync \
  systemd

sudo pipx upgrade-all --global
sudo \
  pipx \
  install \
  --global \
  podman-compose
