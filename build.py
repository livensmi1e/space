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
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DIVIDER = '    <div><hr class="divider" /></div>'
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
        "--toc", "--toc-depth=3", "--highlight-style=pygments",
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
        "time": escape(metadata["time"]),
        "display_date": escape(display_date),
        "sort_date": sort_date,
    }


def render_preview(post, root):
    url = f'{root}writings/{post["slug"]}/'
    title = post["title"]
    if post["draft"]:
        title = f"[wip] {title}"
    metadata = f'<span>{post["display_date"]}</span>'
    if post["time"]:
        metadata += f' <span>|</span> <span>{post["time"]}</span>'
    return f"""    <article class="preview">
      <h3 class="preview__title"><a href="{url}">{title}</a></h3>
      <div class="preview__meta">{metadata}</div>
      <p class="preview__text">{post["description"]}</p>
      <p class="rm__link"><a href="{url}" aria-label="Read {title}">Read?</a></p>
    </article>
{DIVIDER}"""


def render_paginator(page, total, root):
    def link(label, number):
        if not 1 <= number <= total:
            return f'      <a class="paginator__nav paginator__nav--disable"><span>{label}</span></a>'
        url = root if number == 1 else f"{root}writings/pages/{number}/"
        return f'      <a href="{url}" class="paginator__nav"><span>{label}</span></a>'

    return f"""    <section class="paginator">
{link("Prev", page - 1)}
      <span>{page} / {total}</span>
{link("Next", page + 1)}
    </section>
{DIVIDER}"""


def render_tags(posts):
    groups = {}
    for post in posts:
        for tag in dict.fromkeys(post["tags"] or [""]):
            groups.setdefault(tag, []).append(post)

    sections = []
    for tag, entries in sorted(groups.items()):
        heading = f"#{escape(tag)}" if tag else "Untagged"
        items = "\n".join(
            f"""          <div class="writings__item">
            <span class="item__date">{post["display_date"]}</span>
            <span><a href="{post["slug"]}/">{post["title"]}</a></span>
          </div>"""
            for post in entries
        )
        sections.append(f"""      <section class="writings">
        <h3 class="writings__tag">{heading}</h3>
        <div class="writings__list">
{items}
        </div>
      </section>""")
    return "\n".join(sections)


def stage_listings(stage, posts):
    posts.sort(key=lambda post: post["sort_date"], reverse=True)
    total = max(1, (len(posts) + PAGE_SIZE - 1) // PAGE_SIZE)
    template = Template((TEMPLATES / "posts.html").read_text(encoding="utf-8"))

    # Keep the original page-one URL for bookmarks.
    for page in range(total + 1):
        number = max(page, 1)
        name = f"writings/pages/{number}" if page else "index"
        root = "../../../" if page else "./"
        posts_on_page = posts[(number - 1) * PAGE_SIZE:number * PAGE_SIZE]
        content = [render_preview(post, root) for post in posts_on_page]
        if total > 1:
            content.append(render_paginator(number, total, root))
        path = Path(name) / "index.html" if page else Path("index.html")
        output = stage / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            template.substitute(page=name, root=root, post_list="\n".join(content)),
            encoding="utf-8",
        )
        yield path

    path = Path("writings/index.html")
    template = Template((TEMPLATES / "writings.html").read_text(encoding="utf-8"))
    (stage / path).write_text(template.substitute(tag_list=render_tags(posts)), encoding="utf-8")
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
