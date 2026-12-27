#!/bin/sh
# Build and serve the web version locally with pygbag (http://localhost:8000)
set -e
rm -rf build
mkdir -p build/shatranj-web
cp -r main.py shatranj build/shatranj-web/
find build -name __pycache__ -exec rm -rf {} +
python3 -m pygbag --ume_block 0 build/shatranj-web
