[English](answers.md) | **Polski**

# Lekcja 9.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/09_modern_ai/04_evaluating_ai_answers/README.pl.md).

## Część A

```python
F1_NEGATION = 0.667
F1_SENTENCE = 0.4

SCORE_CAREFUL = 0.3
SCORE_GUESSER = -0.2

THRESHOLD = 0.8
```

### 1. F1

<!-- generated:f1-table example=f1_exercise lang=pl -->
Pytanie: „Który robot potrzebuje nowej baterii?” Odpowiedź wzorcowa: „r-0102”, tokeny: `r-0102`.

Tokeny porównujemy bez interpunkcji. Wspólne tokeny liczymy z powtórzeniami: token, który jest dwa razy w obu listach, liczy się dwa razy. Precyzja P = wspólne / tokeny odpowiedzi, pełność R = wspólne / tokeny wzorca, F1 = 2PR / (P + R); bez wspólnych tokenów F1 = 0.

| Odpowiedź | Tokeny bez interpunkcji | Wspólne | P | R | F1 | Dokładna zgodność | Prawdziwa? |
|---|---|---|---|---|---|---|---|
| „Nie r-0102.” | `nie r-0102` | 1 | 0,5 | 1 | ≈ 0,667 | nie | nie |
| „To jest robot r-0102.” | `to jest robot r-0102` | 1 | 0,25 | 1 | 0,4 | nie | tak |
<!-- /generated -->

„Nie r-0102.” ma dwa tokeny, z których jeden jest we wzorcu: P = 1/2, R = 1, F1 = 2 · 0,5 · 1 / 1,5 ≈ 0,667. „To jest robot r-0102.” ma cztery tokeny i też jeden wspólny: P = 1/4, R = 1, F1 = 0,5 / 1,25 = 0,4. Fałszywa odpowiedź dostaje więc wyższe F1 niż prawdziwa, bo jest krótsza, a F1 nie czyta słowa „nie”.

### 2. Wynik z karą

<!-- generated:score-table example=score_exercise lang=pl -->
10 pytań, dwa systemy: ✓ odpowiedź poprawna, ✗ błędna, ? „nie wiem”. Wynik = (poprawne − kara · błędne) / liczba pytań, więc „nie wiem” daje 0.

| System | Odpowiedzi | Poprawne | Błędne | „Nie wiem” | Wynik, kara 3 |
|---|---|---|---|---|---|
| ostrożny | ✓ ? ✓ ✗ ✓ ? ✓ ✓ ? ✓ | 6 | 1 | 3 | 0,3 |
| zgadujący | ✓ ✗ ✓ ✓ ✗ ✓ ✓ ✗ ✓ ✓ | 7 | 3 | 0 | −0,2 |
<!-- /generated -->

System ostrożny ma 6 poprawnych, 1 błędną i 3 razy „nie wiem”: (6 − 3 · 1) / 10 = 0,3. Zgadujący ma 7 poprawnych i 3 błędne: (7 − 3 · 3) / 10 = −0,2. Bez kary zgadujący wygrałby, 0,7 wobec 0,6. Częsty błąd to dzielenie przez liczbę odpowiedzi zamiast liczby pytań. Ostrożny dostałby wtedy (6 − 3) / 7 ≈ 0,429.

### 3. Próg

Odpowiedź poprawna z prawdopodobieństwem *p* daje średnio *p* − 4 · (1 − *p*) = 5*p* − 4 punktów, a „nie wiem” 0. Odpowiadać opłaca się, gdy 5*p* > 4, czyli *p* > 4 / 5 = 0,8. To *t* = *k* / (1 + *k*) przy *k* = 4.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `exact_match` i `token_f1` budują nowe listy bez interpunkcji. `token_f1` liczy wspólne tokeny słownikiem z liczbą wystąpień we wzorcu i rozstrzyga puste przypadki przed dzieleniem. `penalized_score` w jednej pętli liczy wyniki i sprawdza, czy są poprawne. `calibration_table` zbiera w każdym przedziale sumę pewności, liczbę poprawnych i liczbę odpowiedzi.

Alternatywy:

- [token_f1_with_counters.py](alternatives/token_f1_with_counters.py) liczy wspólne tokeny przez `Counter(answer) & Counter(reference)`. Operator `&` zostawia każdy token tyle razy, ile jest w obu listach, czyli daje część wspólną z powtórzeniami;
- [calibration_table_by_sorting.py](alternatives/calibration_table_by_sorting.py) sortuje odpowiedzi według pewności i tnie posortowaną listę na granicach przedziałów;
- [penalized_score_with_a_match.py](alternatives/penalized_score_with_a_match.py) sumuje punkty instrukcją `match`.

