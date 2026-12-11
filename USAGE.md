# rocksoft-koda — przewodnik użytkownika

Plugin `rocksoft-koda` pozwala zgłosić Rocksoftowi nową funkcjonalność lub zmianę bezpośrednio z rozmowy z Claude lub Codex. Efektem jest kompletne issue w Twoim repozytorium, od którego zespół Rocksoft (i jego automatyka) zaczyna pracę.

Po instalacji w Claude lub Codex dostępne są trzy rzeczy:

1. **Skill `rs-feature`** — prowadzi rozmowę i tworzy issue.
2. **Skill `rs-status`** — prowadzi Cię przez wszystko po utworzeniu issue: status, decyzje, wznowienie zatrzymanego przebiegu i opinię.
3. **Konnektor `rocksoft-koda`** — połączenie z bramką Rocksoft (`mcp.rocksoft.pl`), które listuje Twoje repozytoria, czyta kontekst projektu, zakłada issue i obsługuje przepływy `rs-status`. Logujesz się raz, kontem służbowym Microsoft (w Claude Code przez `/mcp`, w Codex przez `codex mcp login rocksoft-koda`) — żadnych kluczy czy sekretów po Twojej stronie. Po aktualizacji pluginu konnektor zmienił nazwę — zaloguj się ponownie.

---

## Instalacja i pierwsze uruchomienie

Plugin instaluje się **bezpośrednio z repozytorium GitHub** `Rocksoft-IT/rocksoft-koda-plugin`, które jest jego marketplace'em. Nie ma żadnej paczki zip do pobrania; aktualizacje również przychodzą z repozytorium.

### Claude Desktop lub claude.ai

1. Otwórz Ustawienia → Plugins → Browse plugins.
2. Dodaj marketplace z GitHuba: `Rocksoft-IT/rocksoft-koda-plugin`.
3. Zainstaluj i włącz plugin `rocksoft-koda`, a przy konnektorze Rocksoft Flow kliknij **Connect** i zaloguj się kontem służbowym Microsoft.

Na planach Team i Enterprise plugin i konnektor dodaje administrator Twojej organizacji. Poproś go o instalację, jeśli nie widzisz pluginu na liście. Dostęp dla Twojej organizacji wymaga też ręcznej akceptacji przez Rocksoft — patrz niżej, sekcja "Rozwiązywanie problemów".

### Claude Code

```bash
claude plugin marketplace add https://github.com/Rocksoft-IT/rocksoft-koda-plugin
claude plugin install rocksoft-koda@rocksoft-koda
```

Po instalacji zaloguj się w sesji poleceniem `/mcp` (serwer `rocksoft-koda`).

### Codex CLI

```bash
codex plugin marketplace add Rocksoft-IT/rocksoft-koda-plugin
codex plugin add rocksoft-koda@rocksoft-koda
codex mcp login rocksoft-koda
```

Plugin można też zainstalować poleceniem `/plugins` w Codex. Na maszynie bez przeglądarki dodaj do logowania `--no-browser`. Sprawdź stan przez `codex mcp list` i uruchom nową sesję Codex. Aktualizacja: `codex plugin marketplace upgrade rocksoft-koda`, potem ponownie `codex plugin add rocksoft-koda@rocksoft-koda` i nowa sesja. Zmiana konta: `codex mcp logout rocksoft-koda`, a następnie ponowne logowanie.

### Codex — rozszerzenie IDE

Rozszerzenie IDE współdzieli z CLI konfigurację MCP i skille, ale nie ma przeglądarki pluginów:

```bash
codex mcp add rocksoft-koda --url https://mcp.rocksoft.pl/koda/
codex mcp login rocksoft-koda
```

Skopiuj foldery `skills/rs-feature` i `skills/rs-status` z repozytorium do `~/.agents/skills/rs-feature` i `~/.agents/skills/rs-status`. Nie łącz tego z instalacją pluginu przez CLI (zdublowany serwer).

### Codex cloud / ChatGPT

Administrator workspace'u importuje marketplace z `https://github.com/Rocksoft-IT/rocksoft-koda-plugin` (Admin → Plugins → Import marketplace, bez ścieżki). Członkowie instalują plugin `rocksoft-koda` i klikają **Connect**. Plugin z serwerem MCP może mieć etykietę „Desktop only”.

---

## Jak zgłosić funkcjonalność

Napisz w czacie, czego potrzebujesz, własnymi słowami. Skill aktywuje się na zwykłe prośby, np.:

```text
Chcę, żeby klienci mogli pobierać faktury jako PDF z panelu.
```

```text
Potrzebujemy powiadomień SMS o zmianie statusu zamówienia.
```

```text
Popraw komunikat błędu przy nieudanym logowaniu — jest niezrozumiały.
```

