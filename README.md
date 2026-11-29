# InIt CTF 2026 — writeups

Website tĩnh ghi lại 26 challenge của **InIt CTF 2026** (OSINT · Crypto · Forensics · Misc · Web), kèm toàn bộ file đề tải được.

## Cấu trúc

```
index.html                 # mục lục + tìm kiếm/lọc
categories/<mảng>.html     # 5 trang mảng
challenges/<slug>.html     # 26 trang write-up
files.html                 # kho handout
assets/css, assets/js      # design system + tương tác
assets/fonts, assets/css/fonts.css  # font tự host (Latin + Vietnamese)
assets/files               # handout gốc (96 MB)
tools/build_site.py        # generator: sửa nội dung rồi build lại
```

## Chạy thử local

Mở `index.html` trực tiếp bằng trình duyệt là đủ. Nếu muốn mô phỏng GitHub Pages:

```bash
python -m http.server 8000
# http://localhost:8000
```

## Đưa lên GitHub Pages

Repo đã sẵn sàng, chỉ cần tạo remote và push:

```powershell
git init
git add .
git commit -m "InIt CTF 2026 writeups"
git branch -M main
git remote add origin https://github.com/<username>/init-ctf-2026-writeups.git
git push -u origin main
```

Sau đó vào **Settings → Pages → Build and deployment → Source: GitHub Actions**.
Workflow `.github/workflows/pages.yml` sẽ tự deploy mỗi lần push lên `main`.
Site có dạng `https://<username>.github.io/init-ctf-2026-writeups/`.

> Mọi đường dẫn trong site là tương đối, nên chạy được cả ở gốc domain lẫn trong subpath của project page.

## Sửa nội dung

Sửa `CHALLENGES` trong `tools/build_site.py`, rồi:

```bash
python tools/build_site.py
```

Generator ghi lại toàn bộ HTML, tự tính dung lượng và SHA-256 cho file trong `assets/files`.

## Ghi chú

- Flag giữ nguyên như hệ thống chấm đã nhận.
- Riêng *The Ink That Bled* dùng lời giải đã kiểm chứng trực tiếp (`InIt{u_5h0uLd_h3ar_Taba_ch4k3}`).
- Server web của giải đã tắt; phần Web hướng dẫn chạy lại bằng handout local.
- `careless.zip` của challenge *The Careless Twins* không có trong bộ file gốc.
