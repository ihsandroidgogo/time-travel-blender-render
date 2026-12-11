# Render Blender 3D "Time Travel Paradox" di GitHub Actions

Repo ini berisi semua yang dibutuhkan untuk merender sisa video Blender 3D
"Time Travel Paradox" (Siberuang Clips) di GitHub Actions — karena render di
VM terus mati kena restart server.

**Status saat README ini ditulis (11 Des 2026, 10:35 WIB):** 180/1.992 frame
sudah selesai di VM (`a_v3` 90/90, `b_v3` 90/90). **Sisa: 1.812 frame, 12
scene** (c1–i). Workflow di sini hanya merender 12 scene itu.

---

## ⚠️ PENTING: repo ini PUBLIC

Repo GitHub-nya dibuat **PUBLIC** (keputusan Ihsan, 11 Des 2026). Artinya:

- **Siapa pun di internet bisa melihat semua file yang di-push** — script
  scene, `tt_common.py`, `tt_full.py`, tekstur, dan workflow.
- **JANGAN PERNAH push file berisi kredensial, token, password, API key,
  atau data pribadi** ke repo ini. Repo ini memang tidak berisi apa pun
  seperti itu — daftar file yang di-push ada di bawah; periksa lagi sebelum
  `git push`.
- Keuntungan repo public: **GitHub Actions GRATIS tanpa batas menit**
  (tidak ada jatah 2.000 menit/bulan seperti repo privat). Jadi tidak ada
  kekhawatiran menit habis — termasuk bila nanti render K6 3D (2.399 frame)
  juga dipindah ke GitHub Actions.

---

## Isi repo ini

| File / folder | Isi |
|---|---|
| `.github/workflows/render-timetravel.yml` | Workflow utama (matrix 12 scene) |
| `scene_c1.py` … `scene_i.py` (12 file) | Script pembangun + render tiap scene |
| `tt_common.py`, `tt_full.py` | Helper bersama (material, karakter, render per potongan 15 frame + resume) |
| `textures/` (27 PNG, 1,4 MB) | Tekstur karakter & properti |
| `download-artifacts.sh` | Skrip bantu unduh hasil render ke VM (dijalankan di VM, bukan di GitHub) |
| `.gitignore` | Pengaman: frame, `.blend`, log tidak ikut ter-push |

**Yang TIDAK ada di repo ini (sengaja):** `frames_*` (frame hasil render —
hemat upload, frame yang sudah jadi di VM tetap dipakai), file `.blend`
(itu output dari script scene, bukan input), log render, folder `full/`,
proyek Remotion, dan file referensi. Semua itu tetap di VM untuk tahap
perakitan.

**Snapshot:** file-file di atas adalah salinan dari proyek VM per 11 Des
2026. Bila script scene berubah di VM setelah tanggal itu, salin ulang file
yang berubah ke sini sebelum push.

---

## Langkah 1 — Buat repo PUBLIC di GitHub

1. Buka github.com → **New repository**.
2. Nama repo bebas, misal `timetravel-blender-render`.
3. Pilih **Public**.
4. **Jangan** centang "Add a README file" (repo ini sudah punya README).
5. Create repository, lalu salin URL repo-nya (misal
   `https://github.com/<username>/timetravel-blender-render.git`).

## Langkah 2 — Push folder ini ke repo

Jalankan di VM (atau di komputer mana pun yang punya folder ini):

```bash
cd ~/workspace/siberuang-clips/blender-timetravel/github-actions
git init
git add .
git status        # PERIKSA: hanya file dari tabel di atas yang terdaftar
git commit -m "Render Time Travel Blender 3D - 12 scene tersisa"
git branch -M main
git remote add origin https://github.com/<username>/<nama-repo>.git
git push -u origin main
```

> Periksa `git status` sebelum commit: bila ada file aneh (misal `.env`,
> token, atau `frames_*.png`) ikut terdaftar, jangan commit — hapus dulu
> dari staging (`git rm --cached <file>`).

## Langkah 3 — Jalankan workflow

1. Di GitHub, buka tab **Actions** → workflow **"Render Time Travel Blender 3D"**.
2. Klik **Run workflow** (tombol di kanan atas).
3. Pilih **scene**: `all` (12 scene sekaligus) atau satu scene saja (untuk
   mengulang scene yang gagal).
4. Klik **Run workflow**. 12 job jalan paralel; pantau progres di halaman
   run tersebut.
5. **Bila satu scene gagal:** tidak perlu mengulang semuanya — di halaman
   run, klik **"Re-run failed jobs"**. Script scene bersifat idempotent
   (frame PNG yang sudah valid dilewati), jadi pengulangan hanya merender
   frame yang belum jadi.

## Langkah 4 — Unduh hasil render ke VM

Setelah semua job selesai, tiap scene menghasilkan satu artifact bernama
`frames-<scene>` (misal `frames-c1`) berisi file `f_0001.png` … +
`still.png` (still QA tengah scene).

**Cara otomatis (di VM):**

```bash
cd ~/workspace/siberuang-clips/blender-timetravel
./github-actions/download-artifacts.sh <username>/<nama-repo> [RUN_ID]
```

- `RUN_ID` boleh dikosongkan — skrip memakai run sukses terakhir.
- Skrip memeriksa `gh` sudah login atau belum; bila belum, skrip berhenti
  dengan pesan jelas (login dulu: `gh auth login`).
- Skrip idempotent: scene yang framenya sudah lengkap di VM dilewati;
  jalankan ulang dengan aman bila unduhan terputus.

**Cara manual:** di halaman run workflow → bagian **Artifacts** → unduh
`frames-<scene>` satu per satu, ekstrak isinya ke folder `frames_<scene>`
di proyek VM (misal isi `frames-c1` → `frames_c1/`).

