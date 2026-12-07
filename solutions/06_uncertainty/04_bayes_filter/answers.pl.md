[English](answers.md) | **Polski**

# Lekcja 6.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/06_uncertainty/04_bayes_filter/README.pl.md).

## Część A

```python
AFTER_READING = [0.053, 0.421, 0.421, 0.053, 0.053]
AFTER_MOVE = [0.053, 0.053, 0.311, 0.421, 0.163]
AFTER_SECOND_READING = [0.073, 0.016, 0.096, 0.587, 0.227]
MOST_LIKELY_CELL = 3
```

<!-- generated:filter-trace example=corridor_exercise lang=pl -->
Korytarz to pętla 5 pól, od 0 do 4; po polu 4 jest znowu pole 0. „S” oznacza stację ładowania.

| Pole | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Stacja | | S | S | | |

- model ruchu: P(krok = 1) = 0,7, P(krok = 2) = 0,3;
- model czujnika: P(„stacja” | pole ze stacją) = 0,8, P(„stacja” | pole bez stacji) = 0,1;
- zdarzenia po kolei: odczyt „stacja”, ruch, odczyt „brak stacji”;
- na początku robot może być na każdym polu z tym samym prawdopodobieństwem.

**Zdarzenie 1: odczyt „stacja”.**

| | 0 | 1 | 2 | 3 | 4 | Suma |
|---|---|---|---|---|---|---|
| Przed odczytem | 0,2 | 0,2 | 0,2 | 0,2 | 0,2 | 1 |
| P(„stacja” \| pole) | 0,1 | 0,8 | 0,8 | 0,1 | 0,1 | |
| Iloczyn | 0,02 | 0,16 | 0,16 | 0,02 | 0,02 | 0,38 |
| Po odczycie | ≈ 0,0526 | ≈ 0,4211 | ≈ 0,4211 | ≈ 0,0526 | ≈ 0,0526 | 1 |

**Zdarzenie 2: ruch.**

| | 0 | 1 | 2 | 3 | 4 | Suma |
|---|---|---|---|---|---|---|
| Przed ruchem | ≈ 0,0526 | ≈ 0,4211 | ≈ 0,4211 | ≈ 0,0526 | ≈ 0,0526 | 1 |
| Po ruchu | ≈ 0,0526 | ≈ 0,0526 | ≈ 0,3105 | ≈ 0,4211 | ≈ 0,1632 | 1 |

Na przykład pole 3 po ruchu: 0,7 · 0,4211 (robot był na polu 2 i przesunął się o 1) + 0,3 · 0,4211 (był na polu 1 i przesunął się o 2) ≈ 0,421.

**Zdarzenie 3: odczyt „brak stacji”.**

| | 0 | 1 | 2 | 3 | 4 | Suma |
|---|---|---|---|---|---|---|
| Przed odczytem | ≈ 0,0526 | ≈ 0,0526 | ≈ 0,3105 | ≈ 0,4211 | ≈ 0,1632 | 1 |
| P(„brak stacji” \| pole) | 0,9 | 0,2 | 0,2 | 0,9 | 0,9 | |
| Iloczyn | ≈ 0,0474 | ≈ 0,0105 | ≈ 0,0621 | ≈ 0,3789 | ≈ 0,1468 | ≈ 0,6458 |
| Po odczycie | ≈ 0,0733 | ≈ 0,0163 | ≈ 0,0962 | ≈ 0,5868 | ≈ 0,2274 | 1 |

Po wszystkich zdarzeniach najbardziej prawdopodobne jest pole 3, P ≈ 0,587.
<!-- /generated -->

Po pierwszym odczycie pola ze stacją (1 i 2) mają iloczyn 0,2 · 0,8 = 0,16, a pozostałe 0,2 · 0,1 = 0,02. Suma to 0,38, więc stacje dostają po 0,16 / 0,38 ≈ 0,421, a pozostałe pola po 0,02 / 0,38 ≈ 0,053. Przy ruchu na pole *j* trafia 0,7 prawdopodobieństwa z pola *j* − 1 i 0,3 z pola *j* − 2. Na przykład pole 3 dostaje 0,7 · 0,421 z pola 2 i 0,3 · 0,421 z pola 1, razem 0,421. Pole 0 dostaje udziały z pól 4 i 3, bo korytarz jest pętlą. Odczyt „brak stacji” mnoży pola ze stacją przez 0,2, a pozostałe przez 0,9. Najwięcej zostaje na polu 3: robot najpewniej minął obie stacje.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `predict` rozdaje prawdopodobieństwo każdego pola do przodu, a `update` mnoży, sumuje i dzieli przez sumę, a przy sumie 0 zgłasza `ValueError`.

