#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/.. && pwd)"
OUTPUT_DIR="$ROOT_DIR/dist"
ZIP_NAME="bookxpert-rag-submission.zip"

mkdir -p "$OUTPUT_DIR"
rm -f "$OUTPUT_DIR/$ZIP_NAME"

cd "$ROOT_DIR"

zip -r "$OUTPUT_DIR/$ZIP_NAME" . \
  -x ".git/*" \
  -x ".venv/*" \
  -x ".env" \
  -x ".~lock.*#" \
  -x "AI Intern - RAG_Assignment_DocumentQA_Bot.docx" \
  -x "Claude.md" \
  -x "deep-research-report.md" \
  -x "data/chroma/*" \
  -x "dist/*" \
  -x "*.pyc" \
  -x "__pycache__/*" \
  -x "*/__pycache__/*" \
  -x ".pytest_cache/*" \
  -x ".streamlit/*"

echo "Created $OUTPUT_DIR/$ZIP_NAME"
