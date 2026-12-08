[English](answers.md) | **Polski**

# Lekcja 7.3 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/03_perceptron/README.pl.md).

## Część A

```python
AND_WEIGHTS = (1, 1, -1.5)
OR_WEIGHTS = (1, 1, -0.5)
NAND_WEIGHTS = (-1, -1, 1.5)
XOR_NETWORK = [
    [((1, 1), -0.5), ((-1, -1), 1.5)],  # OR i NAND
    [((1, 1), -1.5)],  # AND obu
]

AFTER_EPOCH_1 = (1.0, 0.0, 0.0)
FINAL = (1.0, -1.0, -1.0)
EPOCHS = 3
```

Bramki i sieć XOR to jedna z wielu dobrych odpowiedzi. Testy sprawdzają, co wagi obliczają, a nie same liczby.

- **AND** (1, 1, −1,5): sumy dla (0, 0), (0, 1), (1, 0), (1, 1) to −1,5, −0,5, −0,5 i 0,5. Tylko ostatnia jest dodatnia. Przy wagach (1, 1) działa każde *b* większe od −2 i nie większe od −1. Dla *b* = −1 suma dla (1, 0) wynosi 0, więc wyjście to 0, tak jak trzeba. Dla *b* = −2 suma 0 wypada dla (1, 1) i daje 0, a to już błąd.
- **OR** (1, 1, −0,5): sumy −0,5, 0,5, 0,5 i 1,5, więc 0 daje tylko (0, 0).
- **NAND** (−1, −1, 1,5): to AND z przeciwnymi znakami, czyli sumy 1,5, 0,5, 0,5 i −0,5.
- **XOR**: XOR jest prawdziwy, gdy przynajmniej jedno wejście to 1 (OR), ale nie oba (NAND). Neurony ukryte liczą OR i NAND, a neuron wyjściowy łączy je bramką AND. Dla (1, 1) OR daje 1, NAND 0, więc AND daje 0. Dla (0, 1) oba neurony ukryte dają 1, więc wyjście to 1.

<!-- generated:perceptron-trace example=perceptron_exercise lang=pl -->
Przykłady w kolejności czytania, (x₁, x₂) → y: (1, 1) → 0, (1, −1) → 1, (1, −2) → 1, (0, −1) → 0. Współczynnik uczenia 1. Start: w = (0, 0), b = 0.

| Epoka | x | y | w · x + b | Wyjście | Poprawka | w po kroku | b po kroku |
|---|---|---|---|---|---|---|---|
| 1 | (1, 1) | 0 | 0 | 0 | — | (0, 0) | 0 |
| 1 | (1, −1) | 1 | 0 | 0 | w + x, b + 1 | (1, −1) | 1 |
| 1 | (1, −2) | 1 | 4 | 1 | — | (1, −1) | 1 |
| 1 | (0, −1) | 0 | 2 | 1 | w − x, b − 1 | (1, 0) | 0 |
| 2 | (1, 1) | 0 | 1 | 1 | w − x, b − 1 | (0, −1) | −1 |
| 2 | (1, −1) | 1 | 0 | 0 | w + x, b + 1 | (1, −2) | 0 |
| 2 | (1, −2) | 1 | 5 | 1 | — | (1, −2) | 0 |
| 2 | (0, −1) | 0 | 2 | 1 | w − x, b − 1 | (1, −1) | −1 |
| 3 | (1, 1) | 0 | −1 | 0 | — | (1, −1) | −1 |
| 3 | (1, −1) | 1 | 1 | 1 | — | (1, −1) | −1 |
| 3 | (1, −2) | 1 | 2 | 1 | — | (1, −1) | −1 |
| 3 | (0, −1) | 0 | 0 | 0 | — | (1, −1) | −1 |

Epoka 3 mija bez pomyłki, więc uczenie się kończy: w = (1, −1), b = −1, po 5 poprawkach.
<!-- /generated -->

