# Kontrakt rs-feature ↔ Rocksoft Flow (n8n)

Skill `rs-feature` używa wyłącznie narzędzi MCP z Rocksoft Flow, wystawionych
przez bramkę `https://mcp.rocksoft.pl/koda/`. Ten dokument opisuje, czego
skill oczekuje od serwera, żeby można było zbudować lub zmienić workflow-y w
n8n niezależnie od pluginu. Plan całości: issue #1 w tym repo.

## Tożsamość klienta

Żadne z narzędzi poniżej nie przyjmuje `email` jako argumentu. Tożsamość
klienta pochodzi z zweryfikowanego tokenu Microsoft Entra, który bramka
dołącza do każdego wywołania po zalogowaniu do konnektora (`/mcp` w Claude Code, `codex mcp login rocksoft-koda` w Codex) — katalog
repozytoriów klienta jest kluczowany dokładnie tym adresem logowania (bez
przemapowania UPN). `list_repositories` nadal zwraca ten e-mail w swojej
odpowiedzi, żeby skill mógł go użyć jako wartość metadanych `client:`.

## Odmowy dostępu na poziomie dzierżawcy (tenant)

Każde z czterech narzędzi poniżej (`list_repositories`,
`get_repository_context`, `upload_attachment`, `create_feature_issue`) może, zamiast zwykłej odpowiedzi, zwrócić
odmowę dostępu dla zalogowanej dzierżawcy:

```json
{ "error": "pending" }
```
```json
{ "error": "not_allowed" }
```
```json
{ "error": "revoked" }
```

- `pending` — pierwsze logowanie tej dzierżawcy; bramka założyła wiersz
  `mcp_tenant_access` (`plugin = koda`) i czeka na ręczną akceptację przez
  Rocksoft.
- `not_allowed` — dzierżawca nigdy nie miał dostępu.
- `revoked` — dostęp był przyznany i został cofnięty.

Zwykłe błędy (np. repozytorium nie znalezione) zachowują dotychczasowy
kształt `{ error: "<czytelny komunikat>" }`.

## Narzędzia używane przez skill

### `list_repositories` (istnieje)

