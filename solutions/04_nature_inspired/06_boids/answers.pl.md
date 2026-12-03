[English](answers.md) | **Polski**

# Lekcja 4.6 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/06_boids/README.pl.md).

## Część A

Odpowiedź:

```python
NEIGHBOURS = [1, 2, 3]
SEPARATION = [0.0, -2.0]
ALIGNMENT = [0.1, -0.1]
COHESION = [0.0, -0.5]
NEW_VELOCITY = [0.212, -0.212]
POLARIZATION = 0.5
```

<!-- generated:boids-table example=boids_exercise lang=pl -->
Hala 20 × 12 m zamknięta w pętlę. Robot widzi na 3 m, przestrzeń osobista ma 1 m. Wagi: separacja 0,1, wyrównanie 0,5, spójność 0,2. Prędkość od 0,1 do 0,3 m na krok.

| Robot | Położenie | Prędkość | Przesunięcie od M | Odległość | M go widzi? | W przestrzeni osobistej? |
|---|---|---|---|---|---|---|
| M | (19; 6) | (0,2; 0,1) | | | | |
| P | (1; 6) | (0,4; 0) | (2; 0) | 2 | tak | nie |
| Q | (19; 6,5) | (0,1; 0,2) | (0; 0,5) | 0,5 | tak | tak |
| R | (17; 4) | (0,4; −0,2) | (−2; −2) | 2,828 | tak | nie |
| T | (15; 6) | (−0,3; 0) | (−4; 0) | 4 | nie | nie |

- Separacja: Q: −(0; 0,5) / 0,25 = (0; −2). Razem (0; −2).
- Wyrównanie: średnia prędkość widzianych robotów (0,3; 0) minus prędkość M (0,2; 0,1) = (0,1; −0,1).
- Spójność: średnie przesunięcie do widzianych robotów = (0; −0,5).
- Po sterowaniu: (0,2; 0,1) + 0,1 · separacja + 0,5 · wyrównanie + 0,2 · spójność = (0,25; −0,25), prędkość 0,354.
- Prędkość 0,354 przekracza 0,3, więc skracamy wektor do tej długości: nowa prędkość M to (0,2121; −0,2121).
<!-- /generated -->

Robot P stoi przy lewej ścianie, ale w pętli jest od M tylko o 2 m: przesunięcie przez ścianę to (2; 0), a nie (−18; 0). Robot T jest o 4 m, więc M go nie widzi. Tylko Q jest w przestrzeni osobistej M i tylko on odpycha. Po sterowaniu prędkość wynosi 0,354 m na krok, więcej niż limit 0,3, więc skracamy wektor (0,25; −0,25) do długości 0,3, nie zmieniając kierunku.

<!-- generated:boids-table example=polarization_exercise lang=pl -->
| Robot | Prędkość | Szybkość | Kierunek |
|---|---|---|---|
| 1 | (0,3; 0) | 0,3 | (1; 0) |
| 2 | (0; 0,2) | 0,2 | (0; 1) |
| 3 | (0,1; 0) | 0,1 | (1; 0) |
| 4 | (0; −0,4) | 0,4 | (0; −1) |

Suma kierunków (2; 0), jej długość 2, polaryzacja 2 / 4 = 0,5.
<!-- /generated -->

Dwa roboty jadą na wschód, jeden na północ i jeden na południe. Kierunki na północ i na południe się znoszą, a dwa na wschód dają sumę (2; 0). Szybkości nie mają znaczenia: robot 3 jest trzy razy wolniejszy od robota 1, a liczy się tak samo.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `step` najpierw liczy wszystkie nowe prędkości z niezmienionej floty, a potem buduje nową listę robotów przez `hall.move`.

Alternatywy:

