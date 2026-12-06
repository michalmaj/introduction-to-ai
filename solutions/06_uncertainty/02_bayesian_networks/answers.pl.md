[English](answers.md) | **Polski**

# Lekcja 6.2 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/06_uncertainty/02_bayesian_networks/README.pl.md).

## Część A

### Ćwiczenie 1: jedno pełne przypisanie

```python
JOINT = 0.0166
```

Jeden czynnik na zmienną, w kolejności sieci:

| Zmienna | Wartość | Czynnik |
|---|---|---|
| battery_worn | T | 0,05 |
| charger_fault | F | 1 − 0,02 = 0,98 |
| motor_overload | F | 1 − 0,10 = 0,90 |
| power_fault | T, przy bateria T, ładowarka F | 0,90 |
| battery_light_red | T, przy zasilanie T | 0,90 |
| charging_slow | F, przy bateria T, ładowarka F | 1 − 0,30 = 0,70 |
| robot_slow | T, przy zasilanie T, przeciążenie F | 0,70 |
| motor_hot | F, przy przeciążenie F | 1 − 0,05 = 0,95 |

Iloczyn: 0,05 · 0,98 · 0,9 · 0,9 · 0,9 · 0,7 · 0,7 · 0,95 ≈ 0,0166. Najczęstsze pomyłki to czynnik P(T) w miejscu P(F) (np. 0,30 zamiast 0,70 dla normalnego ładowania) i wiersz robot_slow wybrany dla innej kolejności rodziców.

### Ćwiczenie 2: wspólny skutek

```python
P_BATTERY_GIVEN_LIGHT = 0.630
P_BATTERY_GIVEN_LIGHT_AND_CHARGER = 0.117
```

<!-- generated:enumeration-trace example=battery_exercise lang=pl -->
**Pytanie 1:** P(battery_worn | battery_light_red = T). Zmienne ukryte: charger_fault.

| battery_worn | charger_fault | Czynniki | Iloczyn |
|---|---|---|---|
| T | T | 0,1 · 0,05 · 0,95 | ≈ 0,0048 |
| T | F | 0,1 · 0,95 · 0,9 | 0,0855 |
| F | T | 0,9 · 0,05 · 0,8 | 0,036 |
| F | F | 0,9 · 0,95 · 0,02 | 0,0171 |

- czynniki w kolejności zmiennych sieci: battery_worn, charger_fault, battery_light_red;
- suma dla battery_worn = T: 0,0048 + 0,0855 ≈ 0,0903;
- suma dla battery_worn = F: 0,036 + 0,0171 = 0,0531;
- po normalizacji P(battery_worn = T | battery_light_red = T) = 0,0903 / (0,0903 + 0,0531) ≈ 0,63.

**Pytanie 2:** P(battery_worn | charger_fault = T, battery_light_red = T). Zmienne ukryte: brak.

| battery_worn | Czynniki | Iloczyn |
|---|---|---|
| T | 0,1 · 0,05 · 0,95 | ≈ 0,0048 |
| F | 0,9 · 0,05 · 0,8 | 0,036 |

- czynniki w kolejności zmiennych sieci: battery_worn, charger_fault, battery_light_red;
- suma dla battery_worn = T: 0,0048;
- suma dla battery_worn = F: 0,036;
- po normalizacji P(battery_worn = T | charger_fault = T, battery_light_red = T) = 0,0048 / (0,0048 + 0,036) ≈ 0,117.
<!-- /generated -->

Czerwona lampka podnosi prawdopodobieństwo zużytej baterii z 0,1 do około 0,63. Wiadomość, że ładowarka jest uszkodzona, obniża je do około 0,117: ładowarka sama wyjaśnia lampkę. To wyjaśnianie przez inną przyczynę. Wynik 0,117 jest nadal wyższy niż prior 0,1, bo przy uszkodzonej ładowarce lampka świeci częściej, gdy bateria też jest zużyta (0,95 zamiast 0,80).

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `probability` buduje klucz wiersza z wartości rodziców w kolejności `node.parents`. `joint_probability` mnoży czynniki wszystkich zmiennych. `enumeration_ask` wywołuje rekurencyjną funkcję `enumerate_all` dla obu wartości zapytania, zawsze na nowym słowniku `{**evidence, query: value}`, i normalizuje wynik.

