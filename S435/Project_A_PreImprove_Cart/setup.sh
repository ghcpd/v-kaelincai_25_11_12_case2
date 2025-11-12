#!/usr/bin/env bash
python -m venv .venv
. .venv/Scripts/activate; pip install --upgrade pip
. .venv/Scripts/activate; pip install -r requirements.txt
# install playwright browsers
. .venv/Scripts/activate; playwright install --with-deps || true
echo "Environment setup complete"