- [neighbours_by_squared_distance.py](alternatives/neighbours_by_squared_distance.py) porównuje kwadrat odległości z kwadratem promienia i nie liczy pierwiastka.
- [polarization_from_angles.py](alternatives/polarization_from_angles.py) zamienia każdą prędkość na kąt i dodaje jego cosinus i sinus.
- [step_from_a_snapshot.py](alternatives/step_from_a_snapshot.py) zapamiętuje kopię floty sprzed kroku i czyta tylko z niej, podmieniając roboty w drugiej liście jeden po drugim.

## Pytania kontrolne

### 1. Robot wśród własnych sąsiadów

Gdyby robot widział siebie, jego własna prędkość weszłaby do średniej prędkości sąsiadów, a przesunięcie (0; 0) do średniej przesunięć. Średnia przesunęłaby się w stronę samego robota, więc wyrównanie i spójność byłyby słabsze: przy *k* widzianych sąsiadach zostałoby im dokładnie *k* / (*k* + 1) siły. Przy jednym sąsiedzie to połowa siły. Separacja by się nie zmieniła, bo robot w tym samym miejscu jest pomijany.

Dobra odpowiedź zawiera:

- co trafia do obu średnich;
- osłabienie reguł (najmocniejsze przy niewielu sąsiadach);
- uwagę, że separacji to nie dotyczy.

### 2. Dlaczego |*d*|<sup>2</sup>

Wektor −*d* / |*d*|<sup>2</sup> ma kierunek od sąsiada i długość 1 / |*d*|. Im bliżej sąsiad, tym mocniej odpycha, a przy zbliżaniu się do zera siła rośnie bez ograniczeń. To działa jak zderzak, który twardnieje, gdy się zbliżamy. Gdyby każdy sąsiad w przestrzeni osobistej odpychał tak samo (wektor jednostkowy −*d* / |*d*|), robot na 0,9 m i robot na 0,1 m dawałyby ten sam wkład. Słaba separacja przegrywałaby wtedy ze spójnością i roboty częściej by się stykały. Wersja −*d* jest jeszcze gorsza: bliski sąsiad odpycha słabiej niż daleki.

Dobra odpowiedź zawiera:

- długość wkładu 1 / |*d*|;
- skutek: siła rośnie przy zbliżaniu;
- porównanie z równym odpychaniem i jego konsekwencję dla zderzeń.

### 3. Polaryzacja 0,56

To ziarno 1. Po 300 krokach flota tworzy dwie grupy: 14 i 26 robotów. Każda z nich jest uporządkowana (polaryzacja wewnątrz grupy 0,98), ale jadą w kierunkach różniących się o około 120°. Roboty z różnych grup się nie widzą, więc wyrównanie nie może ich połączyć. Polaryzacja po 100 i 200 krokach wynosiła 0,60 i 0,59, więc stan jest trwały.

Jak to sprawdzić:

- narysować flotę (`plot_fleet`) i zobaczyć dwie strzałkowe grupy;
- policzyć grupy (`groups` z promieniem widzenia) i polaryzację każdej grupy osobno;
- obejrzeć wykres polaryzacji w czasie: stała wartość poniżej 1 oznacza utrwalony podział, a nie powolne porządkowanie.

Dobra odpowiedź zawiera:

- hipotezę o kilku grupach jadących w różne strony;
- uwagę, że grupy, które się nie widzą, nie mogą się wyrównać;
- co najmniej jeden sposób sprawdzenia.

### 4. Skąd kierunek floty

Reguły są symetryczne: żaden kierunek nie jest wyróżniony. Kierunek wybiera przypadek. Na starcie roboty jadą w losowych kierunkach, ale ich średnia nigdy nie jest dokładnie zerowa. Wyrównanie wzmacnia przewagę, która akurat istnieje w okolicy, i rozprzestrzenia ją od sąsiada do sąsiada, aż obejmie całą grupę. Przy innym ziarnie wygrywa inny kierunek. Fizycy nazywają to spontanicznym złamaniem symetrii.

Dobra odpowiedź zawiera:

- symetrię reguł;
- rolę losowego startu i wzmacniania lokalnej przewagi;
- uwagę, że inne ziarno daje inny kierunek.

