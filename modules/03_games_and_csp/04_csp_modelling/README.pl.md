[English](README.md) | **Polski**

# Lekcja 3.4 — Modelowanie problemów z ograniczeniami

**Core** · Wymagania: 2.5 Porównanie strategii przeszukiwania (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zapiszesz problem jako CSP: zmienne, dziedziny i ograniczenia;
- rozróżnisz ograniczenia unarne, binarne i globalne i zamienisz „wszystkie różne” na pary;
- narysujesz graf ograniczeń i powiesz, co mówi o problemie;
- policzysz, ile przypisań ma przestrzeń problemu, i wyjaśnisz, dlaczego przeszukiwanie CSP przypisuje zmienne po jednej;
- zbudujesz model dnia dostaw w magazynie, który przyjmuje poprawne harmonogramy i odrzuca błędne.

## Problem

Do magazynu przyjeżdża w ciągu dnia kilka ciężarówek. Każdą trzeba rozładować przy jednej z ramp, a rozładunek trwa od godziny do kilku godzin. Część towaru jest chłodzona i może trafić tylko na rampę z chłodzeniem. Dwie ciężarówki nie zmieszczą się naraz przy jednej rampie. Niektóre dostawy muszą się skończyć, zanim zacznie się inna, a wózek widłowy nie może pracować w dwóch miejscach jednocześnie.

Kierownik zmiany pyta tylko o jedno: czy da się ułożyć plan dnia, w którym wszystko się zgadza? Nie szuka najkrótszej drogi ani najlepszego ruchu. Każdy plan, który spełnia wszystkie warunki, jest równie dobry.

## Intuicja

W module 2 stan był czarną skrzynką: algorytm umiał go tylko rozwinąć i sprawdzić, czy to cel. Tutaj rozwiązanie składa się z wielu małych decyzji, a warunki dotyczą zwykle dwóch decyzji naraz. Gdy algorytm widzi te warunki, może odrzucić całą gałąź po pierwszym konflikcie, zamiast budować pełny plan i dopiero na końcu sprawdzać, czy jest dobry.

Dlatego najpierw trzeba problem dobrze zapisać. Ta lekcja jest o modelu, a dwie następne o tym, jak model wykorzystać.

## Model formalny

### CSP jako (X, D, C)

Problem spełniania ograniczeń (*constraint satisfaction problem*, CSP) to trzy rzeczy:

- **X** — zbiór zmiennych *X*<sub>1</sub>, …, *X*<sub>*n*</sub>;
- **D** — dla każdej zmiennej jej **dziedzina** *D*<sub>*i*</sub>, czyli wartości, które może przyjąć;
- **C** — zbiór **ograniczeń**. Każde ma postać ⟨zakres, relacja⟩: zakres to zmienne, których dotyczy, a relacja mówi, jakie kombinacje ich wartości są dozwolone.

W kursie ograniczenie zapisujemy jako `Constraint((x, y), relacja, nazwa)`, gdzie `relacja(wartość_x, wartość_y)` zwraca `True` dla dozwolonej pary:

```python
from introai.csp import CSP, Constraint

csp = CSP(
    ["X", "Y"],
    {"X": (1, 2, 3), "Y": (1, 2, 3)},
    [Constraint(("X", "Y"), lambda x, y: x < y, "X < Y")],
)
```

### Rodzaje ograniczeń

- **Unarne** dotyczą jednej zmiennej, na przykład „dostawa chłodzona tylko przy rampie z chłodzeniem”. Nie potrzebują osobnego ograniczenia, bo wystarczy od razu zawęzić dziedzinę. Klasa `CSP` w kursie przyjmuje tylko ograniczenia na dwóch zmiennych i przy próbie dodania unarnego podpowiada właśnie to.
- **Binarne** dotyczą dwóch zmiennych, na przykład „sąsiednie województwa mają różne kolory”. To z nich zbudujemy wszystkie modele w module.
- **Globalne** dotyczą dowolnie wielu zmiennych. Najczęstsze to „wszystkie różne” (*AllDiff*). Takie ograniczenie zawsze można zapisać jako zbiór ograniczeń „≠” dla każdej pary zmiennych. Lekcja 3.6 pokaże, ile się na tym traci.

Bywają też **preferencje**, czyli warunki miękkie typu „lepiej rano niż wieczorem”. Zamieniają problem spełniania ograniczeń w problem optymalizacji. W tym module ich nie ma: plan jest dobry albo zły.

### Przypisania i rozwiązania

**Przypisanie** nadaje wartości niektórym zmiennym, na przykład {*X* = 1}. Przypisanie jest:

- **częściowe**, gdy brakuje w nim jakiejś zmiennej, i **pełne**, gdy ma wszystkie;
- **spójne**, gdy nie łamie żadnego ograniczenia między przypisanymi zmiennymi.

**Rozwiązanie** to przypisanie pełne i spójne. W kodzie przypisanie to słownik, a `csp.is_solution(przypisanie)` sprawdza, czy przypisanie jest pełne, czy każda wartość należy do dziedziny swojej zmiennej i czy żadne ograniczenie nie jest złamane.

### Graf ograniczeń

Zmienne to węzły grafu, a każde ograniczenie binarne łączy krawędzią swoje dwie zmienne. Graf pokazuje, które decyzje wpływają na siebie nawzajem. Problem bez krawędzi rozpada się na niezależne kawałki, a graf pełny oznacza, że każda decyzja może kolidować z każdą inną.

## Trzy klasyczne przykłady

### Kolorowanie mapy

Szesnaście województw ma dostać kolory tak, żeby sąsiednie się różniły. Zmienne to województwa, dziedzina to kolory, a ograniczenie „≠” łączy każdą parę sąsiadów. Granic lądowych jest 34:

<!-- generated:neighbour-table example=map_4 lang=pl -->
| Województwo | Sąsiedzi |
|---|---|
| dolnośląskie (DS) | lubuskie (LB), opolskie (OP), wielkopolskie (WP) |
| kujawsko-pomorskie (KP) | łódzkie (LD), mazowieckie (MZ), pomorskie (PM), warmińsko-mazurskie (WN), wielkopolskie (WP) |
| lubelskie (LU) | mazowieckie (MZ), podkarpackie (PK), podlaskie (PD), świętokrzyskie (SK) |
| lubuskie (LB) | dolnośląskie (DS), wielkopolskie (WP), zachodniopomorskie (ZP) |
| łódzkie (LD) | kujawsko-pomorskie (KP), mazowieckie (MZ), opolskie (OP), śląskie (SL), świętokrzyskie (SK), wielkopolskie (WP) |
| małopolskie (MA) | podkarpackie (PK), śląskie (SL), świętokrzyskie (SK) |
| mazowieckie (MZ) | kujawsko-pomorskie (KP), lubelskie (LU), łódzkie (LD), podlaskie (PD), świętokrzyskie (SK), warmińsko-mazurskie (WN) |
| opolskie (OP) | dolnośląskie (DS), łódzkie (LD), śląskie (SL), wielkopolskie (WP) |
| podkarpackie (PK) | lubelskie (LU), małopolskie (MA), świętokrzyskie (SK) |
| podlaskie (PD) | lubelskie (LU), mazowieckie (MZ), warmińsko-mazurskie (WN) |
| pomorskie (PM) | kujawsko-pomorskie (KP), warmińsko-mazurskie (WN), wielkopolskie (WP), zachodniopomorskie (ZP) |
| śląskie (SL) | łódzkie (LD), małopolskie (MA), opolskie (OP), świętokrzyskie (SK) |
| świętokrzyskie (SK) | lubelskie (LU), łódzkie (LD), małopolskie (MA), mazowieckie (MZ), podkarpackie (PK), śląskie (SL) |
| warmińsko-mazurskie (WN) | kujawsko-pomorskie (KP), mazowieckie (MZ), podlaskie (PD), pomorskie (PM) |
| wielkopolskie (WP) | dolnośląskie (DS), kujawsko-pomorskie (KP), lubuskie (LB), łódzkie (LD), opolskie (OP), pomorskie (PM), zachodniopomorskie (ZP) |
| zachodniopomorskie (ZP) | lubuskie (LB), pomorskie (PM), wielkopolskie (WP) |
<!-- /generated -->

### *n* hetmanów

Na szachownicy *n* × *n* trzeba ustawić *n* hetmanów tak, żeby żadne dwa się nie atakowały. Dobry model korzysta z tego, co wiemy z góry: w każdej kolumnie stoi dokładnie jeden hetman. Zmienna *Q*<sub>*i*</sub> to kolumna *i*, a jej wartość to wiersz, w którym stoi hetman. Każda para kolumn ma jedno ograniczenie: różne wiersze i różne przekątne, czyli |*Q*<sub>*i*</sub> − *Q*<sub>*j*</sub>| ≠ |*i* − *j*|.

Każda kolumna jest powiązana z każdą, więc graf ograniczeń jest pełny. Dla czterech hetmanów:

<!-- generated:constraint-graph example=queens_4 -->
```mermaid
graph LR
    v0((0)) --- v1((1))
    v0 --- v2((2))
    v0 --- v3((3))
    v1 --- v2
    v1 --- v3
    v2 --- v3
```
<!-- /generated -->

Wybór zmiennych ma znaczenie. Przy ośmiu hetmanach model „kolumna → wiersz” ma 8<sup>8</sup> = 16 777 216 przypisań. Model, w którym wybieramy dowolne 8 pól z 64, ma ich C(64, 8) = 4 426 165 368, czyli ponad 260 razy więcej.

### Sudoku

Zmienne to 81 pól, a dziedzina pustego pola to cyfry 1–9. Pole z podpowiedzią ma dziedzinę z jedną cyfrą. Warunek gry dotyczy 27 grup: 9 wierszy, 9 kolumn i 9 kwadratów 3 × 3, w każdej z nich cyfry są różne. To 27 ograniczeń „wszystkie różne”, które zapisujemy jako pary. Każda grupa daje C(9, 2) = 36 par, razem 972. Para pól z jednego wiersza i jednego kwadratu jest jednak liczona dwa razy, podobnie para z jednej kolumny i jednego kwadratu. Takich par jest 162, więc zostaje 972 − 162 = 810 ograniczeń „≠”. Każde pole ma 20 sąsiadów: 8 w wierszu, 8 w kolumnie i 4 jeszcze w kwadracie.

## CSP jako przeszukiwanie

CSP da się rozwiązać zwykłym przeszukiwaniem z modułu 2. Stan to przypisanie częściowe, stan początkowy to przypisanie puste, a akcja nadaje wartość jednej zmiennej. Celem jest przypisanie pełne i spójne.

Weźmy *n* zmiennych z dziedzinami po *d* wartości. Jeśli na każdym poziomie wolno przypisać dowolną nieprzypisaną zmienną, na poziomie pierwszym mamy *n*·*d* gałęzi, na drugim (*n* − 1)·*d* i tak dalej. Drzewo ma wtedy *n*!·*d*<sup>*n*</sup> liści, a pełnych przypisań jest tylko *d*<sup>*n*</sup>. To samo przypisanie powstaje *n*! razy, w różnej kolejności.

Kolejność nie ma znaczenia: {*X* = 1, *Y* = 2} to to samo co {*Y* = 2, *X* = 1}. Mówimy, że CSP jest **przemienne**. Wystarczy więc na każdym poziomie drzewa przypisywać jedną, ustaloną zmienną. Drzewo ma wtedy *d*<sup>*n*</sup> liści i wszystkie rozwiązania leżą na głębokości *n*. Dlatego CSP przeszukuje się w głąb: BFS trzymałby w pamięci cały poziom, a rozwiązanie i tak jest na samym dole (porównanie strategii jest w [lekcji 2.5](../../02_search/05_comparing_strategies/README.pl.md)).

## Dzień w magazynie jako CSP

### Pięć reguł

Dzień w magazynie ma godziny otwarcia, rampy (część z chłodzeniem) i listę dostaw. Każda dostawa trwa pełną liczbę godzin, może wymagać chłodzenia i może potrzebować jednego z wózków widłowych. Plan dnia przypisuje każdej dostawie rampę i godzinę rozpoczęcia. Dostawa trwająca *d* godzin, która zaczyna się o *s*, zajmuje godziny [*s*, *s* + *d*), więc dostawa kończąca się o 10:00 i dostawa zaczynająca się o 10:00 nie kolidują.

Plan jest dobry, gdy spełnia pięć reguł:

1. **godziny:** każda dostawa zaczyna się nie wcześniej niż otwarcie i kończy nie później niż zamknięcie;
2. **chłodzenie:** dostawa chłodzona trafia na rampę z chłodzeniem. Zwykła dostawa może trafić na dowolną rampę;
3. **rampa:** dwie dostawy przy jednej rampie nie nakładają się w czasie;
4. **kolejność:** jeśli para (*a*, *b*) jest na liście kolejności, *a* kończy się nie później, niż zaczyna się *b*;
5. **wózek:** dwie dostawy, które potrzebują tego samego wózka, nie nakładają się w czasie, nawet przy różnych rampach.

Dni są zapisane w plikach `data/schedules/*.toml` i wczytuje je `DeliveryDay.from_file`. Najmniejszy, `mini`, wygląda tak:

| | |
|---|---|
| Godziny | 8:00–12:00 |
| Rampy | R1 z chłodzeniem, R2 bez chłodzenia |
| Dostawy | A: 2 h, chłodzona; B: 1 h, wózek W; C: 2 h, wózek W |
| Kolejność | A przed C |

### Model

Zmienną jest dostawa, a jej wartością para (rampa, godzina rozpoczęcia), na przykład `("R1", 8)`. Reguły dzielą się wtedy naturalnie na dwie grupy:

- **reguły 1 i 2** dotyczą jednej dostawy, więc są unarne i trafiają do dziedzin. Dziedzina dostawy to wszystkie pary (rampa, start), przy których dostawa mieści się w godzinach i stoi przy odpowiedniej rampie;
- **reguły 3–5** dotyczą dwóch dostaw, więc są binarnymi ograniczeniami. Reguła rampy łączy każdą parę dostaw, reguła wózka tylko pary z tym samym wózkiem, a reguła kolejności pary z listy.

Reguła rampy dotyczy każdej pary, więc graf ograniczeń dnia dostaw jest pełny.

Dlaczego rampa i start to jedna zmienna, a nie dwie? Gdyby rampa dostawy *a* i jej start były osobnymi zmiennymi, reguła rampy dla pary *a*, *b* mówiłaby o czterech zmiennych naraz: o dwóch rampach i dwóch startach. Takie ograniczenie nie jest binarne. Połączenie obu decyzji w jedną wartość sprowadza wszystkie reguły do par.

## Prześledź ręcznie

### Przykład rozwiązany

Dzień `small` trwa od 6:00 do 14:00 i ma trzy rampy: R1 z chłodzeniem, R2 i R3 bez chłodzenia.

| Dostawa | Czas | Chłodzona | Wózek |
|---|---|---|---|
| D1 | 2 h | tak | — |
| D2 | 3 h | tak | — |
| D3 | 2 h | tak | — |
| D4 | 3 h | nie | — |
| D5 | 2 h | nie | W1 |
| D6 | 1 h | nie | W1 |
| D7 | 2 h | nie | W1 |
| D8 | 4 h | nie | — |

Kolejność: D4 przed D6 i D1 przed D5.

**Dziedziny.**

- D1 jest chłodzona, więc stoi tylko przy R1. Trwa 2 godziny i musi skończyć się do 14:00, więc może się zacząć o 6, 7, …, 12. To 7 wartości: `("R1", 6)`, …, `("R1", 12)`.
- D4 może stanąć przy każdej z trzech ramp. Trwa 3 godziny, więc zaczyna się najpóźniej o 11. To 6 startów razy 3 rampy, czyli 18 wartości.
- Tak samo liczymy pozostałe: D2 ma 6 wartości, D3 7, D5 21, D6 24, D7 21, a D8 15.

Pełnych przypisań jest 7 · 6 · 7 · 18 · 21 · 24 · 21 · 15 = 840 157 920.

**Ograniczenia.** Reguła rampy daje 28 ograniczeń, po jednym dla każdej z C(8, 2) par. Wózek W1 potrzebny jest dostawom D5, D6 i D7, co daje 3 pary. Kolejność to 2 pary. Razem 33 ograniczenia.

**Sprawdzenie planu.** Weźmy plan D1 = (R1, 7), D2 = (R1, 9), D3 = (R1, 12), D4 = (R2, 7), D5 = (R2, 10), D6 = (R2, 13), D7 = (R3, 6), D8 = (R3, 8):

- R1: D1 zajmuje 7–9, D2 9–12, D3 12–14. Dostawy się stykają, ale nie nakładają;
- R2: D4 7–10, D5 10–12, D6 13–14. R3: D7 6–8, D8 8–12;
- kolejność: D4 kończy się o 10, a D6 zaczyna o 13. D1 kończy się o 9, a D5 zaczyna o 10;
- wózek W1: D7 6–8, D5 10–12, D6 13–14, nic się nie nakłada.

Wszystkie reguły są spełnione, więc to rozwiązanie.

### Twoja kolej

Weź dzień `mini` z tabeli powyżej.

1. Policz, ile wartości ma dziedzina każdej dostawy po uwzględnieniu reguł 1 i 2. Wpisz wyniki w `DOMAIN_SIZES`.
2. Sprawdź sześć planów. Każdy łamie co najwyżej jedną regułę. Wpisz w `VIOLATIONS` nazwę złamanej reguły: `"hours"`, `"cold"`, `"ramp"`, `"order"` albo `"forklift"`, a dla poprawnego planu `"none"`.

| Plan | A | B | C |
|---|---|---|---|
| 1 | (R1, 8) | (R1, 9) | (R2, 10) |
| 2 | (R1, 8) | (R2, 9) | (R2, 10) |
| 3 | (R1, 8) | (R2, 9) | (R2, 11) |
| 4 | (R1, 9) | (R2, 8) | (R2, 10) |
| 5 | (R2, 8) | (R1, 9) | (R1, 10) |
| 6 | (R1, 8) | (R1, 10) | (R2, 10) |

## Własności

Rozmiar przestrzeni przypisań w przykładach z tej lekcji:

| Problem | Zmienne | Ograniczenia | Pełne przypisania |
|---|---|---|---|
| mapa, 4 kolory | 16 | 34 | 4<sup>16</sup> ≈ 4,3 · 10<sup>9</sup> |
| 8 hetmanów | 8 | 28 | 8<sup>8</sup> ≈ 1,7 · 10<sup>7</sup> |
| sudoku `medium` (57 pustych pól) | 81 | 810 | 9<sup>57</sup> ≈ 2,5 · 10<sup>54</sup> |
| dzień `mini` | 3 | 5 | policz w ćwiczeniu 1 |
| dzień `small` | 8 | 33 | ≈ 8,4 · 10<sup>8</sup> |
| dzień `peak` | 16 | 127 | ≈ 2,6 · 10<sup>21</sup> |

Metoda „wygeneruj i sprawdź”, która przegląda wszystkie pełne przypisania, wystarcza na `mini`. Przy `small` sprawdzenie wszystkich przypisań zajęłoby na zwykłym laptopie około godziny, przy `peak` kilkaset milionów lat, a przy sudoku znacznie dłużej, niż istnieje Wszechświat. Lekcja 3.5 pokaże, jak przeszukiwanie z nawrotami omija prawie całą tę przestrzeń.

### Ograniczenia

- **Model układa człowiek.** Wybór zmiennych i dziedzin decyduje o tym, czy reguły da się zapisać jako ograniczenia binarne i jak duża jest przestrzeń przypisań.
- **CSP szuka przypisania spójnego, a nie najlepszego.** Gdy chcemy planu najkrótszego albo najtańszego, potrzebna jest optymalizacja, jak w opcjonalnej lekcji 4.5.
- **Reguły są twarde.** Model nie wyraża preferencji ani reguł, które wolno złamać za jakąś cenę.
- **Przestrzeń rośnie wykładniczo.** „Wygeneruj i sprawdź” wystarcza tylko na dzień `mini`. Lekcja 3.5 i opcjonalna 3.6 pokazują, jak przycinać przeszukiwanie.

## Częste błędy

1. **Ostatni możliwy start pominięty.** Dostawa trwająca *d* godzin może zacząć się o *zamknięcie* − *d* i skończyć dokładnie o zamknięciu. `range(otwarcie, zamknięcie - d)` gubi ten ostatni start.
2. **Chłodzone towary przy każdej rampie.** Dziedzina powstaje ze wszystkich ramp, bez sprawdzenia chłodzenia. Model przyjmuje wtedy plany, w których mrożonki stoją na zwykłej rampie.
3. **Styk liczony jako kolizja.** Warunek „nie nakładają się” zapisany z ostrą nierównością odrzuca dostawy, z których jedna kończy się o 10, a druga zaczyna o 10. Godziny są przedziałami półotwartymi, więc taki plan jest poprawny.
4. **Kolejność sprawdzana po starcie.** Ograniczenie kolejności sprawdza tylko, czy *a* zaczyna się przed *b*. Reguła wymaga, żeby *a* się skończyła, zanim *b* się zacznie.
5. **Odwrócona kolejność.** Para (*a*, *b*) zostaje przeczytana jako „*b* przed *a*”. Model odrzuca wtedy wszystkie poprawne plany.
6. **Wózek sprawdzany tylko przy jednej rampie.** Ograniczenie wózka porównuje godziny tylko wtedy, gdy obie dostawy stoją przy tej samej rampie. Wózek nie może jednak być w dwóch miejscach naraz.
7. **Lambda, która pamięta ostatnią dostawę.** Relacja kolejności powstaje w pętli jako `lambda x, y: x[1] + duration <= y[1]`. Lambda odczytuje `duration` dopiero przy wywołaniu, a wtedy zmienna ma wartość z ostatniego obrotu pętli. Każde ograniczenie kolejności używa więc czasu trwania dostawy z ostatniej pary na liście.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: dziedziny i reguły ręcznie

Wypełnij w `task.py` słownik `DOMAIN_SIZES` i listę `VIOLATIONS` dla dnia `mini` z sekcji „Twoja kolej”.

### Część B: model dnia dostaw

Zaimplementuj w `task.py` funkcję `delivery_csp(day)`, która zwraca `CSP` dla dowolnego dnia:

- zmienne to nazwy dostaw z `day.deliveries`, w tej kolejności;
- wartość dostawy to krotka `(nazwa rampy, godzina rozpoczęcia)`. Krotka, a nie lista, bo wartości muszą być haszowalne;
- dziedziny spełniają już reguły godzin i chłodzenia;
- reguły rampy, kolejności i wózka to ograniczenia binarne. Nazwij je `"ramp"`, `"order"` i `"forklift"`, bo komunikaty testów podają nazwę ograniczenia, które odrzuciło plan.

Z dnia odczytasz `day.opens`, `day.closes`, `day.ramps` (pola `name`, `refrigerated`), `day.deliveries` (pola `name`, `duration`, `refrigerated`, `forklift`) i `day.precedence` (pary nazw). `task.py` nie importuje `introai.csp.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/03_games_and_csp/04_csp_modelling
```

Testy sprawdzają dziedziny w trzech dniach, przyjmowanie poprawnych planów i odrzucanie planów, które łamią jedną regułę. Na końcu wzorcowy solver kursu szuka planu na Twoim modelu. Komunikaty podają dostawę, wartość i regułę, której dotyczy błąd.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Wszystkich planów.** Testy sprawdzają kilka planów poprawnych i kilka błędnych. Model, który przechodzi testy, wciąż może mylić się w przypadku, którego nikt nie sprawdził.
- **Kolejności wartości w dziedzinie.** Dziedziny są porównywane jako zbiory. Kolejność ma znaczenie dopiero dla przeszukiwania w lekcji 3.5, a przed uruchomieniem solvera testy porządkują Twój model.
- **Nazw ograniczeń.** Służą tylko komunikatom. Model z jednym wspólnym ograniczeniem na parę też przejdzie.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz uzasadnić wybór zmiennych.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak duże są przestrzenie przypisań mapy, hetmanów, sudoku i trzech dni dostaw? Ile trwa „wygeneruj i sprawdź” na `mini` i ile trwałoby na `small`?
2. Jak wyglądają plany dni `small` i `peak`, które solver znajduje na Twoim modelu?
3. Dzień `overbooked` nie ma planu. Co trzeba zmienić w magazynie, żeby go miał?

## Pytania kontrolne

1. Dlaczego rampa i godzina rozpoczęcia tworzą jedną zmienną, a nie dwie?
2. Graf ograniczeń dnia dostaw jest pełny. Co to mówi o problemie?
3. Jak dodać do modelu przerwę obiadową 12:00–13:00, w której żadna dostawa nie trwa? A warunek „D3 i D5 przy tej samej rampie”?
4. Dlaczego model „kolumna → wiersz” dla ośmiu hetmanów ma 8<sup>8</sup> przypisań, a nie C(64, 8)? Co zyskujemy?
5. Skąd w sudoku bierze się 810 ograniczeń?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: dziedziny</summary>

Dla każdej dostawy zbuduj listę par `(ramp.name, start)` w dwóch pętlach: po rampach (pomiń rampę bez chłodzenia, jeśli dostawa jest chłodzona) i po startach od `day.opens` do ostatniego, przy którym `start + duration <= day.closes`. Sprawdź wynik na dniu `mini`: liczba wartości dostawy A powinna się zgadzać z Twoją odpowiedzią z części A.

</details>

<details>
<summary>Podpowiedź 2: „nie nakładają się”</summary>

Dostawa *a* zajmuje [*x*, *x* + *d*<sub>*a*</sub>), a *b* zajmuje [*y*, *y* + *d*<sub>*b*</sub>). Nie nakładają się, gdy jedna kończy się, zanim zacznie się druga: `x + da <= y or y + db <= x`. Relacja ograniczenia rampy dostaje dwie wartości `(rampa, start)` i może zwrócić `True` od razu, jeśli rampy są różne.

</details>

<details>
<summary>Podpowiedź 3: lambda w pętli</summary>

Lambda zdefiniowana w pętli widzi zmienne z pętli dopiero w chwili wywołania, czyli ich ostatnie wartości. Jeśli relacja korzysta z czasu trwania dostawy, przekaż go jako parametr domyślny: `lambda x, y, d=a.duration: x[1] + d <= y[1]`, albo zbuduj relację w osobnej funkcji.

</details>

## Co zapamiętać

- CSP to zmienne, dziedziny i ograniczenia. Rozwiązanie to przypisanie pełne i spójne.
- Ograniczenia unarne zawężają dziedziny, a globalne można zapisać jako pary. Wybór zmiennych decyduje o tym, czy wszystkie reguły da się zapisać jako ograniczenia binarne.
- Graf ograniczeń pokazuje, które decyzje wpływają na siebie nawzajem.
- Przypisania są przemienne, więc przeszukiwanie CSP przypisuje na każdym poziomie jedną zmienną i ma *d*<sup>*n*</sup> liści zamiast *n*!·*d*<sup>*n*</sup>.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/03_games_and_csp/04_csp_modelling/](../../../solutions/03_games_and_csp/04_csp_modelling/).
- [Lekcja 3.5](../05_backtracking/README.pl.md) rozwiązuje te modele przeszukiwaniem z nawrotami: wybiera kolejność zmiennych i wartości i przycina dziedziny po każdym przypisaniu.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 6.1 (definicja CSP i przykłady).
- R. Dechter, *Constraint Processing*, Morgan Kaufmann, 2003, rozdz. 1–2.
