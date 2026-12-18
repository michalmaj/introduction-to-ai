[English](README.md) | **Polski**

# Lekcja 5.2 — Reguły i wnioskowanie w przód

**Core** · Wymagania: 5.1 Reprezentacja wiedzy i logika zdań (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zapiszesz wiedzę eksperta jako reguły „jeśli … to …” i rozpoznasz klauzule Horna;
- prześledzisz ręcznie wnioskowanie w przód z licznikami przesłanek i agendą;
- zaimplementujesz wnioskowanie w przód i wyjaśnisz, dlaczego jest poprawne i zupełne dla reguł Horna;
- zmierzysz, jak koszt wnioskowania zależy od rozmiaru bazy reguł i od indeksu;
- wskażesz, czego reguły Horna nie potrafią wyrazić.

## Problem

Robot magazynowy zgłasza objawy: lampka baterii świeci na czerwono, ładowanie trwa za długo, dioda ładowarki nie świeci. Doświadczony serwisant od razu wie, co robić: „to ładowarka, do naprawy”. Jego wiedzę da się zapisać w regułach:

```text
battery_light_red & charging_slow => power_fault
power_fault & charger_led_off => charger_fault
charger_fault => repair_charger
```

Plik [`data/rules/robot_diagnostics.txt`](../../../data/rules/robot_diagnostics.txt) zawiera 22 takie reguły o zasilaniu, silniku, kołach, lidarze i łączności. Program, który z obserwacji wyprowadza wszystkie wnioski tych reguł, to najprostszy **system regułowy**.

W lekcji 5.1 sprawdzanie modeli było poprawne i zupełne, ale wykładnicze. Tutaj zdania są prostsze i dzięki temu wnioskowanie jest szybkie.

## Intuicja

Serwisant zaczyna od tego, co widzi, i dopisuje kolejne wnioski. Lampka i ładowanie dają usterkę zasilania; usterka zasilania i wyłączona dioda dają usterkę ładowarki; usterka ładowarki daje zalecenie naprawy. Każdy nowy wniosek może uruchomić następne reguły. Kończy, gdy nic nowego już nie wynika.

To jest **wnioskowanie w przód**: od faktów do wniosków, sterowane danymi.

## Model formalny i pseudokod

### Klauzule Horna

**Literał** to symbol albo jego negacja. **Klauzula** to alternatywa literałów. **Klauzula Horna** ma co najwyżej jeden literał bez negacji, a **klauzula określona** dokładnie jeden. Klauzula określona ¬*a* ∨ ¬*b* ∨ *c* jest równoważna implikacji *a* ∧ *b* ⇒ *c*, czyli regule. Fakt *a* to klauzula określona bez przesłanek.

Reguły w tej lekcji są klauzulami określonymi: koniunkcja symboli ⇒ jeden symbol. Symbole, których nie wnioskuje żadna reguła (np. `battery_light_red`), to **obserwacje**: system może je tylko dostać z zewnątrz.

### Modus ponens

Z *a*<sub>1</sub>, …, *a*<sub>*k*</sub> oraz reguły *a*<sub>1</sub> ∧ … ∧ *a*<sub>*k*</sub> ⇒ *c* wynika *c*. To reguła wnioskowania zwana **modus ponens**. Jest poprawna: jeśli przesłanki i reguła są prawdziwe w modelu, to *c* też.

### Wnioskowanie w przód z licznikami

Algorytm PL-FC-ENTAILS z podręcznika Russella i Norviga:

- każda reguła ma **licznik**: ile jej przesłanek jeszcze nie jest znanych (na początku liczba przesłanek);
- **agenda** to kolejka faktów do przetworzenia: pierwszy wchodzi, pierwszy wychodzi; na początku zawiera fakty startowe;
- algorytm zdejmuje fakt z początku agendy. Fakt już znany pomija. Nowy fakt zapisuje jako znany i zmniejsza o 1 licznik każdej reguły, w której ten fakt jest przesłanką, przeglądając reguły w kolejności z pliku. Gdy licznik spada do 0, wniosek reguły trafia na koniec agendy;
- kończy, gdy agenda jest pusta.

Fakt pojawia się na agendzie drugi raz, gdy wnioskują go dwie reguły albo gdy podano go dwa razy. Wtedy trzeba go pominąć: inaczej zmniejszyłby liczniki drugi raz i reguła odpaliłaby bez wszystkich przesłanek. Pomijanie znanych faktów chroni też przed cyklami reguł, np. *a* ⇒ *b* i *b* ⇒ *a*, w wersji bez liczników, w której reguła odpala za każdym razem, gdy wszystkie jej przesłanki są znane. Wersja z licznikami kończy się nawet bez pomijania, bo każdy licznik przechodzi przez 0 tylko raz.

### Pseudokod

```text
function FORWARD-CHAIN(rules, facts) returns the known facts, in order
    count[r] ← number of premises of r, for every rule r
    known ← empty list;  agenda ← a queue with facts, in the given order
    while agenda is not empty do
        p ← take from the front of agenda
        if p is in known then continue                  ▷ a fact is processed once
        append p to known
        for each rule r, in order, with p among its premises do
            count[r] ← count[r] − 1
            if count[r] = 0 then put the conclusion of r at the end of agenda
    return known

function FC-ENTAILS(rules, facts, q) returns true or false
    the same loop, returning true as soon as q is taken from the agenda
    return false
```

### Własności

- **Poprawność.** Każdy krok to modus ponens, więc każdy wyprowadzony fakt wynika z bazy.
- **Zupełność dla klauzul określonych.** Gdy algorytm się kończy, znane fakty tworzą model bazy: każda reguła, której przesłanki są znane, ma znany wniosek. To najmniejszy model, w którym prawdziwe są wszystkie fakty; każdy fakt, który wynika z bazy, jest w nim prawdziwy, a więc został wyprowadzony.
- **Czas.** Każdy fakt jest przetwarzany raz, a każda przesłanka każdej reguły jest „odliczana” raz. Z **indeksem** (dla każdego symbolu lista reguł, w których jest przesłanką) czas jest liniowy w rozmiarze bazy. Wersja z lekcji, która dla każdego faktu przegląda wszystkie reguły, kosztuje około *f* · *m* kroków dla *f* faktów i *m* reguł. Różnicę zmierzysz w eksperymencie 3.

### Czego reguły Horna nie wyrażą

Z regułami Horna nie da się zapisać alternatywy we wniosku. Zdanie „pole wilgotne ⇒ woda na którymś z sąsiadów” z lekcji 5.1 to *D* ⇒ *W*<sub>1</sub> ∨ *W*<sub>2</sub> ∨ …, a nie reguła z jednym wnioskiem. Bezpieczeństwo pól da się jednak zapisać regułami Horna: „pole odwiedzone i suche ⇒ każdy jego sąsiad jest bezpieczny”. W eksperymencie 2 robot na takich regułach dojeżdża tak samo daleko jak robot ze sprawdzaniem modeli, w ułamku milisekundy, ale nie wie, gdzie stoi woda.

Jak cała logika klasyczna, reguły Horna są **monotoniczne**: nowy fakt albo nowa reguła może tylko dodać wnioski. Wyjątków typu „robot jest sprawny, chyba że…” nie da się w nich wprost zapisać.

### Ograniczenia

- Tylko reguły z koniunkcją przesłanek i jednym wnioskiem; bez alternatyw i negacji we wnioskach.
- Wnioskowanie wyprowadza wszystko, co się da, także fakty, o które nikt nie pytał.
- Brak niepewności: jedna błędna obserwacja daje pewny, błędny wniosek.

## Prześledź ręcznie

### Przykład rozwiązany

<!-- generated:fc-trace example=fc_worked lang=pl -->
Reguły:

1. a ⇒ c
2. b ∧ c ⇒ d
3. c ∧ e ⇒ f
4. d ⇒ f

Fakty na początku: a, b.

| Krok | Fakt z agendy | Liczniki, które się zmieniają | Odpalone reguły | Agenda po kroku |
|---|---|---|---|---|
| 1 | a | reguła 1: 0 | 1 | b, c |
| 2 | b | reguła 2: 1 | — | c |
| 3 | c | reguła 2: 0, reguła 3: 1 | 2 | d |
| 4 | d | reguła 4: 0 | 4 | f |
| 5 | f | — | — | — |

Znane fakty, po kolei: a, b, c, d, f. Liczniki na końcu: 0, 0, 1, 0.
<!-- /generated -->

Fakt *f* wyprowadza reguła 4, choć reguła 3 też ma go we wniosku: jej przesłanka *e* nigdy nie stała się znana, więc licznik reguły 3 zostaje na 1.

### Twoja kolej

<!-- generated:fc-trace example=fc_exercise lang=pl show=inputs -->
Reguły:

1. a ⇒ d
2. b ∧ d ⇒ e
3. c ∧ e ⇒ f
4. a ∧ f ⇒ g
5. d ∧ h ⇒ g
6. b ⇒ c
7. e ∧ g ⇒ b

Fakty na początku: a, b.
<!-- /generated -->

Wpisz w `task.py`:

- `ORDER`: fakty w kolejności, w jakiej po raz pierwszy schodzą z agendy;
- `COUNTS`: licznik każdej z 7 reguł na końcu.

## Własności

| | Wnioskowanie w przód |
|---|---|
| Poprawne | tak |
| Zupełne | tak, dla klauzul określonych (reguł Horna) |
| Czas | liniowy z indeksem; ok. *f* · *m* przy przeglądaniu wszystkich reguł dla każdego faktu |
| Kierunek | od faktów do wniosków (sterowane danymi) |
| Wynik | wszystkie wnioski, także te, o które nikt nie pytał |

## Częste błędy

1. **Jedna przesłanka wystarcza.** Reguła odpala, gdy znana jest którakolwiek przesłanka, a nie wszystkie.
2. **Brak pamięci znanych faktów.** Fakt zdjęty z agendy drugi raz jest przetwarzany jeszcze raz i drugi raz trafia do wyniku. Jeśli do tego reguła odpala za każdym razem, gdy wszystkie jej przesłanki są znane, cykl reguł napełnia agendę bez końca.
3. **Fakt liczony dwa razy.** Fakt, który wraca na agendę, zmniejsza liczniki drugi raz. Reguła z przesłankami *c* ∧ *d* odpala wtedy po dwukrotnym *c*, bez *d*.
4. **Wnioski, które niczego nie uruchamiają.** Wniosek odpalonej reguły jest zapisany jako znany, ale nie trafia na agendę, więc nie odpala kolejnych reguł. Łańcuchy dłuższe niż jeden krok się urywają.
5. **Zapomniane fakty startowe.** Wynik zawiera tylko fakty wyprowadzone, bez tych, od których zaczęliśmy.

Testy lekcji wykrywają każdy z tych błędów, zarówno w `forward_chain`, jak i w `fc_entails`.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` `ORDER` i `COUNTS` według sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` według pseudokodu:

- `forward_chain(rules, facts)`: wszystkie znane fakty, w kolejności, w jakiej po raz pierwszy schodzą z agendy;
- `fc_entails(rules, facts, query)`: czy wnioskowanie w przód dochodzi do `query`.

Reguła ma `rule.premises` (krotkę nazw) i `rule.conclusion` (nazwę), a fakty to nazwy. Agendą może być `collections.deque`.

Testy porównują **zbiór** wyprowadzonych faktów z wersją kursu, więc kolejność w części B nie musi się zgadzać co do faktu. Sprawdzają:

- bazy diagnostyczne z różnymi obserwacjami i losowe bazy reguł;
- reguły, które nie mogą odpalić bez wszystkich przesłanek;
- fakt osiągnięty dwa razy i fakty startowe podane dwa razy;
- cykl reguł, który musi się zakończyć;
- `fc_entails` na przykładach i robota w hali, który jeździ na Twoim `fc_entails`.

`task.py` nie importuje `introai.logic.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/05_knowledge_and_logic/02_forward_chaining
```

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego fakt zdjęty z agendy drugi raz trzeba pominąć.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Kolejności faktów w części B.** Sprawdza ją tylko część A.
- **Szybkości działania kodu.** Wersja bez indeksu przechodzi; różnicę pokazuje eksperyment 3.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego wnioskowanie w przód jest zupełne.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.logic.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Co wyprowadza wnioskowanie w przód z dwóch zestawów objawów robota?
2. Jak daleko dojeżdża robot w hali na regułach Horna i czego nie potrafi?
3. Jak rośnie czas wnioskowania z rozmiarem bazy reguł, bez indeksu i z indeksem?
4. Twoja kolej: własne reguły.

## Pytania kontrolne

1. Dlaczego reguła *a* ∧ *b* ⇒ *c* jest klauzulą Horna? Zapisz ją jako alternatywę literałów.
2. Wnioskowanie w przód jest zupełne dla reguł Horna, a sprawdzanie modeli dla wszystkich zdań. Co w takim razie zyskujemy, ograniczając się do reguł Horna?
3. Załóżmy, że reguła odpala za każdym razem, gdy wszystkie jej przesłanki są znane, a znanych faktów nie pomijamy. Dlaczego wnioskowanie może się wtedy nie skończyć? Podaj najmniejszy przykład. Dlaczego wersja z licznikami z pseudokodu kończy się nawet bez pomijania?
4. Robot na regułach Horna dojeżdża w hali tak samo daleko jak robot ze sprawdzaniem modeli. Czy to przypadek? Czego mu brakuje?
5. Dodanie reguły nigdy nie odbiera wniosku. Dlaczego? Jak to utrudnia zapis wyjątków?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: liczniki</summary>

Zrób listę `count = [len(rule.premises) for rule in rules]`. Gdy zdejmujesz nowy fakt, przejdź po `enumerate(rules)` i zmniejsz `count[k]` tam, gdzie `fact in rule.premises`.

</details>

<details>
<summary>Podpowiedź 2: agenda</summary>

`agenda = deque(facts)`, a w pętli `fact = agenda.popleft()`. Wniosek reguły dopisz przez `agenda.append(rule.conclusion)`. Znane fakty trzymaj na liście (dla kolejności) albo w zbiorze i liście.

</details>

<details>
<summary>Podpowiedź 3: fc_entails</summary>

To ta sama pętla, która zwraca `True`, gdy zdjęty fakt to `query`, a `False`, gdy agenda się skończy. Może też po prostu sprawdzić, czy `query` jest w wyniku `forward_chain`.

</details>

## Co zapamiętać

- Reguła *a* ∧ *b* ⇒ *c* to klauzula określona; system regułowy wyprowadza z obserwacji wszystkie wnioski reguł.
- Wnioskowanie w przód z licznikami i agendą jest poprawne i zupełne dla reguł Horna.
- Fakt przetwarza się raz: chroni to liczniki i kończy cykle.
- Z indeksem reguł wnioskowanie działa w czasie liniowym; bez niego koszt rośnie szybciej.
- Reguły Horna nie wyrażą alternatywy we wniosku ani wyjątków.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/05_knowledge_and_logic/02_forward_chaining/](../../../solutions/05_knowledge_and_logic/02_forward_chaining/).
- Lekcja 5.3 odwraca kierunek: wnioskowanie wstecz zaczyna od pytania i pyta użytkownika tylko o potrzebne obserwacje.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 7.5.4 (wnioskowanie w przód i wstecz).
