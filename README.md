Blog website I and ChatGPT write in free time :)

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