W pierwszej epoce perceptron myli się na robocie (1, −1) i na robocie (0, −1). Po pierwszej epoce w = (1, 0), b = 0. W drugiej epoce myli się trzy razy, w tym na robocie (1, −1), dla którego suma wynosi dokładnie 0: wyjście to 0, a powinno być 1. Trzecia epoka mija bez pomyłki, więc uczenie kończy się po 3 epokach z w = (1, −1), b = −1. Granica *x*<sub>1</sub> − *x*<sub>2</sub> − 1 = 0 oznacza: przeciążony, gdy temperatura przewyższa prędkość o więcej niż 1 (w odchyleniach standardowych).

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `perceptron_output` dodaje iloczyny do wyrazu wolnego w pętli. `train_perceptron` tworzy nową listę wag po każdej pomyłce, więc niczego nie zmienia w miejscu, i przerywa pętlę po epoce bez pomyłek. `forward` przechowuje wyjścia poprzedniej warstwy w `values` i sprawdza rozmiar każdego neuronu, zanim policzy sumę.

Alternatywy:

- [forward_recursive.py](alternatives/forward_recursive.py) liczy pierwszą warstwę i przekazuje jej wyjścia, razem z resztą sieci, do samej siebie. Pusta sieć zwraca swoje wejścia;
- [perceptron_with_a_dot_helper.py](alternatives/perceptron_with_a_dot_helper.py) wydziela iloczyn skalarny do funkcji `dot`, z której korzystają `perceptron_output` i `forward`.

## Pytania kontrolne

### 1. Dlaczego perceptron nie oblicza XOR

Warunki na wagi dla czterech wejść XOR to: (0, 0) → 0, więc *b* ≤ 0; (1, 1) → 0, więc *w*<sub>1</sub> + *w*<sub>2</sub> + *b* ≤ 0; (0, 1) → 1, więc *w*<sub>2</sub> + *b* > 0; (1, 0) → 1, więc *w*<sub>1</sub> + *b* > 0. Dodanie dwóch ostatnich daje *w*<sub>1</sub> + *w*<sub>2</sub> + 2*b* > 0, a dodanie dwóch pierwszych *w*<sub>1</sub> + *w*<sub>2</sub> + 2*b* ≤ 0. Sprzeczność, więc takich wag nie ma. Geometrycznie: punkty z wyjściem 1 leżą na jednej przekątnej kwadratu, a z wyjściem 0 na drugiej, i żadna prosta ich nie rozdziela.

Dobra odpowiedź zawiera:

- warunki na wagi i sprzeczność albo argument geometryczny (przekątne, brak prostej);
- że perceptron rysuje jedną prostą, więc oblicza tylko funkcje liniowo separowalne.

### 2. Jak pomaga warstwa ukryta

Każdy neuron ukryty rysuje jedną prostą i odpowiada, po której jej stronie leży wejście. Neuron wyjściowy dostaje te odpowiedzi jako nowe wejścia i łączy je jak bramka logiczna. Dla XOR jeden neuron ukryty liczy OR, drugi NAND, a wyjście AND obu. W przestrzeni odpowiedzi neuronów ukrytych punkty XOR stają się liniowo separowalne, choć w przestrzeni wejść nie były.

Dobra odpowiedź zawiera:

- że neurony ukryte to kilka granic albo nowe cechy;
- że neuron wyjściowy łączy je, np. jako AND z OR i NAND.

### 3. Perceptron na przeciążeniach

Przeciążone i zdrowe roboty zachodzą na siebie, więc dane nie są liniowo separowalne. Zawsze jest jakiś robot po złej stronie granicy, reguła poprawia wagi po każdym takim robocie i nigdy nie kończy epoki bez pomyłki. Granica przesuwa się w stronę ostatnich pomyłek, więc wynik zależy od tego, na którym przykładzie przerwiemy uczenie (w epokach 1–20 trafność skacze od 91,6% do 94,8%). Można zapamiętywać najlepsze wagi widziane w czasie uczenia (algorytm kieszonkowy, *pocket*) albo uśredniać wagi z wielu kroków. Wybierać trzeba na danych walidacyjnych, nie testowych. Można też zastąpić skok sigmoidą i uczyć spadkiem gradientu, który zbliża się do jednego rozwiązania, zamiast krążyć.

Dobra odpowiedź zawiera:

