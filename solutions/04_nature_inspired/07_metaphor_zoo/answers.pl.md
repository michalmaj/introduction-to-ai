[English](answers.md) | **Polski**

# Lekcja 4.7 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/07_metaphor_zoo/README.pl.md).

## Część A

### Ćwiczenie 1: no free lunch

Odpowiedź:

```python
BEST_LEFT = [0, 0, 0, 0, 0, 0, 1, 1]
BEST_JUMP = [0, 0, 0, 0, 0, 1, 0, 1]
MEANS_ALL = [0.25, 0.25]
MEANS_DECREASING = [0.5, 0.25]
```

<!-- generated:nfl-table example=nfl_exercise lang=pl -->
Punkty 1, 2, 3, wartości 0 albo 1 (mniejsza jest lepsza), dwie oceny.

| f(1) f(2) f(3) | Nierosnąca? | „1, potem 2” | „1, potem 3” |
|---|---|---|---|
| 0 0 0 | tak | 0 | 0 |
| 0 0 1 | nie | 0 | 0 |
| 0 1 0 | nie | 0 | 0 |
| 0 1 1 | nie | 0 | 0 |
| 1 0 0 | tak | 0 | 0 |
| 1 0 1 | nie | 0 | 1 |
| 1 1 0 | tak | 1 | 0 |
| 1 1 1 | tak | 1 | 1 |

- Średnia najlepszej wartości po wszystkich 8 funkcjach: „1, potem 2” 2/8 = 0,25; „1, potem 3” 2/8 = 0,25.
- Średnia po 4 funkcjach nierosnących: „1, potem 2” 2/4 = 0,5; „1, potem 3” 1/4 = 0,25.
<!-- /generated -->

Obie tabele mają po dwie jedynki, ale na różnych funkcjach: „1, potem 2” przegrywa na 110 i 111, a „1, potem 3” na 101 i 111. Każdy algorytm, który ocenia dwa różne punkty, ma wynik 1 dokładnie na tych 2 funkcjach z 8, które mają jedynki w obu jego punktach. Stąd ta sama średnia 1/4 u każdego, także u algorytmu „3, potem 2” z przykładu rozwiązanego. Na funkcjach nierosnących jedynki stoją po lewej, więc „1, potem 2” patrzy tam, gdzie jest najgorzej, a „1, potem 3” sięga do prawego końca.

### Ćwiczenie 2: FHO w notacji PSO

FHO i jego artykuł wymyśliliśmy na potrzeby tej lekcji; nie ma takiej metody ani takiej publikacji.

```python
FHO_AS_PSO = {
    "location": "x",
    "momentum": "v",
    "favourite_spot": "p",
    "beacon": "g",
    "fatigue": "w",
    "first_mood": "r1",
    "second_mood": "r2",
}
TWO_KAPPA = 1.49618
```

Po podstawieniu wzór na rozpęd FHO to dokładnie wzór na prędkość PSO z wartościami Clerca–Kennedy'ego: *v* ← 0,7298 · *v* + 1,49618 · *r*<sub>1</sub> · (*p* − *x*) + 1,49618 · *r*<sub>2</sub> · (*g* − *x*), bo 2κ = 2 · 0,74809 = 1,49618. „Wózek staje przy ścianie” to przycięcie pozycji do granic. Jedyny nowy składnik to ładowanie: co 20 iteracji najgorsza cząstka zaczyna od nowa w losowym miejscu. To znany pomysł restartu części populacji, a nie nowa metoda.

## Część B

Ta lekcja nie ma części B. Alternatywa [means_as_fractions.py](alternatives/means_as_fractions.py) wpisuje średnie jako ułamki `Fraction(2, 8)` i tak dalej; test przyjmuje także taki zapis.

## Pytania kontrolne

### 1. No free lunch a rój i przeszukiwanie losowe

Twierdzenie uśrednia po wszystkich funkcjach, a większość z nich wygląda jak szum: wartość w jednym punkcie nic nie mówi o wartościach w sąsiednich. Na takich funkcjach żadna metoda nie może być lepsza od losowania. Funkcja Rastrigina ma strukturę: to suma niezależnych składników dla każdej współrzędnej, z wyraźnym spadkiem w stronę środka. Rój korzysta z tej struktury, bo przyciąga cząstki do dobrych miejsc, które już znalazł, a przeszukiwanie losowe jej nie używa. Przewaga roju na funkcji Rastrigina musi być okupiona gorszymi wynikami na funkcjach, które w praktyce nas nie interesują.

Dobra odpowiedź zawiera:

- że twierdzenie dotyczy średniej po wszystkich funkcjach;
- strukturę funkcji Rastrigina (albo innych prawdziwych problemów);
- że przewaga na jednej klasie oznacza stratę na innej.

### 2. Funkcje gładkie: rozproszenie a przeszukiwanie lokalne

Na funkcji gładkiej sąsiad ocenionego punktu ma wartość różniącą się o co najwyżej 1, więc niewiele mówi nowego. Przeszukiwanie lokalne ocenia właśnie sąsiadów, czyli wydaje budżet na punkty, których wartość prawie zna. Rozproszona kolejność sprawdza odległe części dziedziny, gdzie wartość może być zupełnie inna, w tym niższa. Po 4 ocenach średnie wynoszą 0,716 dla kolejności rozproszonej, 0,770 dla przeszukiwania lokalnego i 0,861 dla kolejności od lewej do prawej, która też trzyma się jednej okolicy. Przeszukiwanie lokalne opłaca się, gdy trzeba dopracować dobre miejsce, a nie wtedy, gdy przy bardzo małym budżecie trzeba je dopiero znaleźć.

