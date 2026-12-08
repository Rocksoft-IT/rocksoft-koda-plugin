# Client feedback 1 (increment 2)

### piotrczyz — 2026-12-08 — PR #16

Zawężamy zakres #14 do tego, czego jeszcze brakuje. Instalację rs-skills w repozytoriach klientów pokrywa już bundle rs-skills (build_bundle.py i PR-y aktualizacji do subskrybentów, w tym Fide-Platform), dlatego:

Usuń zależność Kody od pluginu rs-skills (dependencies w plugin.json i wpisy rs-skills w obu marketplace'ach). Część 1 (#15) nie będzie mergowana i zostanie zamknięta.
Zostaw i dokończ to, czego brakuje:
routing w hookach: SessionStart z mapą routingu i następnym krokiem oraz podpowiedź przy promptach wyglądających na pracę;
jednorazowe pytanie o tryb local/server, z zapisem w .rocksoft/koda.json;
Koda doctor: jedno powiadomienie o nakładających się skillach i jedno pytanie, gdy dwa pasują tak samo;
komunikat o Rocksoft jako partnerze (koda@rocksoft.pl);
przypomnienie o aktualizacji w Codexie.
Sekcja AGENTS.md ma uzupełniać zarządzany blok bundla rs-skills (<!-- rs-skills:begin --> … <!-- rs-skills:end -->), a nie go powielać. Routing i doctor mają traktować skille z bundla (.claude/skills, .agents/skills) jako zainstalowane rs-skills.
Zaktualizuj gałąź do main. Na main jest już wersja 0.9.0, a hooks/hooks.json ma moduł register.tsx, więc oba wpisy trzeba połączyć. Podnieś wersję.
