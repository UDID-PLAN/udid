#!/usr/bin/env python3
"""개요 흐름도 이미지: python3 ui/build.py 다음에 실행하면 개요 흐름도 2종을 png로 저장한다(playwright 필요)"""
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox']); g = b.new_page(viewport=dict(width=1600, height=600), device_scale_factor=2)
    for a, o in (('flow','ov-flow'),('cancel-flow','ov-cancel')): g.goto((R / f'ui/{a}.html').as_uri()); g.screenshot(path=str(R / f'ui/{o}.png'), full_page=True)
    b.close()