Alternatywy:

- [sum_over_completions.py](alternatives/sum_over_completions.py) nie ma rekurencji: przechodzi `itertools.product` po wartościach zmiennych ukrytych i sumuje `joint_probability`. To dokładnie wzór na wnioskowanie z rozkładu łącznego, z rozkładem łącznym liczonym z tablic sieci;
- [divide_by_evidence_probability.py](alternatives/divide_by_evidence_probability.py) liczy osobno P(*X* = T, **e**) i P(**e**), a wynik to ich iloraz. Normalizacja z lekcji robi to samo, bo P(*X* = T, **e**) + P(*X* = F, **e**) = P(**e**).

## Pytania kontrolne

### 1. Ile liczb

Rozkład łączny 20 zmiennych binarnych ma 2<sup>20</sup> = 1 048 576 komórek. Ostatnia wynika z tego, że wszystkie sumują się do 1, więc trzeba podać 1 048 575 liczb. W sieci, w której każdy węzeł ma najwyżej trzech rodziców, węzeł potrzebuje najwyżej 2<sup>3</sup> = 8 liczb, czyli razem najwyżej 160.

Dobra odpowiedź zawiera:

- 2<sup>20</sup> (albo 2<sup>20</sup> − 1) dla rozkładu łącznego;
- *n* · 2<sup>*k*</sup> = 160 dla sieci.

### 2. Kolejność topologiczna

Czynnik zmiennej to P(wartość | wartości rodziców), więc gdy ENUMERATE-ALL do niego dochodzi, rodzice muszą mieć już wartości: z dowodu albo z wcześniejszych gałęzi sumy. W kolejności topologicznej rodzice zawsze są wcześniej. W kolejności alfabetycznej sieci diagnostyki pierwsza jest *battery_light_red*, której rodzic *power_fault* nie ma jeszcze wartości. Tablica nie ma wtedy odpowiedniego wiersza i program kończy się błędem (`KeyError`).

Dobra odpowiedź zawiera:

- że czynnik potrzebuje wartości rodziców;
- konkretny przykład zmiennej, której rodzic przychodzi później w kolejności alfabetycznej.

### 3. Bateria, ładowarka i lampka

To wspólny skutek: obie usterki prowadzą do usterki zasilania, a ta zapala lampkę. Bez obserwacji przyczyny są niezależne. Gdy lampka świeci, potrzebne jest jakieś wyjaśnienie. Jeśli znajdziemy jedno, drugie staje się mniej potrzebne, więc mniej prawdopodobne. W sieci diagnostyki P(*battery_worn* | lampka) ≈ 0,45, a gdy dowiemy się, że ładowarka jest uszkodzona, spada do około 0,061.

Dobra odpowiedź zawiera:

- nazwę układu: wspólny skutek, wyjaśnianie przez inną przyczynę;
- kierunek: wiadomość o jednej przyczynie obniża prawdopodobieństwo drugiej;
- wyjaśnienie słowami, najlepiej z liczbami.

### 4. Gorący silnik i wolna jazda

To wspólna przyczyna: oba objawy zależą od przeciążenia. Gorący silnik podnosi P(*robot_slow*) z około 0,167 do około 0,531, bo zwiększa szansę przeciążenia. Gdy wiadomo, czy silnik jest przeciążony, objawy przestają od siebie zależeć. Przy przeciążeniu P(*robot_slow*) ≈ 0,810 niezależnie od tego, czy silnik jest gorący.

Dobra odpowiedź zawiera:

- że zależność znika, gdy znana jest wspólna przyczyna;
- nazwę układu: wspólna przyczyna.

### 5. Próbkowanie z odrzucaniem a ważenie wiarygodnością

