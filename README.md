# space

A static personal blog: Markdown, Pandoc, one shell script, plain HTML/CSS/JS.
The complete published website lives in `site/` and is committed to Git.

## Requirements

- Bash, Python 3, and Pandoc 3.7 or newer for building the blog.
- Python 3 also runs the optional local preview server.
- Install Pandoc using your package manager or https://pandoc.org/installing.html.
- No npm packages, framework, or production runtime is required.

## Write

```sh
./space.sh new my-new-post
# Edit posts/my-new-post.md in your preferred editor.
./space.sh build-all
./space.sh serve
```

Open http://127.0.0.1:8000. The homepage shows three Go posts under “Let's Go”
alongside recent writing. Edit `GO_POSTS` in `build.py` to change the selection.
The homepage quote and player are in `render_home` in the same file.
The Writings index groups tags with `TOPICS` in the same file and links to
the chronological archive, which shows ten posts per page.

Delete or rename a Markdown file and run `./space.sh build-all` again to remove
its old generated page and links. The full build also removes obsolete pagination
pages. Use `./space.sh build <slug>` to rebuild just one article while editing.

Each Markdown file has YAML frontmatter with `title`, `date` (YYYY-MM-DD), and
`description`. Use `tags` for the Writings index.
The full build publishes every Markdown file in `posts/`, including posts marked
`isDraft: true`. Those posts have a `[wip]` label in the lists.
Use headings, fenced code blocks, tables, `$inline math$`, and `$$display math$$`.
The template creates the table of contents automatically.
Article filenames become `/writings/<filename>/` URLs.
Lists can follow a paragraph without a blank line. Give code fences a supported
language such as `html`, `js`, or `go`; unsupported languages remain plain code.
Code blocks use the shared stylesheet and scroll horizontally when needed.

## Maintain

- `posts/`: article source; edit these rather than generated article HTML.
- `templates/post.html`: article layout. Run `./space.sh build-all` after changing it.
- `templates/posts.html`: homepage and Writings layouts. Run `./space.sh build-all` after changing it.
- Other static pages, such as `site/ideas/index.html`: edit directly.
- `site/assets/style.css`: styles shared across the site.
- `site/assets/script.js`: lì xì wishes, snowfall, petals, and fireworks.
- `site/assets/gallery.js`: PhotoSwipe initialization, loaded only by galleries.
- `site/assets/vendor/`: local KaTeX and PhotoSwipe distributions and licenses.
- `site/assets/images/`: article images and original gallery photographs.

Article images use `../../assets/images/writings/<name>` paths. Relative links
support both domain-root deployment and a subdirectory such as `/space/`.
Pandoc highlights code during compilation. KaTeX formats equations in the browser;
article text, code, and the table of contents work without JavaScript.
Equation source remains visible when JavaScript is disabled.

Original gallery photos are served directly; no image optimization pipeline runs.
Giscus is loaded directly on article pages, without React.

## Publish

Commit the Markdown, generated HTML, and assets. Upload `site/` to any static host.
GitHub Actions publishes committed HTML without a build. Docker serves the same
directory using the existing nginx TLS configuration.
Run `./space.sh build-all` before committing post changes.

### Custom domain

The intended URL is `https://dev.livensmi1e.space/`.

1. In GitHub account Settings > Pages, optionally verify `livensmi1e.space`
   using the TXT record GitHub provides; keep that record in Cloudflare.
2. In repository Settings > Pages, select GitHub Actions as the publishing source
   and save `dev.livensmi1e.space` as the custom domain before pointing DNS at it.
3. In the Cloudflare zone `livensmi1e.space`, add a DNS-only CNAME named `dev`
   targeting `livensmi1e.github.io`, with TTL Auto. Do not include `/space/`.
4. After DNS validation and certificate issuance, enable Enforce HTTPS in GitHub.
5. Deploy the vanilla workflow and verify the home page, an article, and the gallery.

The workflow deploys automatically on pushes to `vanilla`. Manual runs must also
select `vanilla`; other branches are skipped by this workflow. No merge into
`main` is needed. In repository Settings > Environments > github-pages, allow
`vanilla` under Deployment branches and tags. To prevent the old Astro workflow
on `main` from replacing this site, allow only `vanilla` in that environment.
`site/CNAME` records the intended hostname for portability; GitHub Actions
publishing requires the custom domain to be configured in Pages Settings.

`vanilla-design.md` is the shared project plan and implementation checklist.

```
1. Đọc file .md
        ↓
2. gray-matter tách frontmatter và body
        ↓
3. remark-parse biến body thành Markdown AST
        ↓
4. remark-gfm xử lý table/task list/strikethrough
        ↓
5. remark-math nhận diện công thức
        ↓
6. remark-toc sinh mục lục từ headings
        ↓
7. remark-rehype chuyển Markdown AST thành HTML AST
        ↓
8. rehype-slug thêm id cho headings
        ↓
9. rehype-katex biến math nodes thành HTML KaTeX
        ↓
10. highlighter tô màu code trong HTML AST
        ↓
11. rehype-stringify biến HTML AST thành HTML string
        ↓
12. Ghép HTML string vào post template
        ↓
13. Ghi thành dist/.../index.html
```
