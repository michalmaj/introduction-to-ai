[English](README.md) | **Polski**

# Lekcja 4.5 — Algorytm genetyczny dla harmonogramu

**Opcjonalna** · Wymagania: 4.3 Optymalizacja mrowiskowa (ACO) i 3.5 Backtracking z heurystykami i forward checking (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zapiszesz harmonogram dostaw jako osobnika algorytmu genetycznego;
- zamienisz ograniczenia twarde na karę w funkcji kosztu i dobierzesz jej wagę;
- policzysz ręcznie konflikty, czekanie i koszt planu oraz dziecko krzyżowania jednostajnego;
- zaimplementujesz funkcje, z których gotowy algorytm genetyczny układa plan dnia;
- wyjaśnisz, kiedy algorytm genetyczny ma przewagę nad backtrackingiem z lekcji 3.5, a kiedy nie.

## Problem

W lekcjach 3.4 i 3.5 układałeś plan dnia w magazynie: każdej dostawie trzeba przydzielić rampę i godzinę tak, żeby spełnić wszystkie reguły. Backtracking z MRV i forward checking robił to błyskawicznie. Zwracał jednak pierwszy poprawny plan, jaki znalazł, a nie najlepszy.

W prawdziwym magazynie ciężarówki przyjeżdżają o różnych porach, a każda godzina, którą kierowca spędza pod bramą, kosztuje. Dostawa nie może zacząć się, zanim ciężarówka przyjedzie, a magazyn chce, żeby łączne **czekanie** było jak najkrótsze. Na dniu `rush` (dwanaście ciężarówek, większość rano) pierwszy plan z backtrackingu każe ciężarówkom czekać łącznie 21 godzin, a da się zejść do 9.

Problem ma więc dwie warstwy: **ograniczenia twarde** (plan musi być poprawny) i **cel** (wśród poprawnych planów chcemy ten z najkrótszym czekaniem). Backtracking świetnie radzi sobie z pierwszą, a algorytm genetyczny może pomóc w drugiej.

## Intuicja

Algorytm genetyczny z lekcji 4.2 potrzebuje trzech rzeczy: zapisu osobnika, funkcji oceny i operatorów. Plan dnia zapisujemy po prostu jako słownik: dla każdej dostawy para (rampa, godzina rozpoczęcia). To jeden gen na dostawę.

Kłopot sprawiają ograniczenia. Krzyżowanie dwóch poprawnych planów często daje plan niepoprawny: dwie dostawy na tej samej rampie o tej samej godzinie. Moglibyśmy takie plany odrzucać, ale wtedy przez długi czas nie mielibyśmy w ogóle poprawnych osobników. Zamiast tego pozwalamy planom łamać reguły i doliczamy **karę** za każde złamanie. Plan z konfliktami jest wtedy po prostu bardzo drogi, a selekcja sama go odsiewa.

## Model formalny i pseudokod

### Przyjazdy i czekanie

Każda dostawa ma godzinę przyjazdu ciężarówki *a*. Dzień bez przyjazdów (jak dni z lekcji 3.4) traktujemy tak, jakby każda ciężarówka przyjechała w chwili otwarcia. W pakiecie podaje ją `day.arrival(delivery)`. Dostawa o czasie trwania *d* zaczęta o *s* zajmuje godziny [*s*, *s* + *d*), tak jak w lekcji 3.4. **Czekanie** planu to suma *s* − *a* po wszystkich dostawach.

### Ustawienia dopuszczalne i konflikty

Reguły z lekcji 3.4 dzielimy na dwie grupy.

- **Reguły jednej dostawy:** godziny pracy (*s* ≥ otwarcie, *s* + *d* ≤ zamknięcie), chłodnia (dostawa chłodnicza tylko na rampie chłodzonej) i przyjazd (*s* ≥ *a*). Dla każdej dostawy wypisujemy wszystkie pary (rampa, godzina), które je spełniają. To jej **ustawienia dopuszczalne**, czyli dziedzina z lekcji 3.4. Losowe plany i mutacje wybierają tylko z nich, więc tych reguł nigdy nie łamią.
- **Reguły par dostaw:** rampa (dwie dostawy na jednej rampie nie mogą się nakładać), wózek (dwie dostawy z tym samym wózkiem nie mogą się nakładać, nawet na różnych rampach) i kolejność (pierwsza dostawa z pary musi skończyć się, zanim zacznie się druga). Te reguły plan może łamać. Każde złamanie to jeden **konflikt**: liczymy go raz na parę i regułę.

Przedziały są półotwarte. Dostawa, która kończy się o 10, i dostawa, która zaczyna się o 10, nie nakładają się.

### Koszt z karą

Koszt planu to

koszt = *w* · konflikty + czekanie,

gdzie *w* to **waga kary**. Algorytm minimalizuje koszt. Waga decyduje, ile godzin czekania warto „zapłacić”, żeby usunąć jeden konflikt. Przy *w* = 1 konflikt kosztuje tyle co godzina czekania, więc algorytm chętnie łamie reguły, jeśli dzięki temu ciężarówki czekają krócej. Przy bardzo dużym *w* każdy plan z konfliktem jest gorszy od każdego poprawnego, ale różnice w czekaniu stają się wtedy mało widoczne na tle kary. Eksperyment 3 pokazuje oba skrajne przypadki.

### Krzyżowanie i mutacja

- **Krzyżowanie jednostajne** (*uniform crossover*): dziecko bierze gen każdej dostawy od jednego z rodziców, każdego z prawdopodobieństwem ½. W przeciwieństwie do tras z lekcji 4.2 tu nie ma problemu z permutacją: każdy gen jest niezależny, więc dziecko zawsze jest poprawnie zapisanym planem (choć może mieć konflikty).
- **Mutacja:** każda dostawa z prawdopodobieństwem `rate` dostaje nowe, losowe ustawienie dopuszczalne.

Oba operatory tworzą nowy słownik. Rodzice zostają w populacji bez zmian, bo jeden z nich może być elitą.

### Pseudokod

Pętla algorytmu genetycznego jest gotowa w `task.py`. Ćwiczyłeś ją w lekcji 4.2:

```text
function GENETIC-ALGORITHM(day, rng, size, generations, rate, w, k)
    population ← size schedules from RANDOM-SCHEDULE(day, rng)
    costs ← COST(day, s, w) for each schedule s
    history ← [min(costs)]
    repeat generations times
        children ← [the cheapest schedule]                       ▷ elitism
        while |children| < size do
            a, b ← the cheapest of k schedules drawn with rng, twice
            append MUTATE(day, CROSSOVER(a, b, rng), rng, rate) to children
        population ← children;  costs ← COST of each
        append min(costs) to history
    return the cheapest schedule, history
```

Ty piszesz funkcje, z których ta pętla korzysta:

```text
function PLACEMENTS(day, delivery)       ▷ ramps in file order, then hours ascending
    return every (ramp, s) with s ≥ ARRIVAL(delivery), s + duration ≤ closes,
           and a refrigerated ramp if the delivery is refrigerated

function CONFLICTS(day, schedule)
    count ← 0
    for each pair of deliveries (a, b):
        if same ramp and [s_a, s_a + d_a) overlaps [s_b, s_b + d_b) then count ← count + 1
        if a and b need the same forklift (not None) and they overlap then count ← count + 1
    for each precedence pair (first, second):
        if s_first + d_first > s_second then count ← count + 1
    return count

function COST(day, schedule, w) = w · CONFLICTS(day, schedule) + WAITING(day, schedule)
```

### Czego algorytm genetyczny nie potrafi

- **Dowieść, że planu nie ma.** Na dniu `overbooked` (lekcja 3.4) algorytm utyka na jednym konflikcie. Nie wie, czy plan istnieje i jeszcze go nie znalazł, czy nie istnieje wcale. Backtracking przegląda przestrzeń systematycznie, więc to wie.
- **Zagwarantować poprawności.** Nawet przy dużej karze wynik może mieć konflikt, jeśli budżet był za mały. Plan trzeba na końcu sprawdzić.
- **Zastąpić propagacji tam, gdzie ograniczeń jest dużo.** Na dniu `peak`, gdzie wszystkie rampogodziny są zajęte, krzyżowanie dwóch prawie poprawnych planów rzadko daje plan poprawny. Algorytm często kończy z jednym konfliktem, a backtracking z forward checking znajduje plan od razu.

Przewaga algorytmu genetycznego pojawia się wtedy, gdy poprawnych planów jest wiele, a my szukamy wśród nich najlepszego. Tak jest na dniu `rush`.

## Prześledź ręcznie

### Przykład rozwiązany

Dzień `mini` z lekcji 3.4 z godzinami przyjazdów. Plan, waga kary 10:

<!-- generated:schedule-table example=schedule_worked lang=pl -->
Dzień: otwarcie 8, zamknięcie 12; rampy R1 (chłodzona), R2; kolejność: A przed C. Waga 10.

| Dostawa | Czas | Chłodnicza | Wózek | Przyjazd | Rampa | Start | Koniec | Czekanie |
|---|---|---|---|---|---|---|---|---|
| A | 2 | tak | — | 8 | R1 | 8 | 10 | 0 |
| B | 1 | nie | W | 9 | R2 | 9 | 10 | 0 |
| C | 2 | nie | W | 8 | R2 | 9 | 11 | 1 |

Konflikty:

- rampa R2: B [9, 10) i C [9, 11);
- wózek W: B [9, 10) i C [9, 11);
- kolejność A → C: A kończy się o 10, C zaczyna o 9.

Koszt = 10 · 3 + 1 = 31.
<!-- /generated -->

B i C stoją na tej samej rampie i nakładają się w godzinach [9, 10), więc to konflikt rampy. Mają też ten sam wózek W, więc to drugi konflikt, choć chodzi o tę samą parę. Trzeci konflikt to kolejność: A musi skończyć się przed C, a kończy się o 10, gdy C zaczyna o 9.

### Twoja kolej

**Koszt planu.** Ten sam dzień, inny plan:

<!-- generated:schedule-table example=schedule_exercise lang=pl show=inputs -->
Dzień: otwarcie 8, zamknięcie 12; rampy R1 (chłodzona), R2; kolejność: A przed C. Waga 10.

| Dostawa | Czas | Chłodnicza | Wózek | Przyjazd | Rampa | Start |
|---|---|---|---|---|---|---|
| A | 2 | tak | — | 8 | R1 | 9 |
| B | 1 | nie | W | 9 | R2 | 9 |
| C | 2 | nie | W | 8 | R2 | 10 |
<!-- /generated -->

Policz konflikty, czekanie i koszt (waga 10). Wpisz je w `CONFLICTS`, `WAITING` i `COST`.

**Dziecko krzyżowania.** Rodzic P to plan z poprzedniego ćwiczenia, a rodzic Q to inny plan. Dla każdej dostawy wylosowano liczbę:

<!-- generated:schedule-table example=crossover_exercise lang=pl show=inputs -->
Gen dostawy pochodzi od P, gdy wylosowana liczba jest mniejsza niż 0,5, a w przeciwnym razie od Q. Waga 10.

| Dostawa | P | Q | Losowanie |
|---|---|---|---|
| A | (R1, 9) | (R1, 8) | 0,7 |
| B | (R2, 9) | (R2, 11) | 0,2 |
| C | (R2, 10) | (R1, 10) | 0,5 |
<!-- /generated -->

Wpisz dziecko w `CHILD` (na przykład `{"A": ("R1", 8), ...}`), a jego koszt przy wadze 10 w `CHILD_COST`.

## Własności

| | Algorytm genetyczny z karą |
|---|---|
| Pokolenie | tyle ocen kosztu, ile planów w populacji |
| Pamięć | cała populacja planów |
| Koniec | po zadanej liczbie pokoleń |
| Poprawność wyniku | niegwarantowana; zależy od wagi kary i budżetu |
| Optymalność | nie |
| Dowód, że planu nie ma | nie |

W wersji wzorcowej populacja 100 planów przez 200 pokoleń na dniu `rush` to około 0,2 s.

### Ograniczenia

- **Brak gwarancji.** Algorytm genetyczny nie dowodzi, że planu nie ma, i nie gwarantuje, że znaleziony plan spełnia wszystkie reguły.
- **Wagę kary trzeba dobrać.** Za mała pozwala łamać reguły, za duża zasłania cel.
- **Wynik zależy od losowania.** Różne ziarna dają różne plany, więc porównuje się wyniki wielu uruchomień.
- **Gdy poprawnych planów jest mało, lepszy jest backtracking.** Algorytm genetyczny ma przewagę, gdy poprawnych planów jest wiele, a szukamy wśród nich najlepszego.

## Częste błędy

1. **Start przed przyjazdem ciężarówki.** Ustawienia dopuszczalne zaczynają się od otwarcia magazynu zamiast od przyjazdu. Plan wygląda wtedy świetnie, bo nikt nie czeka, ale dostawy zaczynają się, zanim ciężarówka przyjedzie.
2. **Chłodnia na zwykłej rampie.** Ustawienia dopuszczalne dostawy chłodniczej obejmują wszystkie rampy.
3. **Styk to nie nakładanie.** Porównanie `<=` zamiast `<` liczy jako konflikt dostawy, z których jedna kończy się o 10, a druga zaczyna o 10. Algorytm odrzuca wtedy poprawne plany.
4. **Zapomniane wózki.** Konflikty pomijają regułę wózka. Dwie dostawy z tym samym wózkiem na różnych rampach w tej samej godzinie przechodzą bez kary.
5. **Czekanie od rana.** Czekanie liczone jest od otwarcia magazynu, a nie od przyjazdu. Ciężarówka, która przyjechała o 12 i zaczęła o 12, „czeka” wtedy sześć godzin.
6. **Kara bez wagi.** Koszt to konflikty + czekanie, bez mnożenia przez wagę. Jeden konflikt kosztuje wtedy tyle co godzina czekania i algorytm woli łamać reguły.
7. **Rodzic zmieniony w miejscu.** Krzyżowanie wpisuje geny drugiego rodzica do słownika pierwszego i go zwraca. Rodzic w populacji zamienia się w dziecko, choć jego koszt policzono wcześniej.
8. **Mutacja, która ignoruje prawdopodobieństwo.** Każda dostawa dostaje nowe ustawienie, niezależnie od `rate`. Każde dziecko jest wtedy w praktyce losowym planem.
9. **Mutacja rodzica.** Mutacja zmienia słownik, który dostała, i go zwraca. W gotowej pętli `mutate` dostaje dziecko świeżo zbudowane przez krzyżowanie, więc nic się nie psuje, ale tylko dlatego, że krzyżowanie tworzy nowy słownik. Funkcja, która zmienia swój argument, psuje populację, gdy tylko ktoś wywoła ją na jednym z jej planów.
10. **Brak wózka to nie wspólny wózek.** Porównanie `a.forklift == b.forklift` daje `True` także dla dwóch dostaw, które w ogóle nie potrzebują wózka, bo `None == None`. Konfliktów wychodzi wtedy za dużo, a poprawne plany wyglądają na niepoprawne.
11. **Losowość z modułu `random`.** Losowe plany, krzyżowanie albo mutacja korzystają z funkcji modułu `random` zamiast z metod `rng`. Uruchomienie z tym samym ziarnem daje wtedy za każdym razem co innego.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: koszt i dziecko ręcznie

Wypełnij w `task.py` stałe `CONFLICTS`, `WAITING`, `COST`, `CHILD` i `CHILD_COST` według sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` siedem funkcji:

- `placements(day, delivery)`: lista ustawień dopuszczalnych (rampa, godzina);
- `random_schedule(day, rng)`: plan, w którym każda dostawa ma ustawienie wybrane przez `rng.choice` z jej ustawień dopuszczalnych;
- `waiting(day, schedule)`: suma start − przyjazd;
- `conflicts(day, schedule)`: liczba złamań reguł rampy, wózka i kolejności, liczona raz na parę i regułę; dostawa, która nie potrzebuje wózka, ma `forklift` równe `None` i z nikim wózka nie dzieli;
- `cost(day, schedule, weight)`: waga · konflikty + czekanie;
- `crossover(a, b, rng)`: nowy plan, każdy gen od `a` albo `b` z prawdopodobieństwem ½;
- `mutate(day, schedule, rng, rate)`: nowy plan, każda dostawa z prawdopodobieństwem `rate` w nowym, losowym ustawieniu dopuszczalnym.

Funkcja `genetic_algorithm` na końcu pliku jest gotowa i z nich korzysta: nie zmieniaj jej. Nie zmieniaj też planów, które dostajesz, tylko twórz nowe słowniki. Każdy losowy wybór rób przez `rng`.

Testy sprawdzają `placements`, `waiting`, `conflicts` i `cost` dokładnie, a krzyżowanie i mutację przez ich własności na wielu ziarnach. Na koniec uruchamiają gotowy algorytm z Twoimi funkcjami na dniu `rush`: w co najmniej 8 ziarnach na 10 musi znaleźć poprawny plan z czekaniem co najwyżej 13 godzin.

`task.py` nie importuje `introai.optimize.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/05_ga_for_scheduling
```

Zacznij od `placements`, `waiting` i `conflicts`, które nie korzystają z losowości.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Kolejności ustawień dopuszczalnych.** Testy porównują je jako zbiory.
- **Doboru wagi kary.** Uruchomienie algorytmu w testach używa wagi 10. Jak waga zmienia wynik, pokazuje eksperyment 3.
- **Szybkości.** Wolny kod przejdzie, ale eksperymenty w notebooku będą trwały długo.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego na dniu `overbooked` algorytm genetyczny nie znajdzie planu i nie wie dlaczego.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.optimize.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak algorytm genetyczny radzi sobie z samą wykonalnością na dniach `small`, `peak` i `overbooked`?
2. Ile czekania daje plan z backtrackingu, a ile plany algorytmu genetycznego na dniu `rush`?
3. Jak waga kary wpływa na poprawność i czekanie?
4. Twoja kolej: co się zmienia, gdy cel jest inny?

## Pytania kontrolne

1. Dlaczego reguły godzin, chłodni i przyjazdu wbudowujemy w ustawienia dopuszczalne, a reguły rampy, wózka i kolejności zamieniamy na karę?
2. Przy wadze 1 algorytm nie znalazł poprawnego planu w żadnym ziarnie. Wyjaśnij to na przykładzie: ile kosztuje plan z jednym konfliktem, a ile poprawny?
3. Na dniu `overbooked` algorytm genetyczny skończył z jednym konfliktem. Co możesz powiedzieć o tym dniu, a czego nie?
4. Backtracking z lekcji 3.5 znalazł plan z czekaniem 21. Jak zmienić backtracking, żeby szukał planu z najmniejszym czekaniem? Ile by to kosztowało?
5. Kiedy wybrałbyś do układania planu algorytm genetyczny, a kiedy backtracking?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: ustawienia dopuszczalne</summary>

To dwie pętle: po rampach (pomiń rampy niechłodzone, jeśli dostawa jest chłodnicza) i po godzinach od `day.arrival(delivery)` do `day.closes - delivery.duration` włącznie.

</details>

<details>
<summary>Podpowiedź 2: nakładanie się przedziałów</summary>

Przedziały [*s*<sub>1</sub>, *e*<sub>1</sub>) i [*s*<sub>2</sub>, *e*<sub>2</sub>) nakładają się dokładnie wtedy, gdy *s*<sub>1</sub> < *e*<sub>2</sub> i *s*<sub>2</sub> < *e*<sub>1</sub>. Przejdź po wszystkich parach dostaw (`for i, a in enumerate(...)` i `for b in ...[i + 1:]`), a dla każdej pary sprawdź osobno rampę i wózek.

</details>

<details>
<summary>Podpowiedź 3: algorytm nie znajduje poprawnego planu</summary>

Sprawdź po kolei: czy `cost` mnoży konflikty przez wagę; czy `mutate` zmienia dostawę tylko z prawdopodobieństwem `rate`; czy krzyżowanie i mutacja tworzą nowe słowniki, zamiast zmieniać rodzica (elita musi przetrwać bez zmian); czy dwie dostawy bez wózka (`forklift` to `None`) nie liczą się jako konflikt wózka.

</details>

## Co zapamiętać

- Plan dnia można zapisać jako osobnika: jeden gen (rampa, godzina) na dostawę.
- Reguły jednej dostawy wbudowujemy w ustawienia dopuszczalne, a reguły par zamieniamy na karę: koszt = waga · konflikty + cel.
- Waga kary to parametr: za mała pozwala łamać reguły, za duża zasłania cel.
- Algorytm genetyczny nie dowodzi, że planu nie ma, i nie gwarantuje poprawności. Backtracking robi jedno i drugie, ale nie optymalizuje celu.
- Algorytm genetyczny ma przewagę, gdy poprawnych planów jest wiele, a my szukamy wśród nich najlepszego.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/05_ga_for_scheduling/](../../../solutions/04_nature_inspired/05_ga_for_scheduling/).
- Lekcja opcjonalna [4.6](../06_boids/README.pl.md) pokazuje, jak z reguł lokalnych powstaje porządek we flocie robotów, a [4.7](../07_metaphor_zoo/README.pl.md) patrzy krytycznie na metody „inspirowane naturą”.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 4.1.4 (algorytmy ewolucyjne) i 6 (problemy z ograniczeniami).
- A. E. Eiben, J. E. Smith, *Introduction to Evolutionary Computing*, 2nd ed., Springer, 2015, rozdz. 13 (problemy z ograniczeniami).
- C. A. Coello Coello, *Theoretical and numerical constraint-handling techniques used with evolutionary algorithms: a survey of the state of the art*, Computer Methods in Applied Mechanics and Engineering 191(11–12), 2002, s. 1245–1287.
- G. Syswerda, *Uniform crossover in genetic algorithms*, w: *Proceedings of the Third International Conference on Genetic Algorithms*, 1989, s. 2–9.