Wejście: `{}` (brak argumentów). Wyjście: `{ repositories: [{ name, git_url,
description, role, client }], email, count }` — `email` to zalogowany adres,
wstrzyknięty przez bramkę. `role` (string) i `client` (string) są opcjonalne
na każdym wpisie: `role` opisuje, do czego służy repozytorium (np. "backend
API", "frontend"), `client` grupuje repozytoria tego samego klienta, gdy
klient ma ich kilka. Brak tych pól na wpisie (starszy serwer) oznacza, że
skill pokazuje płaską listę i zawsze pyta, dokładnie jak dotychczas — ta sama
konwencja "brak pola jest normalny", co przy `files`/`missing` niżej.

### `get_repository_context` (istnieje)

Wejście:

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `git_url` | string | tak | Dokładnie to, co zwróciło `list_repositories`. |
| `include_related` | boolean | nie | Domyślnie `false`. Gdy `true`, odpowiedź może dołożyć `related_repositories` dla repozytoriów, które mają skonfigurowane relacje (Rocksoft-IT/n8n-hosting#130). |

Wyjście: `{ repository: { owner, repo, git_url }, files: {...},
missing: [...] }`, a przy `include_related: true` opcjonalnie też
`related_repositories: [{ name, git_url, description, files, missing }]` —
jedna pozycja na każde powiązane repozytorium, o tym samym kształcie
`files`/`missing` co główne repozytorium. Pole pojawia się tylko wtedy, gdy
repozytorium ma skonfigurowane relacje; jego brak lub pusta lista oznaczają
brak relacji (ta sama konwencja co "brakujące pliki są normalne" dla
`files`/`missing`). Repozytorium wymienione w `related_repositories` może nie
należeć do repozytoriów przypisanych zalogowanej dzierżawcy w
`list_repositories` — mimo to `create_feature_issue` może je targetować (patrz
niżej).
Bez innych zmian poza usunięciem `email`. W kolejnej fazie warto dołożyć
`README.md` i listę plików w `context/`.

### `create_feature_issue` (NOWE — do zbudowania)

Tworzy issue w repozytorium klienta. Nie tworzy gałęzi ani PR-a.

Wejście:

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `git_url` | string | tak | Dokładnie to, co zwróciło `list_repositories`, albo jeden z `related_repositories` zwróconych przez `get_repository_context` (patrz "Autoryzacja" niżej). Żadnego innego źródła, żadnego fallbacku. |
| `title` | string | tak | Tytuł issue, ≤ 80 znaków. |
| `body` | string | tak | Treść w markdownie, po angielsku, wg `skills/rs-feature/references/issue-template.md`. |
| `track` | `quick` \| `feature` \| `initiative` | tak | Głębokość rozmowy; trafia do etykiet i metadanych. |
| `labels` | string[] | nie | Skill wysyła `["rs-feature", "<track>"]`. Workflow zawsze dokłada `rs-feature`, nawet gdy pole jest puste. |
| `feature` | string | nie | UUID łączący kilka issue z jednego rozbicia na repozytoria (multi-issue split); obecny tylko wtedy, gdy ten `create_feature_issue` jest częścią takiej partii, pominięty dla pojedynczego issue. |
| `attachments` | string[] | nie | Identyfikatory (`attachment_id`) plików wgranych wcześniej przez `upload_attachment` na tym samym koncie, w kolejności z szkicu issue. Skill pomija pole całkowicie, gdy issue nie ma plików. Dodatkowe i opcjonalne: starsze serwery i prośby bez plików są bez zmian. Identyfikatory waliduje serwer (Rocksoft-IT/n8n-hosting#190). |

`email` nie jest już polem wejściowym — tożsamość klienta pochodzi z
zalogowanej sesji (patrz "Tożsamość klienta" powyżej).

Zachowanie workflow-u:

1. **Autoryzacja:** sprawdź, że zalogowana dzierżawca ma dostęp (patrz
   "Odmowy dostępu" powyżej) i że `git_url` należy albo do repozytoriów
   przypisanych bezpośrednio do tej dzierżawcy, albo do `related_repositories`
   jednego z przypisanych repozytoriów (Rocksoft-IT/n8n-hosting#130) — relacja
   wystarczy, dzierżawca nie musi mieć repozytorium przypisanego wprost.
   Jeśli żaden z tych dwóch warunków nie jest spełniony, zwróć `{ error:
   "repository not assigned to this account" }` i nic nie twórz. To jedyny
   test bezpieczeństwa w fazie 0, więc nie może być pominięty.
2. Sparsuj `git_url` na `owner/repo` (SSH i HTTPS).
3. Utwórz issue przez GitHub API z `title`, `body` i etykietami. Brakujące
   etykiety utwórz (`rs-feature`, `quick`, `feature`, `initiative`).
4. Dopisz na końcu `body` blok metadanych, jeśli go brakuje (klient, tor, wersja
   pluginu, data). Gdy wejście niosło `feature`, upewnij się, że ten UUID
   trafia też do stopki utworzonego issue (`feature: <uuid>`), żeby Cezar
   Pipeline mógł pogrupować wszystkie issue tego rozbicia jako jedną funkcję.
5. Zaloguj zdarzenie (kto, jakie repo, numer issue).

Wyjście:

```json
{
  "issue_url": "https://github.com/<owner>/<repo>/issues/<n>",
  "issue_number": 123,
  "repository": { "owner": "<owner>", "repo": "<repo>", "git_url": "<git_url>" },
  "labels": ["rs-feature", "feature"]
}
```

Błędy zwracaj jako `{ error: "<czytelny komunikat>" }`. Skill pokazuje komunikat
klientowi dosłownie, więc powinien być zrozumiały bez znajomości n8n.

### `upload_attachment` (NOWE — do zbudowania, Rocksoft-IT/n8n-hosting#190)

Opcjonalne. Przyjmuje jeden plik tekstowy podany przez klienta w czacie i
przechowuje go po stronie Rocksoft Flow, zanim issue istnieje. Skill woła je raz
na plik, dopiero po jawnym „tak” klienta na pełny szkic z listą załączników i
tuż przed `create_feature_issue` tego samego repozytorium.

**Schemat poniżej to oczekiwanie pluginu, do potwierdzenia z
Rocksoft-IT/n8n-hosting#190** — skill i tak czyta schemat narzędzia przed
pierwszym wywołaniem i przekazuje argumenty dokładnie tak, jak serwer ich
oczekuje.

Wejście (zakładane):

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `git_url` | string | tak | Repozytorium, do którego należy plik; ta sama zasada co przy `create_feature_issue` (Guardrail 2). |
| `name` | string | tak | Nazwa pliku, wg limitów poniżej. |
| `content` | string | tak | Tekst pliku bez zmian (bez przycinania, streszczania, tłumaczenia). |

Wyjście: `{ attachment_id, name, size }` — `attachment_id` trafia do pola
`attachments` w `create_feature_issue`; `name` i `size` (w bajtach UTF-8) to
wartości zaakceptowane przez serwer. Błędy jako `{ error: "<czytelny komunikat>" }`;
skill pokazuje komunikat dosłownie.

Limity (te same co w Rocksoft-IT/n8n-hosting#190; skill sprawdza je przed
wysłaniem czegokolwiek, serwer pozostaje rozstrzygający):

| Limit | Wartość |
|---|---|
| Liczba plików na issue | najwyżej 5 |
| Rozmiar pliku | najwyżej 60 KB (skill liczy w bajtach UTF-8, limit 60 000) |
| Format | wyłącznie tekst UTF-8; pliki binarne, PDF, docx i obrazy są odrzucane |
| Rozszerzenia | `md, txt, csv, json, yaml, yml, xml, html` (małymi literami) |
| Nazwa | `^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$` |
| Unikalność | nazwy unikalne w obrębie jednego issue |

Po utworzeniu issue Rocksoft Flow dokłada pliki do issue, a rs-skills#92
zatwierdza je w repozytorium w `context/attachments/<numer-issue>/<nazwa>`.

## Narzędzia, których skill już NIE używa

`create_spec_pr`, `create_change_pr`. Mogą zostać wystawione do czasu wycofania
starych wersji pluginu; `rs-feature` ma zakaz ich wołania.

`attach_files_to_issue` (dodawanie plików do już istniejącego issue) jest
wystawiane przez serwer, ale `rs-feature` go nie używa i nie woła.

## Zachowanie skilla, gdy `create_feature_issue` nie istnieje

Skill informuje klienta, że narzędzie nie jest wystawione, i drukuje gotowy
tytuł oraz treść issue w jednym bloku do przekazania opiekunowi z Rocksoft.
Dzięki temu plugin da się oddać klientom, zanim workflow będzie gotowy.

## Zachowanie skilla, gdy `upload_attachment` nie istnieje lub zawodzi

- **Narzędzie niewystawione:** skill informuje, że plików nie da się dołączyć
  automatycznie, i proponuje wysłanie issue bez nich. Po zgodzie pokazuje szkic
  bez sekcji `## Attachments`, pyta o „tak” jeszcze raz (treść się zmieniła) i
  drukuje zawartość plików do przekazania opiekunowi z Rocksoft. Po odmowie
  drukuje szkic i pliki i kończy.
- **Błąd wgrania:** komunikat dosłownie, żadne issue nie powstaje dla tego
  repozytorium, jedna oferowana ponowna próba; przy drugim błędzie skill
  drukuje szkic i zawartość plików dla opiekuna z Rocksoft.
- **Odmowa dostępu dzierżawcy** (`pending`, `not_allowed`, `revoked`):
  jak dla pozostałych narzędzi (patrz wyżej).

## Sygnał dla automatyki

Etykieta `rs-feature` na issue jest sygnałem, że treść powstała w
ustrukturyzowanym procesie i może być podjęta automatycznie. Etykieta toru
(`quick` / `feature` / `initiative`) pozwala dobrać ścieżkę realizacji.
