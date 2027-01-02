"""Build the static blog. The command-line entry point is space.sh."""

import fcntl
import json
import os
import re
import subprocess
import sys
from contextlib import suppress
from datetime import date
from html import escape
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory


SITE = Path("site")
TEMPLATES = Path("templates")
PAGE_SIZE = 10
GO_POSTS = (
    "moving-from-echo-to-net-http",
    "write-finite-state-machine",
    "learn-to-write-lexer-and-parser",
)
TOPICS = {
    "net/http": "Go",
    "antlr4": "Parsers and state machines",
    "fsm": "Parsers and state machines",
    "language": "Parsers and state machines",
    "cloud": "Homelab and infrastructure",
    "homelab": "Homelab and infrastructure",
    "mqtt": "Homelab and infrastructure",
    "security": "Homelab and infrastructure",
    "discord-bot": "Tools and scripting",
    "judge0": "Tools and scripting",
    "scripting": "Tools and scripting",
    "blog": "Personal notes and talks",
    "experience": "Personal notes and talks",
    "swe": "Personal notes and talks",
    "writing": "Personal notes and talks",
}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def build_post(source, output, *, collect_metadata):
    if not SLUG.fullmatch(source.stem):
        raise ValueError(f"Invalid post slug: {source.name}")
    if not source.is_file():
        raise ValueError(f"Missing post: {source.stem}")

    output.parent.mkdir(parents=True, exist_ok=True)
    args = [
        "pandoc", str(source),
        "--from=markdown+autolink_bare_uris+pipe_tables+task_lists+strikeout"
        "+lists_without_preceding_blankline-implicit_figures",
        "--to=html5", "--standalone", f"--template={TEMPLATES / 'post.html'}",
        "--toc", "--toc-depth=3",
        "--katex=../../assets/vendor/katex/", f"--output={output}",
    ]
    if collect_metadata:
        args.append("--lua-filter=templates/metadata.lua")
    subprocess.run(args, check=True)

    # Pandoc leaves indentation on lines omitted by template conditionals.
    html = re.sub(r"^[ \t]+$", "", output.read_text(encoding="utf-8"), flags=re.M)
    output.write_text(html, encoding="utf-8")


def listing_date(value):
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return date.min, value
    return parsed, f"{parsed.day:02d} {MONTHS[parsed.month - 1]} {parsed.year}"


def read_post(source, staged_article):
    metadata = json.loads(staged_article.with_suffix(".html.json").read_text(encoding="utf-8"))
    sort_date, display_date = listing_date(metadata["date"])
    return {
        **metadata,
        "slug": source.stem,
        "title": escape(metadata["title"] or source.stem),
        "description": escape(metadata["description"]),
        "display_date": escape(display_date),
        "sort_date": sort_date,
    }


def render_list(posts, prefix, *, summaries=True):
    lines = ['      <ul class="post-list">']
    for post in posts:
        url = f'{prefix}{post["slug"]}/'
        status = " · [wip]" if post["draft"] else ""
        lines.extend([
            "        <li>",
            f'          <a href="{url}">{post["title"]}</a>',
            f'          <span class="post-date">{post["display_date"]}{status}</span>',
        ])
        if summaries and post["description"]:
            lines.append(f'          <p>{post["description"]}</p>')
        lines.append("        </li>")
    lines.append("      </ul>")
    return "\n".join(lines)


def render_home(posts):
    published = {post["slug"]: post for post in posts if not post["draft"]}
    selected = {slug: published[slug] for slug in GO_POSTS if slug in published}
    recent = [post for post in posts if post["slug"] not in selected][:5]
    sections = ["""      <div class="home-notes">
        <figure>
          <blockquote>
            <p>“Good morning, and in case I don't see ya, good afternoon, good evening, and good night.”</p>
          </blockquote>
          <figcaption>— Truman</figcaption>
        </figure>
        <figure id="music">
          <figcaption>“Take Me Home, Country Roads” by John Denver</figcaption>
          <audio controls preload="none" src="./assets/country-roads-john-denver.mp3"></audio>
        </figure>
      </div>"""]
    if selected:
        sections.extend(["      <h2>Let's Go</h2>", render_list(selected.values(), "./writings/")])
    if recent:
        sections.extend(["      <h2>Recent writing</h2>", render_list(recent, "./writings/")])
    sections.append('      <p class="archive-link"><a href="./writings/">All writings</a></p>')
    return "\n".join(sections)


