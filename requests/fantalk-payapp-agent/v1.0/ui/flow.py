#!/usr/bin/env python3
"""개요 흐름도 이미지: python3 ui/build.py 다음에 실행하면 ui/flow.html을 notes/ov-flow.png로 저장한다(playwright 필요)"""
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox']); g = b.new_page(viewport=dict(width=1600, height=600), device_scale_factor=2)
    g.goto((R / 'ui/flow.html').as_uri()); g.screenshot(path=str(R / 'notes/ov-flow.png'), full_page=True); b.close()