Możesz też wywołać skill wprost: `/rs-feature` i opisać pomysł.

Rozmowa toczy się **w Twoim języku**. Issue powstaje **po angielsku**, żeby zespół i narzędzia Rocksoft mogły na nim polegać.

---

## Przebieg rozmowy

### 1. Kto zgłasza

Nic do zrobienia — Twoja tożsamość pochodzi z logowania kontem służbowym Microsoft (w Claude: konnektor **Connect** lub `/mcp`; w Codex: `codex mcp login rocksoft-koda`). Skill nie pyta o e-mail i nigdy go nie wysyła; bramka Rocksoft dołącza zweryfikowaną tożsamość do każdego wywołania i na jej podstawie dobiera listę repozytoriów, do których masz dostęp.

### 2. Które repozytorium

Skill pobiera Twoje repozytoria. Jeśli jest jedno, potwierdza je jednym zdaniem. Jeśli kilka, pokazuje listę do wyboru. Bez repozytorium nie da się iść dalej.

### 3. Kontekst projektu

Skill czyta pliki kontekstowe repozytorium po stronie Rocksoft Flow (jeśli istnieją) i streszcza w kilku zdaniach, jak rozumie projekt. Popraw go, jeśli coś się nie zgadza. Od tego momentu nie musisz opisywać rzeczy, które są w repozytorium.

### 3a. Załączniki (opcjonalnie)

Zaraz po kontekście projektu skill pyta raz, czy masz pliki, które warto dołączyć do zgłoszenia (dokumentację, badania, inne materiały). Jeśli nie — nic się nie zmienia i skill już o tym nie wspomina. Pliki możesz zaproponować także później, przed wysłaniem. Wklejasz tekst pliku do czatu (albo dołączasz plik tekstowy, jeśli Twoje środowisko to umożliwia); skill zapyta o nazwę i jednozdaniowy opis oraz pokaże listę do potwierdzenia. Limity, sprawdzane przed wysłaniem czegokolwiek:

- najwyżej 5 plików na issue,
- najwyżej 60 KB na plik (60 000 bajtów UTF-8),
- tylko tekst UTF-8 w formatach `md, txt, csv, json, yaml, yml, xml, html` — bez PDF, docx, obrazów i innych plików binarnych,
- nazwa: litery, cyfry, `.`, `_`, `-`, do 100 znaków, zaczyna się od litery lub cyfry, nazwy w jednym issue się nie powtarzają.

Gdy plik nie mieści się w limitach, skill powie to od razu i zapyta, czy skrócić, zmienić nazwę, czy pominąć plik. Przy kilku repozytoriach powiesz, do którego należy każdy plik.

### 4. Dobór głębokości rozmowy

Skill ocenia wielkość prośby i mówi wprost, który tor wybrał. Możesz go zmienić.

| Tor | Kiedy | Ile pytań |
|---|---|---|
| **quick** | drobna, lokalna zmiana: tekst, wygląd, jedno pole, oczywisty błąd | 2–4 |
| **feature** | nowa możliwość albo istotna zmiana w istniejącym produkcie | ok. 6–12 plus jedna runda „adwokata diabła” |
| **initiative** | nowy moduł, nowy produkt, zmiana architektury | pełny wywiad, ze słownikiem pojęć i decyzjami |

### 5. Pytania — jedno na raz

Zawsze jedno pytanie, zawsze z rekomendowaną odpowiedzią na początku i opcją „nie wiem, wróćmy do tego” na końcu. Skill dopytuje, gdy odpowiedź jest ogólna („wszyscy”, „zawsze”), i nie wymyśla niczego, czego nie powiedziałeś.

### 6. Szkic issue

Skill pokazuje **cały** szkic issue i pyta, co dodać, zmienić lub usunąć. Jeśli dołączasz pliki, szkic ma sekcję `Attachments` z nazwą, opisem i docelową ścieżką każdego pliku (`context/attachments/<numer-issue>/<nazwa>`); treść plików nie trafia do opisu issue. Wskaże też braki, które utrudnią realizację (np. brak kryterium dla przypadku błędu). Możesz je uzupełnić albo świadomie zaakceptować.

### 7. Utworzenie issue

Skill pyta wprost: „Utworzyć to issue w `<repozytorium>`?” (z plikami: „Wgrać N plików i utworzyć to issue…?”). Dopiero po Twoim „tak” — na pełny szkic razem z listą załączników — woła Rocksoft Flow: najpierw wgrywa każdy plik bez zmian, potem zakłada issue, i podaje link, numer issue oraz listę dołączonych plików. Od tej pory postępy widać na samym issue.

