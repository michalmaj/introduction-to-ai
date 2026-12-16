[English](answers.md) | **Polski**

# Lekcja 3.6 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/03_games_and_csp/06_ac3/README.pl.md).

## Część A

Odpowiedź:

```python
AC3_DOMAINS = {"A": {1, 2}, "B": {2, 3}, "C": {3, 4}, "D": {3, 4}}
```

Przebieg AC-3 w kolejności z wersji wzorcowej:

<!-- generated:ac3-table example=ac3_exercise lang=pl -->
| Krok | Łuk | Usunięte z X | Dziedzina X | Dopisane do kolejki |
|---|---|---|---|---|
| 1 | (A, B) | 4 | {1, 2, 3} | — |
| 2 | (A, D) | — | {1, 2, 3} | — |
| 3 | (B, A) | 1 | {2, 3, 4} | — |
| 4 | (B, C) | 4 | {2, 3} | (A, B) |
| 5 | (C, B) | 1, 2 | {3, 4} | — |
| 6 | (C, D) | — | {3, 4} | — |
| 7 | (D, A) | 1 | {2, 3, 4} | (C, D) |
| 8 | (D, C) | — | {2, 3, 4} | — |
| 9 | (A, B) | 3 | {1, 2} | (D, A) |
| 10 | (C, D) | — | {3, 4} | — |
| 11 | (D, A) | 2 | {3, 4} | (C, D) |
| 12 | (C, D) | — | {3, 4} | — |

Kolejka jest pusta. Wynik: A {1, 2}, B {2, 3}, C {3, 4}, D {3, 4}.
<!-- /generated -->

Najważniejsze kroki:

- *A* < *B* usuwa 4 z *A* i 1 z *B*, a *B* < *C* usuwa 4 z *B* oraz 1 i 2 z *C*;
- *A* + *D* = 5 przenosi dziedzinę *A* na *D*: *D* = 5 − *A*;
- po zmianie *B* łuk (*A*, *B*) wraca do kolejki i *A* traci 3, bo *B* ma już tylko {2, 3}. *A* jest zawężane dwa razy, więc wersja bez dopisywania łuków kończy z *A* ∈ {1, 2, 3};
- zmiana *A* wraca przez łuk (*D*, *A*) i *D* traci 2;
- *C* ≠ *D* niczego nie usuwa: każda wartość *C* ma w *D* inną wartość jako wsparcie.

Najczęstsza pomyłka to brak drugiego zawężenia *A* albo usunięcie wartości przez *C* ≠ *D*. To ograniczenie usuwa coś dopiero wtedy, gdy któraś dziedzina ma jedną wartość.

## Część B

Rozwiązanie wzorcowe to pseudokod z lekcji: `revise` buduje nową krotkę wartości ze wsparciem, a `ac3` trzyma kolejkę `deque` i zbiór łuków, które w niej czekają. Pierwszą czynnością `ac3` jest kopia `dict(...)` dziedzin, więc argument zostaje bez zmian, a `revise` zmienia już tylko kopię.

Alternatywy:

- [stack_ac3.py](alternatives/stack_ac3.py) zdejmuje łuki ze stosu, a nie z kolejki. Wynik jest ten sam, a liczba sprawdzeń zwykle trochę większa: na sudoku `medium` 20 151 zamiast 14 069.
- [set_domains.py](alternatives/set_domains.py) trzyma dziedziny jako zbiory i usuwa wartości bez wsparcia różnicą zbiorów. Testy porównują dziedziny jako zbiory, więc taki wynik też jest poprawny.
- [queue_with_duplicates.py](alternatives/queue_with_duplicates.py) nie sprawdza, czy łuk już czeka w kolejce. Ten sam łuk bywa sprawdzany kilka razy z rzędu. Wynik się nie zmienia, ale na sudoku `medium` sprawdzeń jest 32 073.

## Pytania kontrolne

### 1. Kolejność łuków

`revise` usuwa wartość, gdy nie ma ona wsparcia w bieżącej dziedzinie sąsiada. Dziedziny tylko się zmniejszają, więc tej wartości nic później nie uratuje: w każdej kolejności musiałaby w końcu zniknąć. AC-3 kończy, gdy żaden łuk nie usuwa już nic, czyli przy największych dziedzinach, w których wszystkie łuki są spójne. Takie dziedziny są tylko jedne. Kolejność zmienia więc tylko liczbę sprawdzeń.

Dobra odpowiedź zawiera:

- obserwację, że usunięta wartość nigdy nie odzyska wsparcia, bo dziedziny tylko maleją;
- wniosek, że wynik to jedyne największe dziedziny spójne łukowo.

### 2. Które łuki wracają do kolejki

Po zmianie *X* wsparcie mogły stracić wartości sąsiadów *Z*, które były wspierane tylko przez usunięte wartości *X*. To sprawdza łuk (*Z*, *X*). Łuk (*X*, *Z*) sprawdza wartości *X* względem *Z*, a dziedzina *Z* się nie zmieniła, więc wsparcia nie ubyło. Łuku (*Y*, *X*) też nie trzeba sprawdzać: usunięte wartości *X* nie miały wsparcia w *Y*, czyli nie pasowały do żadnej wartości *Y*, więc nie mogły żadnej z nich wspierać.

