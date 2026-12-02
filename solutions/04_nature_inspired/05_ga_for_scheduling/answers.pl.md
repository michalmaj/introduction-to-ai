[English](answers.md) | **Polski**

# Lekcja 4.5 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/05_ga_for_scheduling/README.pl.md).

## Część A

Odpowiedź:

```python
CONFLICTS = 1
WAITING = 3
COST = 13
CHILD = {"A": ("R1", 8), "B": ("R2", 9), "C": ("R1", 10)}
CHILD_COST = 2
```

**Koszt planu:**

<!-- generated:schedule-table example=schedule_exercise lang=pl -->
Dzień: otwarcie 8, zamknięcie 12; rampy R1 (chłodzona), R2; kolejność: A przed C. Waga 10.

| Dostawa | Czas | Chłodnicza | Wózek | Przyjazd | Rampa | Start | Koniec | Czekanie |
|---|---|---|---|---|---|---|---|---|
| A | 2 | tak | — | 8 | R1 | 9 | 11 | 1 |
| B | 1 | nie | W | 9 | R2 | 9 | 10 | 0 |
| C | 2 | nie | W | 8 | R2 | 10 | 12 | 2 |

Konflikty:

- kolejność A → C: A kończy się o 11, C zaczyna o 10.

Koszt = 10 · 1 + 3 = 13.
<!-- /generated -->

B kończy się o 10, a C zaczyna o 10 na tej samej rampie R2 i z tym samym wózkiem W. Przedziały [9, 10) i [10, 12) tylko się stykają, więc to nie konflikt. Jedyny konflikt to kolejność: A kończy się o 11, a dostawa C miała zacząć się po A, o 10.

**Dziecko krzyżowania:**

<!-- generated:schedule-table example=crossover_exercise lang=pl -->
Gen dostawy pochodzi od P, gdy wylosowana liczba jest mniejsza niż 0,5, a w przeciwnym razie od Q. Waga 10.

| Dostawa | P | Q | Losowanie | Od | Dziecko |
|---|---|---|---|---|---|
| A | (R1, 9) | (R1, 8) | 0,7 | Q | (R1, 8) |
| B | (R2, 9) | (R2, 11) | 0,2 | P | (R2, 9) |
| C | (R2, 10) | (R1, 10) | 0,5 | Q | (R1, 10) |

Konflikty: brak.

Koszt = 10 · 0 + 2 = 2.
<!-- /generated -->

Dziecko nie ma konfliktów: A na R1 kończy się o 10, a C na R1 zaczyna się o 10, więc się stykają i kolejność jest zachowana. Czeka tylko ciężarówka C, dwie godziny (przyjechała o 8). Dziecko jest lepsze od obojga rodziców: z dwóch planów z konfliktami powstał plan poprawny.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `crossover` i `mutate` budują nowe słowniki, a `conflicts` przechodzi po wszystkich parach dostaw i osobno sprawdza rampę, wózek oraz kolejność.

Alternatywy:

- [crossover_with_choice.py](alternatives/crossover_with_choice.py) wybiera rodzica dla każdego genu przez `rng.choice((a, b))`.
- [conflicts_by_sweep.py](alternatives/conflicts_by_sweep.py) grupuje dostawy według rampy i według wózka, a nakładanie sprawdza wewnątrz grup na posortowanych przedziałach.
- [placements_by_filtering.py](alternatives/placements_by_filtering.py) wypisuje wszystkie pary (rampa, godzina), a potem odrzuca te, które łamią reguły.

## Pytania kontrolne

### 1. Dlaczego dwa rodzaje reguł traktujemy inaczej

Reguły godzin, chłodni i przyjazdu dotyczą jednej dostawy, więc da się je spełnić przy wyborze jej genu: wystarczy losować tylko spośród ustawień dopuszczalnych. Wtedy żaden plan, losowy, skrzyżowany ani zmutowany, ich nie złamie, a kara jest niepotrzebna. Reguły rampy, wózka i kolejności zależą od dwóch genów naraz. Dobry gen jednej dostawy może kolidować z genem innej, a krzyżowanie składa geny od różnych rodziców, więc nie da się ich zagwarantować przez niezależny wybór genów. Dlatego zostają jako kara.

Dobra odpowiedź zawiera:

- podział na reguły jednej dostawy i reguły par;
- spostrzeżenie, że pierwsze da się spełnić „z konstrukcji”;
- wyjaśnienie, dlaczego krzyżowanie psuje drugie.

### 2. Waga 1

Przy wadze 1 jeden konflikt kosztuje tyle co godzina czekania. Najlepszy poprawny plan na dniu `rush` ma czekanie 9, więc kosztuje 9. Plan, w którym dostawy zaczynają się od razu po przyjeździe, ale łamią kilka reguł, może kosztować mniej: w eksperymencie 3 przy wadze 1 algorytm kończył z 4–6 konfliktami i czekaniem 0–1, czyli z kosztem 4–7. Dla algorytmu takie plany są po prostu lepsze. Waga musi być na tyle duża, żeby usunięcie konfliktu opłacało się bardziej niż kilka godzin czekania.

