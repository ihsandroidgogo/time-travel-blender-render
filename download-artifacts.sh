#!/bin/bash
# Unduh artifact frame hasil workflow GitHub Actions ke folder frames_* lokal.
#
# CARA PAKAI (dijalankan di VM, dari folder proyek blender-timetravel):
#   ./github-actions/download-artifacts.sh <username>/<nama-repo> [RUN_ID]
#
#   - RUN_ID boleh dikosongkan: skrip memakai run workflow sukses terakhir.
#   - Prasyarat: `gh` sudah login (gh auth login). Bila belum, skrip berhenti
#     dengan pesan jelas sebelum mencoba apa pun.
#   - Idempotent: scene yang framenya sudah lengkap di VM dilewati; aman
#     dijalankan ulang bila unduhan terputus di tengah jalan.
#   - Frame dari GitHub TIDAK menimpa frame VM yang sudah ada dan valid:
#     unduhan hanya mengisi frame yang belum ada (f_*.png yang hilang).
set -u

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR" || exit 1

REPO="${1:-${GH_REPO:-}}"
RUN_ID="${2:-}"

if [ -z "$REPO" ]; then
  echo "ERROR: repo GitHub belum disebutkan."
  echo "Pakai: $0 <username>/<nama-repo> [RUN_ID]"
  echo "   atau set env GH_REPO=<username>/<nama-repo>"
  exit 1
fi

# Guard 1: gh harus sudah login — gagal dengan pesan jelas bila belum.
if ! gh auth status >/dev/null 2>&1; then
  echo "ERROR: gh (GitHub CLI) belum login ke GitHub mana pun."
  echo "Jalankan dulu: gh auth login"
  echo "Lalu ulangi: $0 $REPO ${RUN_ID:-}"
  exit 1
fi

# Tentukan run workflow yang dipakai (default: run sukses terakhir).
if [ -z "$RUN_ID" ]; then
  RUN_ID=$(gh run list --repo "$REPO" --workflow render-timetravel.yml \
    --status success --limit 1 --json databaseId --jq '.[0].databaseId' 2>/dev/null)
  if [ -z "$RUN_ID" ] || [ "$RUN_ID" = "null" ]; then
    echo "ERROR: tidak ada run workflow 'render-timetravel.yml' yang sukses di $REPO."
    echo "Jalankan dulu workflow-nya di tab Actions GitHub, lalu ulangi skrip ini."
    exit 1
  fi
fi
echo "Repo: $REPO | Run ID: $RUN_ID"
echo

# Jumlah frame yang diharapkan per scene (dari full/progress.json, 11 Des 2026).
declare -A EXPECTED=(
  [c1]=126 [c2]=96 [d1]=123 [d2]=180 [e1]=174 [e2]=201
  [f1]=144 [f2]=249 [g]=231 [g2]=27 [h]=126 [i]=135
)
SCENES="c1 c2 d1 d2 e1 e2 f1 f2 g g2 h i"

count_png() { ls "$1"/f_*.png 2>/dev/null | wc -l; }

OK=0; LEWAT=0; GAGAL=0
for tag in $SCENES; do
  dir="frames_$tag"
  need=${EXPECTED[$tag]}
  mkdir -p "$dir"
  have=$(count_png "$dir")
  if [ "$have" -ge "$need" ]; then
    echo "LEWAT $tag: sudah lengkap ($have/$need frame)"
    LEWAT=$((LEWAT + 1))
    continue
  fi
  echo "UNDUH $tag: ada $have/$need frame, mengunduh artifact frames-$tag ..."
  tmp="$dir/.gh-download"
  rm -rf "$tmp"
  mkdir -p "$tmp"
  if ! gh run download "$RUN_ID" --repo "$REPO" -n "frames-$tag" -D "$tmp" >/dev/null 2>&1; then
    echo "GAGAL $tag: artifact frames-$tag tidak ditemukan di run $RUN_ID"
    rm -rf "$tmp"
    GAGAL=$((GAGAL + 1))
    continue
  fi
  # Pindahkan f_*.png ke folder scene (tahan terhadap layout artifact
  # yang datar maupun bersarang), tanpa menimpa frame lokal yang valid.
  moved=0
  while IFS= read -r f; do
    base=$(basename "$f")
    if [ ! -f "$dir/$base" ]; then
      mv "$f" "$dir/$base"
      moved=$((moved + 1))
    fi
  done < <(find "$tmp" -name 'f_*.png' -type f)
  # still.png (QA) ikut dipindah ke out_<tag>/ bila ada.
  still=$(find "$tmp" -name 'still.png' -type f | head -1)
  if [ -n "$still" ]; then
    mkdir -p "out_$tag"
    [ ! -f "out_$tag/still.png" ] && cp "$still" "out_$tag/still.png"
  fi
  rm -rf "$tmp"
  have=$(count_png "$dir")
  if [ "$have" -ge "$need" ]; then
    echo "OK $tag: lengkap ($have/$need frame, +$moved baru)"
    OK=$((OK + 1))
  else
    echo "BELUM LENGKAP $tag: $have/$need frame setelah unduh (+$moved baru)"
    GAGAL=$((GAGAL + 1))
  fi
done

echo
echo "Ringkasan: $OK scene dilengkapi, $LEWAT dilewati (sudah lengkap), $GAGAL bermasalah."
if [ "$GAGAL" -gt 0 ]; then
  echo "Periksa scene yang bermasalah di atas; ulangi skrip ini setelah workflow-nya diperbaiki/di-rerun."
  exit 1
fi
echo "Semua scene lengkap. Lanjut perakitan lokal (lihat README.md Langkah 5):"
echo "  python3 full/update_progress.py cek"
echo "  python3 assemble_frames_all.py remotion/public/frames_all"