Dobra odpowiedź zawiera:

- argument dla (*Z*, *X*): wsparcie mogły stracić wartości *Z*;
- argument przeciw (*X*, *Z*): *Z* się nie zmieniło;
- argument przeciw (*Y*, *X*): usunięte wartości nie wspierały niczego w *Y*.

### 3. Mapa w trzech kolorach

AC-3 nie usuwa z mapy niczego, bo przy trzech kolorach każdy kolor województwa ma u sąsiada dwa inne kolory jako wsparcie. Rozwiązania jednak nie ma. Siła spójności łuków to tanie wykrywanie sprzeczności między parami zmiennych. Słabość: nie widzi przyczyn, które dotyczą wielu zmiennych naraz, takich jak nieparzysty cykl siedmiu sąsiadów WP z lekcji 3.5. Pusta dziedzina dowodzi braku rozwiązania, ale brak pustej dziedziny niczego nie dowodzi.

Dobra odpowiedź zawiera:

- obserwację, że mapa jest spójna łukowo, a nie ma rozwiązania;
- przyczynę: AC-3 patrzy na pary, a sprzeczność dotyczy cyklu;
- wniosek o jednostronnej gwarancji AC-3.

### 4. MAC czy forward checking

MAC wykrywa ślepe zaułki wcześniej, więc robi mniej przypisań: na mapie w trzech kolorach 9 zamiast 45, w dniu `overbooked` 12 zamiast 42. Każde przypisanie kosztuje jednak więcej sprawdzeń, bo AC-3 idzie dalej niż do bezpośrednich sąsiadów. W dniu `peak` liczba przypisań jest ta sama, 16, a sprawdzeń jest 11 razy więcej. MAC opłaca się w problemach ciasnych, w których forward checking długo błądzi po ślepych zaułkach (trudne sudoku, dowody braku rozwiązania), i wtedy, gdy przypisanie jest drogie w porównaniu ze sprawdzeniem.

Dobra odpowiedź zawiera:

- zysk: mniej przypisań dzięki wcześniejszemu wykrywaniu sprzeczności;
- koszt: więcej sprawdzeń na przypisanie;
- przykład, w którym MAC się nie opłaca (`peak`), i warunek, kiedy się opłaca.

### 5. Cyfra z jednym możliwym polem

Cyfra z jednym możliwym polem (*hidden single*) to cyfra, która w wierszu, kolumnie albo kwadracie może stać już tylko w jednym polu, choć to pole ma jeszcze inne możliwe cyfry. Po AC-3 na sudoku `medium` w wierszu 2 cyfra 3 może stać tylko w polu (2, 5) o dziedzinie {3, 4}. Ograniczenie „≠” łączy jednak tylko dwa pola, a każda para z osobna dopuszcza, żeby to pole miało 4. Wniosek „któreś pole musi mieć 3, a zostało tylko jedno” wymaga spojrzenia na cały wiersz naraz, czyli ograniczenia globalnego „wszystkie różne”.

Dobra odpowiedź zawiera:

- definicję cyfry z jednym możliwym polem, z przykładem;
- wyjaśnienie, że żadna para pól nie wymusza tej cyfry;
- wniosek, że potrzebne jest ograniczenie na całą grupę.

## Eksperymenty

Wyniki implementacji wzorcowej.

- **Eksperyment 1.** Po AC-3 sudoku `medium` ma 51 rozstrzygniętych pól na 81, a w niezałatwionych wierszach widać cyfry z jednym możliwym polem, na przykład 3 w wierszu 2. Z wygenerowanych łamigłówek AC-3 rozwiązuje sam 0 z 10 przy 24 podpowiedziach, 1 przy 28, 6 przy 32, 9 przy 36 i 10 przy 40. Więcej podpowiedzi to więcej pól z jedną cyfrą na starcie, a każda taka cyfra rozpoczyna łańcuch kolejnych pól z jedną możliwą cyfrą. Wykres rośnie najszybciej między 28 a 32 podpowiedziami.
- **Eksperyment 2.** Wyniki są takie jak w tabeli z lekcji. MAC zmniejsza liczbę przypisań wszędzie poza dniem `peak`, gdzie MRV z forward checking i tak nie robi żadnego nawrotu (16 przypisań na 16 dostaw). Tam MAC płaci 11 razy więcej sprawdzeń za nic. Mniej sprawdzeń niż forward checking MAC nie robi w żadnym z tych problemów, a najbliżej jest na mapie: 597 zamiast 429.
- **Eksperyment 3.** AC-3 nie usuwa z mapy żadnego koloru, a z dnia `overbooked` usuwa 22 wartości bez pustej dziedziny. Przeszukiwanie dowodzi braku rozwiązania w obu przypadkach. Warunek „dostawy chłodzone razem trwają najwyżej tyle, ile czynna jest rampa z chłodzeniem” dotyczy wszystkich dostaw chłodzonych naraz. Propagacja zobaczyłaby go jako ograniczenie globalne na zasoby, na przykład ograniczenie typu *cumulative* znane z systemów do szeregowania zadań.