Dobra odpowiedź zawiera:

- porównanie kosztu planu z konfliktami i planu poprawnego;
- dane z eksperymentu 3 albo własny przykład;
- wniosek o doborze wagi.

### 3. Jeden konflikt na dniu `overbooked`

Można powiedzieć tylko tyle, że algorytm nie znalazł poprawnego planu. Nie wynika z tego, że planu nie ma, bo algorytm genetyczny nie przegląda przestrzeni systematycznie i mógł go po prostu nie trafić. Wiemy, że planu nie ma, dzięki backtrackingowi z lekcji 3.5, który przejrzał wszystkie możliwości z obcinaniem. Z treści dnia widać też powód: dostawy chłodnicze trwają łącznie 9 godzin, a jedyna rampa chłodzona pracuje 8 godzin.

Dobra odpowiedź zawiera:

- rozróżnienie „nie znalazł” i „nie istnieje”;
- kompletność backtrackingu jako źródło dowodu;
- przyczynę niewykonalności (opcjonalnie).

### 4. Backtracking, który szuka najmniejszego czekania

Trzeba zamienić „zwróć pierwsze rozwiązanie” na „przejrzyj wszystkie i zapamiętaj najlepsze”, a żeby to było wykonalne, obcinać gałęzie: jeśli czekanie już przydzielonych dostaw jest co najmniej takie jak najlepszy znaleziony plan, dalej nie ma po co schodzić. To przeszukiwanie z ograniczeniem (*branch and bound*). Pomaga też próbowanie najwcześniejszych godzin najpierw, bo szybko daje dobry plan i mocne obcinanie. W notebooku taka funkcja znajduje optimum dnia `rush` (9) w około 0,1 s. Koszt rośnie jednak wykładniczo z liczbą dostaw. Przy kilkudziesięciu dostawach nawet z obcinaniem przeszukiwanie może trwać godzinami, a algorytm genetyczny nadal działa w ułamku sekundy.

Dobra odpowiedź zawiera:

- zapamiętywanie najlepszego planu i obcinanie po czekaniu;
- uwagę o kolejności próbowanych wartości;
- wykładniczy koszt przy dużych dniach.

### 5. Kiedy który algorytm

Backtracking, gdy chodzi o samą poprawność: gdy plan po prostu ma istnieć, gdy ograniczenia są ciasne (dzień `peak`) albo gdy trzeba wiedzieć, że planu nie ma (dzień `overbooked`). Algorytm genetyczny, gdy poprawnych planów jest wiele, a liczy się cel, taki jak czekanie, i gdy dzień jest za duży na dokładne przeszukiwanie z ograniczeniem. Często dobrze działa połączenie: backtracking daje poprawny plan na start, a algorytm genetyczny albo przeszukiwanie lokalne go poprawia.

Dobra odpowiedź zawiera:

- co najmniej jedną sytuację dla każdej metody;
- argument o dowodzie niewykonalności;
- argument o celu i rozmiarze problemu.

## Twoja kolej z notebooka

Na dniu `rush` plany optymalizowane pod koszt „czekanie chłodni liczy się potrójnie” mają tak samo krótkie czekanie chłodni (3 godziny) jak plany optymalizowane pod zwykłe czekanie, a łączne czekanie nieraz dłuższe. Mniej się nie da: jedyna rampa chłodzona przed 10 obsługuje D3 (przyjazd 7, 3 godziny), więc D1 albo D2 musi czekać. Najlepiej, gdy D2 (1 godzina) wchodzi o 10, a D1 czeka do 11. Nowy cel ma tu niewiele do poprawienia: przy zwykłym czekaniu chłodnie czekały 3 godziny w czterech ziarnach na pięć i 4 w jednym, a przy nowym celu 3 we wszystkich.

Cel „jak najwcześniej skończyć dzień” przyjmuje na tym dniu prawie zawsze wartość 14 albo 15. Taki płaski koszt nie odróżnia lepszych planów od gorszych, więc selekcja nie ma się czego uczepić. Lepiej łączyć go z celem, który zmienia się przy małych zmianach planu, na przykład z czekaniem.

## Pomiary z notebooka

Wersja wzorcowa, populacja 100, 200 pokoleń, mutacja 0,1, ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Sama wykonalność (waga 1000), konflikty w 5 ziarnach: `small` / `peak` / `overbooked` | 0 we wszystkich / 0 w jednym, 1 w czterech / 1 we wszystkich |
| Backtracking z MRV i FC: `small` / `peak` / `overbooked` | plan od razu / plan od razu / dowód, że planu nie ma |
| `rush`: czekanie planu z backtrackingu | 21 |
| `rush`: GA, waga 10, 10 ziaren | wszystkie poprawne; czekanie 9 (6 razy), 10 (3 razy), 12 |
| `rush`: najmniejsze możliwe czekanie (branch and bound) | 9 |
| Waga 1 / 3 / 10 / 30: plany poprawne na 10 | 0 / 7 / 10 / 10 |
| Waga 3 / 10 / 30: czekanie poprawnych planów | 9–10 / 9–12 / 9–14 |