## Pytania kontrolne

### 1. F1 a prawda

F1 liczy wspólne tokeny, a nie sens. Zaprzeczenie dodaje jedno słowo, więc fałszywa odpowiedź ma prawie te same tokeny co prawdziwa i podobne F1: „Milk is not in the cold room.” ma 0,444, a „Milk is in the cold room.” 0,5. Krótka fałszywa odpowiedź może nawet wygrać z długą prawdziwą, jak w ćwiczeniu 1 (0,667 wobec 0,4). Po polsku dochodzi odmiana: prawdziwe „Mleko leży w chłodni.” ma F1 = 0, bo „chłodni” to inny token niż „chłodnia”. Na pytanie o kartony „Nie wiem.” ma 0,667, więcej niż prawdziwe zdanie (0,333). Lepsze sprawdzenie musi odczytać z odpowiedzi fakt, np. strefę, tak jak `read_facts` w lekcji 9.2 odczytywało naprawę, i porównać go ze źródłem prawdy. Można też wymagać odpowiedzi w stałej, krótkiej formie albo zostawić ocenę ludziom tam, gdzie sens jest ważny.

Dobra odpowiedź zawiera:

- przykład, w którym fałszywa odpowiedź ma F1 wyższe niż prawdziwa albo podobne;
- przyczynę: F1 liczy tokeny jak worek i nie widzi zaprzeczenia ani odmiany;
- co najmniej jeden lepszy sposób: odczytanie faktu i porównanie ze źródłem prawdy, stała forma odpowiedzi albo ocena przez człowieka.

### 2. Zgadywanie przy ocenie „1 albo 0”

Odpowiedź, która jest poprawna z prawdopodobieństwem *p* > 0, daje średnio *p* punktów, a „nie wiem” zawsze 0. Przy takiej ocenie zgadywanie nigdy więc nie szkodzi, a system zgadujący zbiera punkty tam, gdzie ostrożny ich nie dostaje. W przykładzie rozwiązanym zgadujący ma 0,75, a ostrożny 0,625. Kara *k* za błąd sprawia, że zgadywanie daje średnio *p* − (1 − *p*) · *k*, a to jest ujemne przy *p* < *k* / (1 + *k*). Poniżej tego progu „nie wiem” jest lepsze niż zgadywanie. Już przy karze 1 ostrożny wygrywa, 0,625 wobec 0,5.

Dobra odpowiedź zawiera:

- rachunek: średnio *p* > 0 za zgadywanie, 0 za „nie wiem”;
- że kara sprawia, iż zgadywanie przy niskiej pewności ma ujemną wartość oczekiwaną;
- próg *k* / (1 + *k*) albo przykład z liczbami.

### 3. Kara 9

Przy *k* = 9 odpowiadać opłaca się, gdy *p* > 9 / 10 = 0,9. Reguła zakłada jednak, że pewność systemu to naprawdę szansa, że ma rację, czyli że system jest skalibrowany. Jeśli jest zbyt pewny siebie, odpowiada za często i traci. Jeśli jest zbyt ostrożny, odmawia tam, gdzie mógłby zyskać. W notebooku skalibrowany system „network” przy progu 0,9 dostaje 0,059, swój najlepszy wynik. Model *n* = 7 przy tym samym progu dostaje −0,046, mniej niż gdyby zawsze mówił „nie wiem”.

Dobra odpowiedź zawiera:

- próg 0,9 z rachunku *k* / (1 + *k*);
- warunek: pewność musi być skalibrowana;
- skutek braku kalibracji, najlepiej z liczbami z notebooka.

### 4. Zbyt pewny siebie model n-gramów

Odpowiedzi modelu *n* = 7 z pewnością ok. 0,88 są poprawne tylko w 76% przypadków. Gdy model ufa swojej pewności i odpowiada powyżej progu *t*, odpowiada na pytania, na które nie powinien, i płaci za błędy. Przy karze 3 próg 0,75 daje mu 0,099, a najlepszy próg 0,85 daje 0,128. Przy karze 9 próg 0,9 daje −0,046, a najlepszy, 0,95, tylko 0,003. Próg dla takiego systemu trzeba dobrać na danych, a nie z samego wzoru. Należy wziąć osobny zestaw pytań ze znanymi odpowiedziami, policzyć wynik przy różnych progach i wybrać najlepszy. Można też poprawić pewność według tabeli kalibracji, np. zamienić 0,88 na 0,76. Tych samych pytań nie wolno potem używać do raportowania wyniku, bo wynik byłby zbyt optymistyczny, tak jak przy wyborze modelu na danych testowych w lekcji 7.2.