def render_paginator(page, total):
    def link(label, number):
        if not 1 <= number <= total:
            return f"        <span>{label}</span>"
        return f'        <a href="../{number}/">{label}</a>'

    return f"""      <nav class="paginator" aria-label="Pages">
{link("Previous", page - 1)}
        <span>{page} / {total}</span>
{link("Next", page + 1)}
      </nav>"""


def render_topics(posts):
    groups = {}
    for post in posts:
        topics = {TOPICS.get(tag, tag) for tag in post["tags"] if tag}
        for topic in topics or {"Untagged"}:
            groups.setdefault(topic, []).append(post)

    sections = []
    for topic in sorted(groups, key=lambda label: (label.casefold(), label)):
        sections.append(f"      <h2>{escape(topic)}</h2>")
        sections.append(render_list(groups[topic], "./", summaries=False))
    return "\n".join(sections)


def stage_listings(stage, posts):
    posts.sort(key=lambda post: post["sort_date"], reverse=True)
    total = max(1, (len(posts) + PAGE_SIZE - 1) // PAGE_SIZE)
    template = Template((TEMPLATES / "posts.html").read_text(encoding="utf-8"))

    for page in range(total + 1):
        name = f"writings/pages/{page}" if page else "index"
        root = "../../../" if page else "./"
        if page:
            title = "Writings by date | livensmi1e"
            content = [
                "      <h1>Writings by date</h1>",
                '      <p><a href="../../">Browse by topic</a></p>',
                render_list(posts[(page - 1) * PAGE_SIZE:page * PAGE_SIZE], "../../"),
            ]
            if total > 1:
                content.append(render_paginator(page, total))
        else:
            title = "livensmi1e"
            content = [render_home(posts)]
        path = Path(name) / "index.html" if page else Path("index.html")
        output = stage / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            template.substitute(page=name, root=root, title=title, content="\n".join(content)),
            encoding="utf-8",
        )
        yield path

    path = Path("writings/index.html")
    content = [
        "      <h1>Writings</h1>",
        '      <p><a href="pages/1/">Browse by date</a></p>',
        render_topics(posts),
    ]
    (stage / path).write_text(
        template.substitute(
            page="writings", root="../", title="Writings | livensmi1e", content="\n".join(content),
        ),
        encoding="utf-8",
    )
    yield path


def prune_stale_pages(generated):
    writings = SITE / "writings"
    candidates = [
        (path, "post")
        for path in writings.glob("*/index.html")
        if SLUG.fullmatch(path.parent.name)
    ]
    candidates.extend(
        (path, f"writings/pages/{path.parent.name}")
        for path in (writings / "pages").glob("*/index.html")
        if re.fullmatch(r"[1-9][0-9]*", path.parent.name)
    )
    for path, page in candidates:
        if path.relative_to(SITE) in generated or path.is_symlink() or path.parent.is_symlink():
            continue
        marker = f'<body data-page="{page}">'.encode()
        if path.is_file() and marker in path.read_bytes():
            path.unlink()
            with suppress(OSError):
                path.parent.rmdir()
            print(f"Removed {path}")


def build(stage, slug):
    sources = [Path("posts") / f"{slug}.md"] if slug else sorted(Path("posts").glob("*.md"))
    generated = []
    posts = []
    for source in sources:
        path = Path("writings") / source.stem / "index.html"
        build_post(source, stage / path, collect_metadata=slug is None)
        generated.append(path)
        if slug is None:
            posts.append(read_post(source, stage / path))

    if slug is None:
        generated.extend(stage_listings(stage, posts))

    # Finish every render before replacing any published files.
    for path in generated:
        destination = SITE / path
        for parent in destination.parents:
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f"Invalid output directory: {parent}")
        if destination.is_dir():
            raise ValueError(f"Output path is a directory: {destination}")
        (stage / path).chmod(0o644)

    for path in generated:
        destination = SITE / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        (stage / path).replace(destination)
        print(f"Built {destination}")

    if slug is None:
        prune_stale_pages(set(generated))


def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else None
    SITE.mkdir(exist_ok=True)
    # Serialize single-post and full builds without leaving a lock file.
    lock = os.open(SITE, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with TemporaryDirectory(prefix=".build-", dir=SITE) as directory:
            build(Path(directory), slug)
    except FileNotFoundError as error:
        sys.exit("Install Pandoc first (see README.md)." if error.filename == "pandoc" else str(error))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
    finally:
        os.close(lock)


if __name__ == "__main__":
    main()
