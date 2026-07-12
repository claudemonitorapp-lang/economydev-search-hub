#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 1 ]; then
  echo "사용법: ./configure.sh GITHUB_USERNAME"
  exit 1
fi
python3 build.py --base-url "https://$1.github.io/economydev-search-hub/"
echo "완료: https://$1.github.io/economydev-search-hub/ 기준으로 docs/를 생성했습니다."