- że dane nie są liniowo separowalne, więc reguła się nie zatrzymuje, a wagi zależą od momentu przerwania;
- sposób wyboru wag: najlepsze według walidacji, uśrednianie, kieszonkowy albo spadek gradientu.

### 4. Utknięte sieci

W nieudanych startach spadek gradientu doszedł do minimum lokalnego: każda mała zmiana wag zwiększa stratę, a sieć liczy coś innego niż XOR. Typowa utknięta sieć daje wyjścia (0, 0,5, 1, 0,5): dla dwóch wejść jest pewna, dla dwóch pozostałych odpowiada „pół na pół”. To samo zjawisko co przy wspinaczce i przeszukiwaniu lokalnym w lekcji 4.1. Pomagały tam losowe restarty, więc i tu można uczyć sieć z kilku losowych startów i wziąć tę o najmniejszej stracie. Pomaga też większa sieć: przy czterech neuronach ukrytych udało się w 100 na 100 startów.

Dobra odpowiedź zawiera:

- minimum lokalne albo brak spadku straty mimo zmian wag;
- powiązanie z przeszukiwaniem lokalnym i sposób zaradzenia: restarty albo większa sieć.

### 5. Sieć zamiast kNN albo reguł

Sieć jest trafniejsza i bardziej czuła na usterki, a do tego mała i szybka. Zanim się ją wdroży, trzeba wybrać liczbę neuronów walidacją, a nie na zbiorze testowym. Trzeba też sprawdzić rzadkie naprawy (jak w lekcji 7.2 przy `full_service`), koszty pomyłek i działanie na danych z miejsca wdrożenia. Tracimy wyjaśnienie: 45 liczb nie mówi mechanikowi, dlaczego robot ma iść do serwisu. Odpowiedzialność za decyzję zostaje po stronie serwisu, który powinien móc odrzucić podpowiedź. Rozsądna odpowiedź może być „tak, ale razem z regułami technika dla najdroższych przypadków”.

Dobra odpowiedź zawiera:

- porównanie trafności z tym, co trzeba jeszcze sprawdzić (walidacja, rzadkie naprawy, nowe dane);
- utratę wyjaśnienia albo kwestię odpowiedzialności.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, epoki do nauczenia AND / OR / NAND / XOR (najwyżej 50) | 6 / 4 / 6 / nigdy |
| Eksperyment 1, wagi po uczeniu AND / OR / NAND (tylko w trybie `mine`, tu z rozwiązaniem wzorcowym) | (2, 1), *b* = −2 / (1, 1), *b* = 0 / (−2, −1), *b* = 3 |
| Eksperyment 2, trafność na przeciążeniach po 1 / 3 / 5 / 20 epokach | 94,2% / 91,6% / 94,5% / 93,3% |
| Eksperyment 2, zakres w epokach 1–20; „zawsze 0” | 91,6–94,8%; 89,8% |
| Eksperyment 4, XOR nauczony na 100 startów, *h* = 2 / 3 / 4 | 77 / 99 / 100 |
| Eksperyment 4, mediana epok do nauczenia | 248 / 225 / 186 |
| Eksperyment 4, wyjścia utkniętej sieci *h* = 2 | (0, 0,5, 1, 0,5) |
| Eksperyment 5, sieć 4–4–5 (45 parametrów) | 92,7%; na zepsutych robotach 64,2% |
| Eksperyment 5, kNN, *k* = 15 | 92,1%; na zepsutych robotach 58,6% |
| Eksperyment 6, *h* = 8, krok 1, 3000 epok | 92,9%; na zepsutych robotach 64,8% |
| Czas notebooka | ok. 15 s na wersję językową |

Wagi nauczone przez regułę perceptronu stoją dokładnie na granicy niektórych punktów: dla AND (2, 1), *b* = −2 robot (1, 0) ma sumę 0 i dostaje 0. To dopuszczalne, bo wyjście 1 wymaga sumy większej od 0. Przy 200 startach (pomiar z pakietu przy pisaniu lekcji) XOR udaje się w 145, 195 i 199 startach dla *h* = 2, 3 i 4, czyli w podobnych proporcjach jak przy 100 startach.
