#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

usage() { echo 'Usage: ./space.sh new <slug> | build <slug> | build-all | serve [port]'; }

check_slug() {
    [[ $1 =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || {
        echo 'Use lowercase letters, numbers, and single hyphens for slugs.' >&2; exit 1;
    }
}

case ${1:-help} in
    new)
        [[ $# == 2 ]] || { usage >&2; exit 1; }
        check_slug "$2"
        mkdir -p posts
        # Refuse to overwrite existing source files.
        (set -o noclobber; printf '%s\n' \
            '---' "title: $2" "date: \"$(date +%F)\"" 'description: ""' \
            '---' '' '## Introduction' '' 'Write here.' > "posts/$2.md")
        echo "Created posts/$2.md"
        ;;
    build)
        [[ $# == 2 ]] || { usage >&2; exit 1; }
        check_slug "$2"
        exec python3 build.py "$2"
        ;;
    build-all)
        [[ $# == 1 ]] || { usage >&2; exit 1; }
        exec python3 build.py
        ;;
    serve)
        [[ $# -le 2 ]] || { usage >&2; exit 1; }
        port=${2:-8000}
        [[ $port =~ ^[0-9]+$ ]] && ((port > 0 && port < 65536)) || {
            echo 'Port must be between 1 and 65535.' >&2; exit 1;
        }
        python3 -m http.server "$port" --bind 127.0.0.1 --directory site
        ;;
    help|-h|--help) usage ;;
    *) usage >&2; exit 1 ;;
esac