Dobra odpowiedź zawiera:

- że sąsiad w funkcji gładkiej jest przewidywalny;
- że rozproszone punkty niosą więcej nowej informacji;
- liczby z eksperymentu albo uwagę o małym budżecie.

### 3. Wygrana w 7 uruchomieniach na 7

Pytania, które warto zadać:

- Ile było uruchomień i ziaren, i czy te same ziarna dostały obie metody?
- Czy obie metody miały ten sam budżet ocen funkcji kosztu?
- Jaki jest cały rozkład wyników: mediana, rozrzut, najgorszy wynik? Czy różnica jest większa niż różnice między ziarnami?
- Ile ustawień nowej metody sprawdzono, zanim wybrano to opisane, i czy starą metodę stroiono tak samo starannie?
- Na ilu problemach ją testowano? Czy to te same problemy, na których ją stroiono?
- Który składnik daje przewagę: co się stanie, gdy go usunąć?

Siedem wygranych na siedem przy dwóch metodach o równej jakości zdarza się z prawdopodobieństwem 1/128, ale gdy ktoś sprawdzi kilka ustawień i zgłosi najlepsze, taki wynik przestaje dziwić.

Dobra odpowiedź zawiera co najmniej cztery z tych pytań, w tym pytanie o budżet i o liczbę sprawdzonych ustawień.

### 4. Co wnosi ładowanie

Ładowanie to restart najgorszej cząstki: co 20 iteracji jedna cząstka dostaje losową pozycję, zerową prędkość i zapomina swoją najlepszą pozycję. Rozstrzygnąć to może tylko porównanie FHO z ładowaniem i bez niego (czyli z PSO):

- przy tym samym budżecie ocen;
- na kilkudziesięciu ziarnach;
- na kilku problemach;
- z kilkoma wartościami okresu ładowania, wszystkimi zgłoszonymi;
- z porównaniem rozkładów, nie tylko najlepszych wyników.

W notebooku na funkcji Rastrigina w 10 wymiarach FHO wygrało w 10 ziarnach na 20, a PSO w pozostałych 10. Mediana FHO wyniosła 8,97, a PSO 8,03; najgorszy wynik FHO 28,86, a PSO 15,94. Na zadaniu ze stacjami obie metody dały te same układy we wszystkich 20 ziarnach. Po tych pomiarach uczciwie można napisać tylko tyle, że ładowanie niczego nie poprawiło.

Dobra odpowiedź zawiera:

- co ładowanie robi w standardowych pojęciach;
- porównanie z wersją bez dodatku przy tym samym budżecie, na wielu ziarnach i problemach;
- wynik z notebooka albo przewidywanie, które da się nim sprawdzić.

### 5. Mrówki i boidy a FHO

W ACO metafora doprowadziła do mechanizmu, który da się opisać bez niej: prawdopodobieństwa wyboru krawędzi uczone z jakości tras i zapominane przez parowanie. Ten mechanizm jest nowy w stosunku do wcześniejszych metod, a w lekcji 4.3 porównaliśmy go z innymi metodami przy tym samym budżecie i na wielu ziarnach. W boidach metafora nie jest opakowaniem metody, tylko przedmiotem badania: model opisuje ruch zbiorowy i sprawdzamy go, porównując z zachowaniem stad, a nie wynikiem optymalizacji. W FHO metafora zastępuje opis: po przepisaniu na symbole zostaje PSO z restartem, a dowodem przewagi jest kilka wybranych liczb.

Dobra odpowiedź zawiera:

- że w ACO mechanizm da się opisać bez metafory i jest nowy;
- że boidy są modelem zjawiska, a nie metodą optymalizacji;
- że w FHO metafora ukrywa znaną metodę.

## Pomiary z notebooka

FHO i artykuł są wymyślone, ale wszystkie liczby zmierzono na kodzie kursu. Wersja wzorcowa (PSO kursu), 30 cząstek przez 200 iteracji, na tym samym komputerze co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Wszystkie 16 384 funkcje: średnia najlepsza wartość po 1 / 2 / 3 / 4 ocenach, każdy z trzech algorytmów | 3/2 / 7/8 / 9/16 / 49/128 |
| 1220 funkcji gładkich, po 3 ocenach: od lewej / rozproszona / lokalna | 1,000 / 0,934 / 0,941 |
| 1220 funkcji gładkich, po 4 ocenach: od lewej / rozproszona / lokalna | 0,861 / 0,716 / 0,770 |
| 5103 funkcje z jednym zerem: po 1 / 2 / 3 / 4 ocenach, każdy z trzech algorytmów | 12/7 / 10/9 / 16/21 / 14/27 |
| FHO bez ładowania a PSO kursu, 5 ziaren × 2 problemy | identyczne liczby w 10 na 10 |
| Rastrigin 10D, pierwsze 7 ziaren: PSO / FHO (ładowanie co 20) | najlepszy 4,01, mediana 6,97 / najlepszy 3,98, mediana 6,07 |
| Rastrigin 10D, 20 ziaren: PSO / FHO | 2,99–15,94, mediana 8,03 / 3,98–28,86, mediana 8,97; po 10 wygranych |
| Stacje, 20 ziaren: PSO / FHO | 2,38 w 19 i 2,453 w 1 / to samo |
| Oceny w jednym uruchomieniu: PSO / FHO co 20 / FHO co 5 | 6030 / 6040 / 6070 |
