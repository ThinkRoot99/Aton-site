# Site-ul Aton

aton.thinkopen.ro: fișiere statice, în engleză (rădăcina) și română (`lang/ro/`).

- Textele paginilor: `tools/continut/` (prima pagină, documentația, confidențialitatea, știrile din `stiri/`, câte un fișier pe limbă).
- `python3 tools/pagini.py` face paginile, cu antetul, subsolul, fereastra de încercat de pe prima pagină, legăturile de descărcare (`VERSION` din script), RSS, `sitemap.xml`, `robots.txt`, `404.html` și `.htaccess`.
- Notițele inventate sunt în `tools/note.py`: din ele se fac fereastra de încercat și capturile (`python3 tools/note-proba.py <dosar> ro|en`, apoi Aton cu `ATON_DIR=<dosar> ATON_PNG=… ATON_SCARA=2`), niciodată din notițele adevărate.
- Fonturile (Roboto Serif, Inter, JetBrains Mono) sunt în `assets/fonts/`, cu licențele lor OFL.
