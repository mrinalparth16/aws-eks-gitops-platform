# conftest.py
# Pytest discovers this file automatically.
# It ensures that the backend package root (one directory up from tests/)
# is on sys.path so that "from main import app" works without installation.

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
