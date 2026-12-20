#!/usr/bin/env python3
"""Notițele inventate pentru capturile de pe site (niciodată notițele adevărate).
Folosire: python3 tools/note-proba.py <dosar> <ro|en>"""
import json
import os
import sys
import time

dosar, limba = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from note import NOTE  # noqa: E402

os.makedirs(dosar, exist_ok=True)
acum = time.time()
fixate = []
for i, (titlu, text, fixata) in enumerate(NOTE[limba]):
    cale = os.path.join(dosar, titlu + ".md")
    with open(cale, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    t = acum - i * 5400 - (86400 if i > 2 else 0)
    os.utime(cale, (t, t))
    if fixata:
        fixate.append(titlu + ".md")
with open(os.path.join(dosar, ".aton.json"), "w", encoding="utf-8") as f:
    json.dump({"fixate": fixate}, f, ensure_ascii=False)
