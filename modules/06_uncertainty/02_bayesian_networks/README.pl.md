[English](README.md) | **Polski**

# Lekcja 6.2 — Wnioskowanie probabilistyczne i sieci bayesowskie

**Core** · Wymagania: 6.1 Prawdopodobieństwo warunkowe i twierdzenie Bayesa (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- policzysz prawdopodobieństwo warunkowe z rozkładu łącznego przez sumowanie po zmiennych ukrytych;
- odczytasz z sieci bayesowskiej, które zmienne od siebie zależą, i zapiszesz rozkład łączny jako iloczyn tablic;
- rozpoznasz trzy układy: łańcuch, wspólną przyczynę i wspólny skutek, i wyjaśnisz, czym jest wyjaśnianie przez inną przyczynę;
- zaimplementujesz wnioskowanie przez wyliczanie (ENUMERATION-ASK) i zmierzysz, jak rośnie jego koszt;
- porównasz dokładny wynik z próbkowaniem i powiesz, kiedy próbkowanie się przydaje.

## Problem

Serwis magazynu diagnozuje roboty. Robot może mieć zużytą baterię, uszkodzoną ładowarkę albo przeciążony silnik. Tych usterek nie widać z zewnątrz. Widać objawy: czerwoną lampkę baterii, wolne ładowanie, wolną jazdę, gorący silnik. Każdy objaw ma kilka możliwych przyczyn, a każda przyczyna daje kilka objawów, choć nie zawsze.

Serwisant chce wiedzieć, jak prawdopodobna jest każda usterka przy objawach, które widzi. W lekcji 6.1 wystarczyła jedna hipoteza i jeden czujnik. Tutaj zmiennych jest osiem i zależą od siebie na różne sposoby. Potrzebny jest sposób, żeby zapisać tę wiedzę bez tabeli ze wszystkimi kombinacjami i żeby wyciągać z niej wnioski.

Jeśli robiłeś lekcje 5.2–5.3: reguła `battery_light_red & charging_slow => power_fault` stwierdzała usterkę zasilania z pewnością. Sieć bayesowska mówi, o ile każdy objaw zmienia prawdopodobieństwo usterki. Działa też wtedy, gdy części objawów nikt nie sprawdził albo gdy objawy sobie przeczą.

## Intuicja

Lampka baterii świeci na czerwono. Serwisant myśli: „Lampka zapala się, gdy zasilanie szwankuje. Zasilanie szwankuje zwykle przez zużytą baterię, czasem przez ładowarkę. Baterie zużywają się częściej, niż psują się ładowarki, więc stawiam na baterię”. Potem sprawdza ładowanie: jest wolne. „Wolne ładowanie zdarza się przy zużytej baterii, ale dużo częściej przy uszkodzonej ładowarce. Teraz obie przyczyny są mniej więcej równie prawdopodobne”.

Serwisant rozumuje lokalnie: od usterki do zasilania, od zasilania do lampki. Nie wyobraża sobie wszystkich 256 kombinacji ośmiu zmiennych. Sieć bayesowska zapisuje właśnie taką lokalną wiedzę i pozwala z niej policzyć wszystko, co dałoby się policzyć z pełnej tabeli.

## Wnioskowanie z rozkładu łącznego

Zmienne dzielimy na trzy grupy: zmienną zapytania *X* (np. *battery_worn*), dowód **e**, czyli zmienne o znanych wartościach (np. *battery_light_red* = T), i zmienne ukryte **y**, czyli całą resztę. Z rozkładu łącznego odpowiedź na pytanie dostajemy, sumując po wszystkich wartościach zmiennych ukrytych i normalizując:

$$P(X \mid \mathbf{e}) = \alpha \sum_{\mathbf{y}} P(X, \mathbf{e}, \mathbf{y}).$$

To ta sama normalizacja co w lekcji 6.1. Kłopot jest z samym rozkładem łącznym: dla *n* zmiennych binarnych ma 2<sup>*n*</sup> komórek. Osiem zmiennych to 256 liczb, które ktoś musiałby oszacować. Trzydzieści zmiennych to ponad miliard. Nikt nie zna takich liczb, a nawet gdyby znał, nie zmieściłyby się w pamięci.

## Sieć bayesowska

**Sieć bayesowska** to graf skierowany bez cykli. Węzły to zmienne, a strzałka *A* → *B* mówi, że *A* bezpośrednio wpływa na *B*. Każdy węzeł ma **tablicę prawdopodobieństw warunkowych**: prawdopodobieństwo swojej wartości dla każdej kombinacji wartości rodziców. Węzeł bez rodziców ma po prostu swój prior.

### Sieć diagnostyki robota

Sieć z pliku `data/networks/robot_diagnostics.txt` ma trzy usterki, stan pośredni *power_fault* (usterka zasilania) i cztery objawy:

<!-- generated:network-diagram network=robot_diagnostics -->
```mermaid
flowchart TD
    battery_worn
    charger_fault
    motor_overload
    power_fault
    battery_light_red
    charging_slow
    robot_slow
    motor_hot
    battery_worn --> power_fault
    charger_fault --> power_fault
    power_fault --> battery_light_red
    battery_worn --> charging_slow
    charger_fault --> charging_slow
    power_fault --> robot_slow
    motor_overload --> robot_slow
    motor_overload --> motor_hot
```
<!-- /generated -->

Usterka zasilania zależy od baterii i ładowarki. Czerwona lampka zależy tylko od zasilania. Wolne ładowanie zależy bezpośrednio od baterii i ładowarki, bo ładowarka spowalnia ładowanie nawet wtedy, gdy zasilanie jeszcze działa. Wolna jazda ma dwie przyczyny: zasilanie i przeciążenie. Gorący silnik zależy tylko od przeciążenia.

W pliku każdy węzeł to nagłówek i wcięte wiersze. Węzeł bez rodziców ma jeden wiersz z P(T). Węzeł z rodzicami ma wiersz dla każdej kombinacji ich wartości, w kolejności z nagłówka, a na końcu wiersza P(T):

```text
battery_worn
    0.05

robot_slow | power_fault motor_overload
    T T 0.95
    T F 0.70
    F T 0.80
    F F 0.05
```

Wiersz `F T 0.80` czytamy tak: gdy zasilanie działa (F), a silnik jest przeciążony (T), robot jest wolny z prawdopodobieństwem 0,80. Tablica przechowuje tylko P(T). P(F) to zawsze 1 − P(T).

### Rozkład łączny jako iloczyn

Sieć wyznacza cały rozkład łączny. Prawdopodobieństwo pełnego przypisania to iloczyn jednego czynnika na zmienną: prawdopodobieństwa jej wartości przy wartościach jej rodziców:

$$P(x_1, \ldots, x_n) = \prod_{i=1}^{n} P(x_i \mid \text{rodzice}(X_i)).$$

Sieć diagnostyki potrzebuje 19 liczb (1 + 1 + 1 + 4 + 2 + 4 + 4 + 2) zamiast 255. W sieci, w której każdy węzeł ma najwyżej *k* rodziców, liczb jest najwyżej *n* · 2<sup>*k*</sup>, a nie 2<sup>*n*</sup>.

### Co graf mówi o niezależności

Iloczyn działa, bo sieć zakłada coś o niezależności: **każdy węzeł jest warunkowo niezależny od swoich niepotomków, gdy znamy jego rodziców**. Gdy wiemy, czy silnik jest przeciążony, gorący silnik nie mówi już nic o baterii ani o lampce. Trzy podstawowe układy pokazują, kiedy informacja przepływa przez sieć:

- **łańcuch** *battery_worn* → *power_fault* → *battery_light_red*: lampka mówi coś o baterii, ale gdy znamy stan zasilania, lampka nic już nie dodaje;
- **wspólna przyczyna** *motor_hot* ← *motor_overload* → *robot_slow*: gorący silnik zwiększa szansę wolnej jazdy, bo oba wskazują na przeciążenie. Gdy znamy stan silnika, objawy przestają od siebie zależeć;
- **wspólny skutek** *battery_worn* → *power_fault* ← *charger_fault*: bateria i ładowarka psują się niezależnie. Gdy jednak zaobserwujemy usterkę zasilania (albo jej skutek, np. lampkę), stają się zależne: jeśli winna jest bateria, ładowarka prawdopodobnie jest w porządku.

Ostatni układ to **wyjaśnianie przez inną przyczynę** (*explaining away*). P(*charger_fault* | *power_fault*) ≈ 0,233, ale gdy dowiemy się, że bateria jest zużyta, spada do około 0,022: zużyta bateria wyjaśnia usterkę zasilania i ładowarka przestaje być potrzebna jako wyjaśnienie. Logika, w której zdanie jest tylko prawdziwe albo fałszywe, nie wyrazi takiego rozumowania, bo żadna z przyczyn nie wynika z obserwacji na pewno.

Ogólne kryterium, które z grafu odczytuje każdą warunkową niezależność, to **d-separacja**. W tej lekcji wystarczą trzy powyższe układy.

## Wnioskowanie przez wyliczanie

Żeby odpowiedzieć na pytanie, nie trzeba budować całej tabeli. Wystarczy w sumie z wnioskowania z rozkładu łącznego wstawić iloczyn tablic sieci. Dla sieci ze wspólną przyczyną z przykładu rozwiązanego:

$$P(o \mid h) = \alpha \sum_{s} P(o)\, P(h \mid o)\, P(s \mid o),$$

gdzie *o* to przeciążenie, *h* gorący silnik, a *s* wolna jazda. Algorytm **ENUMERATION-ASK** z podręcznika Russella i Norviga liczy taką sumę rekurencyjnie: przechodzi po zmiennych w kolejności topologicznej, dla zmiennej z dowodu bierze jej czynnik, a dla zmiennej ukrytej sumuje po obu wartościach.

Kolejność topologiczna (rodzice przed dziećmi) jest konieczna. Czynnik zmiennej zależy od wartości jej rodziców, więc gdy do niego dochodzimy, rodzice muszą mieć już wartości. Lista `network.variables` jest właśnie w tej kolejności.

### Pseudokod

```text
function PROBABILITY(bn, V, v, assignment) returns a number
    p ← the entry of V's table for the values of parents(V) in assignment,
        listed in the order of parents(V)
    return p if v is true else 1 − p

function JOINT-PROBABILITY(bn, assignment) returns a number
    return the product of PROBABILITY(bn, V, assignment[V], assignment) over all V in bn.VARS

function ENUMERATION-ASK(X, e, bn) returns a distribution over X
    for each value x of X do                                   ▷ true, then false
        Q(x) ← ENUMERATE-ALL(bn.VARS, e extended with X = x)    ▷ a copy of e
    return NORMALIZE(Q)

function ENUMERATE-ALL(vars, e) returns a number
    if vars is empty then return 1.0
    V ← FIRST(vars)                                            ▷ vars in topological order
    if V has a value v in e then
        return PROBABILITY(bn, V, v, e) × ENUMERATE-ALL(REST(vars), e)
    else
        return Σ over v of PROBABILITY(bn, V, v, e ∪ {V = v})
                          × ENUMERATE-ALL(REST(vars), e ∪ {V = v})
```

### Koszt i przybliżenia

Wyliczanie przegląda wszystkie wartości zmiennych ukrytych, więc dla *n* zmiennych działa w czasie O(*n* · 2<sup>*n*</sup>). W eksperymencie 3 każde dwa dodatkowe węzły to mniej więcej czterokrotnie dłuższe pytanie. Te same iloczyny liczy się przy tym wiele razy. Algorytm **eliminacji zmiennych** zapamiętuje wyniki pośrednie i dla sieci o prostym kształcie działa dużo szybciej. W ogólnym przypadku dokładne wnioskowanie w sieciach bayesowskich jest jednak NP-trudne.

Dlatego w dużych sieciach się **próbkuje**. Próbkowanie z odrzucaniem (*rejection sampling*) losuje całe przypisania zgodnie z tablicami, od rodziców do dzieci. Odrzuca te, które nie zgadzają się z dowodem, a w pozostałych liczy, jak często *X* jest prawdziwe. Przy rzadkim dowodzie odrzuca prawie wszystko. Ważenie wiarygodnością (*likelihood weighting*) ustawia dowód na sztywno i każdą próbkę waży prawdopodobieństwem dowodu przy jej wartościach. Obie metody są w pakiecie kursu, a eksperyment 4 porównuje je z dokładnym wynikiem.

### Ograniczenia

- **Skąd tablice.** Liczby w sieci diagnostyki są wymyślone dla lekcji. W prawdziwym serwisie trzeba je oszacować z historii napraw albo od ekspertów, a od nich zależy każda diagnoza (eksperyment 6).
- **Tylko zmienne binarne.** W tej lekcji każda zmienna ma dwie wartości. Sieci bayesowskie dopuszczają więcej wartości, a nawet zmienne ciągłe. Idea jest ta sama, tylko tablice są większe, a dla zmiennych ciągłych sumy zastępują całki.
- **Koszt.** Wyliczanie nadaje się do kilkunastu, najwyżej dwudziestu kilku zmiennych. Większe sieci wymagają eliminacji zmiennych albo próbkowania.
- **Struktura to też założenie.** Brak strzałki to twierdzenie o niezależności. Jeśli jest fałszywe, sieć policzy złą odpowiedź bez ostrzeżenia.

## Prześledź ręcznie

### Przykład rozwiązany: wspólna przyczyna

Przeciążony silnik się grzeje i spowalnia robota:

<!-- generated:network-diagram network=overload_worked -->
```mermaid
flowchart TD
    motor_overload
    motor_hot
    robot_slow
    motor_overload --> motor_hot
    motor_overload --> robot_slow
```
<!-- /generated -->

<!-- generated:network-tables network=overload_worked lang=pl -->
W tabelach P(X) oznacza P(X = T | wartości rodziców), a P(X = F) = 1 − P(X).

**motor_overload** (bez rodziców)

| P(motor_overload) |
|---|
| 0,1 |

**motor_hot**, rodzic: motor_overload

| motor_overload | P(motor_hot) |
|---|---|
| T | 0,7 |
| F | 0,05 |

**robot_slow**, rodzic: motor_overload

| motor_overload | P(robot_slow) |
|---|---|
| T | 0,8 |
| F | 0,1 |
<!-- /generated -->

<!-- generated:enumeration-trace example=overload_worked lang=pl -->
**Pytanie 1:** P(motor_overload | motor_hot = T). Zmienne ukryte: robot_slow.

| motor_overload | robot_slow | Czynniki | Iloczyn |
|---|---|---|---|
| T | T | 0,1 · 0,7 · 0,8 | 0,056 |
| T | F | 0,1 · 0,7 · 0,2 | 0,014 |
| F | T | 0,9 · 0,05 · 0,1 | 0,0045 |
| F | F | 0,9 · 0,05 · 0,9 | 0,0405 |

- czynniki w kolejności zmiennych sieci: motor_overload, motor_hot, robot_slow;
- suma dla motor_overload = T: 0,056 + 0,014 = 0,07;
- suma dla motor_overload = F: 0,0045 + 0,0405 = 0,045;
- po normalizacji P(motor_overload = T | motor_hot = T) = 0,07 / (0,07 + 0,045) ≈ 0,609.

**Pytanie 2:** P(motor_overload | motor_hot = T, robot_slow = T). Zmienne ukryte: brak.

| motor_overload | Czynniki | Iloczyn |
|---|---|---|
| T | 0,1 · 0,7 · 0,8 | 0,056 |
| F | 0,9 · 0,05 · 0,1 | 0,0045 |

- czynniki w kolejności zmiennych sieci: motor_overload, motor_hot, robot_slow;
- suma dla motor_overload = T: 0,056;
- suma dla motor_overload = F: 0,0045;
- po normalizacji P(motor_overload = T | motor_hot = T, robot_slow = T) = 0,056 / (0,056 + 0,0045) ≈ 0,926.
<!-- /generated -->

Gorący silnik podnosi prawdopodobieństwo przeciążenia z 0,1 do około 0,61. Wolna jazda, druga obserwacja tej samej przyczyny, podnosi je do około 0,93. W drugim pytaniu nie ma zmiennych ukrytych, więc suma ma po jednym składniku.

### Twoja kolej

**Ćwiczenie 1.** W sieci diagnostyki robota tablice są takie:

<!-- generated:network-tables network=robot_diagnostics lang=pl -->
W tabelach P(X) oznacza P(X = T | wartości rodziców), a P(X = F) = 1 − P(X).

**battery_worn** (bez rodziców)

| P(battery_worn) |
|---|
| 0,05 |

**charger_fault** (bez rodziców)

| P(charger_fault) |
|---|
| 0,02 |

**motor_overload** (bez rodziców)

| P(motor_overload) |
|---|
| 0,1 |

**power_fault**, rodzice: battery_worn, charger_fault

| battery_worn | charger_fault | P(power_fault) |
|---|---|---|
| T | T | 0,99 |
| T | F | 0,9 |
| F | T | 0,8 |
| F | F | 0,01 |

**battery_light_red**, rodzic: power_fault

| power_fault | P(battery_light_red) |
|---|---|
| T | 0,9 |
| F | 0,03 |

**charging_slow**, rodzice: battery_worn, charger_fault

| battery_worn | charger_fault | P(charging_slow) |
|---|---|---|
| T | T | 0,95 |
| T | F | 0,3 |
| F | T | 0,9 |
| F | F | 0,05 |

**robot_slow**, rodzice: power_fault, motor_overload

| power_fault | motor_overload | P(robot_slow) |
|---|---|---|
| T | T | 0,95 |
| T | F | 0,7 |
| F | T | 0,8 |
| F | F | 0,05 |

**motor_hot**, rodzic: motor_overload

| motor_overload | P(motor_hot) |
|---|---|
| T | 0,7 |
| F | 0,05 |
<!-- /generated -->

Robot ma zużytą baterię, ale sprawną ładowarkę i nieprzeciążony silnik. Zasilanie szwankuje, lampka świeci na czerwono, ładowanie jest normalne, robot jedzie wolno, a silnik nie jest gorący. Czyli: *battery_worn* = T, *charger_fault* = F, *motor_overload* = F, *power_fault* = T, *battery_light_red* = T, *charging_slow* = F, *robot_slow* = T, *motor_hot* = F. Wpisz w `task.py` jako `JOINT` prawdopodobieństwo tego pełnego przypisania.

**Ćwiczenie 2.** Mała sieć ze wspólnym skutkiem: czerwoną lampkę może zapalić zużyta bateria albo uszkodzona ładowarka.

<!-- generated:network-diagram network=battery_exercise -->
```mermaid
flowchart TD
    battery_worn
    charger_fault
    battery_light_red
    battery_worn --> battery_light_red
    charger_fault --> battery_light_red
```
<!-- /generated -->

<!-- generated:network-tables network=battery_exercise lang=pl -->
W tabelach P(X) oznacza P(X = T | wartości rodziców), a P(X = F) = 1 − P(X).

**battery_worn** (bez rodziców)

| P(battery_worn) |
|---|
| 0,1 |

**charger_fault** (bez rodziców)

| P(charger_fault) |
|---|
| 0,05 |

**battery_light_red**, rodzice: battery_worn, charger_fault

| battery_worn | charger_fault | P(battery_light_red) |
|---|---|---|
| T | T | 0,95 |
| T | F | 0,9 |
| F | T | 0,8 |
| F | F | 0,02 |
<!-- /generated -->

<!-- generated:enumeration-trace example=battery_exercise lang=pl show=inputs -->
**Pytanie 1:** P(battery_worn | battery_light_red = T).

**Pytanie 2:** P(battery_worn | charger_fault = T, battery_light_red = T).
<!-- /generated -->

Wpisz w `task.py`:

- `P_BATTERY_GIVEN_LIGHT`: odpowiedź na pytanie 1;
- `P_BATTERY_GIVEN_LIGHT_AND_CHARGER`: odpowiedź na pytanie 2.

## Własności

| | Wyliczanie (ENUMERATION-ASK) |
|---|---|
| Wynik | dokładny |
| Czas | O(*n* · 2<sup>*n*</sup>) dla *n* zmiennych; wykładniczy w liczbie zmiennych ukrytych |
| Pamięć | O(*n*): głębokość rekurencji |
| Kolejność zmiennych | topologiczna: rodzice przed dziećmi |
| Pytanie bez dowodu | prior zmiennej (dla węzła z rodzicami: jego rozkład brzegowy) |
| Dowód o prawdopodobieństwie 0 | błąd: obie sumy są zerami i nie ma czego normalizować |

## Częste błędy

1. **Fałsz odczytany jak prawda.** `probability` zwraca wpis z tablicy także dla wartości `False`. Tablica przechowuje tylko P(T), więc dla `False` trzeba wziąć 1 − P(T).
2. **Rodzice w złej kolejności.** `probability` układa wartości rodziców alfabetycznie, a nie w kolejności `node.parents`. Dla *robot_slow*, którego rodzice to *power_fault* i *motor_overload*, wybiera wtedy zły wiersz.
3. **Dowód bez swojego czynnika.** `enumerate_all` pomija czynnik zmiennej z dowodu, jakby znana wartość nie miała prawdopodobieństwa. Dowód przestaje wtedy cokolwiek zmieniać.
4. **Sumy bez normalizacji.** `enumeration_ask` zwraca dwie sumy bez dzielenia przez ich sumę. To P(*X*, **e**), a nie P(*X* | **e**).
5. **Dowód zawsze prawdziwy.** Dla zmiennej z dowodu bierzemy czynnik wartości `True`, choć w dowodzie ma wartość `False`.
6. **Zmienne w kolejności alfabetycznej.** `enumeration_ask` przechodzi po zmiennych posortowanych alfabetycznie. Gdy dochodzi do zmiennej, której rodzic nie ma jeszcze wartości, tablica nie ma odpowiedniego wiersza.
7. **Zmieniony dowód.** `enumeration_ask` dopisuje zapytanie do słownika z dowodem, który dostała. Kolejne pytanie z tym samym słownikiem dostaje wtedy cudzą wartość.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z obu ćwiczeń sekcji „Twoja kolej”. `JOINT` zapisz z co najmniej trzema cyframi znaczącymi, np. `0.0123`; test przyjmuje błąd do 2%. Pozostałe prawdopodobieństwa zaokrąglij do trzech miejsc po przecinku; testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `probability(network, variable, value, assignment)`: P(*variable* = *value* | wartości rodziców w `assignment`). Inne zmienne w `assignment` pomija;
- `joint_probability(network, assignment)`: prawdopodobieństwo pełnego przypisania, iloczyn `probability` po wszystkich zmiennych;
- `enumeration_ask(network, query, evidence)`: słownik `{True: p, False: 1 − p}`. Nie zmienia słownika `evidence`. Funkcję pomocniczą ENUMERATE-ALL napisz według własnego uznania.

Sieć to obiekt `BayesNet`:

- `network.variables` to lista nazw zmiennych w kolejności topologicznej;
- `network[name]` to węzeł z polami `parents` (krotka nazw) i `cpt`. Słownik `cpt` mapuje krotkę wartości rodziców, w kolejności `parents`, na P(T). Węzeł bez rodziców ma jeden klucz `()`.

Przypisanie i dowód to słowniki {nazwa zmiennej: `True` albo `False`}.

Testy sprawdzają:

- `probability` dla węzła bez rodziców, z jednym i z dwoma rodzicami, dla obu wartości, z rodzicami w kolejności innej niż alfabetyczna i z dodatkowymi zmiennymi w przypisaniu;
- `joint_probability` na przykładach i to, że suma po wszystkich 256 przypisaniach sieci diagnostyki wynosi 1;
- `enumeration_ask` na sieci diagnostyki (bez dowodu, z dowodem prawdziwym i fałszywym, pary z wyjaśnianiem przez inną przyczynę) i na losowych sieciach, w których kolejność topologiczna nie jest alfabetyczna. Wynik porównują z wersją wzorcową;
- że `enumeration_ask` nie zmienia dowodu.

`task.py` nie importuje `introai.probability.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/06_uncertainty/02_bayesian_networks
```

Zacznij od `probability`, potem napisz `joint_probability`, a na końcu `enumeration_ask`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz na przykładzie baterii i ładowarki wyjaśnić, czym jest wyjaśnianie przez inną przyczynę.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu liczenia w `enumeration_ask`.** Rekurencja z pseudokodu, suma `joint_probability` po wszystkich uzupełnieniach zmiennych ukrytych czy osobne liczenie P(*X*, **e**) i P(**e**) dają ten sam wynik i wszystkie przechodzą.
- **Szybkości działania kodu**, o ile mieści się w limicie kroków. Eksperyment 3 pokaże, jak szybki jest Twój kod.
- **Dowodu o prawdopodobieństwie 0.** Testy go nie podają. Twoja funkcja może wtedy zgłosić dowolny błąd.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego wiadomość o baterii zmienia ocenę ładowarki.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.probability.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Diagnoza z objawów: prawdopodobieństwo każdej usterki dla kilku zestawów objawów.
2. Wyjaśnianie przez inną przyczynę na sieci diagnostyki.
3. Jak rośnie czas wyliczania z liczbą węzłów?
4. Próbkowanie z odrzucaniem i ważenie wiarygodnością a dokładny wynik.
5. Robot w hali z kałużami: gdzie prawdopodobnie stoi woda i co się dzieje, gdy robot ryzykuje.
6. Twoja kolej: zmień tablicę w kopii sieci.

## Pytania kontrolne

1. Ile liczb trzeba podać, żeby zapisać rozkład łączny 20 zmiennych binarnych wprost? A sieć, w której każdy węzeł ma najwyżej trzech rodziców?
2. Dlaczego ENUMERATE-ALL musi przechodzić po zmiennych w kolejności topologicznej? Co się stanie przy kolejności alfabetycznej?
3. Bateria i ładowarka są a priori niezależne. Dlaczego po zaobserwowaniu czerwonej lampki przestają być niezależne? Podaj kierunek zmiany i wyjaśnij go słowami.
4. Gorący silnik i wolna jazda zależą od siebie. Kiedy przestają? Który układ z lekcji to opisuje?
5. Kiedy próbkowanie z odrzucaniem marnuje większość pracy? Jak radzi sobie z tym ważenie wiarygodnością?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: probability</summary>

Weź węzeł `node = network[variable]`. Klucz wiersza to `tuple(assignment[p] for p in node.parents)`, a `node.cpt[klucz]` to P(T). Dla `value` równego `False` zwróć `1 - p`.

</details>

<details>
<summary>Podpowiedź 2: joint_probability</summary>

Zacznij od `result = 1.0` i dla każdej zmiennej z `network.variables` pomnóż `result` przez `probability(network, v, assignment[v], assignment)`.

</details>

<details>
<summary>Podpowiedź 3: enumeration_ask</summary>

Napisz funkcję pomocniczą `enumerate_all(network, variables, assignment)` według pseudokodu. Wywołaj ją dwa razy z `network.variables`: z `{**evidence, query: True}` i z `{**evidence, query: False}`. Zapis `{**evidence, query: value}` tworzy nowy słownik, więc dowód się nie zmienia. Na końcu podziel obie liczby przez ich sumę.

</details>

## Co zapamiętać

- Każde pytanie o prawdopodobieństwo warunkowe to suma po zmiennych ukrytych i normalizacja.
- Sieć bayesowska zapisuje rozkład łączny jako iloczyn małych tablic: P(*x*<sub>1</sub>, …, *x*<sub>*n*</sub>) = ∏ P(*x*<sub>*i*</sub> | rodzice).
- Brak strzałki to założenie o niezależności. Węzeł jest niezależny od niepotomków, gdy znamy jego rodziców.
- Przy wspólnym skutku obserwacja skutku uzależnia od siebie przyczyny: jedna przyczyna wyjaśnia skutek i druga staje się mniej prawdopodobna.
- Wyliczanie jest dokładne, ale wykładnicze. Duże sieci wymagają eliminacji zmiennych albo próbkowania.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/06_uncertainty/02_bayesian_networks/](../../../solutions/06_uncertainty/02_bayesian_networks/).
- Lekcja 6.3 pyta, co z tymi prawdopodobieństwami zrobić: którą naprawę wybrać, gdy każda kosztuje, a robot z usterką traci zmianę pracy.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 12.3 (wnioskowanie z rozkładu łącznego) oraz 13.1–13.4 (sieci bayesowskie, wyliczanie, eliminacja zmiennych, próbkowanie).
- J. Pearl, *Probabilistic Reasoning in Intelligent Systems*, Morgan Kaufmann, 1988 (sieci bayesowskie, d-separacja, wyjaśnianie przez inną przyczynę).
