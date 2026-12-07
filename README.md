# Sanddesk OS

React / Express / tRPC / Drizzle starter, adapted from the Sandbox web-db-user template.

- `pnpm dev`: development server; honors `PORT` (default 3000).
- `pnpm build` / `pnpm start`: build and serve `dist/index.js` and `dist/public/`.
- `pnpm db:migrate`: apply checked-in migrations. `pnpm db:push`: generate and apply new schema changes.
- `pnpm check` / `pnpm test`: types and application tests.
- `pnpm pages:sync`: build static app rồi thay thế nội dung `/docs` bằng `dist/public` để GitHub Pages phục vụ bản mới.
- `pnpm pages:check`: build static app và kiểm tra `/docs` đã đồng bộ với `dist/public` chưa; lệnh trả mã lỗi nếu có khác biệt.
- `pnpm pages:sync -- --no-build`: đồng bộ lại từ build có sẵn trong `dist/public` mà không build lại.

## GitHub Pages

Ứng dụng có một nguồn build duy nhất trong thư mục dự án. Script `scripts/sync-github-pages.mjs` giữ `client/`, `public/` và các file cấu hình ở thư mục gốc làm nguồn, sau đó sao chép output static sang `/docs`. Vì vậy không nên sửa thủ công các file được sinh trong `/docs`; hãy chạy:

```bash
pnpm pages:sync
git add docs package.json README.md scripts/sync-github-pages.mjs
git commit -m "Sync GitHub Pages build"
git push origin main
```

Để kiểm tra trong CI hoặc trước khi commit:

```bash
pnpm pages:check
```

GitHub Pages cần được cấu hình thủ công với **Branch: `main`** và **Folder: `/docs`**.

Start with the Webdev skill's default-template guide. Platform login, storage, payments and service contracts live in its shared references; read the relevant capability before extending its helper.

`server/_core/publicConfig.ts` exposes only named public runtime values. Private keys stay server-side. The platform serves managed `/manus-storage/` assets; the application does not register a second proxy.

Platform configuration is readable and editable through `webdev.config`. Default settings are initial values, not enforced constraints. The agent may modify the files, commands and configuration or follow the flexible guide for another stack.
