#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

usage() { echo 'Usage: ./space.sh new <slug> | build <slug> | build-all | serve [port]'; }

check_slug() {
    [[ $1 =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || {
        echo 'Use lowercase letters, numbers, and single hyphens for slugs.' >&2; exit 1;
    }
}

build_post() {
    local slug=$1 output temp
    check_slug "$slug"
    [[ -f posts/$slug.md ]] || { echo "Missing post: $slug" >&2; exit 1; }
    command -v pandoc >/dev/null || { echo 'Install Pandoc first (see README.md).' >&2; exit 1; }
    output="site/writings/$slug"
    mkdir -p -- "$output"
    temp=$(mktemp "$output/.index.XXXXXX")
    # Publish only after compilation succeeds.
    if pandoc "posts/$slug.md" \
        --from=markdown+autolink_bare_uris+pipe_tables+task_lists+strikeout+lists_without_preceding_blankline-implicit_figures \
        --to=html5 --standalone --template=template.html \
        --toc --toc-depth=3 --highlight-style=pygments \
        --katex=../../assets/vendor/katex/ --output="$temp"; then
        # Pandoc leaves indentation on lines omitted by template conditionals.
        sed -i '/^[[:blank:]]*$/s/[[:blank:]]//g' "$temp"
        chmod 644 "$temp"
        mv -- "$temp" "$output/index.html"
        echo "Built $output/index.html"
    else
        rm -f -- "$temp"
        return 1
    fi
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
        build_post "$2"
        ;;
    build-all)
        [[ $# == 1 ]] || { usage >&2; exit 1; }
        for post in posts/*.md; do
            [[ -f $post ]] || continue
            slug=${post#posts/}
            build_post "${slug%.md}"
        done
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
