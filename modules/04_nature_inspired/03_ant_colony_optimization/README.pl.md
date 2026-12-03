[English](README.md) | **Polski**

# Lekcja 4.3 — Optymalizacja mrowiskowa (ACO)

**Core** · Wymagania: 4.2 Algorytmy genetyczne (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz, jak mrówki znajdują krótkie drogi dzięki feromonowi i jak przenosi się to na algorytm;
- policzysz ręcznie prawdopodobieństwa wyboru następnego przystanku i aktualizację feromonu;
- zaimplementujesz algorytm Ant System dla kolejności kompletacji zamówienia;
- wyjaśnisz rolę parametrów α, β i ρ oraz zjawisko stagnacji;
- porównasz uczciwie cztery metody z tego modułu i wyjaśnisz, dlaczego wynik zależy od tego, jak liczysz budżet.

## Problem

Lekcje 4.1 i 4.2 poprawiały gotowe trasy: przesuwały fragmenty albo krzyżowały całe trasy. Można też inaczej: budować trasę krok po kroku, za każdym razem wybierając następny przystanek. Tak działa zachłanna heurystyka „jedź do najbliższego nieodwiedzonego pola”. Jest szybka, ale często prowadzi w ślepy zaułek: na końcu zostają rozrzucone pola, do których trzeba daleko jechać.

Mrówki rozwiązują podobny problem każdego dnia. Pojedyncza mrówka nie zna mapy, a mimo to kolonia znajduje krótkie drogi między mrowiskiem a pożywieniem. W doświadczeniu z mostem o dwóch ramionach różnej długości mrówki argentyńskie po pewnym czasie chodziły głównie krótszym. Optymalizacja mrowiskowa (*ant colony optimization*, ACO) przenosi ten mechanizm na problemy na grafach. Pierwszą wersję, Ant System, Marco Dorigo zastosował właśnie do problemu komiwojażera, czyli do naszego problemu tras.

## Intuicja

Mrówka, która idzie, zostawia ślad zapachowy, **feromon**. Kolejne mrówki wybierają drogę losowo, ale chętniej tam, gdzie feromonu jest więcej. Mrówka na krótszej drodze wraca szybciej, więc w tym samym czasie po krótszej drodze przejdzie więcej mrówek i zostawi więcej feromonu. Feromon z czasem paruje, więc drogi, których nikt nie używa, są zapominane. Kolonia nie ma przywódcy ani mapy: informacja jest zapisana w środowisku. To zjawisko nazywa się **stygmergią**.

W algorytmie każda sztuczna mrówka buduje całą trasę: zaczyna w doku i wybiera kolejne przystanki losowo, chętniej te bliskie i te, na których krawędziach jest dużo feromonu. Po każdej iteracji krótkie trasy dostają więcej feromonu niż długie, a cały feromon trochę paruje.

## Model formalny i pseudokod

### Budowa trasy

Feromon leży na krawędziach grafu przystanków: τ(*i*, *j*) to ilość feromonu na krawędzi między przystankami *i* i *j*, a 0 to dok. Mrówka stoi w *i* i ma jeszcze do odwiedzenia zbiór przystanków *U*. Następny przystanek *j* ∈ *U* wybiera z prawdopodobieństwem

*p*(*j*) = τ(*i*, *j*)<sup>α</sup> · η(*i*, *j*)<sup>β</sup> / Σ<sub>*k* ∈ *U*</sub> τ(*i*, *k*)<sup>α</sup> · η(*i*, *k*)<sup>β</sup>,

gdzie η(*i*, *j*) = 1/*d*(*i*, *j*) to **widoczność**: im bliżej, tym większa. Wykładnik α ustala, jak bardzo mrówka ufa feromonowi, a β, jak bardzo odległości. Licznik nazywamy **wagą** przystanku. Prawdopodobieństwo to waga podzielona przez sumę wag wszystkich nieodwiedzonych przystanków.

Mrówka zaczyna w doku, wybiera kolejne przystanki, aż odwiedzi wszystkie, i wraca do doku. Nigdy nie wraca do przystanku, który już odwiedziła, więc zawsze buduje poprawną trasę.

### Feromon: parowanie i odkładanie

Po iteracji, w której *m* mrówek zbudowało trasy o długościach *L*<sub>1</sub>, …, *L*<sub>*m*</sub>, feromon zmienia się w dwóch krokach:

1. **Parowanie:** każda krawędź traci część ρ swojego feromonu: τ(*i*, *j*) ← (1 − ρ) · τ(*i*, *j*).
2. **Odkładanie:** każda mrówka *k* dodaje *q*/*L*<sub>*k*</sub> na każdą krawędź swojej zamkniętej trasy, od doku do doku. Krótsza trasa zostawia więcej feromonu.

Krawędź z *i* do *j* to ta sama krawędź co z *j* do *i*, więc feromon dodajemy w obu kierunkach i tablica τ zostaje symetryczna. Na początku każda krawędź ma ten sam feromon τ<sub>0</sub>.

### Pseudokod

```text
function ANT-COLONY(problem, ants, iterations, rng, α, β, ρ, q, τ0)
    τ ← a table with τ0 on every edge
    best ← none; history ← []
    repeat iterations times
        tours ← for each of the ants: CONSTRUCT-TOUR(problem, τ, rng, α, β)
        lengths ← the length of each tour
        UPDATE-PHEROMONE(τ, tours, lengths, ρ, q)        ▷ evaporate, then deposit
        best ← the shortest tour found so far
        append the length of best to history
    return best, history

function CONSTRUCT-TOUR(problem, τ, rng, α, β)
    current ← the dock; tour ← []
    while some stop is unvisited do
        choose the next stop j with rng, with probabilities p(j)
        append j to tour; current ← j
    return tour
```

Domyślne parametry w tej lekcji to α = 1, β = 3, ρ = 0,2, *q* = 1 i τ<sub>0</sub> = 1. Wartość ρ = 0,2 jest mniejsza niż typowe dla Ant System 0,5: na naszych zamówieniach wolniejsze parowanie daje lepsze wyniki.

### Rola α, β i ρ

- **β = 0:** mrówki nie patrzą na odległości, a w pierwszej iteracji feromon jest wszędzie taki sam, więc budują trasy całkiem losowe. Feromon wzmacnia potem najlepsze z tych losowych tras, ale to za mało. W eksperymencie 1 kolonia nie znalazła najkrótszej trasy w żadnym ziarnie.
- **α = 0:** feromon nie ma wpływu, a każda mrówka buduje trasę losową z preferencją bliskich przystanków, niezależnie od innych. To wielokrotnie powtórzona, losowa wersja heurystyki „najbliższy przystanek”. Czasem trafia na najkrótszą trasę, ale nie uczy się na wynikach poprzednich mrówek.
- **ρ** decyduje o pamięci kolonii. Małe ρ długo pamięta stare ślady. Duże szybko je zapomina, więc feromon na kilku ostatnio używanych krawędziach szybko przewyższa resztę.

### Stagnacja

Im więcej feromonu na krawędziach jednej trasy, tym chętniej mrówki ją powtarzają i tym więcej feromonu dostaje. W końcu wszystkie mrówki budują tę samą trasę. To **stagnacja**: kolonia przestaje szukać. W eksperymencie 2 przy ρ = 0,8 wszystkie mrówki zbudowały tę samą trasę już w 16. iteracji, przy ρ = 0,2 w 65., a przy ρ = 0,05 do setnej iteracji najczęstszą trasę budowała najwyżej połowa mrówek.

Stagnacja to przedwczesna zbieżność z lekcji 4.2 w innym przebraniu. Popularne lekarstwo to MAX–MIN Ant System (Stützle i Hoos): feromon na każdej krawędzi jest ograniczony z dołu i z góry, więc żadna krawędź nie staje się prawie niemożliwa ani prawie pewna, a feromon odkłada tylko najlepsza mrówka. Wspominamy o nim tylko w teorii.

### Kiedy ACO pasuje

ACO pasuje do problemów, w których rozwiązanie buduje się krok po kroku na grafie, a każdy krok ma naturalną, lokalną ocenę, taką jak odległość do następnego przystanku. Do takich problemów należą trasy, harmonogramy i przydziały. Nie pasuje do problemów ciągłych ani do takich, w których nie ma sensownego „następnego kroku”.

### Uczciwe porównanie

W lekcjach 4.1–4.3 poznałeś cztery metody. Która jest najlepsza? Uczciwe porównanie wymaga tego samego problemu, tego samego budżetu i wielu ziaren. Ale budżet można liczyć na dwa sposoby, a wynik od tego zależy. Eksperyment 3 w notebooku porównuje metody na zamówieniu z 40 polami (najlepsza znana trasa: 200), na sześciu ziarnach:

| Budżet | Wspinaczka 2-opt z restartami | Wyżarzanie | Algorytm genetyczny | ACO |
|---|---|---|---|---|
| 5000 ocen tras | 464–612 | 200–212 | 344–430 | 202 we wszystkich ziarnach |
| około 0,7 s na uruchomienie | 200–206 | 200 we wszystkich ziarnach | 272–296 | 202 we wszystkich ziarnach |

- **Na jedną ocenę trasy ACO jest najlepsze.** Każda mrówka buduje trasę, która od początku jest rozsądna, bo preferuje bliskie przystanki. Wspinaczce 5000 ocen nie wystarcza nawet na skończenie jednej wspinaczki: jeden jej krok to 780 ocen.
- **Na jedną sekundę wygrywa wyżarzanie.** Zbudowanie trasy przez mrówkę kosztuje w czystym Pythonie kilkadziesiąt razy więcej niż jedna ocena trasy w wyżarzaniu, które tylko odwraca fragment. W tym samym czasie wyżarzanie wykonuje 220 000 kroków, a kolonia buduje 5000 tras i utyka w stagnacji na 202.
- **Algorytm genetyczny bez przeszukiwania lokalnego odstaje przy obu budżetach.**

Wniosek nie brzmi „ta metoda jest najlepsza”, tylko: wynik zależy od problemu, od tego, co liczymy jako koszt, i od dostrojenia parametrów. To, że metoda jest „inspirowana naturą”, nic jeszcze nie mówi o jej jakości. Do tego tematu wraca lekcja opcjonalna 4.7.

### Ograniczenia

- **Brak gwarancji.** Jak inne metody modułu, ACO nie wie, czy znalazło optimum.
- **Koszt budowy trasy.** Każdy krok mrówki liczy wagi wszystkich nieodwiedzonych przystanków, więc jedna trasa to O(*n*²) działań.
- **Stagnacja.** Bez ograniczeń feromonu kolonia w końcu przestaje szukać.
- **Parametry.** α, β, ρ, liczba mrówek i τ<sub>0</sub> wpływają na wynik, a dobre wartości zależą od problemu.

## Prześledź ręcznie

### Przykład rozwiązany

**Jeden krok mrówki.** Zamówienie z przykładu rozwiązanego w lekcji 4.1, z tą samą tabelą odległości:

<!-- generated:distance-table example=transition_worked -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 15 | 8 | 12 | 7 |
| **1** | 15 | 0 | 13 | 11 | 8 |
| **2** | 8 | 13 | 0 | 6 | 13 |
| **3** | 12 | 11 | 6 | 0 | 11 |
| **4** | 7 | 8 | 13 | 11 | 0 |
<!-- /generated -->

Mrówka stoi na przystanku 2. Feromon na krawędziach do pozostałych przystanków jest różny, a wagi i prawdopodobieństwa wyglądają tak:

<!-- generated:aco-table example=transition_worked lang=pl -->
Mrówka jest na przystanku 2. Do odwiedzenia zostały: 1, 3, 4. α = 1, β = 2.

| Przystanek j | τ | d | η = 1/d | τ^α · η^β | p(j) |
|---|---|---|---|---|---|
| 1 | 3 | 13 | 1/13 | 0,0178 | 0,3661 |
| 3 | 1 | 6 | 1/6 | 0,0278 | 0,5729 |
| 4 | 0,5 | 13 | 1/13 | 0,0030 | 0,0610 |

Suma wag: 0,0485. Każde prawdopodobieństwo to waga podzielona przez tę sumę.
<!-- /generated -->

Przystanki 1 i 4 są równie daleko (13), ale na krawędzi do 1 jest sześć razy więcej feromonu, więc 1 jest sześć razy bardziej prawdopodobne. Przystanek 3 ma trzy razy mniej feromonu niż 1, ale jest ponad dwa razy bliżej (6 zamiast 13), a widoczność wchodzi do wagi w kwadracie, więc to on jest najbardziej prawdopodobny.

**Aktualizacja feromonu.** Dok i trzy przystanki, dwie mrówki:

<!-- generated:aco-table example=pheromone_worked lang=pl -->
ρ = 0,25, q = 1. Mrówki: [1, 2, 3] z L = 16, [3, 1, 2] z L = 20.

| Krawędź | τ przed | po parowaniu | dodane | τ po |
|---|---|---|---|---|
| (0, 1) | 0,8 | 0,6 | 0,0625 | 0,6625 |
| (0, 2) | 1,2 | 0,9 | 0,05 | 0,95 |
| (0, 3) | 0,4 | 0,3 | 0,0625 + 0,05 | 0,4125 |
| (1, 2) | 0,6 | 0,45 | 0,0625 + 0,05 | 0,5625 |
| (1, 3) | 1 | 0,75 | 0,05 | 0,8 |
| (2, 3) | 2 | 1,5 | 0,0625 | 1,5625 |
<!-- /generated -->

Krawędzie (0, 3) i (1, 2) leżą na trasach obu mrówek, więc dostają oba depozyty. Każda krawędź najpierw traci jedną czwartą feromonu.

### Twoja kolej

**Jeden krok mrówki.** Zamówienie z ćwiczenia w lekcji 4.1:

<!-- generated:distance-table example=transition_exercise -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 16 | 7 | 10 | 16 |
| **1** | 16 | 0 | 11 | 12 | 6 |
| **2** | 7 | 11 | 0 | 9 | 9 |
| **3** | 10 | 12 | 9 | 0 | 10 |
| **4** | 16 | 6 | 9 | 10 | 0 |
<!-- /generated -->

Mrówka startuje z doku. Feromon na krawędziach z doku:

<!-- generated:aco-table example=transition_exercise lang=pl show=inputs -->
Mrówka jest w doku (0). Do odwiedzenia zostały: 1, 2, 3, 4. α = 1, β = 2.

| Przystanek j | τ | d |
|---|---|---|
| 1 | 2 | 16 |
| 2 | 1 | 7 |
| 3 | 1 | 10 |
| 4 | 4 | 16 |
<!-- /generated -->

Policz prawdopodobieństwo, że pierwszym przystankiem będzie każdy z czterech. Wpisz je w `TRANSITION_PROBABILITIES` z dokładnością do czterech miejsc po przecinku.

**Aktualizacja feromonu.** Dok i trzy przystanki, jedna mrówka:

<!-- generated:aco-table example=pheromone_exercise lang=pl show=inputs -->
ρ = 0,5, q = 1. Mrówki: [2, 1, 3] z L = 20.

| Krawędź | τ przed |
|---|---|
| (0, 1) | 1 |
| (0, 2) | 0,5 |
| (0, 3) | 2 |
| (1, 2) | 1,5 |
| (1, 3) | 1 |
| (2, 3) | 0,5 |
<!-- /generated -->

Policz feromon na każdej krawędzi po parowaniu i odłożeniu. Wpisz go w `PHEROMONE_AFTER` z dokładnością do czterech miejsc po przecinku.

## Własności

| | Ant System |
|---|---|
| Iteracja | tyle tras, ile mrówek; każda trasa to O(*n*²) działań |
| Pamięć | tablica feromonu, (*n* + 1) × (*n* + 1) |
| Koniec | po zadanej liczbie iteracji |
| Optymalność | nie |
| Losowość | tak; wynik zależy od ziarna |
| Najlepsza długość w historii | nigdy nie rośnie, bo kolonia pamięta najlepszą trasę |

W wersji wzorcowej 20 mrówek przez 50 iteracji na zamówieniu z 12 polami to około 0,02 s, a przez 250 iteracji na zamówieniu z 40 polami około 0,75 s.

## Częste błędy

1. **Odległość zamiast widoczności.** Waga zawiera *d*<sup>β</sup> zamiast (1/*d*)<sup>β</sup>. Mrówki wolą wtedy dalekie przystanki i budują trasy dwa razy dłuższe od najlepszych.
2. **Zamienione wykładniki.** α stoi przy widoczności, a β przy feromonie. Kolonia ufa wtedy feromonowi bardziej niż odległościom, a powinno być odwrotnie przy domyślnych parametrach.
3. **Mrówka, która wraca.** Mrówka wybiera spośród wszystkich przystanków poza tym, na którym stoi, także już odwiedzonych. Trasa powtarza przystanki i nie jest trasą.
4. **Prawdopodobieństwa policzone, ale nieużyte.** Mrówka wybiera następny przystanek z równym prawdopodobieństwem, na przykład przez `rng.choice`. Feromon i widoczność nie mają wtedy żadnego wpływu.
5. **Zapomniane parowanie.** Feromon tylko przybywa. Pierwsze trasy, często słabe, zostawiają ślad, który nigdy nie znika.
6. **Nagroda za długie trasy.** Mrówka odkłada *q*·*L* zamiast *q*/*L*. Dłuższa trasa zostawia więcej feromonu, a nie mniej.
7. **Feromon w jedną stronę.** Mrówka dodaje feromon tylko do τ[*a*][*b*], a nie do τ[*b*][*a*]. Tablica przestaje być symetryczna, a ta sama trasa przejechana w drugą stronę nie korzysta z feromonu.
8. **Zapomniana najlepsza trasa.** Kolonia zwraca najlepszą trasę ostatniej iteracji, a historia zawiera najlepszą długość każdej iteracji z osobna. Dobra trasa znaleziona wcześniej ginie, a historia potrafi rosnąć.
9. **Losowość z modułu `random`.** Mrówka losuje funkcją `random.choices` zamiast metodą `rng.choices`. Uruchomienie z tym samym ziarnem daje wtedy za każdym razem co innego.
10. **Długość liczona na boku.** Kolonia sumuje odległości tras sama, zamiast mierzyć je przez `problem.tour_length`. Wynik może być dobry, ale nikt nie widzi, ile tras kolonia zmierzyła, więc porównanie budżetów i rysunek feromonu w notebooku przestają działać.
11. **Wspólne wiersze tablicy feromonu.** Tablica zbudowana jako `[[tau0] * size] * size` ma *n* + 1 odwołań do jednej i tej samej listy. Depozyt na jednej krawędzi zmienia wtedy całą kolumnę, a feromon przestaje mówić, które krawędzie są dobre.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: krok mrówki i feromon ręcznie

Wypełnij w `task.py` słowniki `TRANSITION_PROBABILITIES` i `PHEROMONE_AFTER` według sekcji „Twoja kolej”. Wartości test przyjmuje z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje:

- `transition_probabilities(problem, tau, current, unvisited, alpha, beta)`: słownik {przystanek: prawdopodobieństwo} dla nieodwiedzonych przystanków;
- `construct_tour(problem, tau, rng, alpha, beta)`: trasa jednej mrówki od doku; następny przystanek losuj z prawdopodobieństwami, na przykład `rng.choices(stops, weights=...)[0]`;
- `update_pheromone(tau, tours, lengths, rho, q)`: parowanie, a potem odkładanie, w tej samej tablicy `tau` (funkcja nic nie zwraca);
- `ant_colony(problem, ants, iterations, rng, alpha, beta, rho, q, tau0)`: kolonia według pseudokodu, zwraca parę (najlepsza trasa, historia).

`tau` to lista *n* + 1 list po *n* + 1 liczb, a `tau[a][b]` to feromon na krawędzi między *a* i *b*. Trasy mierz wyłącznie przez `problem.tour_length(tour)`, a odległości bierz z `problem.distance(a, b)`.

Testy sprawdzają prawdopodobieństwa i aktualizację dokładnie, a wybory mrówki na 2000 ziarnach: częstość pierwszego przystanku musi zgadzać się z prawdopodobieństwem z dokładnością do 3 punktów procentowych. Całą kolonię sprawdzają na stałych ziarnach: na zamówieniu z 12 polami (20 mrówek, 50 iteracji, parametry domyślne) musi znaleźć najkrótszą trasę, o długości 124, w co najmniej 8 ziarnach na 10.

`task.py` nie importuje `introai.optimize.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/03_ant_colony_optimization
```

Zacznij od `transition_probabilities` i `update_pheromone`, które da się sprawdzić bez losowości. Potem `construct_tour`, a na końcu `ant_colony`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Jakości na dużych zamówieniach i przy innych parametrach.** Testy sprawdzają zamówienie z 12 polami i parametry domyślne.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków, ale eksperyment 3 w notebooku będzie trwał długo.
- **Sposobu losowania.** Testy przyjmują dowolny sposób, o ile korzysta z `rng` i daje właściwe prawdopodobieństwa.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego wynik porównania zależy od budżetu.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.optimize.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak α i β wpływają na to, czy kolonia znajdzie najkrótszą trasę?
2. Jak szybko przy różnym ρ wszystkie mrówki zaczynają budować tę samą trasę?
3. Która z czterech metod modułu wygrywa przy tej samej liczbie ocen, a która przy tym samym czasie?
4. Jak wygląda feromon na mapie po 50 iteracjach?

## Pytania kontrolne

1. Mrówka stoi w doku, a dwa przystanki są równie daleko. Na krawędzi do pierwszego jest dwa razy więcej feromonu. Ile razy bardziej prawdopodobny jest pierwszy przy α = 1? A przy α = 2?
2. Dlaczego feromon musi parować? Co się dzieje, gdy paruje za szybko?
3. Czym różni się kolonia przy α = 0 od zachłannej heurystyki „jedź do najbliższego nieodwiedzonego pola”?
4. W eksperymencie 3 kolonia wygrywa przy 5000 ocen, a przegrywa z wyżarzaniem przy tym samym czasie. Który budżet jest uczciwszy? Od czego to zależy w prawdziwym magazynie?
5. Kolonia przy dłuższym czasie nie poprawia wyniku 202, a wyżarzanie dochodzi do 200. Co zmieniłbyś w kolonii, żeby szukała dalej?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: prawdopodobieństwa</summary>

Najpierw policz wagę każdego nieodwiedzonego przystanku *j*: `tau[current][j] ** alpha * (1 / problem.distance(current, j)) ** beta`. Potem podziel każdą wagę przez sumę wszystkich wag. Słownik ma mieć klucze dokładnie z listy `unvisited`.

</details>

<details>
<summary>Podpowiedź 2: losowanie z wagami</summary>

`rng.choices(stops, weights=probabilities)[0]` losuje jeden element listy `stops`, każdy z podanym prawdopodobieństwem. Po wyborze usuń przystanek z listy nieodwiedzonych i przejdź do niego.

</details>

<details>
<summary>Podpowiedź 3: aktualizacja feromonu</summary>

Najpierw pomnóż każdą liczbę w tablicy przez `1 - rho`. Dopiero potem, dla każdej mrówki, przejdź po krawędziach listy `[0, *tour, 0]` i dodaj `q / length` do `tau[a][b]` i do `tau[b][a]`. Zmieniaj tablicę, którą dostałeś: kolonia używa tej samej tablicy w kolejnych iteracjach.

</details>

## Co zapamiętać

- ACO buduje rozwiązania krok po kroku. Następny krok mrówka wybiera losowo z prawdopodobieństwem proporcjonalnym do τ<sup>α</sup>η<sup>β</sup>.
- Feromon jest pamięcią kolonii: krótkie trasy go wzmacniają, a parowanie pozwala zapominać.
- Za szybkie wzmacnianie prowadzi do stagnacji, czyli przedwczesnej zbieżności kolonii.
- Wynik porównania metod zależy od tego, jak liczymy budżet. Na jedną ocenę trasy wygrywa ACO, a na sekundę wyżarzanie. Uczciwe porównanie podaje oba i mówi, który ma znaczenie w danym zastosowaniu.
- „Inspirowany naturą” nie znaczy „lepszy”. Metodę ocenia się na problemie, a nie po metaforze.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/03_ant_colony_optimization/](../../../solutions/04_nature_inspired/03_ant_colony_optimization/).
- To ostatnia lekcja core modułu 4. Lekcje opcjonalne pokazują optymalizację rojem cząstek ([4.4](../04_particle_swarm/README.pl.md)), algorytm genetyczny dla harmonogramu dostaw z modułu 3 ([4.5](../05_ga_for_scheduling/README.pl.md)), zachowania floty robotów ([4.6](../06_boids/README.pl.md)) i krytyczne spojrzenie na metody „inspirowane naturą” ([4.7](../07_metaphor_zoo/README.pl.md)).

## Bibliografia

- M. Dorigo, V. Maniezzo, A. Colorni, *Ant system: optimization by a colony of cooperating agents*, IEEE Transactions on Systems, Man, and Cybernetics, Part B 26(1), 1996, s. 29–41.
- M. Dorigo, T. Stützle, *Ant Colony Optimization*, MIT Press, 2004.
- T. Stützle, H. H. Hoos, *MAX–MIN Ant System*, Future Generation Computer Systems 16(8), 2000, s. 889–914.
- S. Goss, S. Aron, J.-L. Deneubourg, J. M. Pasteels, *Self-organized shortcuts in the Argentine ant*, Naturwissenschaften 76, 1989, s. 579–581.
