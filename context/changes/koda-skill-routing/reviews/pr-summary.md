<!-- preview-link -->

**Co zmieniło się po Twoich uwagach:** Zakres zawężamy do tego, czego nie pokrywa bundle rs-skills. Koda przestaje zależeć od pluginu rs-skills i nie instaluje go: znikają zależność i wpisy rs-skills w obu marketplace'ach, a opis konfiguracji zespołu dotyczy już tylko Kody. Skille z bundla (`.claude/skills`, `.agents/skills`) są traktowane jako zainstalowane rs-skills, więc routing i doctor działają na nich tak samo. Sekcja `AGENTS.md` uzupełnia zarządzany blok bundla zamiast go powtarzać. Wersja rośnie powyżej 0.9.0 z main. Gałąź jest zaktualizowana do main, a część 1 (#15) nie jest już potrzebna.

**Co to daje:** Gdy programista pracuje w Claude Code lub Codex w repozytorium z Kodą, nowa sesja zaczyna się krótką mapą i następnym krokiem dla otwartej zmiany, a prośba typu „dodaj…” lub „popraw…” (także po norwesku i angielsku) uruchamia właściwą ścieżkę, podczas gdy pytanie „jak działa X?” niczego nie uruchamia. Koda raz pyta, czy zmiany budujemy lokalnie w sesji, czy po stronie Kody z issue, i zapisuje odpowiedź dla całego zespołu w `.rocksoft/koda.json`. Raz informuje o nakładających się komendach i skillach i raz pyta, którego użyć. W Codexie przypomina o aktualizacji wtyczki. Rocksoft jest przedstawiony jako partner (koda@rocksoft.pl). Nic nie jest wysyłane na zewnątrz ani zmieniane w kodzie.

**Do Twojej decyzji:**
- Nie potwierdziliśmy, że Codex w wersji wiersza poleceń uruchamia hooki wtyczek (dokumentacja wspomina tylko aplikację desktopową). Jeśli nie, routing w Codexie działa tylko w aplikacji. Daj znać, czy to akceptowalne.
- Wybraliśmy wersję 0.10.0 (kolejna po 0.9.0); napisz, jeśli wolisz inny numer.

## QA brief (for the preview check)
- **Applies to browser QA:** no (hooki i dokumentacja dla Claude Code i Codex; nic nie renderuje się w przeglądarce)

**Status:** Not ready: usunięcie zależności od rs-skills i dopasowanie dokumentacji są jeszcze w trakcie; gotowe do merge po sprawdzeniu przez programistę nowej sesji, prośby „dodaj…" i pytania w repozytorium z bundlem rs-skills.
