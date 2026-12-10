[English](answers.md) | **Polski**

# Lekcja 7.6 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/06_linear_regression/README.pl.md).

## Część A

```python
SLOPE = 1.5
INTERCEPT = 0.333
MSE_LINE = 0.056
W_AFTER_STEP = 1.533
B_AFTER_STEP = 0.667
```

<!-- generated:regression-steps example=regression_exercise lang=pl -->
Punkty (*x*; *y*):

| Punkt | *x* | *y* |
|---|---|---|
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 5 |

Krok uczenia: 0,1.

**Prosta ze wzoru.** x̄ = (1 + 2 + 3) / 3 = 2, ȳ = (2 + 3 + 5) / 3 ≈ 3,3333.

| Punkt | *x* − x̄ | *y* − ȳ | (*x* − x̄)(*y* − ȳ) | (*x* − x̄)² |
|---|---|---|---|---|
| 1 | −1 | ≈ −1,3333 | ≈ 1,3333 | 1 |
| 2 | 0 | ≈ −0,3333 | 0 | 0 |
| 3 | 1 | ≈ 1,6667 | ≈ 1,6667 | 1 |
| suma | | | 3 | 2 |

Nachylenie = 3 / 2 = 1,5. Wyraz wolny = 3,3333 − 1,5 · 2 ≈ 0,3333.

| Punkt | Przewidywanie | Błąd (przewidywanie − *y*) | Błąd² |
|---|---|---|---|
| 1 | ≈ 1,8333 | ≈ −0,1667 | ≈ 0,0278 |
| 2 | ≈ 3,3333 | ≈ 0,3333 | ≈ 0,1111 |
| 3 | ≈ 4,8333 | ≈ −0,1667 | ≈ 0,0278 |

MSE = (0,0278 + 0,1111 + 0,0278) / 3 ≈ 0,0556.

**Jeden krok spadku gradientu.** Start: *w* = 0, *b* = 0, więc każde przewidywanie to 0, a błąd to −*y*.

- gradient *w*: 2/3 · ((−2) · 1 + (−3) · 2 + (−5) · 3) = 2/3 · (−23) ≈ −15,3333;
- gradient *b*: 2/3 · ((−2) + (−3) + (−5)) = 2/3 · (−10) ≈ −6,6667.

Po kroku: *w* = 0 − 0,1 · (−15,3333) ≈ 1,5333, *b* = 0 − 0,1 · (−6,6667) ≈ 0,6667.
<!-- /generated -->

Średnie to *x̄* = 2 i *ȳ* = 10/3, więc prosta 1,5 · *x* + 1/3 przechodzi przez punkt (2; 10/3). Punkt środkowy leży pod prostą o 1/3, a skrajne nad nią o 1/6, więc MSE to (1/36 + 1/9 + 1/36) / 3 = 1/18 ≈ 0,056. Krok spadku gradientu od zera: przy *w* = *b* = 0 każdy błąd to −*y*, więc gradient *w* to 2/3 · (−23), a gradient *b* to 2/3 · (−10). Po kroku 0,1 *w* = 23/15 ≈ 1,533 i *b* = 2/3 ≈ 0,667. Po jednym kroku *w* jest bliskie nachyleniu najlepszej prostej, ale *b* jest jeszcze dwa razy za duże.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `predict` sumuje iloczyny wag i cech. `mse` liczy listę błędów i średnią ich kwadratów `e * e`. `fit_line` liczy średnie, potem dwie sumy, sprawdza, czy rozrzut *x* nie jest zerem, i zwraca nachylenie oraz wyraz wolny. `gradient_descent` w każdej epoce liczy najpierw jedną listę błędów, z niej wszystkie gradienty, a dopiero potem zmienia wagi i wyraz wolny.

Alternatywy:

- [fit_line_from_sums.py](alternatives/fit_line_from_sums.py) liczy prostą z czterech sum Σ*x*, Σ*y*, Σ*xy* i Σ*x*², bez średnich;
- [gradient_descent_in_one_pass.py](alternatives/gradient_descent_in_one_pass.py) przechodzi raz po przykładach w każdej epoce i dodaje kolejne składniki wszystkich gradientów naraz.

## Pytania kontrolne

### 1. Dlaczego kwadraty

Gdyby błędy w górę i w dół się znosiły, średni błąd nie wskazywałby jednej prostej. Każda prosta przechodząca przez punkt średnich (*x̄*, *ȳ*) ma średni błąd równy zeru, niezależnie od nachylenia, także pozioma. Kwadrat sprawia, że każdy błąd kosztuje, a duże błędy kosztują dużo więcej niż małe. Dzięki temu MSE ma jedno minimum, a do tego jest gładkie, więc ma gradient. Można też mierzyć średni błąd bezwzględny, ale wtedy pochodna nie istnieje tam, gdzie błąd jest zerem, a wynik jest mniej czuły na wartości odstające.

Dobra odpowiedź zawiera:

- że bez kwadratów błędy się znoszą i wiele prostych ma ten sam średni błąd (np. każda przez punkt średnich);
- że kwadrat karze duże błędy mocniej i daje gładką funkcję z jednym minimum.

### 2. Krok uczenia na surowych cechach

MSE na surowych cechach to bardzo wydłużona miska. Długość jest rzędu 100 m, więc w kierunku wagi długości ścianki są ok. 130 000 razy bardziej strome niż w najbardziej płaskim kierunku, który dotyczy głównie wyrazu wolnego. Krok musi być mniejszy niż ok. 6,5 · 10⁻⁵, bo inaczej spadek przeskakuje dno w stromym kierunku i się rozbiega. W płaskim kierunku taki krok jest za mały: wyraz wolny prawie się nie zmienia, nawet po 2000 epokach. Żaden pojedynczy krok nie pasuje do obu kierunków. Po standaryzacji wszystkie kierunki mają podobną stromość (krzywizna ok. 2), więc kroki od 0,01 do 0,9 zbiegają, a krok 0,1 dochodzi do najlepszego wyniku w ok. 20 epok.

