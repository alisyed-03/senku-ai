#!/bin/sh
set -e

python -m streamlit run app.py \
  --server.address 0.0.0.0 \
  --server.port "${PORT:-8000}" \
  --server.headless true \
  --server.enableCORS false \
  --server.enableXsrfProtection true
