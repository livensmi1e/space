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
├── template.html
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
Markdown + template.html
          ↓ Pandoc
      one HTML file
```

Pandoc provides:

- Markdown to HTML conversion.
- HTML templates and frontmatter metadata.
- A table of contents.
- Syntax highlighting for fenced code blocks.
- Mathematics with KaTeX support.

The shared structure comes from `template.html`, and shared styling comes from
`site/assets/style.css`. See the [Pandoc User’s Guide](https://pandoc.org/MANUAL.html).

## Scope Limits

- No Astro, React, Vite, or site generator framework.
- No custom Markdown parser.
- No client-side Markdown rendering.
- Do not intentionally change styling, layout, typography, colors, or responsive behavior.
- No automatic tags, pagination, search, RSS, or image optimization initially.
- No template partials or component system initially.

## Small Implementation Tasks

- [ ] Record the current URLs and confirm Pandoc and required tools are available.
- [ ] Create the target directories without removing the Astro site.
- [ ] Create one Markdown article with frontmatter and one valid `template.html`.
- [ ] Convert it with Pandoc and verify headings, links, code, math, and the table of contents.
- [ ] Create the minimal shared stylesheet.
- [ ] Define `space.sh new <slug>` to create a Markdown draft.
- [ ] Define `space.sh build <slug>` to build one article.
- [ ] Define `space.sh build-all` to rebuild every article.
- [ ] Make all script failures explicit and non-destructive.
- [ ] Create the hand-written home page and archive.
- [ ] Port one real article and compare it with the current site.
- [ ] Port the remaining articles and copy their assets.
- [ ] Port the remaining static pages and galleries as plain HTML.
- [ ] Verify internal links, base paths, mobile layout, and deployment output.
- [ ] Remove Astro only after the vanilla site has feature parity.
- [ ] Document the writing and publishing workflow in `README.md`.

## Definition of Done

- A new article can be created and published using `space.sh` and read without JavaScript.
- The complete production site under `site/` can be served by a basic static file server.
- The documented workflow has no hidden build steps.

## Current Status

Design awaiting review. Do not begin implementation yet.
