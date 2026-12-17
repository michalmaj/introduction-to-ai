[English](README.md) | **Polski**

# Lekcja 4.6 — Boidy i emergencja

**Opcjonalna** · Wymagania: 4.3 Optymalizacja mrowiskowa (ACO) (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz trzy reguły Reynoldsa: separację, wyrównanie i spójność;
- policzysz ręcznie, jak jeden robot skręca pod wpływem robotów, które widzi;
- zaimplementujesz krok floty, w którym wszystkie roboty decydują jednocześnie;
- zmierzysz uporządkowanie floty polaryzacją;
- wyjaśnisz na przykładach, czym jest emergencja i od czego zależy, czy porządek powstanie.

## Problem

Na otwartej hali magazynu, tej samej co w lekcji opcjonalnej 4.4, jeździ czterdzieści robotów transportowych. Nie ma dyspozytora, który mówiłby każdemu, dokąd jechać. Każdy robot ma tylko czujniki, które widzą inne roboty w promieniu kilku metrów. Chcemy, żeby flota mimo to jeździła w porządku: bez zderzeń, w jednym kierunku i w jednej grupie.

Ta lekcja różni się od poprzednich lekcji modułu. Lekcje 4.1–4.5 szukały najlepszego rozwiązania i porównywały koszty. Tutaj niczego nie optymalizujemy. Pytanie brzmi: jak z prostych reguł, które każdy robot stosuje sam, może powstać zachowanie całej floty, którego żadna reguła wprost nie opisuje?

## Intuicja

Ławica ryb i stado szpaków poruszają się jak jeden organizm, choć żadna ryba nie widzi całej ławicy i nikt nią nie kieruje. W 1987 roku Craig Reynolds pokazał, że do takiego ruchu wystarczą trzy reguły stosowane przez każdego osobnika wobec najbliższych sąsiadów:

- **separacja:** nie podjeżdżaj za blisko;
- **wyrównanie:** jedź mniej więcej tak jak sąsiedzi;
- **spójność:** trzymaj się blisko sąsiadów.

Symulowane ptaki nazwał *boidami* (od *bird-oid*). Uporządkowany ruch całego stada nie jest zapisany w żadnej regule. Wynika z ich działania, gdy stosuje je wielu osobników naraz. Takie zjawisko nazywamy **emergencją**.

## Model formalny i pseudokod

### Hala zamknięta w pętlę

Hala ma 20 × 12 m. Żeby ściany nie zaburzały reguł, które badamy, zamykamy ją w pętlę: robot, który wyjeżdża prawą ścianą, wjeżdża lewą, a ten, który wyjeżdża górną, wjeżdża dolną. Matematycznie to torus. Tak robi większość symulacji roju, także model Vicska z 1995 roku. W eksperymencie 5 zobaczysz, co się zmienia, gdy ściany są prawdziwe.

W pętli odległość między robotami liczymy krótszą drogą, także przez ścianę. Robot w punkcie (19,5; 3) i robot w punkcie (0,5; 3) są od siebie o 1 m, a nie o 19 m: przesunięcie od pierwszego do drugiego to (1; 0). Całą geometrię załatwia obiekt `Hall`:

- `hall.offset(p, q)` to najkrótsze przesunięcie od punktu *p* do punktu *q*;
- `hall.distance(p, q)` to jego długość;
- `hall.move(position, velocity)` przesuwa robota o wektor prędkości i zawija go na drugą stronę, gdy przejedzie przez ścianę.

### Kogo robot widzi

Robot to para wektorów: położenie *p* i prędkość *v* (w metrach na krok). Robot widzi inne roboty, które są od niego **bliżej** niż promień widzenia *R*; robot dokładnie w odległości *R* jest już niewidoczny. Samego siebie robot nie widzi. Dalej *N* oznacza zbiór robotów, które widzi robot *M*, a *d*<sub>*j*</sub> przesunięcie od *M* do robota *j*.

### Trzy reguły

Każda reguła daje wektor sterujący:

- **separacja:** *S* = Σ −*d*<sub>*j*</sub> / |*d*<sub>*j*</sub>|<sup>2</sup> po tych robotach z *N*, które są bliżej niż przestrzeń osobista *r*. Wektor −*d*<sub>*j*</sub> wskazuje od sąsiada, a dzielenie przez |*d*<sub>*j*</sub>|<sup>2</sup> sprawia, że jego długość to 1/|*d*<sub>*j*</sub>|: im bliżej sąsiad, tym mocniej odpycha. Robot dokładnie w tym samym punkcie (|*d*<sub>*j*</sub>| = 0) nie wyznacza kierunku i pomijamy go;
- **wyrównanie:** *A* = średnia prędkość robotów z *N* minus prędkość *M*. To nie jest sama średnia prędkość, tylko poprawka, która przybliża prędkość *M* do niej;
- **spójność:** *C* = średnie przesunięcie *d*<sub>*j*</sub> po robotach z *N*. Wskazuje od *M* do środka widzianych robotów, liczonego w pętli.

Gdy *M* nikogo nie widzi, wszystkie trzy reguły dają (0; 0).

### Nowa prędkość

Nowa prędkość to stara prędkość plus reguły z wagami *w*<sub>*S*</sub>, *w*<sub>*A*</sub>, *w*<sub>*C*</sub>:

*v* ← *v* + *w*<sub>*S*</sub> · *S* + *w*<sub>*A*</sub> · *A* + *w*<sub>*C*</sub> · *C*.

Roboty mają ograniczoną prędkość. Jeśli długość nowego wektora przekracza *v*<sub>max</sub>, skracamy go do *v*<sub>max</sub>. Jeśli jest mniejsza niż *v*<sub>min</sub>, wydłużamy go do *v*<sub>min</sub>: robot nigdy się nie zatrzymuje. Kierunek zostaje ten sam. Gdy reguły dokładnie znoszą prędkość do (0; 0), wektor nie ma kierunku, więc robot zachowuje starą prędkość.

Domyślne parametry (`Rules()`): *R* = 3 m, *r* = 1 m, *w*<sub>*S*</sub> = 0,05, *w*<sub>*A*</sub> = 0,1, *w*<sub>*C*</sub> = 0,01, prędkość od 0,1 do 0,4 m na krok.

### Krok floty

Wszystkie roboty decydują **jednocześnie**. Najpierw każdy liczy nową prędkość na podstawie tego samego obrazu floty sprzed kroku. Dopiero potem wszystkie się przesuwają. Gdyby roboty przesuwały się po kolei, robot 7 widziałby już nowe położenia robotów 0–6, a stare robotów 8–39, i wynik zależałby od tego, jak ponumerowaliśmy roboty.

### Polaryzacja

Uporządkowanie floty mierzymy **polaryzacją**:

φ = |Σ<sub>*i*</sub> *v*<sub>*i*</sub> / |*v*<sub>*i*</sub>|| / *n*.

Każdą prędkość dzielimy przez jej długość, więc liczy się tylko kierunek, a nie szybkość. Sumujemy te kierunki i dzielimy długość sumy przez liczbę robotów *n*. Gdy wszystkie roboty jadą w tę samą stronę, φ = 1. Gdy połowa jedzie na wschód, a połowa na zachód, φ = 0. Gdyby kierunki 40 robotów były zupełnie przypadkowe i niezależne, φ wynosiłaby średnio około 0,14.

### Pseudokod

```text
function NEIGHBOURS(hall, fleet, i, R) returns a list of indices
    return [j for each robot j in fleet if j ≠ i and hall.distance(p_i, p_j) < R]

function NEW-VELOCITY(hall, fleet, i, rules) returns a vector
    M ← fleet[i];  N ← the robots with indices NEIGHBOURS(hall, fleet, i, rules.radius)
    S ← (0, 0)
    for each robot j in N do
        d ← hall.offset(M.position, j.position)
        if 0 < |d| < rules.personal_space then S ← S − d / |d|²
    A ← mean velocity of N − M.velocity              ▷ (0, 0) if N is empty
    C ← mean of hall.offset(M.position, j.position)  ▷ (0, 0) if N is empty
    v ← M.velocity + rules.separation·S + rules.alignment·A + rules.cohesion·C
    if v = (0, 0) then return M.velocity
    if |v| > rules.max_speed then v ← v · rules.max_speed / |v|
    if |v| < rules.min_speed then v ← v · rules.min_speed / |v|
    return v

function STEP(hall, fleet, rules) returns a new fleet
    velocities ← [NEW-VELOCITY(hall, fleet, i, rules) for each i]   ▷ all from the old fleet
    return [hall.move(p_i, velocities[i]) for each i]

function POLARIZATION(fleet) returns a number
    return |Σ v_i / |v_i|| / n
```

### Emergencja i roboty rojowe

W tym modelu żaden robot nie zna kierunku floty, jej środka ani liczby robotów. Każdy widzi kilku sąsiadów i stosuje te same trzy reguły. Mimo to po kilkudziesięciu krokach cała flota jedzie w jednym kierunku. Kierunku nikt nie wybrał: wynika z przypadkowego ustawienia na starcie, a przy innym ziarnie będzie inny.

Vicsek i współpracownicy (1995) zbadali jeszcze prostszy model z jedną regułą: każda cząstka jedzie ze stałą szybkością w średnim kierunku sąsiadów, z dodatkiem losowego szumu. Pokazali, że przy małym szumie powstaje uporządkowany ruch, a powyżej pewnego poziomu szumu znika. W eksperymencie 6 sprawdzisz to sam.

Ten sam pomysł wykorzystuje **robotyka rojowa**: wiele prostych robotów, każdy z informacją tylko o sąsiadach, bez centralnego sterowania. Rubenstein, Cornejo i Nagpal (2014) zbudowali rój tysiąca małych robotów Kilobot, które same układały się w zadane kształty, komunikując się tylko z najbliższymi sąsiadami. Zwykle wymienia się ich zalety: awaria jednego robota nie zatrzymuje reszty, a rój łatwo powiększyć. Przegląd Brambilli i współautorów (2013) pokazuje jednak, że inżynierii rojów wciąż brakuje systematycznych metod projektowania i weryfikacji: z reguł lokalnych trudno przewidzieć i zagwarantować zachowanie całości. To, że flota z naszymi regułami zwykle jedzie w porządku, nie dowodzi, że zawsze tak będzie.

### Ograniczenia

- **Uproszczony świat.** Hala jest pętlą, bez ścian, regałów i przeszkód, a czujniki widzą dokładnie położenie i prędkość sąsiadów.
- **Brak celu.** Flota jedzie w porządku, ale nie wie, dokąd. Prawdziwe roboty potrzebują jeszcze reguły, która prowadzi je do celu.
- **Brak gwarancji.** W jednym z dziesięciu ziaren eksperymentu flota z domyślnymi parametrami kończy z polaryzacją 0,56: porządek nie powstał w całej flocie. Reguły nie obiecują, że powstanie.
- **Koszt.** Każdy robot w każdym kroku sprawdza odległość do wszystkich pozostałych, więc krok kosztuje *n*<sup>2</sup> pomiarów odległości. Dla dużych rojów potrzebny jest podział hali na komórki.

## Prześledź ręcznie

### Przykład rozwiązany

Robot M i cztery inne roboty, z domyślnymi parametrami:

<!-- generated:boids-table example=boids_worked lang=pl -->
Hala 20 × 12 m zamknięta w pętlę. Robot widzi na 3 m, przestrzeń osobista ma 1 m. Wagi: separacja 0,05, wyrównanie 0,1, spójność 0,01. Prędkość od 0,1 do 0,4 m na krok.

| Robot | Położenie | Prędkość | Przesunięcie od M | Odległość | M go widzi? | W przestrzeni osobistej? |
|---|---|---|---|---|---|---|
| M | (5; 5) | (0,3; 0) | | | | |
| A | (5,3; 5,4) | (0,2; 0,2) | (0,3; 0,4) | 0,5 | tak | tak |
| B | (7; 5,5) | (0,1; 0,2) | (2; 0,5) | 2,062 | tak | nie |
| C | (5,7; 2,9) | (0,3; −0,4) | (0,7; −2,1) | 2,214 | tak | nie |
| D | (9; 9) | (0; 0,3) | (4; 4) | 5,657 | nie | nie |

- Separacja: A: −(0,3; 0,4) / 0,25 = (−1,2; −1,6). Razem (−1,2; −1,6).
- Wyrównanie: średnia prędkość widzianych robotów (0,2; 0) minus prędkość M (0,3; 0) = (−0,1; 0).
- Spójność: średnie przesunięcie do widzianych robotów = (1; −0,4).
- Po sterowaniu: (0,3; 0) + 0,05 · separacja + 0,1 · wyrównanie + 0,01 · spójność = (0,24; −0,084), prędkość 0,254.
- Prędkość mieści się w granicach, więc nowa prędkość M to (0,24; −0,084).
<!-- /generated -->

Robot A jest tak blisko M, że wchodzi w jego przestrzeń osobistą, i to on daje największy wkład: separacja odpycha M w lewo i w dół. Wyrównanie lekko hamuje M, bo widziane roboty jadą średnio wolniej niż on. Spójność ciągnie go w prawo i w dół, do środka grupy. Wagi są małe, więc prędkość zmienia się w jednym kroku tylko trochę.

### Twoja kolej

Robot M stoi przy prawej ścianie hali. Zwróć uwagę na robota P, który stoi przy lewej.

<!-- generated:boids-table example=boids_exercise lang=pl show=inputs -->
Hala 20 × 12 m zamknięta w pętlę. Robot widzi na 3 m, przestrzeń osobista ma 1 m. Wagi: separacja 0,1, wyrównanie 0,5, spójność 0,2. Prędkość od 0,1 do 0,3 m na krok.

| Robot | Położenie | Prędkość |
|---|---|---|
| M | (19; 6) | (0,2; 0,1) |
| P | (1; 6) | (0,4; 0) |
| Q | (19; 6,5) | (0,1; 0,2) |
| R | (17; 4) | (0,4; −0,2) |
| T | (15; 6) | (−0,3; 0) |
<!-- /generated -->

Wpisz w `task.py`:

- `NEIGHBOURS`: numery robotów, które widzi M (M ma numer 0, P numer 1 i tak dalej);
- `SEPARATION`, `ALIGNMENT`, `COHESION`: trzy reguły dla M;
- `NEW_VELOCITY`: nową prędkość M, po ograniczeniu szybkości.

Druga flota to cztery roboty z poniższymi prędkościami. Policz jej polaryzację i wpisz ją w `POLARIZATION`.

<!-- generated:boids-table example=polarization_exercise lang=pl show=inputs -->
| Robot | Prędkość |
|---|---|
| 1 | (0,3; 0) |
| 2 | (0; 0,2) |
| 3 | (0,1; 0) |
| 4 | (0; −0,4) |
<!-- /generated -->

## Własności

| | Boidy |
|---|---|
| Informacja | każdy robot widzi tylko roboty w promieniu widzenia |
| Sterowanie centralne | brak |
| Losowość | tylko w położeniach i kierunkach na starcie; krok jest deterministyczny |
| Koszt kroku | *n*<sup>2</sup> pomiarów odległości dla *n* robotów |
| Cel | brak: model opisuje zachowanie, niczego nie optymalizuje |
| Polaryzacja | od 0 do 1; 1, gdy wszystkie roboty jadą w tę samą stronę |

W wersji wzorcowej 300 kroków floty 40 robotów trwa około 0,15 s.

## Częste błędy

1. **Robot wśród własnych sąsiadów.** `neighbours` nie pomija robota *i*: jego odległość od siebie to 0, więc mieści się w promieniu. Robot liczy wtedy własną prędkość do średniej i siebie do środka grupy, więc reguły słabną.
2. **Odległości na wprost przez halę.** Odległość liczona jest jako różnica położeń, bez `hall.distance`. W środku hali wynik się zgadza, ale robot przy ścianie nie widzi sąsiada, który stoi tuż za nią po drugiej stronie pętli.
3. **Separacja, która przyciąga.** Wkład sąsiada ma znak +*d* / |*d*|<sup>2</sup> zamiast −*d* / |*d*|<sup>2</sup>. Roboty zamiast się rozsuwać, zjeżdżają się.
4. **Każdy robot odpycha tak samo.** Wkład sąsiada to −*d* zamiast −*d* / |*d*|<sup>2</sup>. Bliski sąsiad odpycha wtedy słabiej niż dalszy, odwrotnie niż powinien.
5. **Wyrównanie jako sama średnia prędkość.** `alignment` zwraca średnią prędkość sąsiadów i nie odejmuje prędkości robota. Reguła dodaje wtedy do prędkości robota całą prędkość sąsiadów, zamiast ją do niej przybliżać.
6. **Środek surowych położeń.** Spójność liczy średnią z położeń sąsiadów i odejmuje położenie robota, bez `hall.offset`. Gdy grupa stoi po obu stronach ściany, środek wypada na drugim końcu hali i robot jedzie w złą stronę.
7. **Dzielenie przez zero robotów.** Średnia jest liczona także wtedy, gdy robot nikogo nie widzi, i `alignment` dzieli przez 0. Robot, który nie widzi nikogo, powinien dostać (0; 0).
8. **Brak ograniczenia prędkości.** Nowa prędkość nie jest skracana ani wydłużana. Spójność i separacja potrafią wtedy rozpędzić robota bez końca albo prawie go zatrzymać.
9. **Wektor długości zero.** Gdy reguły dokładnie znoszą prędkość, wydłużanie do *v*<sub>min</sub> dzieli przez 0. Wektor zerowy nie ma kierunku, więc robot zachowuje starą prędkość.
10. **Roboty, które decydują po kolei.** Krok przesuwa robota od razu po policzeniu jego prędkości, a następne roboty widzą już nowe położenie. Wynik zależy wtedy od numeracji robotów.
11. **Jazda przed skrętem.** Robot przesuwa się o starą prędkość, a nową dostaje dopiero po ruchu. Flota reaguje wtedy o krok później.
12. **Szybkość wmieszana w porządek.** Polaryzacja sumuje same prędkości i dzieli przez sumę szybkości. Szybsze roboty liczą się wtedy bardziej, a dwa roboty jadące w przeciwne strony z różną szybkością nie dają 0.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: jeden robot i jedna flota ręcznie

Wypełnij w `task.py` `NEIGHBOURS`, `SEPARATION`, `ALIGNMENT`, `COHESION`, `NEW_VELOCITY` i `POLARIZATION` według sekcji „Twoja kolej”. Test przyjmuje liczby z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` siedem funkcji według pseudokodu:

- `neighbours(hall, fleet, i, radius)`: numery robotów, które widzi robot *i*, rosnąco;
- `separation(hall, me, others, personal_space)`, `alignment(me, others)`, `cohesion(hall, me, others)`: trzy reguły jako pary (*x*, *y*);
- `new_velocity(hall, fleet, i, rules)`: nowa prędkość robota *i*, z ograniczeniem szybkości;
- `step(hall, fleet, rules)`: nowa lista robotów po jednym kroku; lista, którą dostajesz, się nie zmienia;
- `polarization(fleet)`: polaryzacja floty.

Przesunięcia i odległości mierz tylko przez `hall.offset` i `hall.distance`, a roboty przesuwaj tylko przez `hall.move`, która zwraca nowego robota. Parametry są w `rules`: `rules.radius`, `rules.personal_space`, `rules.separation`, `rules.alignment`, `rules.cohesion`, `rules.min_speed` i `rules.max_speed`.

Testy sprawdzają reguły dokładnie, na małych flotach, także przez ścianę pętli. Krok floty porównują z wersją kursu na robotach, które widzą się nawzajem. Na koniec uruchamiają całą flotę 40 robotów przez 300 kroków, w 10 ziarnach:

- z wyrównaniem 0,3 polaryzacja dochodzi co najmniej do 0,9 w co najmniej 8 ziarnach;
- bez wyrównania zostaje najwyżej 0,5 w co najmniej 8 ziarnach.

`task.py` nie importuje `introai.swarm.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/06_boids
```

Zacznij od `neighbours` i trzech reguł, potem `new_velocity`, `step` i `polarization`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Tego, czy reguły dają ładny ruch.** Testy sprawdzają wzory z lekcji i to, że wyrównanie porządkuje flotę. Nie oceniają, czy flota na rysunku wygląda jak stado.
- **Hali ze ścianami.** Reguły są testowane w pętli, a `hall.move` ze ścianami pochodzi z kursu.
- **Szybkości działania kodu.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, skąd bierze się kierunek floty.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.swarm.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak zmienia się polaryzacja floty z wyrównaniem i bez niego?
2. Jak duża musi być waga wyrównania, żeby flota się uporządkowała?
3. Jak promień widzenia wpływa na porządek i na liczbę grup?
4. Co się dzieje, gdy usuniesz jedną z trzech reguł?
5. Co zmieniają prawdziwe ściany zamiast pętli?
6. Twoja kolej: przy jakim szumie porządek znika?

## Pytania kontrolne

1. Robot nie widzi samego siebie. Co stałoby się z wyrównaniem i spójnością, gdyby widział?
2. Dlaczego separacja dzieli przez |*d*|<sup>2</sup>? Jak zachowywałaby się flota, gdyby każdy sąsiad w przestrzeni osobistej odpychał tak samo mocno?
3. W jednym ziarnie flota z domyślnymi parametrami kończy z polaryzacją 0,56. Co mogło się stać na hali i jak to sprawdzić?
4. Żaden robot nie wie, dokąd jedzie flota. Skąd w takim razie bierze się jej kierunek?
5. Dlaczego bez separacji roboty zjeżdżają się tak, że po kilka stoi prawie w tym samym miejscu? Co to oznaczałoby dla prawdziwej floty?
6. Jeśli znasz PSO z lekcji 4.4: boidy i PSO to „roje”. Czym się różnią: co jest celem, co porusza cząstkę lub robota i co każda z nich wie o reszcie roju?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: pętla</summary>

Nie odejmuj położeń samodzielnie. `hall.offset(me.position, other.position)` od razu daje przesunięcie krótszą drogą, także przez ścianę. Średnia takich przesunięć to spójność; średnia różnica położeń w pętli nie działa.

</details>

<details>
<summary>Podpowiedź 2: krok floty</summary>

Zrób dwa przejścia. W pierwszym policz listę nowych prędkości wszystkich robotów, czytając tylko z `fleet`. W drugim zbuduj nową listę: `hall.move(robot.position, velocity)` dla każdej pary. Nie zmieniaj `fleet` w trakcie.

</details>

<details>
<summary>Podpowiedź 3: ograniczenie prędkości</summary>

Policz długość wektora `math.hypot(vx, vy)`. Jeśli jest 0, zwróć starą prędkość. Jeśli przekracza `rules.max_speed`, pomnóż obie współrzędne przez `rules.max_speed / długość`; jeśli jest mniejsza niż `rules.min_speed`, przez `rules.min_speed / długość`.

</details>

## Co zapamiętać

- Proste reguły stosowane lokalnie przez wielu robotów mogą dać uporządkowany ruch całej floty. To emergencja: porządku nie ma w żadnej regule z osobna.
- Każda reguła ma swoje zadanie: separacja zapobiega zderzeniom, wyrównanie porządkuje kierunki, spójność trzyma grupę razem. Bez wyrównania porządku nie ma, a bez separacji roboty zjeżdżają się w ciasne kupki.
- Polaryzacja mierzy uporządkowanie jedną liczbą od 0 do 1.
- To, czy porządek powstanie, zależy od zasięgu widzenia, wag i szumu, a reguły tego nie gwarantują.
- Boidy nie optymalizują żadnej funkcji. To model zachowania, a nie metoda szukania rozwiązań.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/06_boids/](../../../solutions/04_nature_inspired/06_boids/).
- Lekcja 4.7 patrzy krytycznie na metody „inspirowane naturą” i pokazuje, jak uczciwie ocenić nowy algorytm.

## Bibliografia

- C. W. Reynolds, *Flocks, herds, and schools: a distributed behavioral model*, Computer Graphics 21(4), 1987, s. 25–34 (SIGGRAPH '87).
- T. Vicsek, A. Czirók, E. Ben-Jacob, I. Cohen, O. Shochet, *Novel type of phase transition in a system of self-driven particles*, Physical Review Letters 75(6), 1995, s. 1226–1229.
- M. Brambilla, E. Ferrante, M. Birattari, M. Dorigo, *Swarm robotics: a review from the swarm engineering perspective*, Swarm Intelligence 7, 2013, s. 1–41.
- M. Rubenstein, A. Cornejo, R. Nagpal, *Programmable self-assembly in a thousand-robot swarm*, Science 345(6198), 2014, s. 795–799.
