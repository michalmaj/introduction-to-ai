[English](answers.md) | **Polski**

# Lekcja 4.2 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/02_genetic_algorithms/README.pl.md).

## Część A

Odpowiedź:

```python
CROSSOVER_CHILDREN = [[6, 5, 1, 8, 2, 4, 7, 3], [7, 1, 5, 2, 8, 6, 4, 3]]
TOURNAMENT_WINNERS = [5, 3, 2]
ROULETTE = [0.3704, 0.2963, 0.1852, 0.1481]
```

**Pierwsze dziecko, OX(rodzic 1, rodzic 2):**

<!-- generated:ga-table example=ox_exercise lang=pl -->
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Rodzic 1 | 3 | 7 | **1** | **8** | **2** | 6 | 4 | 5 |
| Rodzic 2 | 6 | 1 | 5 | 2 | 8 | 4 | 7 | 3 |
| Dziecko | 6 | 5 | **1** | **8** | **2** | 4 | 7 | 3 |

1. Dziecko zachowuje odcinek rodzica 1 na pozycjach 2…4: [1, 8, 2].
2. Geny rodzica 2 od pozycji 5, z zawinięciem na początek: [4, 7, 3, 6, 1, 5, 2, 8].
3. Bez genów z odcinka: [4, 7, 3, 6, 5].
4. Wypełniają po kolei pozycje 5, 6, 7, 0, 1.
<!-- /generated -->

**Drugie dziecko, OX(rodzic 2, rodzic 1).** Dziecko zachowuje fragment rodzica 2 na pozycjach 2…4: [5, 2, 8]. Geny rodzica 1 od pozycji 5, z zawinięciem: [6, 4, 5, 3, 7, 1, 8, 2]. Bez genów z fragmentu: [6, 4, 3, 7, 1]. Trafiają kolejno na pozycje 5, 6, 7, 0, 1, więc dziecko to [7, 1, 5, 2, 8, 6, 4, 3].

**Turnieje:**

<!-- generated:ga-table example=tournament_exercise lang=pl -->
| Osobnik | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Długość trasy | 58 | 44 | 61 | 44 | 70 | 52 |

Turnieje: [0, 2, 5], [4, 3, 1], [2, 4].

Zwycięzcy: 5, 3, 2.
<!-- /generated -->

W drugim turnieju osobniki 3 i 1 mają tę samą długość, 44. Wygrywa 3, bo stoi na liście zawodników wcześniej. Odpowiedzią są indeksy, a nie długości.

**Ruletka:**

<!-- generated:ga-table example=roulette_exercise lang=pl -->
| Osobnik | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Długość trasy | 20 | 25 | 40 | 50 |
| 1/L | 0,0500 | 0,0400 | 0,0250 | 0,0200 |
| Prawdopodobieństwo | 0,3704 | 0,2963 | 0,1852 | 0,1481 |

Suma 1/L: 0,1350.
<!-- /generated -->

Trasa o długości 20 jest wybierana dwa i pół raza częściej niż trasa o długości 50, bo 50/20 = 2,5.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. Elitę wybiera `lengths.index(min(lengths))`, czyli pierwszą z najkrótszych tras. Mutacja zmienia tylko nowe dziecko, przez `reverse_segment`, które zwraca nową listę.

Alternatywy:

- [sorted_population.py](alternatives/sorted_population.py) sortuje populację według długości w każdym pokoleniu. Elitą jest wtedy pierwsza trasa, a turnieje porównują indeksy w posortowanej populacji.
- [contestants_with_replacement.py](alternatives/contestants_with_replacement.py) losuje zawodników ze zwracaniem, przez `rng.choices`. Trasa może wtedy trafić do turnieju dwa razy, więc selekcja jest trochę słabsza, ale algorytm działa.
- [two_elites.py](alternatives/two_elites.py) przenosi do następnego pokolenia dwie najlepsze trasy zamiast jednej.
- [crossover_by_positions.py](alternatives/crossover_by_positions.py) zapisuje OX jako pętlę po wolnych pozycjach zamiast wycinków list.

## Pytania kontrolne

### 1. Hetmany a trasy

W kodowaniu z AIMA każdy ciąg 8 cyfr jest poprawnym ustawieniem: w każdej kolumnie stoi jeden hetman, a powtórzone cyfry oznaczają tylko hetmany w tym samym wierszu, które się atakują. Przystosowanie karze to, ale ustawienie istnieje. Trasa ma ograniczenie, którego ciąg cyfr nie ma: każdy przystanek musi wystąpić dokładnie raz. Krzyżowanie jednopunktowe tego nie pilnuje, więc w eksperymencie 1 aż 985 dzieci na 1000 nie było trasami. Gdyby hetmany kodować permutacją (w każdym wierszu i każdej kolumnie po jednym hetmanie), znikłyby ataki w wierszach, ale krzyżowanie jednopunktowe znów psułoby permutację i trzeba by użyć OX albo innego operatora dla permutacji.

Dobra odpowiedź zawiera:

- spostrzeżenie, że każdy ciąg cyfr jest poprawnym ustawieniem hetmanów;
- ograniczenie permutacji w trasach i skutek krzyżowania jednopunktowego;
- wniosek, że kodowanie i operatory trzeba dobierać razem.

### 2. Po co elityzm

