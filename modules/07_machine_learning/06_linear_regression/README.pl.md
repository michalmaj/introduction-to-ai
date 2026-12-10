[English](README.md) | **Polski**

# Lekcja 7.6 — Regresja liniowa

**Opcjonalna** · Wymagania: 7.3 Perceptron i mała sieć neuronowa (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- odróżnisz regresję (przewidywanie liczby) od klasyfikacji (przewidywanie etykiety);
- dopasujesz prostą metodą najmniejszych kwadratów ze wzoru i policzysz jej błąd średniokwadratowy;
- zaimplementujesz spadek gradientu dla modelu liniowego z wieloma cechami;
- wyjaśnisz, dlaczego za mały krok uczenia pełznie, za duży się rozbiega, a standaryzacja cech pozwala dobrać jeden krok do wszystkich wag;
- rozpoznasz po resztach, że modelowi brakuje cechy, i dodasz cechę pochodną.

## Problem

Robot dostawczy przed wyjazdem musi wiedzieć, czy starczy mu baterii. Jeśli nie, lepiej, żeby najpierw pojechał do ładowarki, niż żeby stanął w połowie trasy z paczką. Serwis zapisał 500 tras: długość w metrach, ładunek w kilogramach i energię, którą robot zużył, w watogodzinach (Wh). 300 tras służy do uczenia, 200 do sprawdzania.

Tym razem odpowiedzią nie jest etykieta, jak naprawa w lekcjach 7.1–7.3 i 7.5, tylko liczba: ile watogodzin zużyje trasa. Takie zadanie to **regresja**.

## Intuicja

Na wykresie energii względem długości punkty układają się w pas, który rośnie z długością. Prosta poprowadzona przez środek tego pasa daje rozsądną prognozę. Pas jest jednak szeroki, bo przy tej samej długości robot z ciężkim ładunkiem zużywa więcej. Lepszy model weźmie pod uwagę obie wielkości naraz. Pytanie brzmi: jak wybrać „najlepszą” prostą (albo płaszczyznę) i jak ją znaleźć, gdy cech jest kilka?

## Model liniowy i błąd

Model liniowy przewiduje

$$\hat{y} = w_1 x_1 + w_2 x_2 + \dots + w_m x_m + b,$$

gdzie *x*<sub>1</sub>, …, *x*<sub>*m*</sub> to cechy (tu długość i ładunek), *w*<sub>1</sub>, …, *w*<sub>*m*</sub> to wagi, a *b* to wyraz wolny. To ten sam rachunek co w neuronie z lekcji 7.3, tylko bez funkcji skoku: wynik jest liczbą, a nie decyzją 0 albo 1.

Jakość modelu mierzy **błąd średniokwadratowy** (MSE, *mean squared error*): średnia kwadratów błędów na *n* przykładach,

$$\text{MSE} = \frac{1}{n} \sum_{i=1}^{n} (\hat{y}_i - y_i)^2.$$

Kwadrat sprawia, że błędy w górę i w dół się nie znoszą, a duże błędy kosztują dużo więcej niż małe. MSE ma jednostkę „watogodzina do kwadratu”, więc do opisu wyników bierzemy jego pierwiastek, **RMSE**, w watogodzinach. RMSE 3 Wh znaczy, że model myli się typowo o około 3 Wh.

## Prosta ze wzoru

Dla jednej cechy MSE zależy od dwóch liczb, nachylenia *a* i wyrazu wolnego *b*. Jako funkcja tych dwóch liczb ma kształt miski: jedno najniższe miejsce i ścianki rosnące we wszystkich kierunkach. W najniższym miejscu obie pochodne są równe zeru, a z tych dwóch równań wychodzi wzór **metody najmniejszych kwadratów**:

$$a = \frac{\sum_i (x_i - \bar{x})(y_i - \bar{y})}{\sum_i (x_i - \bar{x})^2}, \qquad b = \bar{y} - a \bar{x},$$

gdzie *x̄* i *ȳ* to średnie. Licznik mówi, czy *x* i *y* rosną razem, mianownik to rozrzut *x*. Druga równość znaczy, że najlepsza prosta przechodzi przez punkt średnich (*x̄*, *ȳ*). Gdy wszystkie *x* są równe, mianownik jest zerem: przez punkty w jednej pionowej kolumnie nie da się poprowadzić prostej *y* = *ax* + *b*, która byłaby lepsza od innych.

Prosta dla samej długości na trasach uczących to energia ≈ 0,111 Wh/m · długość + 8,08 Wh. Jej RMSE wynosi 7,75 Wh na trasach uczących i 8,06 Wh na testowych (eksperyment 1).

Dla wielu cech też istnieje wzór (równania normalne), ale wymaga rozwiązania układu równań, a przy dziesiątkach tysięcy cech robi się kosztowny. Dlatego w uczeniu maszynowym zwykle szuka się minimum krokami.

## Spadek gradientu

**Gradient** to wektor pochodnych MSE po wszystkich parametrach. Wskazuje kierunek, w którym MSE rośnie najszybciej, więc krok w przeciwną stronę je zmniejsza. Dla modelu liniowego pochodne są proste:

$$\frac{\partial\, \text{MSE}}{\partial w_j} = \frac{2}{n} \sum_i (\hat{y}_i - y_i)\, x_{ij}, \qquad \frac{\partial\, \text{MSE}}{\partial b} = \frac{2}{n} \sum_i (\hat{y}_i - y_i).$$

Spadek gradientu zaczyna od zer i w każdej **epoce** (jednym przejściu przez wszystkie przykłady) przesuwa każdy parametr o −*η* razy jego pochodna, gdzie *η* to **krok uczenia**. To krewny wspinaczki z lekcji 4.1: też idzie zawsze w dół, ale kierunku nie szuka, sprawdzając sąsiadów, tylko liczy go ze wzoru. W lekcji 7.3 tak samo uczyła się sieć z pakietu kursu. Tu piszesz spadek gradientu sam, dla najprostszego modelu.

Ważne jest, żeby wszystkie gradienty liczyć z tych samych, bieżących parametrów, a dopiero potem zmienić je wszystkie naraz.

### Pseudokod

```
funkcja GRADIENT-DESCENT(przykłady, η, epoki):
    w ← (0, …, 0);  b ← 0
    historia ← [MSE(w, b)]
    powtórz epoki razy:
        dla każdego przykładu i: błąd_i ← ŷ_i − y_i          (z bieżących w i b)
        dla każdej cechy j: g_j ← 2/n · Σ_i błąd_i · x_ij
        g_b ← 2/n · Σ_i błąd_i
        w_j ← w_j − η · g_j dla każdego j;  b ← b − η · g_b
        dopisz MSE(w, b) do historii
    zwróć w, b, historia
```

Historia ma epoki + 1 wartości: MSE przed pierwszą epoką i po każdej kolejnej. Kwadrat liczymy jako `e * e`. Przy rozbieganiu liczby rosną tak bardzo, że `e ** 2` zgłasza w Pythonie `OverflowError`, a `e * e` daje po prostu nieskończoność.

## Krok uczenia

Za mały krok **pełznie**: MSE maleje, ale tak wolno, że po tysiącach epok model jest daleko od najlepszego. Za duży krok **przeskakuje** dno miski, ląduje wyżej po drugiej stronie i z każdą epoką odbija się coraz dalej. Wtedy spadek gradientu się **rozbiega**.

Na surowych cechach (eksperyment 2) widać oba zjawiska naraz:

| Krok | RMSE po 2000 epokach |
|---|---|
| 10⁻⁶ | 5,99 Wh |
| 10⁻⁵ | 3,87 Wh |
| 7 · 10⁻⁵ | rozbiega się |

Najlepsza płaszczyzna ma na trasach uczących RMSE 3,58 Wh. Przyczyną jest skala cech. Długość jest rzędu 100 m, więc gradient wagi długości jest dużo większy niż gradient wyrazu wolnego. Krok, który jest bezpieczny dla wagi długości, jest dla wyrazu wolnego mikroskopijny: przy kroku 10⁻⁵ wyraz wolny po 2000 epokach wciąż wynosi około 0, a model nadrabia to wagami.

## Skalowanie cech

Standaryzacja z lekcji 7.1 zamienia każdą cechę na (*x* − średnia) / odchylenie, licząc średnią i odchylenie na trasach uczących. Po niej obie cechy mają średnią 0 i odchylenie 1, więc ich gradienty są podobnej wielkości i jeden krok pasuje do wszystkich parametrów (eksperyment 3):

| Krok | Epoki do RMSE w granicach 0,01 Wh od wyniku po 300 epokach |
|---|---|
| 0,01 | 221 |
| 0,1 | 21 |
| 0,9 | 20 |
| 1,1 | rozbiega się |

Najlepsze RMSE jest to samo, 3,58 Wh, bo standaryzacja nie zmienia tego, co model potrafi wyrazić, tylko kształt miski. Granica rozbiegania zależy od cech. Z trzecią cechą, mocno związaną z dwiema pierwszymi (zobacz niżej), krok 0,9 już się rozbiega.

## Cechy pochodne i reszty

Model „długość i ładunek” ma RMSE 3,92 Wh na trasach testowych, dużo lepiej niż sama długość. Nie jest jednak tak dobry, jak mógłby być. Ciężki ładunek kosztuje więcej na każdym metrze, więc energia zależy od **iloczynu** długość × ładunek, a płaszczyzna tego nie wyrazi.

Widać to w **resztach**, czyli w różnicach energia zmierzona − przewidziana (eksperyment 5). Gdy model jest dobry, reszty tworzą losową chmurę wokół zera. Reszty modelu bez iloczynu narysowane względem iloczynu mają kształt: przy dużych wartościach iloczynu model wyraźnie zaniża. Kształt w resztach to wskazówka, której cechy brakuje.

Dodanie iloczynu jako trzeciej cechy to zmiana **reprezentacji**, tak jak wybór cech w lekcji 7.1. Model nadal jest liniowy w swoich wagach, więc ten sam spadek gradientu go uczy. Wyniki na trasach (eksperyment 4):

| Cechy | RMSE na trasach uczących | RMSE na trasach testowych |
|---|---|---|
| długość | 7,75 Wh | 8,06 Wh |
| długość, ładunek | 3,58 Wh | 3,92 Wh |
| długość, ładunek, długość × ładunek | 2,51 Wh | 2,70 Wh |

Szum pomiaru w danych ma odchylenie 2,5 Wh, więc żaden model nie zejdzie na nowych trasach wyraźnie poniżej 2,5 Wh. Model z iloczynem jest blisko tej granicy.

## Ograniczenia

- **Prosta się nie wygina.** Zależności nieliniowe model liniowy uchwyci tylko wtedy, gdy ktoś doda odpowiednią cechę, jak iloczyn tutaj.
- **Wartości odstające.** Kwadrat sprawia, że jeden bardzo zły pomiar mocno przesuwa prostą.
- **Ekstrapolacja.** Model uczył się na trasach 20–200 m z ładunkiem do 30 kg. Prognoza dla 400 m i 50 kg to zgadywanie poza danymi.
- **Krok uczenia trzeba dobrać.** Spadek gradientu nie mówi sam, kiedy krok jest za duży. Trzeba obserwować historię MSE.

## Prześledź ręcznie

### Przykład rozwiązany: cztery krótkie trasy

Cztery krótkie trasy: długość w dziesiątkach metrów i energia w watogodzinach. Najpierw prosta ze wzoru, potem jeden krok spadku gradientu od zera.

<!-- generated:regression-steps example=regression_worked lang=pl -->
Punkty (*x*; *y*):

| Punkt | *x* | *y* |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 3 |
| 3 | 4 | 4 |
| 4 | 5 | 6 |

Krok uczenia: 0,05.

**Prosta ze wzoru.** x̄ = (1 + 2 + 4 + 5) / 4 = 3, ȳ = (1 + 3 + 4 + 6) / 4 = 3,5.

| Punkt | *x* − x̄ | *y* − ȳ | (*x* − x̄)(*y* − ȳ) | (*x* − x̄)² |
|---|---|---|---|---|
| 1 | −2 | −2,5 | 5 | 4 |
| 2 | −1 | −0,5 | 0,5 | 1 |
| 3 | 1 | 0,5 | 0,5 | 1 |
| 4 | 2 | 2,5 | 5 | 4 |
| suma | | | 11 | 10 |

Nachylenie = 11 / 10 = 1,1. Wyraz wolny = 3,5 − 1,1 · 3 = 0,2.

| Punkt | Przewidywanie | Błąd (przewidywanie − *y*) | Błąd² |
|---|---|---|---|
| 1 | 1,3 | 0,3 | 0,09 |
| 2 | 2,4 | −0,6 | 0,36 |
| 3 | 4,6 | 0,6 | 0,36 |
| 4 | 5,7 | −0,3 | 0,09 |

MSE = (0,09 + 0,36 + 0,36 + 0,09) / 4 = 0,225.

**Jeden krok spadku gradientu.** Start: *w* = 0, *b* = 0, więc każde przewidywanie to 0, a błąd to −*y*.

- gradient *w*: 2/4 · ((−1) · 1 + (−3) · 2 + (−4) · 4 + (−6) · 5) = 2/4 · (−53) = −26,5;
- gradient *b*: 2/4 · ((−1) + (−3) + (−4) + (−6)) = 2/4 · (−14) = −7.

Po kroku: *w* = 0 − 0,05 · (−26,5) = 1,325, *b* = 0 − 0,05 · (−7) = 0,35.
<!-- /generated -->

Prosta 1,1 · *x* + 0,2 przechodzi przez punkt średnich (3; 3,5). Jeden krok spadku gradientu z kroku 0,05 daje *w* = 1,325 i *b* = 0,35. Kierunek jest dobry, ale do najlepszej prostej potrzeba jeszcze wielu kroków.

### Twoja kolej

Trzy punkty:

<!-- generated:regression-steps example=regression_exercise lang=pl show=inputs -->
Punkty (*x*; *y*):

| Punkt | *x* | *y* |
|---|---|---|
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 5 |

Krok uczenia: 0,1.
<!-- /generated -->

Wpisz w `task.py`:

- `SLOPE` i `INTERCEPT`: nachylenie i wyraz wolny prostej metodą najmniejszych kwadratów;
- `MSE_LINE`: MSE tej prostej na trzech punktach;
- `W_AFTER_STEP` i `B_AFTER_STEP`: *w* i *b* po jednym kroku spadku gradientu od *w* = 0, *b* = 0 z podanym krokiem uczenia.

## Własności

| | Prosta ze wzoru | Spadek gradientu |
|---|---|---|
| Cechy | jedna | dowolnie wiele |
| Wynik | dokładne minimum MSE | przybliżenie, coraz lepsze z każdą epoką (przy dobrym kroku) |
| Parametry do dobrania | brak | krok uczenia, liczba epok |
| Skala cech | bez znaczenia | ważna: na surowych cechach jeden krok nie pasuje do wszystkich wag |
| Koszt | jedno przejście przez dane | jedno przejście na epokę |

## Częste błędy

1. **Wyraz wolny o krok za wagami.** `gradient_descent` zmienia wagi, a potem liczy błędy od nowa i z nich gradient wyrazu wolnego. Wszystkie gradienty mają pochodzić z tych samych parametrów.
2. **Gradient bez dwójki.** Gradient z czynnikiem 1/*n* zamiast 2/*n*. To gradient połowy MSE: minimum jest to samo, ale kroki są o połowę krótsze niż w lekcji i wyniki inne.
3. **Historia bez początku.** Historia ma tylko MSE po każdej epoce, bez wartości startowej. Wtedy nie widać pierwszego, zwykle największego spadku.
4. **Błędy bez kwadratów.** `mse` uśrednia same błędy. Błędy −1 i +1 dają wtedy 0, jakby model był bezbłędny.
5. **Nie ten rozrzut.** `fit_line` dzieli przez rozrzut *y* zamiast przez rozrzut *x*.
6. **Prosta przez pierwszy punkt.** `fit_line` liczy wyraz wolny z pierwszego punktu, *y*<sub>1</sub> − *a* · *x*<sub>1</sub>, zamiast ze średnich. Dla punktów leżących dokładnie na prostej to działa, ale dla innych już nie.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje:

- `predict(weights, bias, features)`: Σ *w*<sub>*j*</sub> · *x*<sub>*j*</sub> + *b*;
- `mse(weights, bias, examples)`: średnia kwadratów błędów;
- `fit_line(xs, ys)`: para (nachylenie, wyraz wolny) ze wzoru metody najmniejszych kwadratów. Gdy wszystkie `xs` są równe, funkcja zgłasza `ValueError`;
- `gradient_descent(examples, rate, epochs)`: trójka (wagi, wyraz wolny, historia) według pseudokodu.

Przykład to para (cechy, wartość): krotka liczb i liczba. Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `predict` bez cech, z jedną cechą, z trzema cechami (w tym z ujemną wagą) i z dwiema cechami trasy;
- `mse` dla prostej bez błędów, dla przewidywania 0 dla wszystkich, dla błędów −1 i +1, które nie mogą się znieść, i dla dwóch cech;
- `fit_line` na przykładzie rozwiązanym, dla punktów na prostej, dla prostej poziomej, dla punktów w innej kolejności i dla energii względem długości na 300 trasach, w porównaniu z wersją wzorcową, oraz `ValueError` dla równych *x*;
- `gradient_descent` po 0, 1 i 2 epokach na trzech punktach, krok z przykładu rozwiązanego i 3 epoki z dwiema cechami, w porównaniu z wersją wzorcową, razem z historią;
- `gradient_descent` po 200 epokach na 50 standaryzowanych trasach, w porównaniu z wersją wzorcową;
- że po 400 epokach na jednej standaryzowanej cesze `gradient_descent` daje tę samą prostą co `fit_line`;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/06_linear_regression
```

Zacznij od `predict` i `mse`, potem napisz `fit_line`, a na końcu `gradient_descent`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego na surowych cechach żaden krok uczenia nie działa dobrze, a po standaryzacji działa.
- Potrafisz po wykresie reszt powiedzieć, czy modelowi brakuje cechy.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Rozbiegania.** Testy nie uruchamiają za dużego kroku. Eksperyment 2 pokazuje, jak MSE rośnie. Przy jeszcze większym kroku albo większej liczbie epok liczby przekraczają zakres i pojawia się nieskończoność, `nan` albo, przy `e ** 2`, `OverflowError`.
- **Kolejności dodawania.** Wyniki są porównywane z dokładnością do 10⁻⁹ na małych przykładach i 10⁻⁶ na trasach, więc inna kolejność sumowania nie przeszkadza.
- **Standaryzacji.** Tę funkcję napisałeś w lekcji 7.1. Tutaj testy i notebook standaryzują trasy same, statystykami tras uczących.
- **Doboru cech i kroku uczenia.** To pokazują eksperymenty, nie testy.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, skąd się bierze wzór na prostą.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Prosta dla samej długości i jej RMSE.
2. Krok uczenia na surowych cechach: pełzanie i rozbieganie.
3. Te same cechy po standaryzacji.
4. Trzy zestawy cech i ich RMSE na trasach uczących i testowych.
5. Reszty pokazują brakującą cechę.
6. Twoja kolej: czy robot z 40 Wh w baterii zdąży przejechać 180 m z ładunkiem 25 kg?

## Pytania kontrolne

1. Dlaczego MSE liczy kwadraty błędów, a nie same błędy? Co by się stało z prostą, gdyby błędy w górę i w dół się znosiły?
2. Na surowych cechach krok 10⁻⁵ po 2000 epokach daje RMSE 3,87 Wh, a krok 7 · 10⁻⁵ się rozbiega. Dlaczego nie da się wybrać kroku, który zbiega szybko? Jak pomaga standaryzacja?
3. Model z iloczynem długość × ładunek ma RMSE 2,70 Wh na trasach testowych, a szum pomiaru ma odchylenie 2,5 Wh. Czy warto szukać jeszcze lepszych cech? Czy dodanie dziesięciu kolejnych iloczynów mogłoby zaszkodzić?
4. Reszty modelu „długość, ładunek” narysowane względem iloczynu mają kształt. Jak opisałbyś ten kształt i co z niego wynika? Jak postąpiłbyś, gdyby reszty miały kształt względem cechy, której nie ma w danych?
5. Robot ma 40 Wh, a model przewiduje dla jego trasy 40,5 Wh, z marginesem dwóch RMSE 45,9 Wh. Co powinien zrobić? Jakie koszty błędu w jedną i w drugą stronę bierzesz pod uwagę, wybierając margines?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: predict i mse</summary>

W `predict` przejdź po parach `zip(weights, features)` i dodaj iloczyny, a na końcu wyraz wolny. W `mse` policz dla każdego przykładu błąd `predict(...) - target`, dodaj kwadraty `e * e` i podziel przez liczbę przykładów.

</details>

<details>
<summary>Podpowiedź 2: fit_line</summary>

Najpierw policz średnie *x̄* i *ȳ*, potem dwie sumy: Σ(*x* − *x̄*)(*y* − *ȳ*) i Σ(*x* − *x̄*)². Jeśli druga suma jest zerem, zgłoś `ValueError`. Nachylenie to iloraz sum, a wyraz wolny *ȳ* − nachylenie · *x̄*.

</details>

<details>
<summary>Podpowiedź 3: gradient_descent</summary>

Zacznij od `weights = [0.0] * m` i `bias = 0.0`, a do historii wpisz MSE startowe. W każdej epoce najpierw policz listę błędów dla wszystkich przykładów. Potem z tej jednej listy policz gradient każdej wagi i gradient wyrazu wolnego, a dopiero na końcu zmień wszystkie parametry i dopisz nowe MSE do historii.

</details>

## Co zapamiętać

- Regresja przewiduje liczbę. Model liniowy to suma ważona cech plus wyraz wolny, a jego jakość mierzy MSE (w raportach RMSE, w jednostkach przewidywanej wielkości).
- Dla jednej cechy najlepsza prosta ma wzór i przechodzi przez punkt średnich. Dla wielu cech szuka się minimum spadkiem gradientu.
- Krok uczenia za mały pełznie, za duży się rozbiega. Standaryzacja sprawia, że jeden krok pasuje do wszystkich wag.
- Kształt w resztach wskazuje brakującą cechę. Cecha pochodna, jak iloczyn, zmienia reprezentację, a model zostaje liniowy w wagach.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/06_linear_regression/](../../../solutions/07_machine_learning/06_linear_regression/).
- Lekcja 7.7 dobiera wagi bez gradientu, algorytmem genetycznym. Przydaje się to wtedy, gdy celu nie da się różniczkować.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 19.6 (regresja liniowa i klasyfikacja).
- T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, rozdz. 3.
- A.-M. Legendre, *Nouvelles méthodes pour la détermination des orbites des comètes*, Paris, 1805 (dodatek o metodzie najmniejszych kwadratów).
- A. Cauchy, „Méthode générale pour la résolution des systèmes d'équations simultanées”, *Comptes rendus de l'Académie des sciences* 25, 1847, s. 536–538.
