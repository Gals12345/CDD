#!/usr/bin/env python3
"""Check current upload limit"""

import sys
sys.path.insert(0, 'admin-panel')

from app_simple import app

limit_bytes = app.config.get('MAX_CONTENT_LENGTH', 0)
limit_gb = limit_bytes / (1024 * 1024 * 1024)

print(f"Current upload limit: {limit_gb:.1f} GB ({limit_bytes:,} bytes)")