Alternatywy:

- [predict_by_gathering.py](alternatives/predict_by_gathering.py) zbiera prawdopodobieństwo na każde pole *j* z pól za nim: Σ P(krok) · bel((*j* − krok) mod *n*). To ten sam wzór co w lekcji, liczony od strony pola docelowego;
- [update_with_normalize_helper.py](alternatives/update_with_normalize_helper.py) mnoży, a potem wywołuje małą funkcję normalizującą, jak `normalize` z lekcji 6.1.

## Pytania kontrolne

### 1. Przewidywanie a największe prawdopodobieństwo

Po ruchu każde pole dostaje średnią ważoną kilku pól: Σ P(krok) · bel(*j* − krok), a wagi P(krok) sumują się do 1. Średnia ważona nie może przekroczyć największej ze średniowanych liczb, więc największe prawdopodobieństwo po ruchu jest co najwyżej takie jak przed nim. Aktualizacja może je zmniejszyć, gdy odczyt przeczy szczytowi. Przekonanie [0,8; 0,2] i wiarygodność [0,2; 0,8] dają iloczyny 0,16 i 0,16, czyli przekonanie [0,5; 0,5]. Na pętli magazynu tak działa fałszywy odczyt „stacja”, gdy filtr jest pewny pola bez stacji: obniża ten szczyt i podnosi pola przy stacjach. Spadki największego prawdopodobieństwa między stacjami w eksperymencie 4 to natomiast głównie skutek przewidywania, które rozmywa przekonanie.

Dobra odpowiedź zawiera:

- że przewidywanie to średnia ważona, więc nie przekracza maksimum;
- przykład aktualizacji, która zmniejsza największe prawdopodobieństwo.

### 2. Model bez poślizgu i czujnik bez błędów

Taki filtr zeruje każde pole, które nie pasuje do odczytu, i przesuwa przekonanie bez rozmywania. Po kilku odczytach jest pewny jednego pola. Gdy koła się poślizgną, robot stoi pole za miejscem, które wskazuje filtr, a to pole ma już prawdopodobieństwo 0. Przy pierwszym odczycie, który na prawdziwym polu jest inny niż na polu wskazanym przez filtr, wszystkie iloczyny są zerami: odczyt jest „niemożliwy”, a `update` zgłasza błąd. Zanim taki odczyt przyjdzie, filtr jest pewny i myli się. Model, który wyklucza zdarzenia możliwe w rzeczywistości, nie umie się poprawić.

Dobra odpowiedź zawiera:

- że prawdziwe pole ma prawdopodobieństwo 0;
- że pierwszy sprzeczny odczyt daje same zera i błąd w `update`;
- wniosek: modele nie powinny przypisywać zera rzeczom, które mogą się zdarzyć.

### 3. Porwany robot

Po przeniesieniu prawdopodobieństwo prawdziwego pola jest bardzo małe, bo wcześniejsze odczyty przemawiały za starym miejscem. Jeden odczyt może podnieść jedno pole względem innego najwyżej 18 razy (0,9 / 0,05), więc filtr potrzebuje wielu odczytów, zanim przekonanie przeniesie się na nowe miejsce. Do tego czasu jest pewny i się myli. Pomaga dodanie do modelu ruchu małej szansy ε na przeniesienie w dowolne miejsce: po każdym ruchu nowe przekonanie to (1 − ε) · przewidywanie + ε / *n*. Żadne pole nie spada wtedy prawie do zera, więc filtr szybciej się odnajduje. Kosztem jest to, że po każdym ruchu największe prawdopodobieństwo nie przekracza 1 − ε + ε / *n*. Odczyt może je potem podnieść, ale następny ruch znów je obniża, więc filtr jest stale trochę mniej pewny, a pojedynczy błędny odczyt łatwiej przesuwa przekonanie w złe miejsce.

Dobra odpowiedź zawiera:

- że filtr długo trzyma się starego miejsca, bo nowe ma prawie zerowe prawdopodobieństwo;
- mieszankę z rozkładem równomiernym (albo inny sposób na niezerowe prawdopodobieństwo każdego pola);
- koszt: mniejsza pewność albo większa wrażliwość na błędne odczyty.

### 4. Reguła 0,8 a kalibracja

