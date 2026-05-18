# -*- coding: utf-8 -*-
"""Resolve workspace repo root from `.cursor/skills/juben-fanyi/scripts/`."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
