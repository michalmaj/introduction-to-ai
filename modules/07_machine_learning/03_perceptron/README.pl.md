[English](README.md) | **Polski**

# Lekcja 7.3 — Perceptron i mała sieć neuronowa

**Core** · Wymagania: 7.2 Generalizacja i przeuczenie (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz sztuczny neuron: wagi, próg, funkcję aktywacji i liniową granicę decyzyjną;
- prześledzisz i zaimplementujesz regułę uczenia perceptronu oraz wyjaśnisz, kiedy się zatrzymuje;
- wyjaśnisz, dlaczego jeden perceptron nie nauczy się XOR, i zbudujesz sieć z warstwą ukrytą, która to umie;
- opiszesz słowami, jak sieć uczy się spadkiem gradientu i dlaczego może utknąć;
- zaimplementujesz wyjście perceptronu, jego uczenie i przejście sieci w przód.

## Problem

kNN z lekcji 7.1 pamięta cały dziennik i przy każdym pytaniu przegląda go od nowa. Model można też zbudować inaczej: zamiast pamiętać przykłady, nauczyć się kilku liczb, które same wystarczą do odpowiedzi. Najstarszym i najprostszym takim modelem jest **perceptron** Franka Rosenblatta z 1958 roku, wzorowany luźno na komórce nerwowej. Jeśli robiłeś lekcję 1.4, pamiętasz go z historii AI: najpierw wielkie nadzieje, potem krytyka z 1969 roku, a po latach powrót w postaci sieci wielowarstwowych.

W tej lekcji perceptron uczy się bramek logicznych i rozpoznawania przeciążonego silnika z temperatury i prędkości. Zobaczysz też, czego jeden perceptron nie umie i jak tę granicę przekracza mała sieć.

## Intuicja

Technik z lekcji 7.2 patrzył na pomiary i sprawdzał progi: „gorący i wolny, więc przeciążony”. Perceptron robi coś podobnego, tylko liczbowo. Każdej cesze daje wagę, czyli mówi, jak mocno i w którą stronę ta cecha przemawia za odpowiedzią „tak”. Sumuje głosy i odpowiada „tak”, gdy suma przekroczy próg. Uczenie polega na poprawianiu wag po każdej pomyłce.

## Neuron

Perceptron z wejściami *x*<sub>1</sub>, …, *x*<sub>*d*</sub> ma wagi *w*<sub>1</sub>, …, *w*<sub>*d*</sub> i **wyraz wolny** (*bias*) *b*. Liczy sumę ważoną i przepuszcza ją przez **funkcję aktywacji** skoku:

$$z = w_1 x_1 + \dots + w_d x_d + b, \qquad \text{wyjście} = \begin{cases} 1, & z > 0, \\ 0, & z \le 0. \end{cases}$$

Wyraz wolny przesuwa próg: perceptron odpowiada 1, gdy suma wag razy wejścia przekroczy −*b*. Suma równa dokładnie 0 daje 0.

Przy dwóch wejściach punkty, dla których *z* = 0, leżą na prostej *w*<sub>1</sub>*x*<sub>1</sub> + *w*<sub>2</sub>*x*<sub>2</sub> + *b* = 0. Po jednej jej stronie perceptron odpowiada 1, po drugiej 0. Perceptron rysuje więc jedną **liniową granicę decyzyjną**: prostą na płaszczyźnie, a przy większej liczbie wejść płaszczyznę albo hiperpłaszczyznę.

Dwa przykłady na wejściach 0 i 1:

- **NOT** (jedno wejście): *w* = −1, *b* = 0,5. Dla *x* = 0 suma to 0,5 > 0, więc wyjście 1. Dla *x* = 1 suma to −0,5, więc 0.
- **„*x*<sub>1</sub> i nie *x*<sub>2</sub>”**: *w* = (1, −1), *b* = −0,5. Sumy dla wejść (0, 0), (0, 1), (1, 0), (1, 1) to −0,5, −1,5, 0,5 i −0,5, więc wyjście 1 daje tylko (1, 0).

## Reguła uczenia perceptronu

Wagi nie muszą być dobierane ręcznie. Dla przykładów (**x**, *y*) z *y* równym 0 albo 1 Rosenblatt zaproponował prostą regułę: zacznij od zer, czytaj przykłady po kolei i po każdej pomyłce popraw wagi w stronę dobrej odpowiedzi.

$$w_i \leftarrow w_i + \eta \, (y - \text{wyjście}) \, x_i, \qquad b \leftarrow b + \eta \, (y - \text{wyjście}).$$

*η* to **krok uczenia** (*learning rate*), nazywany też współczynnikiem uczenia. Gdy perceptron odpowiedział 0 zamiast 1, różnica *y* − wyjście wynosi +1 i wagi przesuwają się w stronę **x**, więc suma dla tego przykładu rośnie. Gdy odpowiedział 1 zamiast 0, przesuwają się w przeciwną stronę. Gdy odpowiedź jest dobra, nic się nie zmienia. Jedno przejście przez wszystkie przykłady to **epoka**.

### Pseudokod

```
funkcja TRAIN-PERCEPTRON(przykłady, epoki, η):
    w ← (0, …, 0), b ← 0
    powtarzaj co najwyżej epoki razy:
        pomyłki ← 0
        dla każdego (x, y) w przykładach, po kolei:
            wyjście ← 1, jeśli w · x + b > 0, inaczej 0
            jeśli wyjście ≠ y:
                pomyłki ← pomyłki + 1
                w ← w + η · (y − wyjście) · x
                b ← b + η · (y − wyjście)
        jeśli pomyłki = 0: zakończ
    zwróć w, b
```

Poprawka następuje zaraz po pomyłce, więc kolejny przykład widzi już nowe wagi. Uczenie kończy się po epoce bez pomyłek albo po zadanej liczbie epok.

**Twierdzenie o zbieżności** (Novikoff, 1962): jeśli istnieje prosta (hiperpłaszczyzna), która bezbłędnie rozdziela przykłady z *y* = 1 od przykładów z *y* = 0, czyli dane są **liniowo separowalne**, to reguła perceptronu popełni skończenie wiele pomyłek i się zatrzyma. Jeśli takiej prostej nie ma, reguła nigdy nie przestanie poprawiać wag.

## XOR i granice jednego neuronu

Bramka XOR daje 1, gdy dokładnie jedno wejście jest równe 1. Punkty (0, 1) i (1, 0) mają wyjście 1, a (0, 0) i (1, 1) wyjście 0. Leżą na przekątnych kwadratu i żadna prosta ich nie rozdziela. Jeden perceptron nie może więc obliczyć XOR, a reguła uczenia krąży bez końca. Marvin Minsky i Seymour Papert opisali to i inne ograniczenia jednowarstwowych perceptronów w książce *Perceptrons* z 1969 roku. Ich analizę często podaje się jako jedną z przyczyn osłabnięcia badań nad sieciami w latach 70.

To samo ograniczenie dotyczy prawdziwych danych. Przeciążone i zdrowe roboty zachodzą na siebie w przestrzeni temperatury i prędkości, więc żadna prosta nie rozdziela ich bezbłędnie. Perceptron wciąż poprawia wagi, a jego trafność skacze z epoki na epokę między 91,6% a 94,8% (eksperyment 2).

## Warstwa ukryta

Rozwiązaniem jest kilka neuronów połączonych w **sieć**. Neurony **warstwy ukrytej** dostają wejścia i każdy rysuje własną granicę. Neuron **wyjściowy** dostaje ich odpowiedzi i łączy je, jak bramka logiczna łączy zdania w module 5. Z bramek da się zbudować każdą funkcję logiczną, więc sieć z jedną warstwą ukrytą i dość wieloma neuronami może obliczyć każdą funkcję zer i jedynek.

**Przykład: pasmo temperatur.** Robot wymaga uwagi, gdy temperatura silnika *t* jest większa niż 50 °C, ale nie większa niż 60 °C. To zadanie z jednym wejściem, a i tak żaden pojedynczy perceptron go nie rozwiąże. Odpowiedź „tak” leży pomiędzy dwiema odpowiedziami „nie”, a jeden próg dzieli prostą liczbową tylko na dwie części. Wystarczą dwa neurony ukryte i jeden wyjściowy:

```mermaid
flowchart LR
    t(["t"]) -- "waga 1" --> h1["h₁ = skok(t − 50)<br/>czy t > 50?"]
    t -- "waga 1" --> h2["h₂ = skok(t − 60)<br/>czy t > 60?"]
    h1 -- "waga 1" --> o["wyjście = skok(h₁ − h₂ − 0,5)<br/>h₁ i nie h₂"]
    h2 -- "waga −1" --> o
```

Dla *t* = 55 °C: *h*<sub>1</sub> = 1, *h*<sub>2</sub> = 0, a neuron wyjściowy dostaje 1 − 0 − 0,5 = 0,5 > 0, więc odpowiada 1. Dla *t* = 65 °C oba neurony ukryte dają 1, a wyjście 1 − 1 − 0,5 < 0 daje 0. Neuron wyjściowy to bramka „*x*<sub>1</sub> i nie *x*<sub>2</sub>” z poprzedniego rozdziału.

Sieć zapisujemy jako listę warstw. Warstwa to lista neuronów, a neuron to para (wagi, wyraz wolny). Sieć pasma to `[[((1,), -50), ((1,), -60)], [((1, -1), -0.5)]]`. **Przejście w przód** liczy wyjścia warstwa po warstwie: pierwsza warstwa dostaje wejścia sieci, a każda kolejna wyjścia poprzedniej.

## Uczenie sieci spadkiem gradientu

Reguła perceptronu poprawia wagi jednego neuronu na podstawie jego pomyłki. Przy warstwie ukrytej nie wiadomo, który neuron ukryty „zawinił”, a skok nie mówi, czy wynik był blisko progu. Dlatego sieci, które się uczą, zamiast skoku używają gładkiej funkcji, najczęściej **sigmoidy** σ(*z*) = 1 / (1 + *e*<sup>−*z*</sup>). Jej wynik płynnie rośnie od 0 do 1.

Uczenie przebiega tak:

1. **Funkcja straty** mierzy jedną liczbą, jak bardzo wyjścia sieci na danych uczących odbiegają od celów.
2. Dla każdej wagi liczymy, jak strata zmienia się przy jej małej zmianie. Te pochodne tworzą **gradient**.
3. Każdą wagę przesuwamy o mały krok w stronę, w której strata maleje najszybciej (**spadek gradientu**), i powtarzamy.

Gradient dla wszystkich wag naraz liczy algorytm **propagacji wstecznej** (*backpropagation*), spopularyzowany przez Rumelharta, Hintona i Williamsa w 1986 roku. W tej lekcji nie wyprowadzamy go: sieci uczy gotowa funkcja z pakietu kursu, a Ty piszesz przejście w przód, którego ta funkcja używa.

Spadek gradientu przypomina przeszukiwanie lokalne z lekcji 4.1. Idzie zawsze w dół, więc może utknąć w **minimum lokalnym**. Sieć z dwoma neuronami ukrytymi uczy się XOR w 77 na 100 losowych startów, a w pozostałych utyka z wyjściami w rodzaju (0, 0,5, 1, 0,5). Z czterema neuronami ukrytymi udaje się w 100 na 100 (eksperyment 4). Większa sieć ma więcej dróg do dobrego rozwiązania.

Sieć 4–4–5 (cztery pomiary, cztery neurony ukryte, po jednym wyjściu na każdą naprawę) nauczona na dzienniku serwisu ma 45 parametrów: 36 wag i 9 wyrazów wolnych. Na robotach testowych ma trafność 92,7% i rozpoznaje 64,2% zepsutych. kNN z *k* = 15 ma trafność 92,1% i rozpoznaje 58,6%, choć pamięta cały dziennik: 2000 robotów po cztery pomiary (eksperyment 5).

## Ograniczenia

- **Jeden neuron, jedna prosta.** Perceptron rozdziela tylko dane liniowo separowalne. Na danych, które się nakładają, reguła uczenia nigdy się nie zatrzymuje, a wynik zależy od tego, kiedy przerwiemy.
- **Ile neuronów.** Liczba neuronów ukrytych, krok uczenia i liczba epok to parametry, które trzeba wybrać walidacją, jak *k* w lekcji 7.2.
- **Minima lokalne.** Spadek gradientu nie gwarantuje najlepszych wag. Wynik zależy od losowego startu.
- **Wyjaśnienie.** 45 liczb trudno przełożyć na zdanie w rodzaju „bo silnik jest gorący”. Sieć często ma rację, ale nie potrafi uzasadnić decyzji tak jak reguły technika.
- **Zakres lekcji.** Głębokie sieci, propagacja wsteczna krok po kroku i sposoby ich trenowania to osobny, obszerny temat, który wykracza poza ten kurs.

## Prześledź ręcznie

### Przykład rozwiązany: perceptron uczy się na czterech robotach

Cztery roboty ze standaryzowaną temperaturą *x*<sub>1</sub> i prędkością *x*<sub>2</sub>. Wyjście 1 oznacza przeciążenie: gorący i wolny silnik.

<!-- generated:perceptron-trace example=perceptron_worked lang=pl -->
Przykłady w kolejności czytania, (x₁, x₂) → y: (−2, −1) → 0, (1, −2) → 1, (0, −1) → 0, (1, 0) → 1. Krok uczenia 1. Start: w = (0, 0), b = 0.

| Epoka | x | y | w · x + b | Wyjście | Poprawka | w po kroku | b po kroku |
|---|---|---|---|---|---|---|---|
| 1 | (−2, −1) | 0 | 0 | 0 | — | (0, 0) | 0 |
| 1 | (1, −2) | 1 | 0 | 0 | w + x, b + 1 | (1, −2) | 1 |
| 1 | (0, −1) | 0 | 3 | 1 | w − x, b − 1 | (1, −1) | 0 |
| 1 | (1, 0) | 1 | 1 | 1 | — | (1, −1) | 0 |
| 2 | (−2, −1) | 0 | −1 | 0 | — | (1, −1) | 0 |
| 2 | (1, −2) | 1 | 3 | 1 | — | (1, −1) | 0 |
| 2 | (0, −1) | 0 | 1 | 1 | w − x, b − 1 | (1, 0) | −1 |
| 2 | (1, 0) | 1 | 0 | 0 | w + x, b + 1 | (2, 0) | 0 |
| 3 | (−2, −1) | 0 | −4 | 0 | — | (2, 0) | 0 |
| 3 | (1, −2) | 1 | 2 | 1 | — | (2, 0) | 0 |
| 3 | (0, −1) | 0 | 0 | 0 | — | (2, 0) | 0 |
| 3 | (1, 0) | 1 | 2 | 1 | — | (2, 0) | 0 |

Epoka 3 mija bez pomyłki, więc uczenie się kończy: w = (2, 0), b = 0, po 4 poprawkach.
<!-- /generated -->

W pierwszej epoce perceptron myli się dwa razy, a poprawki przesuwają granicę tam i z powrotem. W drugiej epoce zdarza się suma równa dokładnie 0 dla robota (1, 0): wyjście to 0, a powinno być 1, więc znów jest poprawka. Trzecia epoka mija bez pomyłki. Ostatnie wagi w = (2, 0), b = 0 oznaczają granicę *x*<sub>1</sub> = 0: przeciążony jest każdy robot cieplejszy niż średnio. Na tych czterech robotach to wystarcza.

### Twoja kolej

1. Dobierz wagi trzech bramek dla wejść 0 i 1, jako krotki (*w*<sub>1</sub>, *w*<sub>2</sub>, *b*): `AND_WEIGHTS` (1 tylko dla (1, 1)), `OR_WEIGHTS` (0 tylko dla (0, 0)) i `NAND_WEIGHTS` (0 tylko dla (1, 1)).
2. Zbuduj `XOR_NETWORK`: sieć z jedną warstwą ukrytą, która z funkcją skoku oblicza XOR.
3. Prześledź regułę perceptronu, z krokiem uczenia 1, na czterech innych robotach:

<!-- generated:perceptron-trace example=perceptron_exercise lang=pl show=inputs -->
Przykłady w kolejności czytania, (x₁, x₂) → y: (1, 1) → 0, (1, −1) → 1, (1, −2) → 1, (0, −1) → 0. Krok uczenia 1. Start: w = (0, 0), b = 0.
<!-- /generated -->

Wpisz w `task.py` wagi i wyraz wolny po pierwszej epoce (`AFTER_EPOCH_1`) i na końcu uczenia (`FINAL`), jako krotki (*w*<sub>1</sub>, *w*<sub>2</sub>, *b*), oraz liczbę epok (`EPOCHS`), wliczając ostatnią, tę bez pomyłek.

## Własności

| | Perceptron | Sieć z warstwą ukrytą |
|---|---|---|
| Model | *d* wag i wyraz wolny | wagi i wyrazy wolne wszystkich neuronów |
| Granica | jedna prosta (hiperpłaszczyzna) | dowolny kształt, zależnie od liczby neuronów |
| Uczenie | reguła perceptronu, poprawka po każdej pomyłce | spadek gradientu, gradient z propagacji wstecznej |
| Zatrzymanie | po epoce bez pomyłek; na danych nieseparowalnych nigdy | po zadanej liczbie epok albo gdy strata przestaje spadać |
| Odpowiedź | jedna suma ważona | przejście w przód, warstwa po warstwie |
| Pułapki | dane liniowo nieseparowalne | minima lokalne, dobór liczby neuronów i kroku |

## Częste błędy

1. **Wyjście 1 przy zerze.** `perceptron_output` porównuje sumę przez `>= 0`. Suma równa dokładnie 0 ma dawać 0.
2. **Wyraz wolny, który się nie uczy.** `train_perceptron` poprawia wagi, ale nie *b*. Granica przechodzi wtedy zawsze przez początek układu i perceptron nie nauczy się nawet AND.
3. **Poprawki raz na epokę.** `train_perceptron` sumuje poprawki całej epoki i stosuje je na końcu. To inny algorytm: reguła perceptronu poprawia wagi zaraz po pomyłce.
4. **Każda warstwa czyta wejścia.** `forward` podaje każdej warstwie wejścia sieci zamiast wyjść poprzedniej warstwy.
5. **Brak aktywacji na wyjściu.** `forward` stosuje funkcję aktywacji w warstwach ukrytych, ale nie w ostatniej.
6. **Niesprawdzone rozmiary.** `forward` nie sprawdza, czy neuron ma tyle wag, ile jego warstwa wejść, albo sprawdza tylko jeden kierunek (za dużo wag, ale nie za mało). `zip` po cichu ucina nadmiar i sieć liczy coś innego, niż miała.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Bramki i sieć XOR testy sprawdzają na czterech wejściach, więc przechodzą każde poprawne wagi. Ślad perceptronu zapisz jako krotki liczb, np. `(0.5, -1.0, 2.0)`, a liczbę epok jako liczbę całkowitą. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według rozdziałów o neuronie, regule perceptronu i warstwie ukrytej:

- `perceptron_output(weights, bias, x)`: 1, jeśli *w*<sub>1</sub>*x*<sub>1</sub> + … + *b* > 0, inaczej 0;
- `train_perceptron(examples, epochs, rate=1.0)`: para (wagi, wyraz wolny) według pseudokodu. Przykład to para (**x**, *y*) z *y* równym 0 albo 1;
- `forward(network, x, activation)`: lista wyjść ostatniej warstwy. Funkcja aktywacji przychodzi jako argument, np. `step` albo `sigmoid` z `introai.learning.network`. Neuron z inną liczbą wag niż liczba wejść jego warstwy daje `ValueError`.

Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `perceptron_output` na przykładach, w tym sumę równą dokładnie 0 i trzy wejścia;
- `train_perceptron` na przykładzie rozwiązanym, na bramkach AND, OR i NAND, z krokiem uczenia 0,5 i 0,25 oraz po jednej epoce, w porównaniu z wersją wzorcową;
- że `train_perceptron` na XOR kończy po zadanej liczbie epok (1, 2 i 10);
- `forward` na sieci pasma, na sieci z trzema warstwami, z funkcją skoku, sigmoidą i bez spłaszczania, a także na sieci 4–4–5 nauczonej przez pakiet na 300 robotach z dziennika;
- że `forward` zgłasza błąd przy złych rozmiarach, gdy wag jest za dużo i gdy jest ich za mało;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/03_perceptron
```

Zacznij od `perceptron_output`, potem napisz `train_perceptron`, a na końcu `forward`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego jeden perceptron nie oblicza XOR, a sieć z warstwą ukrytą tak.
- Potrafisz wyjaśnić, dlaczego reguła perceptronu nie zatrzymuje się na danych o przeciążeniach.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Które wagi wybrałeś w części A.** Każda bramka i sieć XOR, która daje dobre wyjścia, jest poprawna, niezależnie od liczby neuronów i warstw.
- **Sposobu liczenia.** Pętla, `zip` z `sum` albo funkcja pomocnicza dają ten sam wynik. `forward` można też napisać rekurencyjnie.
- **Zatrzymania po epoce bez pomyłek.** Epoka bez pomyłek niczego nie zmienia, więc wynik jest ten sam z zatrzymaniem i bez niego. Zatrzymanie oszczędza tylko czas.
- **Uczenia sieci.** Spadek gradientu i propagację wsteczną daje pakiet kursu. Testy nie sprawdzają, czy rozumiesz, jak działają.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czym jest granica liniowa.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Perceptron na bramkach AND, OR, NAND i XOR: liczba epok albo „nigdy”, wraz z rysunkiem granic.
2. Perceptron rozpoznaje przeciążenie z temperatury i prędkości: trafność po kolejnych epokach i granica po 1, 5 i 20 epokach.
3. Twoja sieć XOR i sieć pasma, przeliczone Twoją funkcją `forward`.
4. Sieć 2–*h*–1 uczy się XOR spadkiem gradientu: ile razy na 100 się udaje przy *h* = 2, 3 i 4.
5. Sieć 4–4–5 na dzienniku serwisu a kNN.
6. Twoja kolej: inna liczba neuronów, inny krok albo inna liczba epok.

## Pytania kontrolne

1. Pokaż, że żaden perceptron nie oblicza XOR. Wskazówka: zapisz warunki na *w*<sub>1</sub>, *w*<sub>2</sub> i *b* dla czterech wejść i dodaj stronami dwa z nich.
2. Jak warstwa ukryta pozwala obliczyć XOR? Co robi każdy neuron ukryty, a co neuron wyjściowy?
3. Perceptron uczony na przeciążeniach ma po 1 epoce trafność 94,2%, po 3 epokach 91,6%, a po 20 epokach 93,3%, i nigdy się nie zatrzymuje. Dlaczego? Którą wersję wag byś wybrał i jak?
4. Sieć z dwoma neuronami ukrytymi uczy się XOR w 77 na 100 losowych startów, a z czterema w 100 na 100. Co dzieje się w nieudanych startach? Co z modułu 4 przypomina to zjawisko i co tam pomagało?
5. Sieć 4–4–5 z 45 parametrami rozpoznaje 64,2% zepsutych robotów, a kNN z *k* = 15 tylko 58,6%. Czy wdrożyłbyś sieć zamiast kNN albo reguł technika? Co musiałbyś jeszcze sprawdzić i co tracisz?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: bramki i XOR</summary>

Dla AND szukasz wag, przy których suma dla (1, 1) jest dodatnia, a dla (0, 1) i (1, 0) nie. Spróbuj *w*<sub>1</sub> = *w*<sub>2</sub> = 1 i dobierz *b*. XOR jest prawdziwy, gdy przynajmniej jedno wejście to 1, ale nie oba naraz. Każdą z tych dwóch części potrafi obliczyć jeden perceptron, a trzeci może je połączyć.

</details>

<details>
<summary>Podpowiedź 2: train_perceptron</summary>

Zacznij od `weights = [0.0] * len(examples[0][0])` i `bias = 0.0`. W każdej epoce licz pomyłki. Po pomyłce `error = y - output` i nowe wagi to `[w + rate * error * v for w, v in zip(weights, x)]`; to tworzy nową listę, więc nic nie zmienia się w miejscu. Po epoce bez pomyłek przerwij pętlę.

</details>

<details>
<summary>Podpowiedź 3: forward</summary>

Trzymaj listę `values`, na początku równą `list(x)`. Dla każdej warstwy policz `outputs`: dla każdego neuronu `(weights, bias)` sprawdź `len(weights) == len(values)`, policz sumę i dopisz `activation(suma)`. Na końcu warstwy podstaw `values = outputs`.

</details>

## Co zapamiętać

- Perceptron liczy sumę ważoną wejść z wyrazem wolnym i odpowiada 1, gdy jest dodatnia. Rysuje jedną liniową granicę.
- Reguła perceptronu poprawia wagi po każdej pomyłce. Na danych liniowo separowalnych się zatrzymuje, na pozostałych nigdy.
- XOR nie jest liniowo separowalny. Sieć z warstwą ukrytą łączy kilka granic i oblicza każdą funkcję logiczną.
- Sieci uczy spadek gradientu z gradientem z propagacji wstecznej. Może utknąć w minimum lokalnym.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/03_perceptron/](../../../solutions/07_machine_learning/03_perceptron/).
- To ostatnia lekcja core modułu 7. Dalej możesz wybrać lekcje opcjonalne, w dowolnej kolejności:
  - [7.4 Grupowanie k-means](../04_k_means/README.pl.md) uczy się bez etykiet i wybiera miejsca stanowisk pakowania w hali;
  - [7.5 Drzewa decyzyjne](../05_decision_trees/README.pl.md) wraca do dziennika serwisu i uczy się reguł, które technik może przeczytać.
  - [7.6 Regresja liniowa](../06_linear_regression/README.pl.md) przewiduje energię trasy i pokazuje spadek gradientu, którym uczy się sieć z tej lekcji;
  - [7.7 Neuroewolucja](../07_neuroevolution/README.pl.md) wraca do sieci z tej lekcji i dobiera jej wagi algorytmem genetycznym z modułu 4.

## Bibliografia

- F. Rosenblatt, „The perceptron: a probabilistic model for information storage and organization in the brain”, *Psychological Review* 65(6), 1958, s. 386–408.
- A. B. J. Novikoff, „On convergence proofs on perceptrons”, *Proceedings of the Symposium on the Mathematical Theory of Automata* 12, 1962, s. 615–622.
- M. Minsky, S. Papert, *Perceptrons*, MIT Press, 1969.
- D. E. Rumelhart, G. E. Hinton, R. J. Williams, „Learning representations by back-propagating errors”, *Nature* 323, 1986, s. 533–536.
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 19.6 (klasyfikacja liniowa, w tym klasyfikatory z progiem) i 21.1 (proste sieci jednokierunkowe).
