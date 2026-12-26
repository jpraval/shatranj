#!/bin/sh
# Builds the browser version into build/web. Needs: pip install pygbag
set -e
rm -rf build; mkdir -p build/shatranj-web
cp -r main.py shatranj build/shatranj-web/
find build -name __pycache__ -exec rm -rf {} +
python -m pygbag --build build/shatranj-web
mv build/shatranj-web/build/web build/web
echo "Built build/web. To try it: python -m http.server -d build/web 8000"