## Langkah 5 — Lanjutkan perakitan di VM (setelah semua frame lengkap)

Urutan lengkap ada di `full/HANDOFF.md` di proyek VM. Ringkasnya:

```bash
cd ~/workspace/siberuang-clips/blender-timetravel
python3 full/update_progress.py cek        # harus 1992/1992
python3 assemble_frames_all.py remotion/public/frames_all
./render_remotion_full.sh                  # Remotion: PNG + VO + caption
./qa_blender.sh                            # QA: blackdetect, freezedetect, loudnorm
python3 make_thumbs_blender.py             # thumbnail A/B/C
```

Deliverable final: `Bagaimana Jika Kamu Bisa Kembali ke Masa Lalu Blender 3D.mp4`
+ 3 thumbnail + `.srt` + post text di `~/workspace/your_files/siberuang-clips/`.
Video RicksClips-Engine lama **jangan ditimpa**.

---

## Estimasi waktu & menit (repo PUBLIC = gratis, tanpa batas)

Dasar hitung: kecepatan terukur di VM **22,7–26,3 detik/frame** (CPU 1,5
core berbagi). Runner GitHub punya 4 vCPU, jadi per-frame di runner bisa
lebih cepat — tapi itu **tidak dijanjikan**; tabel di bawah memakai angka
VM (skenario pesimis) + setup ±8 menit per job (pasang dependensi +
unduh Blender ±339 MB + salin repo).

| Scene | Frame | Estimasi per job (pesimis) |
|---|---|---|
| c1 | 126 | ~63 mnt |
| c2 | 96 | ~50 mnt |
| d1 | 123 | ~62 mnt |
| d2 | 180 | ~87 mnt |
| e1 | 174 | ~84 mnt |
| e2 | 201 | ~96 mnt |
| f1 | 144 | ~71 mnt |
| f2 | 249 | ~117 mnt |
| g | 231 | ~109 mnt |
| g2 | 27 | ~20 mnt |
| h | 126 | ~63 mnt |
| i | 135 | ~67 mnt |
| **Total komputasi** | **1.812** | **±11–13 jam** (bila 26 dtk/frame) |

- **Wall-clock (waktu tunggu nyata): ±1–2 jam** bila 12 job jalan paralel
  (job terlama f2 ≈ 2 jam; batas job paralel repo public: 20).
- **Menit GitHub Actions: GRATIS, tanpa batas** untuk repo public — tidak
  ada jatah 2.000 menit/bulan. Total ±11–13 jam komputasi di atas tidak
  dikenakan biaya apa pun.
- **Ukuran artifact:** ±2 MB/frame → total ±3,7 GB; artifact terbesar
  (f2) ±500 MB.

## Batasan yang tetap berlaku (jujur)

- **Maksimal 6 jam per job** — job terberat (f2) diperkirakan ±2 jam, jadi
  masih aman. Bila suatu job melebihi 6 jam (misal runner lambat), job
  itu gagal tapi frame yang sudah jadi tetap tersimpan di runner? **Tidak
  — artifact hanya di-upload bila job selesai.** Solusinya: ulangi job
  itu; tapi karena frame di runner hilang, render mengulang dari nol
  untuk scene tersebut. (Risiko ini kecil karena estimasi jauh di bawah
  6 jam.)
- **Artifact maksimal 10 GB per artifact** — terbesar di sini ±500 MB,
  aman.
- **Artifact kedaluwarsa 90 hari** (`retention-days: 90`) — unduh hasilnya
  segera setelah workflow selesai; jangan menunda berbulan-bulan.
- **Runner hanya CPU (tanpa GPU)** — render EEVEE jalan di Mesa llvmpipe
  (software GL). Kecepatan per frame tidak dijamin sama dengan VM;
  pantau job pertama (g2, paling kecil) sebagai patokan.
- **Repo public = semua orang bisa melihat isinya** (lihat peringatan di
  atas). Bila nanti ada alasan untuk menutup repo, ubah ke privat —
  konsekuensinya menit Actions jadi berbatas (2.000 menit/bulan gratis)
  dan total ±11–13 jam komputasi ini akan memakan sebagian besar jatah
  sebulan.
- **Render VM tetap jalan paralel** (124–180/1.992 frame saat persiapan
  ini dibuat). Frame dari VM dan dari GitHub Actions tidak boleh
  dicampur sembarangan: bila satu scene sudah selesai di VM, lewati
  scene itu saat unduh artifact (skrip `download-artifacts.sh` sudah
  menangani ini — scene yang framenya lengkap dilewati).

## Troubleshooting

| Masalah | Solusi |
|---|---|
| Job gagal di langkah "Unduh Blender" | GitHub akan retry otomatis 3x di `curl`; bila tetap gagal, klik "Re-run failed jobs". URL resmi + mirror NLUUG sudah disiapkan. |
| Job gagal di langkah render (Blender error) | Cek log job; bila error soal library OpenGL, kemungkinan dependensi `apt` berubah — laporkan lognya. Ulangi job (frame valid tidak dirender ulang). |
| Frame hasil kurang dari target | Job otomatis gagal di langkah verifikasi. Ulangi job tersebut saja. |
| Artifact tidak muncul | Pastikan job berstatus sukses (hijau). Artifact hanya muncul setelah job selesai. |
| `gh` belum login saat unduh | Jalankan `gh auth login` di VM, lalu ulangi `download-artifacts.sh`. |
| Scene di VM berubah setelah push | Salin ulang file scene yang berubah ke folder ini, commit + push lagi, lalu jalankan workflow. |
