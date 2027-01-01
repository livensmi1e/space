# Vanilla Blog Design

## Goal

Build a small static blog with Markdown as the writing format and plain HTML, CSS, and JavaScript as the published output.

## Intent

- Keep the system understandable and preserve the current visual design.
- Use one shell script as the only build interface.
- Keep the home page and archive hand-written.
- Generate complete, permanent HTML documents with no production runtime.
- Prefer boring, durable tools over abstractions and automation.

## Target Structure

```text
space/
├── posts/
│   └── example-post.md
├── site/
│   ├── index.html
│   ├── archive.html
│   ├── writings/
│   └── assets/
├── templates/
│   └── post.html
├── space.sh
├── vanilla-design.md
└── README.md
```

## Content Rules

- One Markdown file represents one article.
- The file name is the article slug.
- Frontmatter contains title, date, and description.
- Article URLs use `/writings/<slug>/`.
- Generated HTML is written to `site/writings/<slug>/index.html`.
- Images live under `site/assets/images/` and are referenced by stable paths.
- `site/` must remain directly deployable by any static web server.

## Approach: Markdown + Pandoc + `space.sh`

This is not a site generator like Astro. Pandoc is used only as a document compiler:

```text
Markdown + templates/post.html
          ↓ Pandoc
      one HTML file
```

Pandoc provides:

- Markdown to HTML conversion.
- HTML templates and frontmatter metadata.
- A table of contents.
- Syntax highlighting for fenced code blocks.
- Mathematics with local KaTeX assets (browser rendering; source visible without JS).

The shared structure comes from `templates/post.html`, and shared styling comes from
`site/assets/style.css`. See the [Pandoc User’s Guide](https://pandoc.org/MANUAL.html).

## Scope Limits

- No Astro, React, Vite, or site generator framework.
- No custom Markdown parser.
- No client-side Markdown rendering.
- Do not intentionally change styling, layout, typography, colors, or responsive behavior.
- No automatic tags, pagination, search, RSS, or image optimization initially.
- No template partials or component system initially.

## Small Implementation Tasks

- [x] Record the current URLs and confirm Pandoc and required tools are available.
- [x] Create the target directories without removing the Astro site.
- [x] Create one Markdown article with frontmatter and a valid `templates/post.html`.
- [x] Convert it with Pandoc and verify headings, links, code, math, and the table of contents.
- [x] Create the shared stylesheet from the existing CSS and responsive rules.
- [x] Define `space.sh new <slug>` to create a Markdown draft.
- [x] Define `space.sh build <slug>` to build one article.
- [x] Define `space.sh build-all` to rebuild every article.
- [x] Make script failures explicit; protect existing sources and published pages.
- [x] Create the hand-maintained home page and archive.
- [x] Port one real article and compare its structure with the current site.
- [x] Port all 15 articles and copy their assets.
- [x] Port static pages, existing pagination, and galleries as plain HTML.
- [x] Check local links and desktop/mobile previews; actual deployment remains untested.
- [x] Remove Astro after preserving all 24 existing HTML routes.
- [x] Document the writing and publishing workflow in `README.md`.

## Definition of Done

- A new article can be created and published using `space.sh` and read without JavaScript.
- The complete production site under `site/` can be served by a basic static file server.
- The documented workflow has no hidden build steps.

## Current Status

Complete locally; GitHub Pages deploys the vanilla branch to dev.livensmi1e.space. Remote verification pending.