W chwili ogłoszenia pewności największe prawdopodobieństwo wynosi co najmniej 0,8. Jeśli przekonanie jest skalibrowane, filtr myli się wtedy w co najwyżej około 20% przypadków, a zwykle rzadziej, bo prawdopodobieństwo bywa wyższe niż 0,8. W eksperymencie 2 odsetek pomyłek wyniósł od 12% do 18%, więc wyniki są zgodne z kalibracją. Eksperyment 3 sprawdza to bezpośrednio: przy prawdziwym modelu czujnika pola wskazane z prawdopodobieństwem od 0,8 do 0,9 były prawdziwe w 85% kroków.

Dobra odpowiedź zawiera:

- górną granicę: około 20% pomyłek;
- porównanie z wynikami eksperymentu 2 (12–18%).

### 5. Próg przy ludziach

Próg wynika z kosztów pomyłki, jak w lekcji 6.3: szybki przejazd obok ludzi przy złej lokalizacji może kogoś zranić, a niepotrzebne zwolnienie kosztuje tylko czas. Próg powinien więc być bardzo wysoki, a samo przekonanie musi być skalibrowane, bo inaczej „0,999” nic nie znaczy (eksperyment 3). Liczby nie powinien ustalać sam programista. Decyzja należy do osób odpowiedzialnych za bezpieczeństwo w magazynie, a jej podstawą powinny być pomiary na prawdziwym robocie. Często dodaje się też niezależne zabezpieczenie, np. czujnik zbliżeniowy, który zatrzymuje robota bez względu na przekonanie filtru.

Dobra odpowiedź zawiera:

- że próg wynika z nierównych kosztów pomyłek;
- że wysoki próg ma sens tylko przy skalibrowanym przekonaniu;
- kto odpowiada za próg i czym się kieruje (pomiary, przepisy bezpieczeństwa), albo niezależne zabezpieczenie.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, przejazd z ziarnem 3 | po 3 krokach dwa szczyty (pola 3 i 10, po ok. 0,34); największe prawdopodobieństwo przekracza 0,8 po kroku 17, na prawdziwym polu 5 |
| Eksperyment 2, poślizg 10%, czujnik 0,9 / 0,05 | 500/500 przejazdów powyżej 0,8; mediana 15 kroków; 12% pomyłek |
| Eksperyment 2, poślizg 10%, czujnik 0,8 / 0,1 | 500/500; mediana 32 kroki; 17% pomyłek |
| Eksperyment 2, poślizg 20%, czujnik 0,9 / 0,05 | 500/500; mediana 19 kroków; 18% pomyłek |
| Eksperyment 2, poślizg 20%, czujnik 0,8 / 0,1 | 445/500; mediana 74 kroki; 16% pomyłek |
| Eksperyment 3, filtr zna czujnik: średnie P w przedziale → trafienia | 0,33 → 30%; 0,50 → 51%; 0,71 → 71%; 0,84 → 85%; 0,93 → 94% |
| Eksperyment 3, filtr zakłada czujnik 0,99 / 0,01 | 0,34 → 25%; 0,50 → 46%; 0,71 → 62%; 0,85 → 75%; 0,95 → 88% |
| Eksperyment 3, powyżej 0,8 po (mediana) / pomyłki wtedy | filtr znający czujnik: 15 kroków / 12%; filtr zbyt ufny: 10 kroków / 25% |
| Eksperyment 4, stacje co 5 pól | 0/200 przejazdów powyżej 0,8; największe prawdopodobieństwo nie przekracza 0,25 |
| Eksperyment 4, jedna stacja przesunięta o pole | 200/200; mediana 28 kroków; 10% pomyłek |
| Eksperyment 5, korytarz domyślny `..S.......S.S.......` | 200/200; mediana 17 kroków; 10% pomyłek |
| Czas wykonania notebooka | ok. 15 s na wersję językową |

W eksperymencie 2 słabszy czujnik spowalnia lokalizację bardziej niż częstszy poślizg, a oba naraz szkodzą najbardziej: przy każdym kroku ruch rozmywa przekonanie bardziej, niż słaby odczyt je wyostrza. Ostatni wiersz eksperymentu 2 pokazuje, że w 55 z 500 przejazdów filtr nie przekroczył 0,8 nawet po 200 krokach. W eksperymencie 4 na przesuniętej pętli największe prawdopodobieństwo rośnie przy stacjach i spada między nimi, bo między stacjami odczyty niewiele mówią, a poślizgi się kumulują.
