#!/usr/bin/env bash
set -euo pipefail

RELEASE=webapp
NAMESPACE=${NAMESPACE:-webapp}
CHART=./helm/e4phiphw

if ! command -v helm >/dev/null 2>&1; then
  echo 'Hiba: a helm nincs telepítve.' >&2
  exit 1
fi

if helm status "$RELEASE" -n "$NAMESPACE" >/dev/null 2>&1; then
  echo 'A release már létezik, frissítés...'
else
  echo 'A release még nem létezik, telepítés...'
fi

helm upgrade --install "$RELEASE" "$CHART" --namespace "$NAMESPACE" --create-namespace
helm status "$RELEASE" -n "$NAMESPACE"