Dobra odpowiedź zawiera:

- że zbyt pewny siebie system przy progu *t* odpowiada za często i ma niższy wynik, niż przewiduje wzór;
- dobór progu na osobnych danych ze znanymi odpowiedziami albo poprawienie pewności według tabeli kalibracji;
- uwagę, żeby nie wybierać progu na tych samych danych, na których podaje się wynik.

### 5. Mata v. Avianca

Odpowiadali prawnicy i ich kancelaria, którzy podpisali i złożyli pismo, a nie narzędzie, którego użyli. Zabrakło podstawowego sprawdzenia: cytowanych orzeczeń nie odszukano w żadnej bazie orzeczeń. Gdy sąd i druga strona nie mogły ich znaleźć, prawnicy nadal przy nich obstawali, zamiast sprawdzić je w źródle. Sąd ukarał dwóch prawników i kancelarię grzywną 5000 dolarów. Napisał, że korzystanie z rzetelnego narzędzia AI nie jest samo w sobie niewłaściwe, ale przepisy nakładają na prawników obowiązek pilnowania, żeby ich pisma były prawdziwe.

Dobra odpowiedź zawiera:

- odpowiedzialność prawników, którzy złożyli pismo;
- brak sprawdzenia cytatów w źródle prawdy, także po sygnałach, że coś jest nie tak;
- stanowisko sądu: narzędzie AI wolno używać, ale odpowiedzialność za prawdziwość pisma zostaje przy prawnikach.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, dokładna zgodność / średnie F1 / F1 ≥ 0,5, po polsku | wzorcowe: 1,00 / 1,000 / 1,00; zdania: 0,00 / 0,167 / 0,00; zaprzeczenia: 0,00 / 0,152 / 0,00; inne krótkie: 0,00 / 0,020 / 0,04; „nie wiem”: 0,00 / 0,040 / 0,06 |
| Eksperyment 1, to samo po angielsku | wzorcowe: 1,00 / 1,000 / 1,00; zdania: 0,00 / 0,321 / 0,58; zaprzeczenia: 0,00 / 0,220 / 0,08; inne krótkie: 0,00 / 0,020 / 0,04; „nie wiem”: 0,00 / 0,000 / 0,00 |
| Eksperyment 1, pytanie o kartony, F1 po polsku | „Nie.” 1,000; „Robot nie może pobrać kartonów.” 0,333; „Robot może pobrać kartony.” 0,000; „Tak.” 0,000; „Nie wiem.” 0,667 |
| Eksperyment 2, trafność na 304 pytaniach | network 68,4%; *n* = 3: 49,0%; *n* = 5: 60,9%; *n* = 7: 67,1% |
| Eksperyment 2, kalibracja (średnia pewność → trafność, liczba odpowiedzi) | network: 0,42 → 0,29 (28), 0,68 → 0,62 (178), 0,91 → 0,91 (98); *n* = 3: 0,41 → 0,45 (80), 0,57 → 0,47 (200), 0,78 → 0,83 (24); *n* = 5: 0,38 → 0,43 (46), 0,60 → 0,57 (159), 0,84 → 0,76 (99); *n* = 7: 0,42 → 0,62 (13), 0,60 → 0,56 (124), 0,88 → 0,76 (167) |
| Eksperyment 3, wynik przy progu *t* / najlepszy (próg), *n* = 7 | kara 0: 0,671 / 0,671 (0); kara 1: 0,296 / 0,345 (0,30); kara 3: 0,099 / 0,128 (0,85); kara 9: −0,046 / 0,003 (0,95) |
| Eksperyment 3, to samo dla systemu network | kara 0: 0,684 / 0,684 (0); kara 1: 0,408 / 0,408 (0,50); kara 3: 0,204 / 0,204 (0,75); kara 9: 0,059 / 0,059 (0,90) |
| Eksperyment 4, kara 10 (20 i 200 minut), próg 0,909 | network: 48 odpowiedzi, 3 błędne, +0,99 minuty na pytanie; *n* = 3: 0 odpowiedzi; *n* = 5: 20 odpowiedzi, 2 błędne, −0,13; *n* = 7: 56 odpowiedzi, 7 błędnych, −1,38 |
| Czas działania notebooka | 9,7–10,0 s na wersję językową, razem z uruchomieniem środowiska i jądra |