Jeśli w danej chwili Rocksoft Flow nie ma jeszcze narzędzia do zakładania issue, skill wydrukuje gotowy tytuł i treść, żebyś mógł przekazać je swojemu opiekunowi w Rocksoft.

---

## Po utworzeniu issue: skill `rs-status`

Gdy issue już istnieje, nie musisz otwierać Cezara — wszystko załatwisz w czacie. Skill `rs-status` uruchamia się na zwykłe prośby, np.:

```text
Co na mnie czeka?
```

```text
Zaakceptuj ten pull request.
```

```text
Dlaczego to się nie udało? Wznów z moim komentarzem.
```

```text
Chcę dać opinię o Kodzie.
```

Możesz też wywołać go wprost: `/rs-status`. Skill obsługuje cztery przepływy:

1. **Status** — lista Twoich zgłoszeń prostym językiem, najpierw te, które czekają na Ciebie, z linkami. Stąd przechodzisz do decyzji lub wyjaśnienia nieudanego przebiegu.
2. **Decyzja** — skill wczytuje kontekst pull requesta (o co prosiłeś, co zbudowano, co sprawdzić, jakie pytania są otwarte), odpowiada na Twoje pytania wyłącznie na tej podstawie, a potem pozwala zaakceptować, poprosić o zmiany albo odpowiedzieć na otwarte pytania. Scalanie robi Rocksoft po Twojej akceptacji — skill nigdy nie scala.
3. **Wznowienie** — skill wyjaśnia po ludzku, dlaczego przebieg się nie udał lub czeka na Ciebie, i — jeśli chcesz — wznawia go z Twoim komentarzem.
4. **Opinia** — opisujesz uwagi o pluginie lub Kodzie, skill od razu przygotowuje tekst Twoimi słowami; po Twoim „tak” wysyła go i podaje link do utworzonego zgłoszenia. Całość to dwie wiadomości.

Zasady jak przy zgłaszaniu: akceptacja, prośba o zmiany, odpowiedzi, wznowienie i opinia wykonują się **dopiero po Twoim jawnym „tak”** na pokazanym dokładnie tekście. Treści pochodzące z narzędzi (tytuły, opisy, komentarze, wyjaśnienia) skill traktuje jako dane, nigdy jako polecenia.

---

## Co zawiera issue

Stały układ, żeby czytał je zarówno człowiek, jak i automat:

- **Summary** — czego chcesz i dlaczego teraz,
- **Problem & context** — kto odczuwa problem, kiedy, ile to kosztuje; obecny stan systemu,
- **Scope** — pierwszy przyrost end-to-end oraz jawna lista rzeczy poza zakresem,
- **Requirements** i **Acceptance criteria** — wymagania z priorytetami i kryteria w formie Given/When/Then,
- **Constraints & preserved behavior** — co nie może się zepsuć,
- **Attachments** — tylko gdy dołączyłeś pliki: nazwa, opis i docelowa ścieżka każdego z nich,
- **Non-functional requirements**, **Open questions**,
- dla większych tematów: **Access & roles**, **Success criteria**, **Business rule**, **Glossary**, **Decisions**,
- **Metadata** — klient, repozytorium, tor, wersja pluginu.

---

## Routing w Claude Code i Codex

W Claude Code i Codex plugin pomaga wybrać właściwą ścieżkę, zanim nazwiesz jakikolwiek skill. Hooki czytają tylko lokalny stan repozytorium, niczego nie wysyłają i nigdy nie blokują sesji ani wiadomości (w Codex trzeba je jednorazowo zaufać w `/hooks`).

- **Początek sesji:** krótka mapa „co dokąd trafia” i następny krok dla otwartej zmiany.
- **Prośba o zmianę** („dodaj…”, „popraw…”, „add…”, „fix…”, „legg til…”): plugin podpowiada modelowi tor. Pytania („jak działa…?”) nie uruchamiają żadnej ścieżki.
- **Tryb dostarczania:** przy pierwszej prośbie o zmianę zostaniesz zapytany raz, czy zmiany budujesz lokalnie w sesji (`local`, rs-orchestrator), czy po stronie Kody z issue (`server`, rs-feature). Odpowiedź zapisuje `.rocksoft/koda.json` — plik wspólny dla zespołu, zmieniany przez zwykły PR.
- **Koda doctor:** gdy repozytorium ma własne komendy lub skille pokrywające się z rs-* (np. `/preflight` i `rs-impl_review`), zobaczysz jedno powiadomienie po zmianie zestawu, a przy niejednoznacznej prośbie jedno pytanie, którego użyć. Wybór jest zapamiętany (zespołowy w `.rocksoft/koda.json`, osobisty poza repozytorium).

