[English](README.md) | **Polski**

# Lekcja 7.4 — Grupowanie k-means

**Opcjonalna** · Wymagania: 7.3 Perceptron i mała sieć neuronowa (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- wyjaśnisz, czym uczenie bez etykiet różni się od uczenia z etykietami i po co mu funkcja celu;
- zaimplementujesz algorytm k-means (algorytm Lloyda) z jego regułami: remisy, puste grupy, zatrzymanie;
- wyjaśnisz, dlaczego k-means kończy w minimum lokalnym i co dają wiele startów i k-means++;
- dobierzesz liczbę grup metodą „łokcia” i powiesz, czego ta metoda nie rozstrzyga;
- wskażesz, kiedy odległość w linii prostej źle opisuje świat, i odróżnisz grupę w danych od jej znaczenia.

## Problem

W hali magazynu pracownicy zbierają towar z regałów i niosą go do stanowiska pakowania. Kierownik chce postawić kilka stanowisk tak, żeby droga od miejsca pobrania do najbliższego stanowiska była krótka. Ma dziennik: 600 ostatnich pobrań, każde to pole przy regale, zapisane jako (wiersz; kolumna) na mapie hali. Na mapie widać, że pobrania skupiają się w kilku miejscach, bo tam leżą najczęściej zamawiane towary.

Tym razem dziennik nie ma etykiet. Nikt nie wie, które pobranie „należy” do którego stanowiska, bo stanowisk jeszcze nie ma. Trzeba je znaleźć z samych danych.

Jeśli robiłeś moduł 4: to ta sama mapa `picking` (plik `data/maps/picking.txt`), na której robot kompletował zamówienia. Pola, na których pobiera się towar, to wolne pola przylegające do regału.

## Intuicja

Postaw stanowiska gdziekolwiek. Każde pobranie przypisz do najbliższego stanowiska. Teraz każde stanowisko ma swoją grupę pobrań: przesuń je na środek tej grupy. Po przesunięciu niektóre pobrania mają bliżej do innego stanowiska, więc przypisz je od nowa, i tak dalej. Gdy przypisanie przestaje się zmieniać, stanowiska stoją na środkach swoich grup. To jest k-means.

## Uczenie bez etykiet

W lekcjach 7.1–7.3 każdy przykład miał etykietę i model uczył się ją przewidywać. W **uczeniu nienadzorowanym** etykiet nie ma, a program szuka struktury w samych danych. Najczęstsze zadanie to **grupowanie** (*clustering*): podzielić przykłady na grupy podobnych.

Bez etykiet nie ma trafności. Żeby powiedzieć, które grupowanie jest lepsze, trzeba wybrać **funkcję celu**. W k-means jest to suma kwadratów odległości punktów od środków ich grup:

$$\text{SSE} = \sum_{i=1}^{n} \lVert x_i - c_{g(i)} \rVert^2,$$

gdzie *c*<sub>*j*</sub> to środek grupy *j* (u nas stanowisko), a *g*(*i*) to grupa punktu *x*<sub>*i*</sub>. Skrót SSE pochodzi od angielskiego *sum of squared errors*. Małe SSE znaczy, że punkty leżą blisko swoich stanowisk. Kwadrat sprawia, że daleki punkt waży dużo więcej niż bliski.

## Algorytm Lloyda

Algorytm k-means (w tej postaci opisany przez Stuarta Lloyda) zaczyna od *k* stanowisk i powtarza dwa kroki:

1. **przypisanie:** każdy punkt trafia do najbliższego stanowiska;
2. **aktualizacja:** każde stanowisko przesuwa się na średnią swoich punktów (średni wiersz i średnią kolumnę).

Potrzebne są trzy reguły, żeby dwie poprawne implementacje dawały ten sam wynik:

- punkt w tej samej odległości od dwóch stanowisk trafia do stanowiska o mniejszym numerze;
- stanowisko, które nie dostało żadnego punktu, zostaje tam, gdzie było (średnia z niczego nie istnieje);
- algorytm kończy, gdy nowe przypisanie jest takie samo jak poprzednie.

### Pseudokod

```
funkcja K-MEANS(punkty, stanowiska, najwyżej):
    przypisanie ← brak
    aktualizacje ← 0
    dopóki aktualizacje < najwyżej:
        nowe ← dla każdego punktu numer najbliższego stanowiska (remis: mniejszy numer)
        jeśli nowe = przypisanie: zakończ
        przypisanie ← nowe
        dla każdego stanowiska j:
            jeśli ma punkty: stanowisko j ← średnia jego punktów
            (inaczej zostaje na miejscu)
        aktualizacje ← aktualizacje + 1
    zwróć stanowiska, przypisanie, aktualizacje
```

Liczba aktualizacji to liczba przesunięć stanowisk. Pierwsze przypisanie zawsze kończy się aktualizacją, więc nawet stanowiska, które od początku stoją na średnich swoich punktów, dają jedną aktualizację (która niczego nie przesuwa). Ostatnie przypisanie, to bez zmian, nie jest aktualizacją. W kodzie stanowiska mają indeksy od 0: stanowisko 1 to indeks 0.

**Dlaczego to się kończy?** Żaden krok nie zwiększa SSE. Przypisanie do najbliższego stanowiska nie może zwiększyć odległości żadnego punktu. Średnia to punkt, dla którego suma kwadratów odległości od punktów grupy jest najmniejsza, więc przesunięcie na średnią też nie zwiększa SSE. Możliwych przypisań jest skończenie wiele, a SSE nie rośnie, więc algorytm nie może krążyć bez końca i w końcu się zatrzymuje.

## Minima lokalne i wiele startów

k-means kończy, gdy żaden z dwóch kroków niczego nie poprawia. To jednak tylko **minimum lokalne**, tak jak szczyt, na który wchodzi wspinaczka w lekcji 4.1. Z innych stanowisk startowych algorytm może skończyć w innym podziale, z wyższym SSE. Dla *k* = 4 i 50 startów z losowych punktów tylko 8 daje SSE najwyżej o 1% większe od najlepszego znalezionego (eksperyment 3).

Dlatego k-means uruchamia się wiele razy i bierze przebieg o najmniejszym SSE, jak restarty w module 4. Pomaga też lepszy wybór startu. **k-means++** wybiera pierwsze stanowisko losowo, a każde następne z prawdopodobieństwem proporcjonalnym do kwadratu odległości od najbliższego już wybranego, więc stanowiska startowe są rozrzucone. W naszym pomiarze k-means++ trafia częściej (13 na 50 przy *k* = 4 i 18 na 50 przy *k* = 5, wobec 8 i 13 dla losowych startów), ale większość startów i tak kończy w gorszym minimum. Nie zawsze też pomaga: przy *k* = 4 najgorszy przebieg z k-means++ (SSE 14 801) jest gorszy od najgorszego z losowych startów (14 389). Lepszy start zmniejsza liczbę potrzebnych restartów, ale ich nie zastępuje.

## Ile grup? Łokieć

SSE maleje z każdym dodanym stanowiskiem, aż do zera przy jednym stanowisku na każdy punkt. Najmniejsze SSE nie może więc decydować o *k*. Popularny sposób to **łokieć**: narysować najmniejsze SSE w zależności od *k* i szukać miejsca, za którym krzywa przestaje opadać stromo. U nas SSE spada z 72 824 (*k* = 1) do 26 315 i 16 572, a potem już wolno: 13 829, 11 181, 9 411… Łokieć wypada przy *k* = 3, bo dane mają trzy ruchliwe strefy (eksperyment 2).

Łokieć to wskazówka, nie reguła. O liczbie stanowisk decyduje ich koszt i to, o ile skracają drogę, a te liczby zna kierownik, nie algorytm.

## Linia prosta a droga między regałami

k-means liczy odległość w linii prostej. Pracownik chodzi alejkami. Średnia współrzędnych grupy może wypaść w środku regału: przy *k* = 3 jedno z trzech stanowisk ląduje na regale (eksperyment 4). Po przesunięciu stanowisk na najbliższe wolne pola średnia odległość w linii prostej wynosi 4,76 pola, a średnia droga, liczona przeszukiwaniem wszerz jak w module 2, aż 6,27 pola.

Można to poprawić, wybierając dla każdej grupy wolne pole, z którego łączna droga do jej punktów jest najmniejsza. Takie pole to **medoid** grupy liczony drogą. Średnia droga spada wtedy do 6,05 pola. Algorytm, który od początku wybiera stanowiska spośród pól i liczy drogę zamiast linii prostej, nazywa się k-medoids. Jest wolniejszy, bo nie da się w nim po prostu policzyć średniej.

## Grupy w danych a ich znaczenie

k-means działa na dowolnych liczbach. Na standaryzowanych pomiarach robotów z lekcji 7.1 pięć grup nie odpowiada pięciu naprawom (eksperyment 5). Trzy grupy to prawie same sprawne roboty: k-means podzielił zdrową większość, bo tam jest najwięcej punktów. Jedna grupa zbiera 176 z 203 robotów z przeciążeniem, ale też 118 sprawnych, a jedna 75 z 87 robotów ze zużytą baterią i 19 z 25 z zepsutą ładowarką, razem ze 105 sprawnymi. Grupowanie znajduje strukturę w danych. Co ona znaczy, musi powiedzieć człowiek albo etykiety.

## Ograniczenia

- **Liczbę grup wybiera człowiek.** Łokieć bywa niewyraźny, a SSE nie zna kosztów.
- **Grupy okrągłe i podobnej wielkości.** k-means dzieli przestrzeń prostymi granicami w połowie między stanowiskami, więc słabo radzi sobie z grupami wydłużonymi albo o bardzo różnej gęstości.
- **Jednostki.** Jak w kNN, cechy w różnych jednostkach trzeba najpierw standaryzować (lekcja 7.1). Wiersze i kolumny mapy mają tę samą jednostkę, więc tu tego nie robimy.
- **Odległość.** Linia prosta nie zawsze opisuje świat, a średnia może wypaść tam, gdzie nic nie może stać.

## Prześledź ręcznie

### Przykład rozwiązany: osiem pobrań, dwa stanowiska

<!-- generated:kmeans-step example=kmeans_worked lang=pl -->
Punkty kompletacji (wiersz; kolumna) i stanowiska na start:

| Punkt | Wiersz | Kolumna |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 1 |
| 3 | 1 | 3 |
| 4 | 5 | 5 |
| 5 | 6 | 6 |
| 6 | 6 | 4 |
| 7 | 1 | 5 |
| 8 | 2 | 5 |

Stanowisko 1: (1; 1). Stanowisko 2: (5; 5).

**Aktualizacja 1.** Kwadraty odległości od stanowisk i najbliższe stanowisko:

| Punkt | Do stanowiska 1 | Do stanowiska 2 | Stanowisko |
|---|---|---|---|
| 1 | 0 | 32 | 1 |
| 2 | 1 | 25 | 1 |
| 3 | 4 | 20 | 1 |
| 4 | 32 | 0 | 2 |
| 5 | 50 | 2 | 2 |
| 6 | 34 | 2 | 2 |
| 7 | 16 | 16 | 1 (remis) |
| 8 | 17 | 9 | 2 |

Nowe stanowiska to średnie ich punktów:

- stanowisko 1, punkty 1, 2, 3, 7: ((1 + 2 + 1 + 1) / 4; (1 + 1 + 3 + 5) / 4) = (1,25; 2,5);
- stanowisko 2, punkty 4, 5, 6, 8: ((5 + 6 + 6 + 2) / 4; (5 + 6 + 4 + 5) / 4) = (4,75; 5).

SSE = 24,5.

**Aktualizacja 2.** Kwadraty odległości od stanowisk i najbliższe stanowisko:

| Punkt | Do stanowiska 1 | Do stanowiska 2 | Stanowisko |
|---|---|---|---|
| 1 | 2,3125 | 30,0625 | 1 |
| 2 | 2,8125 | 23,5625 | 1 |
| 3 | 0,3125 | 18,0625 | 1 |
| 4 | 20,3125 | 0,0625 | 2 |
| 5 | 34,8125 | 2,5625 | 2 |
| 6 | 24,8125 | 2,5625 | 2 |
| 7 | 6,3125 | 14,0625 | 1 |
| 8 | 6,8125 | 7,5625 | 1 (zmiana) |

Nowe stanowiska to średnie ich punktów:

- stanowisko 1, punkty 1, 2, 3, 7, 8: ((1 + 2 + 1 + 1 + 2) / 5; (1 + 1 + 3 + 5 + 5) / 5) = (1,4; 3);
- stanowisko 2, punkty 4, 5, 6: ((5 + 6 + 6) / 3; (5 + 6 + 4) / 3) ≈ (5,6667; 5).

SSE ≈ 19,8667.

Kolejne przypisanie jest takie samo, więc algorytm kończy po 2 aktualizacjach.
<!-- /generated -->

Punkt 7 leży w tej samej odległości od obu stanowisk startowych, więc trafia do stanowiska 1, które ma mniejszy numer. Po pierwszej aktualizacji stanowisko 1 przesuwa się w prawo i punkt 8 ma do niego bliżej niż do stanowiska 2, więc w drugim przypisaniu zmienia grupę. Trzecie przypisanie jest takie samo jak drugie: algorytm kończy po 2 aktualizacjach.

### Twoja kolej

Osiem innych pobrań i dwa stanowiska startowe:

<!-- generated:kmeans-step example=kmeans_exercise lang=pl show=inputs -->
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
<!-- /generated -->

Wykonaj jedno przypisanie i jedną aktualizację, a potem sprawdź drugie przypisanie. Wpisz w `task.py`:

- `AT_FIRST_STATION`: ile pobrań trafia w pierwszym przypisaniu do stanowiska 1;
- `FIRST_STATION` i `SECOND_STATION`: stanowiska 1 i 2 po pierwszej aktualizacji, jako krotki (wiersz, kolumna);
- `SSE_AFTER`: SSE po pierwszej aktualizacji (nowe stanowiska, pierwsze przypisanie);
- `ASSIGNMENT_CHANGES`: czy drugie przypisanie różni się od pierwszego (`True` albo `False`).

## Własności

| | k-means |
|---|---|
| Dane | punkty bez etykiet i liczba grup *k* |
| Cel | najmniejsza suma kwadratów odległości od środków grup (SSE) |
| Krok | przypisanie do najbliższego środka, potem średnia każdej grupy |
| Zbieżność | SSE nie rośnie, algorytm kończy po skończonej liczbie kroków, w minimum lokalnym |
| Koszt | *n* · *k* odległości na przypisanie |
| Start | wynik zależy od startu: wiele startów, k-means++ |
| Remisy | punkt do stanowiska o mniejszym numerze; puste stanowisko zostaje na miejscu |

## Częste błędy

1. **Remis do późniejszego stanowiska.** `assign` porównuje przez `<=`, więc punkt w tej samej odległości od dwóch stanowisk trafia do stanowiska o większym numerze.
2. **Puste stanowisko odskakuje.** `update_centroids` przesuwa stanowisko bez punktów do (0; 0). Takie stanowisko powinno zostać na miejscu.
3. **Stare stanowisko w średniej.** `update_centroids` liczy średnią z punktów grupy i starego stanowiska, jakby było jeszcze jednym punktem.
4. **Odległości zamiast kwadratów.** `sse` dodaje zwykłe odległości. Funkcja celu k-means to suma kwadratów.
5. **O jedną aktualizację za dużo.** `k_means` liczy też ostatnie przypisanie, to bez zmian, jako aktualizację.
6. **Stanowiska zmieniane w miejscu.** `update_centroids` wpisuje nowe stanowiska do listy, którą dostała. Kod, który z niej korzysta, traci stanowiska startowe.
7. **Najbliższe stanowisko zamiast własnego.** `sse` mierzy każdy punkt do najbliższego stanowiska, a nie do tego z przypisania. Po aktualizacji to nie to samo: punkt może mieć bliżej do innego stanowiska, ale do kolejnego przypisania należy do swojej grupy.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczbę pobrań wpisz jako liczbę całkowitą, stanowiska jako krotki (wiersz, kolumna), a SSE jako liczbę, z wartościami zaokrąglonymi do trzech miejsc po przecinku i z kropką dziesiętną. Ostatnia odpowiedź to `True` albo `False`. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje według pseudokodu:

- `assign(points, centroids)`: lista indeksów najbliższego stanowiska dla każdego punktu, przy remisie mniejszy indeks;
- `update_centroids(points, labels, centroids)`: nowa lista stanowisk: średnie punktów każdej grupy, a stanowisko bez punktów zostaje na miejscu;
- `sse(points, centroids, labels)`: suma kwadratów odległości punktów od ich stanowisk;
- `k_means(points, centroids, max_iterations=100)`: trójka (stanowiska, przypisanie, liczba aktualizacji). Po `max_iterations` aktualizacjach funkcja kończy i zwraca przypisanie, którego użyła ostatnia aktualizacja.

Punkt to krotka liczb, np. (3.0, 12.0). Stanowiska to lista punktów, a przypisanie to lista indeksów stanowisk (0, 1, …). Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `assign` na przykładach, w tym remisy dwóch i trzech stanowisk w obu kolejnościach;
- `update_centroids`: średnie, grupę z jednym punktem, puste grupy i trzy współrzędne;
- `sse` na przykładach, w tym z punktem przypisanym do dalszego stanowiska (jak po aktualizacji);
- `k_means` na przykładzie rozwiązanym (2 aktualizacje), dla stanowisk już na średnich (1 aktualizacja), ze stanowiskiem daleko od wszystkich punktów (zostaje na miejscu) i na 600 pobraniach ze startów k-means++, porównane z wersją wzorcową, w tym liczbę aktualizacji;
- że `k_means` przestrzega `max_iterations` i że jego wynik jest stabilny (każdy punkt jest przypisany do najbliższego ze zwróconych stanowisk);
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/04_k_means
```

Zacznij od `assign`, potem napisz `update_centroids` i `sse`, a na końcu `k_means`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego k-means się zatrzymuje i dlaczego nie zawsze w najlepszym podziale.
- Potrafisz wyjaśnić, dlaczego najmniejsze SSE nie mówi, ile postawić stanowisk.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu liczenia.** Pętla, `min` z kluczem albo sumy liczone w jednym przejściu dają ten sam wynik. Testy przyjmują każdy sposób, który zachowuje reguły.
- **Pierwiastka w `assign`.** Najbliższe stanowisko jest to samo dla odległości i dla jej kwadratu, więc testy nie sprawdzają, którą z nich porównujesz.
- **Wyboru startu i liczby startów.** k-means++ i restarty daje pakiet kursu.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, co znaczy grupa.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Pobrania na mapie i trzy stanowiska z Twojego `k_means`.
2. Łokieć: najmniejsze SSE dla *k* od 1 do 8.
3. Minima lokalne: ile z 50 startów, losowych i k-means++, kończy w najlepszym podziale.
4. Linia prosta a droga między regałami: stanowiska na regale, przesunięte na wolne pola i wybrane po drodze.
5. Grupy robotów z dziennika serwisu a ich naprawy.
6. Twoja kolej: inne *k*.

## Pytania kontrolne

1. Dlaczego SSE nigdy nie rośnie w czasie działania k-means? Dlaczego algorytm kończy po skończonej liczbie kroków?
2. Dla *k* = 4 tylko 8 z 50 losowych startów i 13 z 50 startów k-means++ daje SSE najwyżej o 1% większe od najlepszego. Co zrobiłbyś w praktyce? Z czym z modułu 4 to się łączy?
3. SSE maleje z każdym stanowiskiem, aż do zera. Dlaczego nie wybieramy *k* o najmniejszym SSE? Jak zdecydowałbyś, ile postawić stanowisk?
4. Jedno ze stanowisk wypada na regale, a średnia droga (6,27 pola) jest dłuższa niż odległość w linii prostej (4,76 pola). Skąd ta różnica? Jak poprawić wybór stanowisk, żeby liczyła się droga?
5. Pięć grup robotów z dziennika serwisu nie odpowiada pięciu naprawom. Dlaczego? Do czego takie grupy mogłyby się mimo to przydać?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: assign i sse</summary>

Dla każdego punktu zacznij od `best = 0` i przejdź po stanowiskach `1, 2, …`. Zmieniaj `best` tylko wtedy, gdy kwadrat odległości jest ściśle mniejszy, wtedy remis zostaje przy mniejszym indeksie. Przyda się mała funkcja pomocnicza `squared_distance(a, b)`, którą napiszesz sam. `sse` to suma `squared_distance(p, centroids[label])` po parach z `zip(points, labels)`.

</details>

<details>
<summary>Podpowiedź 2: update_centroids</summary>

Dla każdego `j` zbierz punkty z etykietą `j`. Jeśli lista nie jest pusta, policz średnią każdej współrzędnej i zapisz krotkę. Jeśli jest pusta, dopisz `tuple(centroids[j])`. Buduj nową listę, nie zmieniaj `centroids`.

</details>

<details>
<summary>Podpowiedź 3: k_means</summary>

Trzymaj `labels = None` i licznik `updates = 0`. W pętli `while updates < max_iterations` policz nowe przypisanie. Jeśli jest równe `labels`, przerwij. W przeciwnym razie zapamiętaj je, zaktualizuj stanowiska i zwiększ licznik. Na końcu zwróć trójkę.

</details>

## Co zapamiętać

- Uczenie bez etykiet potrzebuje funkcji celu: w k-means to suma kwadratów odległości od środków grup.
- k-means na zmianę przypisuje punkty i przesuwa środki. SSE nie rośnie, a algorytm kończy w minimum lokalnym.
- Wynik zależy od startu: wiele startów i k-means++ zmniejszają ryzyko złego podziału.
- Liczbę grup wskazuje łokieć, ale decyduje o niej człowiek. Grupa w danych nie ma znaczenia, dopóki ktoś go nie nada.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/04_k_means/](../../../solutions/07_machine_learning/04_k_means/).
- [Lekcja 7.5](../05_decision_trees/README.pl.md) wraca do dziennika serwisu i uczy się z niego drzewa decyzyjnego: reguł w rodzaju tych, które pisał technik.
- [Lekcja 7.6](../06_linear_regression/README.pl.md) przewiduje liczbę zamiast grupy albo etykiety, a [lekcja 7.7](../07_neuroevolution/README.pl.md) dobiera wagi sieci algorytmem genetycznym.

## Bibliografia

- S. P. Lloyd, „Least squares quantization in PCM”, *IEEE Transactions on Information Theory* 28(2), 1982, s. 129–137.
- J. MacQueen, „Some methods for classification and analysis of multivariate observations”, *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability* 1, 1967, s. 281–297.
- D. Arthur, S. Vassilvitskii, „k-means++: the advantages of careful seeding”, *Proceedings of the 18th ACM-SIAM Symposium on Discrete Algorithms*, 2007, s. 1027–1035.
- T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, rozdz. 14.3.6 (k-means).
- C. M. Bishop, *Pattern Recognition and Machine Learning*, Springer, 2006, rozdz. 9.1 (grupowanie k-means).