Dobra odpowiedź zawiera:

- że cechy o różnych skalach dają różne stromości: krok dobry dla jednej wagi jest za duży albo za mały dla innej;
- że standaryzacja wyrównuje skale, więc jeden krok pasuje do wszystkich parametrów.

### 3. Czy szukać lepszych cech

RMSE 2,70 Wh na trasach testowych jest blisko szumu pomiaru (2,5 Wh), którego żaden model nie przewidzi. Zostało niewiele do zyskania, więc kolejne cechy prawie nie pomogą na nowych trasach. Mogą za to zaszkodzić: każda nowa cecha to nowa waga, którą model może dopasować do szumu tras uczących. RMSE uczące spadnie, a testowe przestanie maleć albo wzrośnie. To przeuczenie z lekcji 7.2. Cechy warto dodawać wtedy, gdy reszty pokazują kształt, i sprawdzać je na danych walidacyjnych, nie na testowych.

Dobra odpowiedź zawiera:

- porównanie RMSE z szumem: zostało mało do zyskania;
- ryzyko przeuczenia przy wielu cechach i wybór cech walidacją.

### 4. Kształt reszt

Reszty modelu „długość, ładunek” względem iloczynu nie są losową chmurą. Przy dużych iloczynach (długa trasa z ciężkim ładunkiem) są wyraźnie dodatnie, więc model zaniża energię. W środkowym zakresie częściej są ujemne, więc model zawyża. Płaszczyzna próbuje przybliżyć zależność, która rośnie szybciej przy dużym iloczynie, i myli się systematycznie. Wynika z tego, że brakuje cechy związanej z iloczynem, i rzeczywiście po jej dodaniu reszty stają się chmurą. Jeśli reszty mają kształt względem wielkości, której nie ma w danych (np. pory dnia albo nachylenia podjazdu), trzeba ją zacząć mierzyć i dopisać do dziennika. Model nie nauczy się zależności od czegoś, czego nie widzi.

Dobra odpowiedź zawiera:

- opis systematycznego błędu (zaniżanie przy dużym iloczynie);
- że kształt w resztach wskazuje brakującą cechę, a gdy jej nie ma w danych, trzeba ją zmierzyć.

### 5. Czy robot zdąży

Przewidywanie 40,5 Wh już jest większe niż 40 Wh w baterii, więc robot powinien najpierw się naładować. Nawet gdyby model przewidywał 38 Wh, z marginesem dwóch RMSE (ok. 5,4 Wh) wyszłoby ponad 43 Wh, więc decyzja byłaby ta sama. Koszty błędów są nierówne. Niepotrzebne ładowanie kosztuje kilka minut. Robot, który stanie w połowie trasy, blokuje korytarz, spóźnia dostawę i wymaga holowania. Dlatego margines bierze się z rozrzutu reszt, a nie samo przewidywanie. Dwa RMSE pokrywają większość błędów, jeśli są mniej więcej normalne. Większy margines daje rzadsze awarie kosztem częstszego ładowania, jak przy decyzjach z oczekiwaną użytecznością w lekcji 6.3.

Dobra odpowiedź zawiera:

- decyzję „najpierw naładować” z uzasadnieniem liczbowym;
- że margines wynika z nierównych kosztów błędów i z rozrzutu reszt.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Dane | 300 tras uczących i 200 testowych, długość 20–200 m, ładunek 0–30 kg, energia 1,5–51,4 Wh; szum pomiaru 2,5 Wh |
| Eksperyment 1, prosta dla długości | energia ≈ 0,1114 Wh/m · długość + 8,08 Wh; RMSE 7,75 Wh (uczące), 8,06 Wh (testowe) |
| Eksperyment 2, surowe cechy, 2000 epok | krok 10⁻⁶: 5,99 Wh; 10⁻⁵: 3,87 Wh, wyraz wolny ok. 0; 7 · 10⁻⁵: rozbiega się |
| Eksperyment 3, cechy standaryzowane, 300 epok | 3,58 Wh dla kroków 0,01, 0,1 i 0,9 (w granicach 0,01 Wh od wyniku końcowego po 221, 21 i 20 epokach); 1,1: rozbiega się |
| Eksperyment 4, RMSE uczące / testowe | długość 7,75 / 8,06 Wh; długość i ładunek 3,58 / 3,92 Wh; z iloczynem 2,51 / 2,70 Wh |
| Eksperyment 6, 180 m, 25 kg, 40 Wh | przewidywanie 40,5 Wh, z marginesem 45,9 Wh: najpierw ładowanie |
| Krzywizna MSE (wartości własne macierzy drugich pochodnych) | surowe cechy: od 0,23 do 30 905, granica kroku 6,5 · 10⁻⁵; standaryzowane: 1,91–2,09, granica kroku 0,96 |
| Czas notebooka | ok. 12 s na wersję językową |

Granice kroku to 2 podzielone przez największą wartość własną. Zgadzają się z pomiarami: na surowych cechach krok 7 · 10⁻⁵ się rozbiega, a 6 · 10⁻⁵ (sprawdzony poza notebookiem) jeszcze zbiega. Po standaryzacji 0,9 zbiega, a 1,0 (też poza notebookiem) już nie.