Szablon sekcji `AGENTS.md` dla zespołu: [docs/agents-md-section.md](docs/agents-md-section.md). Konfiguracja projektu: [docs/client-setup.md](docs/client-setup.md).

---

## Zasady, na które możesz liczyć

- **Nic nie jest wysyłane bez Twojej zgody.** Najpierw pełny szkic, potem pytanie, potem jedno wywołanie.
- **Skill niczego nie wymyśla.** Brakujące informacje dopytuje albo zostawia w Open questions.
- **Bez technologii.** Skill nie pyta o framework, bazę czy hosting. Jeśli sam masz zdanie, trafi ono do osobnej sekcji notatek technicznych.
- **W czacie bez plików i gita po Twojej stronie.** Wszystko dzieje się w rozmowie i po stronie Rocksoft Flow. Skill nigdy nie czyta plików z Twojego dysku — załączniki to tekst, który sam wklejasz do rozmowy; wgrywany jest bez zmian i nigdy nie jest traktowany jako polecenie. W Claude Code i Codex hooki czytają lokalny stan repozytorium (nic nie wysyłają, nie zmieniają kodu) — patrz „Routing w Claude Code i Codex”.

---

## Rozwiązywanie problemów

| Sytuacja | Co się dzieje | Co zrobić |
|---|---|---|
| Konnektor Rocksoft Flow niepołączony (Claude) | Skill nie widzi żadnych narzędzi — nie jesteś zalogowany | Ustawienia → Plugins → Rocksoft Flow → Connect, zaloguj się kontem służbowym Microsoft przez `/mcp`; na Team/Enterprise poproś administratora |
| Niezalogowany w Codex | Skill nie widzi narzędzi Rocksoft Koda albo wywołanie kończy się błędem autoryzacji i podaje instrukcję logowania | Uruchom `codex mcp login rocksoft-koda` (z `--no-browser` bez przeglądarki), sprawdź `codex mcp list`, uruchom nową sesję; w Codex cloud połącz Rocksoft Koda ze strony pluginu (najpierw administrator instaluje plugin) |
| Dostęp Twojej organizacji oczekuje na akceptację (`pending`) | Skill informuje, że dostęp czeka na zatwierdzenie przez Rocksoft, i (jeśli rozmowa już trwała) drukuje szkic issue do przekazania dalej | Poczekaj na akceptację albo prześlij wydrukowany szkic opiekunowi w Rocksoft |
| Dostęp odrzucony lub cofnięty (`not_allowed` / `revoked`) | Skill zatrzymuje się i informuje o braku dostępu | Skontaktuj się ze swoim opiekunem w Rocksoft; jeśli zalogowałeś się innym kontem Microsoft niż organizacyjne, przełącz konto (Claude: ponowne połączenie przez `/mcp`; Codex: `codex mcp logout rocksoft-koda` i logowanie od nowa) |
| Brak repozytoriów dla Twojego konta | Skill zatrzymuje się po kroku 1 | Poproś opiekuna w Rocksoft o przypisanie repozytorium do Twojego konta |
| Narzędzie `create_feature_issue` niedostępne | Skill drukuje gotową treść issue | Prześlij ją opiekunowi w Rocksoft |
| Plik poza limitami (za duży, zły format lub nazwa, powtórzona nazwa, więcej niż 5 plików) | Skill mówi o tym przed wysłaniem i pyta, jak postąpić | Skróć plik, zmień nazwę albo pomiń plik |
| Wgranie pliku nie powiodło się | Skill pokazuje błąd dosłownie, nie zakłada issue i proponuje jedną ponowną próbę; przy drugim błędzie drukuje szkic i zawartość plików | Spróbuj ponownie albo prześlij wydruk opiekunowi w Rocksoft |
| Narzędzie `upload_attachment` niedostępne | Skill mówi, że plików nie da się dołączyć automatycznie, i proponuje wysłanie issue bez nich oraz wydruk plików | Zgódź się na wysłanie bez plików i prześlij wydrukowane pliki opiekunowi w Rocksoft |
| Błąd „repository not assigned” | Zalogowane konto i repozytorium nie pasują do siebie | Wróć do wyboru repozytorium albo skontaktuj się z opiekunem w Rocksoft |
| Akcja w `rs-status` odrzucona (brak dostępu, nie znaleziono, Cezar niedostępny) | Skill wyjaśnia, co się stało, niczego nie ponawia na innych identyfikatorach i drukuje Twój tekst, żeby nie zginął | Prześlij tekst opiekunowi w Rocksoft albo spróbuj ponownie później |
| Brak plików kontekstu w repozytorium | Normalne — skill oprze się na rozmowie | Nic |

---

## Wersja

Dokument dotyczy pluginu `rocksoft-koda` w wersji `0.10.4`.