Selekcja jest losowa, a dziecko bywa gorsze od rodziców, więc bez elityzmu najlepsza trasa może nie przejść do następnego pokolenia. Historia najlepszych długości przestaje wtedy być nierosnąca: zdarzają się pokolenia gorsze od poprzednich. Wersja bez elityzmu (populacja 60, 150 pokoleń, mutacja 0,5) nie znalazła optimum 124 w żadnym z 10 ziaren, a trasę nie dłuższą niż 130 tylko w jednym; najgorsza skończyła z długością 182. Wersja z elityzmem: optimum w 9 ziarnach, a trasę nie dłuższą niż 130 we wszystkich 10.

Dobra odpowiedź zawiera:

- przyczynę: losowa selekcja i dzieci gorsze od rodziców;
- skutek w historii: najlepsza długość może rosnąć;
- uwagę, że elityzm kosztuje jedno miejsce w populacji i zmniejsza trochę różnorodność.

### 3. Silna selekcja i rzadka mutacja

Duże *k* sprawia, że rodzicami prawie zawsze zostają najlepsze trasy, a rzadka mutacja prawie nic nie zmienia. Populacja szybko wypełnia się kopiami kilku tras, czyli traci różnorodność. Krzyżowanie dwóch takich samych tras daje tę samą trasę, więc poszukiwanie staje, zanim znajdzie najlepszą: to przedwczesna zbieżność. W eksperymencie 3 przy mutacji 0,05 po 50 pokoleniach zostało 9 różnych tras na 60. W eksperymencie 2 populacja 20 z mutacją 0,05 nie znalazła optimum w żadnym ziarnie.

Dobra odpowiedź zawiera:

- utratę różnorodności jako mechanizm;
- nazwę zjawiska: przedwczesna zbieżność;
- dane z eksperymentu 2 albo 3.

### 4. Dlaczego algorytm genetyczny przegrał z wyżarzaniem

Wyżarzanie wydaje każdą ocenę na jeden mały ruch od bieżącej, zwykle dobrej trasy, więc pod koniec biegu prawie każdy krok schodzi w dół albo przechodzi po plateau. Dziecko z OX i losowej mutacji jest zwykle dalekie od obu rodziców i najczęściej gorsze od nich. Większość z 20 000 ocen algorytm genetyczny wydaje na trasy, które nic nie wnoszą, a nie ma mechanizmu dopracowania dobrej trasy w szczegółach. Na 40 polach skończył z trasami 342–398, a wyżarzanie z 200–204.

Nie wynika z tego, że algorytm genetyczny jest gorszy w ogóle. Wynik dotyczy tego problemu, tego kodowania i tych operatorów. Krzyżowanie pomaga tam, gdzie dobre rozwiązania składają się z niezależnych dobrych części. Tak jest na przykład w planach z ograniczeniami, które wrócą w lekcji 4.5. Na trasach algorytm genetyczny działa dobrze dopiero z przeszukiwaniem lokalnym. Że żadna metoda nie wygrywa na wszystkich problemach, mówi twierdzenie no free lunch z lekcji 4.7.

Dobra odpowiedź zawiera:

- na co każda metoda wydaje oceny tras;
- brak lokalnego dopracowania w GA;
- wniosek ograniczony do tego problemu i operatorów;
- przykład sytuacji, w której krzyżowanie może pomóc, albo wzmiankę o algorytmie memetycznym.

### 5. Czy algorytm memetyczny jest lepszy od wyżarzania

Nie, to jeszcze nie dowód. Jedno uruchomienie algorytmu memetycznego zmierzyło 164 230 tras, ponad osiem razy więcej niż wyżarzanie w eksperymencie 4 (20 000). Uczciwe porównanie wymaga tego samego budżetu: wyżarzanie z budżetem 300 000 ocen znajduje trasę o długości 200 we wszystkich ziarnach, co pokazuje eksperyment 3 w lekcji 4.3. Do tego pięć ziaren to mało, a obie metody osiągnęły tę samą najlepszą znaną długość, więc nie widać, która jest lepsza. Trzeba by trudniejszego zamówienia, większej liczby ziaren i tego samego budżetu, liczonego w ocenach albo w czasie.

Dobra odpowiedź zawiera:

- różnicę budżetów (164 230 a 20 000 ocen);
- warunki uczciwego porównania: ten sam budżet, wiele ziaren, problem, na którym metody się różnią;
- uwagę, że budżet można liczyć w ocenach albo w czasie i że wynik może od tego zależeć.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Krzyżowanie jednopunktowe, 1000 par z 12 przystankami | 985 dzieci nie jest trasami; średnio brakuje 2,2 przystanku |
| Krzyżowanie porządkowe, te same pary | 0 dzieci niebędących trasami |
| Ziarna na 10 z trasą 124, 9000 ocen: populacja 20 / 60 / 150, mutacja 0,05 | 0 / 5 / 8 |
| to samo, mutacja 0,2 | 4 / 7 / 7 |
| to samo, mutacja 0,5 | 6 / 9 / 1 |
| Różne trasy w populacji 60, pokolenia 0 / 10 / 25 / 50 / 100, mutacja 0,05 | 60 / 48 / 26 / 9 / 15 |
| to samo, mutacja 0,5 | 60 / 60 / 58 / 57 / 60 |
| 40 pól, 20 000 ocen: GA (populacja 100) | 342, 344, 354, 364, 398 |
| 40 pól, 20 000 ocen: wyżarzanie | 200, 200, 200, 200, 204 |
| Algorytm memetyczny, populacja 20, 10 pokoleń | 200 we wszystkich 5 ziarnach; 164 230 ocen na uruchomienie |
