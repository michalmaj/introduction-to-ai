[English](answers.md) | **Polski**

# Lekcja 7.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/04_k_means/README.pl.md).

## Część A

```python
AT_FIRST_STATION = 3
FIRST_STATION = (1.333, 2.0)
SECOND_STATION = (4.8, 5.4)
SSE_AFTER = 30.667
ASSIGNMENT_CHANGES = False
```

<!-- generated:kmeans-step example=kmeans_exercise lang=pl -->
Punkty kompletacji (wiersz; kolumna) i stanowiska na start:

| Punkt | Wiersz | Kolumna |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 1 | 3 |
| 3 | 2 | 2 |
| 4 | 2 | 7 |
| 5 | 5 | 5 |
| 6 | 6 | 6 |
| 7 | 5 | 7 |
| 8 | 6 | 2 |

Stanowisko 1: (1; 2). Stanowisko 2: (6; 5).

**Aktualizacja 1.** Kwadraty odległości od stanowisk i najbliższe stanowisko:

| Punkt | Do stanowiska 1 | Do stanowiska 2 | Stanowisko |
|---|---|---|---|
| 1 | 1 | 41 | 1 |
| 2 | 1 | 29 | 1 |
| 3 | 1 | 25 | 1 |
| 4 | 26 | 20 | 2 |
| 5 | 25 | 1 | 2 |
| 6 | 41 | 1 | 2 |
| 7 | 41 | 5 | 2 |
| 8 | 25 | 9 | 2 |

Nowe stanowiska to średnie ich punktów:

- stanowisko 1, punkty 1, 2, 3: ((1 + 1 + 2) / 3; (1 + 3 + 2) / 3) ≈ (1,3333; 2);
- stanowisko 2, punkty 4, 5, 6, 7, 8: ((2 + 5 + 6 + 5 + 6) / 5; (7 + 5 + 6 + 7 + 2) / 5) = (4,8; 5,4).

SSE ≈ 30,6667.

Kolejne przypisanie jest takie samo, więc algorytm kończy po 1 aktualizacji.
<!-- /generated -->

Do stanowiska 1 trafiają trzy pobrania z lewego górnego rogu, a pozostałe pięć do stanowiska 2, w tym pobranie 8 z punktu (6; 2): do stanowiska (1; 2) ma 25, a do (6; 5) tylko 9. Po aktualizacji stanowisko 2 przesuwa się na (4,8; 5,4), więc pobranie 8 ma do niego 13, a do nowego stanowiska 1 (1,333; 2) ponad 21. Zostaje więc w swojej grupie, choć leży daleko od jej pozostałych punktów, i drugie przypisanie jest takie samo jak pierwsze. Algorytm kończy po jednej aktualizacji, a największą część SSE (13 z 30,667) daje właśnie pobranie 8.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `assign` zaczyna od stanowiska 0 i zmienia wybór tylko przy ściśle mniejszej odległości. `update_centroids` buduje nową listę, a stanowisko bez punktów przepisuje bez zmian. `k_means` trzyma poprzednie przypisanie (na początku `None`) i licznik aktualizacji.

Alternatywy:

- [update_with_running_sums.py](alternatives/update_with_running_sums.py) zbiera sumy współrzędnych i liczności grup w jednym przejściu po punktach, a potem dzieli;
- [assign_with_min_key.py](alternatives/assign_with_min_key.py) bierze `min` po indeksach z kluczem (odległość, indeks), więc przy remisie wygrywa mniejszy indeks.

## Pytania kontrolne

### 1. Dlaczego SSE nie rośnie i dlaczego algorytm się kończy

Przypisanie każdego punktu do najbliższego stanowiska nie może zwiększyć jego odległości, więc nie zwiększa SSE. Średnia grupy to punkt, od którego suma kwadratów odległości punktów grupy jest najmniejsza, więc przesunięcie stanowiska na średnią też nie zwiększa SSE. Każdy krok zostawia SSE bez zmian albo je zmniejsza. Możliwych przypisań *n* punktów do *k* stanowisk jest skończenie wiele, a SSE nie rośnie, więc przy stałej regule remisów algorytm nie może krążyć bez końca i kończy po skończonej liczbie kroków.

Dobra odpowiedź zawiera:

- że oba kroki nie zwiększają SSE (najbliższe stanowisko, średnia minimalizuje sumę kwadratów);
- że przypisań jest skończenie wiele, więc algorytm nie może krążyć bez końca.

### 2. Minima lokalne w praktyce

Uruchomiłbym k-means wiele razy z różnych startów i wybrał przebieg o najmniejszym SSE. Jeden przebieg na 600 punktach to ułamek sekundy, więc 20–50 startów to mały koszt. Najlepiej startować z k-means++, które częściej trafia (13 i 18 na 50 zamiast 8 i 13). To ten sam problem co przy wspinaczce i symulowanym wyżarzaniu w module 4: algorytm lokalny kończy w najbliższym dołku, a pomagają restarty i lepszy start.