### 5. Flota bez separacji

Bez separacji nic nie odpycha robotów od siebie, a spójność stale ściąga je do środka widzianych sąsiadów. Wyrównanie wyrównuje ich prędkości, więc roboty, które raz się zbliżyły, jadą dalej razem i dalej się zbliżają. W eksperymencie 4 najbliższa para robotów jest po 300 krokach od siebie o mniej niż milimetr w każdym z 10 ziaren, a 40 robotów stoi w jednym do czterech miejsc (z dokładnością do milimetra). Prawdziwe roboty by się zderzyły. Separacja to reguła bezpieczeństwa: z nią najbliższa para trzyma około 0,84–0,92 m.

Dobra odpowiedź zawiera:

- że spójność i wyrównanie zbliżają, a nic nie odpycha;
- liczby z eksperymentu albo opis rysunku;
- konsekwencję dla prawdziwej floty.

### 6. Boidy a PSO

| | PSO (4.4) | Boidy (4.6) |
|---|---|---|
| Cel | minimum funkcji kosztu | brak; model opisuje ruch |
| Co porusza | najlepsza pozycja cząstki i najlepsza pozycja roju | położenia i prędkości widzianych sąsiadów |
| Co wie cząstka lub robot | najlepszą pozycję całego roju (informacja globalna) | tylko sąsiadów w promieniu widzenia |
| Wynik | najlepsza znaleziona pozycja | zachowanie floty w czasie |

Oba modele mają pozycję i prędkość, a nowa prędkość zależy od starej. „Rój” w PSO to jednak metafora metody optymalizacji: cząstki nie zderzają się ze sobą ani nie wyrównują kierunków, tylko przeszukują przestrzeń rozwiązań. Boidy modelują rzeczywisty ruch zbiorowy w przestrzeni hali.

Dobra odpowiedź zawiera:

- cel (optymalizacja albo jego brak);
- informację globalną w PSO i lokalną w boidach;
- co jest wynikiem.

## Pomiary z notebooka

Wersja wzorcowa, 40 robotów, 300 kroków, 10 ziaren, domyślne parametry, o ile nie podano inaczej, na tym samym komputerze co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Polaryzacja w krokach 0 / 50 / 100 / 200 / 300 (ziarno 0): bez wyrównania / z wyrównaniem 0,1 | 0,2 / 0,13 / 0,07 / 0,16 / 0,1 oraz 0,2 / 0,73 / 0,96 / 0,98 / 0,97 |
| Waga wyrównania 0 / 0,02 / 0,05 / 0,1 / 0,3: polaryzacja po 300 krokach | 0,04–0,19 / 0,36–0,97 / 0,97–0,98 / 0,56–0,99 / 0,98–0,99 |
| Promień widzenia 0,5 / 1 / 2 / 3 / 5 m: mediana polaryzacji | 0,26 / 0,87 / 0,97 / 0,98 / 0,98 |
| Promień widzenia 0,5 / 1 / 2 / 3 / 5 m: liczba grup | 38–40 / 36–40 / 1–2 / 1–2 / 1 |
| Bez separacji: polaryzacja / najbliższa para | 0,62–1,00 / poniżej 1 mm we wszystkich ziarnach |
| Bez wyrównania: polaryzacja / najbliższa para | 0,04–0,19 / 0,28–0,68 m |
| Bez spójności: polaryzacja / najbliższa para | 0,65–1,00 / 0,97–1,09 m |
| Wszystkie reguły: polaryzacja / najbliższa para | 0,56–0,99 / 0,84–0,92 m |
| Pętla / ściany: średnia polaryzacja w krokach 200–300 | 0,57–0,98 (mediana 0,98) / 0,55–0,89 (mediana 0,80) |
| Szum kierunku η = 0 / 0,5 / 1 / 2 / 3 rad (5 ziaren) | 0,56–0,99 / 0,91–0,93 / 0,48–0,66 / 0,09–0,19 / 0,05–0,21 |