Próbkowanie z odrzucaniem wyrzuca wszystkie próbki niezgodne z dowodem, więc przy dowodzie o prawdopodobieństwie *p* zostaje tylko część *p* próbek. W eksperymencie 4 dowód zdarza się w około 6% przypadków i ze 100 próbek zostaje średnio 6,5. Ważenie wiarygodnością ustawia dowód na sztywno, więc nie odrzuca niczego. Każdą próbkę waży jednak prawdopodobieństwem dowodu. Gdy dowód jest mało prawdopodobny przy wylosowanych przyczynach, kilka próbek o dużej wadze decyduje o wyniku i rozrzut wciąż bywa duży.

Dobra odpowiedź zawiera:

- że odrzucanie marnuje pracę przy rzadkim dowodzie;
- że ważenie nie odrzuca próbek, ale ich wagi bywają bardzo nierówne.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, P(bateria / ładowarka / przeciążenie) bez objawów | 0,050 / 0,020 / 0,100 |
| … czerwona lampka | 0,450 / 0,162 / 0,100 |
| … czerwona lampka, wolne ładowanie | 0,474 / 0,491 / 0,100 |
| … czerwona lampka, normalne ładowanie | 0,440 / 0,022 / 0,100 |
| … wolna jazda | 0,200 / 0,073 / 0,486 |
| … wolna jazda, gorący silnik | 0,077 / 0,030 / 0,930 |
| … wszystkie cztery objawy | 0,484 / 0,501 / 0,688 |
| Eksperyment 2, P(ładowarka \| zasilanie): bez wiedzy o baterii / przy zużytej baterii | 0,233 / 0,022 |
| Eksperyment 2, P(przeciążenie \| wolna jazda): bez lampki / z czerwoną lampką | 0,486 / 0,167 |
| Eksperyment 2, P(bateria \| zasilanie): bez wiedzy o ładowarce / przy uszkodzonej ładowarce | 0,648 / 0,061 |
| Eksperyment 3, jedno pytanie: 12 / 14 / 16 / 18 węzłów | 0,002 / 0,008 / 0,030 / 0,13 s |
| Eksperyment 4, dokładnie | 0,233 |
| Eksperyment 4, odrzucanie: 100 / 1000 / 10 000 próbek | zostaje średnio 6,5 / 64 / 632; wyniki 0,000–0,400 / 0,161–0,321 / 0,213–0,264 |
| Eksperyment 4, ważenie: 100 / 1000 / 10 000 próbek | wyniki 0,000–0,582 / 0,193–0,297 / 0,215–0,254 |
| Eksperyment 5, hala 4 × 4, tylko pewne pola | 9 pól, potem stop; na granicy P(woda) = 1, 0,556, 0,556 i 1 |
| Eksperyment 5, hala 4 × 4, zawsze najmniej ryzykowne pole | wszystkie 13 suchych pól; ryzyko 0,556, potem dwa razy 0,2 |
| Eksperyment 5, 200 hal 5 × 5: tylko pewne pola | 54% suchych pól, nie tonie |
| Eksperyment 5, 200 hal 5 × 5: zawsze najmniej ryzykowne pole | 78% suchych pól, tonie w 56% hal |
| Eksperyment 6, stara flota (bateria 0,20): czerwona lampka, wolne ładowanie | bateria 0,47 → 0,81, ładowarka 0,49 → 0,22 |

W eksperymencie 1 normalne ładowanie przy czerwonej lampce prawie nie zmienia oceny baterii (0,45 → 0,44), ale niemal wyklucza ładowarkę (0,16 → 0,02): uszkodzona ładowarka spowalnia ładowanie w 90% przypadków, a zużyta bateria tylko w 30%. W eksperymencie 5 pole z granicy, którego suchość wynika z odczytów, ma prawdopodobieństwo wody 0, a każde inne co najmniej 0,2, bo tyle wynosi prior: odczyty „wilgotno” mogą prawdopodobieństwo wody tylko podnieść. Dlatego ostrożny robot zatrzymuje się dokładnie tam, gdzie robot logiczny z lekcji 5.1. Robot, który zawsze ryzykuje, dociera dalej, ale tonie w ponad połowie hal. Czy to się opłaca, zależy od kosztu zwarcia. To pytanie lekcji 6.3.