Dobra odpowiedź zawiera:

- wiele startów i wybór najmniejszego SSE (opcjonalnie k-means++);
- powiązanie z przeszukiwaniem lokalnym i restartami z modułu 4.

### 3. Dlaczego nie najmniejsze SSE

SSE zawsze maleje, gdy dochodzi stanowisko, a przy *k* = *n* spada do zera: każdy punkt ma własne stanowisko. Najmniejsze SSE wybrałoby więc zawsze tyle stanowisk, ile pobrań, co nie ma sensu. Łokieć (tu *k* = 3) pokazuje, gdzie kolejne stanowiska przestają dużo dawać. Decyzja powinna jednak łączyć koszt stanowiska (miejsce, sprzęt, ludzie) z oszczędzonym czasem chodzenia. Na przykład czwarte stanowisko skraca średnią drogę tylko z 6,27 do 5,99 pola (eksperyment 6).

Dobra odpowiedź zawiera:

- że SSE maleje do zera, więc samo nie wskaże *k*;
- łokieć jako wskazówkę i koszt stanowisk albo inne kryterium spoza danych.

### 4. Stanowisko na regale

k-means minimalizuje kwadraty odległości w linii prostej i nie wie o regałach. Średnia współrzędnych grupy może wypaść w środku regału, a droga między dwoma polami po obu stronach regału jest dużo dłuższa niż linia prosta. Można przesunąć stanowisko na najbliższe wolne pole albo, lepiej, wybrać dla każdej grupy wolne pole o najmniejszej łącznej drodze do jej punktów (medoid liczony drogą: 6,05 zamiast 6,27). Pełniejsze rozwiązanie to algorytm k-medoids z odległością liczoną przeszukiwaniem wszerz.

Dobra odpowiedź zawiera:

- że k-means liczy linię prostą i średnią, nie drogę;
- poprawkę: wolne pole, medoid po drodze albo k-medoids.

### 5. Grupy robotów a naprawy

k-means dzieli przestrzeń tak, żeby zmniejszyć SSE, a najwięcej punktów jest wśród sprawnych robotów, więc trzy z pięciu grup dzielą zdrową większość. Rzadkie usterki nie tworzą osobnych gęstych skupisk, tylko „ogony” przy zdrowych robotach. Grupowanie nie wie, co jest dla serwisu ważne. Takie grupy mogą się jednak przydać: do przejrzenia nietypowych robotów (np. grupa z wysoką temperaturą i niską prędkością), do sprawdzenia, czy w danych są podgrupy (inne modele robotów), albo jako cecha dla innego modelu. Znaczenie grupie musi nadać człowiek.

Dobra odpowiedź zawiera:

- że grupy wynikają z gęstości danych i SSE, nie z etykiet, a sprawne roboty dominują;
- przykład użycia i to, że znaczenie nadaje człowiek albo etykiety.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Dane | 600 pobrań na 207 różnych polach (272 pola przy regałach) |
| Eksperyment 1, *k* = 3 (najlepszy z 10 startów k-means++) | stanowiska (5,58; 7,58), (10,8; 30,53), (7,84; 20,03); 5 aktualizacji; SSE 16 572; 203, 202 i 195 pobrań |
| Eksperyment 2, najmniejsze SSE z 10 startów, *k* = 1…8 | 72 824 / 26 315 / 16 572 / 13 829 / 11 181 / 9 411 / 8 066 / 7 012 |
| Eksperyment 3, *k* = 4, SSE najwyżej o 1% większe od najlepszego | losowe starty 8 z 50, k-means++ 13 z 50 |
| Eksperyment 3, *k* = 5, SSE najwyżej o 1% większe od najlepszego | losowe starty 13 z 50, k-means++ 18 z 50 |
| Eksperyment 4, stanowisko na regale | (7,84; 20,03) |
| Eksperyment 4, stanowiska przesunięte na wolne pola | linia prosta 4,76, droga 6,27 pola |
| Eksperyment 4, pola wybrane po drodze | linia prosta 4,84, droga 6,05 pola |
| Eksperyment 5, grupy robotów (5 grup) | 495 z 512, 458 z 465 i 492 z 502 to `wait`; grupa z 176 `reduce_load` i 118 `wait`; grupa z 75 `replace_battery`, 19 `repair_charger` i 105 `wait` |
| Eksperyment 6, *k* = 4 | SSE 13 773, droga 5,99 pola |
| Czas notebooka | ok. 16 s na wersję językową |

Przy *k* = 4 najlepszy z 10 startów w eksperymencie 2 ma SSE 13 829, a najlepszy ze 100 startów w eksperymencie 3 ma 13 745, więc 10 startów nie wystarczyło, żeby trafić w najlepszy znany podział. W eksperymencie 6 inne ziarno dało 13 773.
