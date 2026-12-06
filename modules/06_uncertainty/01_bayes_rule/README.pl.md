[English](README.md) | **Polski**

# Lekcja 6.1 — Prawdopodobieństwo warunkowe i twierdzenie Bayesa

**Core** · Wymagania: 0.1 Instalacja i praca z samouczkiem (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- odczytasz z tabeli rozkładu łącznego prawdopodobieństwa brzegowe i warunkowe;
- sprawdzisz na liczbach, czy dwie zmienne są niezależne, i odróżnisz niezależność od niezależności warunkowej;
- zastosujesz twierdzenie Bayesa i nazwiesz jego części: prior, wiarygodność, posterior i normalizację;
- wyjaśnisz na częstościach naturalnych, dlaczego przy rzadkiej usterce większość alarmów jest fałszywa;
- zaimplementujesz aktualizację przekonania po kolejnych odczytach czujnika i powiesz, kiedy wolno jej używać.

## Problem

W magazynie pracują roboty, a każdy z nich ma czujniki. Czujniki się mylą. Czujnik usterki napędu podnosi alarm u prawie każdego robota z usterką, ale czasem także u sprawnego. Czujnik wilgoci zwykle dobrze rozpoznaje wodę na podłodze, ale bywa, że pokaże „mokro” na suchym polu albo przeoczy kałużę.

W takim świecie agent nigdy nie wie wszystkiego na pewno. Usterka jest ukryta we wnętrzu robota, a czujnik daje tylko wskazówkę. Mimo to agent musi działać: zdjąć robota z trasy albo zostawić go w pracy. Potrzebuje więc miary tego, jak mocno w coś wierzy, i reguły, która mówi, jak tę miarę zmienić po nowym odczycie. Miarą jest prawdopodobieństwo, a regułą twierdzenie Bayesa.

Jeśli robiłeś lekcję 5.1: robot w hali z kałużami umiał powiedzieć „na pewno sucho”, „na pewno woda” albo „nie wiem”. Prawdopodobieństwo pozwala powiedzieć więcej, np. „woda z prawdopodobieństwem 20%”. Do tej hali wróci lekcja 6.2.

## Intuicja

Usterkę napędu ma 1 robot na 100. Czujnik podnosi alarm u 95% robotów z usterką i u 5% sprawnych. Rano czujnik jednego z robotów podnosi alarm. Jak bardzo prawdopodobne jest, że ten robot ma usterkę?

Wiele osób odpowiada „95%”, ale to błąd. Wyobraź sobie 10 000 robotów. Usterkę ma 100 z nich i 95 podnosi alarm. Sprawnych jest 9900, a 5% z nich to 495 fałszywych alarmów. Wszystkich alarmów jest 590, a prawdziwych tylko 95, czyli około 16%. Czujnik jest dobry, ale usterka jest rzadka, więc fałszywe alarmy licznych sprawnych robotów przeważają nad prawdziwymi.

Ten rachunek to właśnie twierdzenie Bayesa. W lekcji zapiszemy go ogólnie, sprawdzimy, co się dzieje po kolejnych alarmach, i napiszemy kod, który aktualizuje przekonanie robota.

## Prawdopodobieństwo w skrócie

Ze statystyki znasz prawdopodobieństwo jako częstość zdarzeń. W tym module patrzymy na nie oczami agenta: prawdopodobieństwo mówi, jak mocno agent wierzy w zdanie, którego prawdziwości nie zna. Rachunek jest ten sam.

### Zmienne i rozkłady

**Zmienna losowa** opisuje fragment świata, którego agent nie zna na pewno, np. *Usterka* (prawda albo fałsz) albo *Odczyt* (alarm albo cisza). W tej lekcji zmienne mają dwie wartości. Zdarzenie *Usterka* = prawda zapisujemy krótko jako *u*, a *Usterka* = fałsz jako ¬*u*.

Prawdopodobieństwo zdarzenia to liczba od 0 do 1. Prawdopodobieństwa wszystkich wartości zmiennej sumują się do 1, więc P(¬*u*) = 1 − P(*u*). **Rozkład** zmiennej podaje prawdopodobieństwo każdej jej wartości. W kodzie zapisujemy go jako słownik, np. `{"fault": 0.01, "healthy": 0.99}`.

### Rozkład łączny, brzegowy i warunkowy

**Rozkład łączny** dwóch zmiennych podaje prawdopodobieństwo każdej kombinacji ich wartości. Dla dwóch zmiennych binarnych to tabela 2 × 2, której komórki sumują się do 1. W przykładzie rozwiązanym niżej są to zmienne *H* (silnik jest gorący) i *S* (robot jest wolny).

**Prawdopodobieństwo brzegowe** jednej zmiennej dostajemy, sumując rozkład łączny po wartościach drugiej. W tabeli to suma wiersza albo kolumny:

$$P(h) = P(h, s) + P(h, \lnot s).$$

**Prawdopodobieństwo warunkowe** P(*h* | *s*) mówi, jak mocno wierzymy w *h*, gdy wiemy już, że zaszło *s*. W tabeli zostaje wtedy tylko kolumna *s*, a jej komórki dzielimy przez sumę tej kolumny, żeby znów sumowały się do 1:

$$P(h \mid s) = \frac{P(h, s)}{P(s)}, \qquad \text{gdy } P(s) > 0.$$

Mnożąc obie strony przez P(*s*), dostajemy **regułę iloczynu**. Można ją zapisać na dwa sposoby, zależnie od tego, którą zmienną warunkujemy:

$$P(h, s) = P(h \mid s)\, P(s) = P(s \mid h)\, P(h).$$

### Niezależność

Zmienne *H* i *S* są **niezależne**, gdy wiedza o jednej nie zmienia przekonania o drugiej: P(*h* | *s*) = P(*h*). Równoważnie P(*h*, *s*) = P(*h*) P(*s*) dla każdej pary wartości. Przykład rozwiązany sprawdza to na liczbach: gorący silnik i wolna jazda nie są niezależne, bo wolny robot częściej ma gorący silnik.

**Niezależność warunkowa** to słabszy warunek, ale w praktyce ważniejszy. Dwa odczyty tego samego czujnika nie są niezależne: po jednym alarmie drugi jest bardziej prawdopodobny, bo pierwszy zwiększył szansę, że robot ma usterkę. Gdy jednak wiemy, czy robot ma usterkę, drugi odczyt nie zależy już od pierwszego, jeśli błędy czujnika są przypadkowe. Mówimy, że odczyty są niezależne **pod warunkiem** stanu robota:

$$P(o_1, o_2 \mid u) = P(o_1 \mid u)\, P(o_2 \mid u).$$

Na tym założeniu opiera się aktualizacja po kilku odczytach w dalszej części lekcji.

## Twierdzenie Bayesa

Dwie postaci reguły iloczynu mają tę samą lewą stronę. Gdy je przyrównamy i podzielimy przez P(*e*), dostaniemy **twierdzenie Bayesa**:

$$P(h \mid e) = \frac{P(e \mid h)\, P(h)}{P(e)}.$$

Tu *h* to hipoteza (np. „robot ma usterkę”), a *e* to obserwacja (np. „czujnik podniósł alarm”). Części wzoru mają swoje nazwy:

- P(*h*) to **prior**, czyli prawdopodobieństwo a priori: przekonanie przed obserwacją, np. częstość usterki w całej flocie;
- P(*e* | *h*) to **wiarygodność** (*likelihood*): jak często hipoteza *h* daje obserwację *e*. Opisuje czujnik. Zwykle znamy ją z testów producenta albo z historii napraw;
- P(*h* | *e*) to **posterior**, czyli prawdopodobieństwo a posteriori: przekonanie po obserwacji;
- P(*e*) to prawdopodobieństwo obserwacji, policzone po wszystkich hipotezach.

Twierdzenie odwraca kierunek wiedzy. Czujnik znamy w kierunku „usterka → alarm”, a pytamy w kierunku „alarm → usterka”.

### Normalizacja

P(*e*) rzadko znamy wprost, ale nie musimy. Wystarczy policzyć licznik P(*e* | *h*) P(*h*) dla każdej hipotezy, a potem podzielić wszystkie liczniki przez ich sumę:

$$P(h \mid e) = \alpha\, P(e \mid h)\, P(h), \qquad \alpha = \frac{1}{\sum_{h'} P(e \mid h')\, P(h')}.$$

Stała α to **stała normalizująca**. Suma w mianowniku to dokładnie P(*e*), więc wynik jest ten sam co ze wzoru Bayesa. Ten sposób działa dla dowolnej liczby hipotez, np. dla trzech możliwych przyczyn wolnej jazdy. Jeśli obserwacja jest niemożliwa przy każdej hipotezie, wszystkie liczniki są zerami i nie ma czego normalizować. Wtedy błędny jest model albo obserwacja i program powinien to zgłosić, a nie liczyć dalej.

## Częstość bazowa

Prior to często **częstość bazowa** (*base rate*): jak często dana hipoteza zdarza się w ogóle. Ludzie oceniający alarm skupiają się na czujniku („wykrywa 95% usterek”) i pomijają częstość bazową. To **pomijanie częstości bazowej** (*base rate neglect*), jeden z najlepiej zbadanych błędów w rozumowaniu o prawdopodobieństwie.

Błąd łatwiej zauważyć, gdy zamienimy prawdopodobieństwa na **częstości naturalne**, czyli liczby robotów:

```mermaid
flowchart TD
    A["10 000 robotów"] --> B["100 z usterką"]
    A --> C["9900 sprawnych"]
    B --> D["95 alarmów"]
    B --> E["5 bez alarmu"]
    C --> F["495 alarmów"]
    C --> G["9405 bez alarmu"]
```

Z 590 alarmów tylko 95 jest prawdziwych: 95 / 590 ≈ 0,161. Gdyby usterkę miało 5% robotów, prawdziwych alarmów byłoby 475 na 950 wszystkich, czyli połowa. Ten sam czujnik i ten sam alarm dają więc zupełnie inną odpowiedź przy innej częstości bazowej.

## Kilka odczytów

Robot, u którego czujnik podniósł alarm, często dostaje drugi odczyt. Posterior po pierwszym odczycie staje się wtedy priorem dla drugiego:

$$P(h \mid e_1, e_2) = \alpha\, P(e_2 \mid h)\, P(h \mid e_1).$$

Wolno tak liczyć, jeśli odczyty są niezależne pod warunkiem hipotezy. Wtedy wynik po wszystkich odczytach to α P(*h*) ∏<sub>*i*</sub> P(*e*<sub>*i*</sub> | *h*), więc kolejność odczytów nie ma znaczenia. W przykładzie z alarmem pierwszy alarm podnosi przekonanie z 0,01 do 0,161, a drugi do 0,785.

Założenie bywa fałszywe. Jeśli soczewka czujnika jest brudna, czujnik podnosi alarm przy każdym odczycie, czy robot ma usterkę, czy nie. Drugi alarm nie wnosi wtedy nowej informacji, a aktualizacja liczona jak dla niezależnych odczytów jest zbyt pewna siebie. Eksperyment 3 pokazuje, o ile.

### Pseudokod

```text
function NORMALIZE(dist) returns a distribution
    total ← the sum of the values of dist
    if total = 0 then error "nothing to normalize"
    return a new table with dist[h] / total for every h

function POSTERIOR(prior, likelihood, e) returns a distribution
    return NORMALIZE({h: prior[h] × likelihood[h][e] for every h in prior})

function UPDATE-ALL(prior, likelihood, observations) returns a distribution
    belief ← prior
    for each e in observations do                  ▷ readings independent given h
        belief ← POSTERIOR(belief, likelihood, e)  ▷ the posterior is the next prior
    return belief
```

### Ograniczenia

- **Skąd liczby.** Prior i wiarygodność trzeba skądś wziąć: z historii napraw, z testów czujnika, z danych producenta. Wzór Bayesa nie ostrzeże, że liczby są złe. Policzy z nich poprawny wynik dla złego modelu.
- **Niezależność odczytów.** Aktualizacja krok po kroku zakłada, że błędy czujnika są przypadkowe. Jeśli się powtarzają, wynik jest zbyt pewny.
- **Liczba zmiennych.** W tej lekcji hipotez jest kilka i wypisujemy je wprost. Rozkład łączny *n* zmiennych binarnych ma 2<sup>*n*</sup> komórek, więc przy wielu zmiennych trzeba go zapisać zwięźlej. Tym zajmie się lekcja 6.2.

## Prześledź ręcznie

### Przykład rozwiązany: tabela łączna

<!-- generated:joint-table example=joint_worked lang=pl -->
H: silnik jest gorący. S: robot jest wolny.

| | S | ¬S | Razem |
|---|---|---|---|
| H | 0,1 | 0,05 | 0,15 |
| ¬H | 0,15 | 0,7 | 0,85 |
| Razem | 0,25 | 0,75 | 1 |

- P(H) = P(H, S) + P(H, ¬S) = 0,1 + 0,05 = 0,15
- P(S) = P(H, S) + P(¬H, S) = 0,1 + 0,15 = 0,25
- P(H | S) = P(H, S) / P(S) = 0,1 / 0,25 = 0,4
- P(H | ¬S) = P(H, ¬S) / P(¬S) = 0,05 / 0,75 ≈ 0,067

P(H) · P(S) = 0,15 · 0,25 = 0,0375, a P(H, S) = 0,1. Iloczyn różni się od P(H, S), więc H i S nie są niezależne.
<!-- /generated -->

Wiedza, że robot jest wolny, podnosi prawdopodobieństwo gorącego silnika z 0,15 do 0,4. Wiedza, że jedzie normalnie, obniża je do około 0,067.

### Przykład rozwiązany: alarm czujnika usterki

<!-- generated:bayes-update example=alarm_worked lang=pl -->
Hipotezy i model czujnika:

| Hipoteza | P(hipoteza) | P(alarm \| hipoteza) | P(cisza \| hipoteza) |
|---|---|---|---|
| usterka | 0,01 | 0,95 | 0,05 |
| sprawny | 0,99 | 0,05 | 0,95 |

Odczyty po kolei: alarm, alarm.

**Odczyt 1: alarm.**

| Hipoteza | Przed odczytem | P(alarm \| hipoteza) | Iloczyn | Po odczycie |
|---|---|---|---|---|
| usterka | 0,01 | 0,95 | 0,0095 | ≈ 0,161 |
| sprawny | 0,99 | 0,05 | 0,0495 | ≈ 0,839 |
| Suma | | | 0,059 | 1 |

Na 10 000 robotów 100 ma usterkę i 95 z nich podnosi alarm. Sprawnych jest 9900 i 495 z nich podnosi alarm. Alarm podnosi więc 95 + 495 = 590 robotów, a usterkę ma 95 z nich: 95 / 590 ≈ 0,161.

**Odczyt 2: alarm.**

| Hipoteza | Przed odczytem | P(alarm \| hipoteza) | Iloczyn | Po odczycie |
|---|---|---|---|---|
| usterka | ≈ 0,161 | 0,95 | ≈ 0,153 | ≈ 0,7848 |
| sprawny | ≈ 0,839 | 0,05 | ≈ 0,0419 | ≈ 0,2152 |
| Suma | | | ≈ 0,1949 | 1 |

Po wszystkich odczytach P(usterka) ≈ 0,785.
<!-- /generated -->

Suma iloczynów w pierwszej tabeli, 0,059, to P(alarm): tak często czujnik podnosi alarm w całej flocie. Kolumna „Po odczycie” pierwszej tabeli wchodzi do drugiej jako „Przed odczytem”. Gdyby usterkę miało 5% robotów, ten sam pierwszy alarm dałby 0,5.

### Twoja kolej

**Ćwiczenie 1.** Po awarii instalacji na niektórych polach hali stoi woda. Robot ma czujnik wilgoci, który pokazuje „mokro” albo „sucho”. Dla losowego pola hali rozkład łączny wody *W* i odczytu „mokro” *R* jest taki:

<!-- generated:joint-table example=joint_exercise lang=pl show=inputs -->
W: na polu stoi woda. R: czujnik wilgoci pokazuje „mokro”.

| | R | ¬R |
|---|---|---|
| W | 0,18 | 0,02 |
| ¬W | 0,08 | 0,72 |
<!-- /generated -->

Wpisz w `task.py`:

- `P_WATER`: P(*W*);
- `P_READING`: P(*R*);
- `P_WATER_GIVEN_READING`: P(*W* | *R*);
- `P_WATER_GIVEN_NO_READING`: P(*W* | ¬*R*).

**Ćwiczenie 2.** Usterkę lidaru ma 10% robotów. Czujnik lidaru podnosi alarm u 80% robotów z usterką i u 20% sprawnych:

<!-- generated:bayes-update example=alarm_exercise lang=pl show=inputs -->
Hipotezy i model czujnika:

| Hipoteza | P(hipoteza) | P(alarm \| hipoteza) | P(cisza \| hipoteza) |
|---|---|---|---|
| usterka | 0,1 | 0,8 | 0,2 |
| sprawny | 0,9 | 0,2 | 0,8 |

Odczyty po kolei: alarm, alarm.
<!-- /generated -->

Odczyty są niezależne pod warunkiem stanu robota. Wpisz w `task.py` prawdopodobieństwo usterki lidaru:

- `AFTER_ONE_ALARM`: po jednym alarmie;
- `AFTER_TWO_ALARMS`: po dwóch alarmach;
- `AFTER_ALARM_AND_SILENCE`: po alarmie, po którym przyszła cisza.

## Własności

| | Aktualizacja Bayesa |
|---|---|
| Wynik | rozkład: wartości od 0 do 1, suma równa 1 |
| Koszt jednego odczytu | O(*k*) działań dla *k* hipotez |
| Kolejność odczytów | bez znaczenia, jeśli odczyty są niezależne pod warunkiem hipotezy |
| Hipoteza z priorem 0 | zostaje przy 0, jakie by nie były odczyty |
| Odczyt równie prawdopodobny przy każdej hipotezie | nie zmienia przekonania |
| Odczyt niemożliwy przy każdej hipotezie | błąd: nie ma czego normalizować |

## Częste błędy

1. **Zapomniany prior.** `posterior` normalizuje same wiarygodności. Po alarmie wychodzi 0,95 zamiast 0,161, czyli dokładnie błąd pomijania częstości bazowej.
2. **Brak normalizacji.** `posterior` zwraca iloczyny priora i wiarygodności. Nie sumują się do 1, a po kilku odczytach maleją prawie do zera.
3. **Dzielenie przez największą wartość.** `normalize` dzieli przez maksimum zamiast przez sumę. Proporcje się zgadzają, ale wartości nie sumują się do 1.
4. **Normalizacja w miejscu.** `normalize` zmienia słownik, który dostała. Kod, który jeszcze potrzebuje starych wartości, np. priora do porównania, dostaje już inne liczby.
5. **Zera zamiast błędu.** Gdy wszystkie wartości są zerami, `normalize` zwraca same zera. Taki „rozkład” nie sumuje się do 1, a program liczy dalej, jakby nic się nie stało.
6. **Każdy odczyt od priora.** `update_all` liczy posterior każdego odczytu z priora, a nie z wyniku poprzedniego odczytu. Liczy się wtedy tylko ostatni odczyt.
7. **Zmieniony prior.** `update_all` mnoży i dzieli wartości słownika `prior`, który dostała, zamiast jego kopii. Wynik jest dobry, ale kod, który wywołał funkcję, traci swój prior.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z obu ćwiczeń sekcji „Twoja kolej”. Prawdopodobieństwa zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną, np. `0.125`. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `normalize(dist)`: nowy słownik z tymi samymi kluczami, w którym każda wartość jest podzielona przez sumę wartości. Gdy wszystkie wartości są zerami, funkcja zgłasza błąd (`ValueError` albo `ZeroDivisionError` ze zwykłego dzielenia). Nie zmienia słownika `dist`;
- `posterior(prior, likelihood, observation)`: twierdzenie Bayesa z normalizacją;
- `update_all(prior, likelihood, observations)`: przekonanie po wszystkich odczytach, liczone odczyt po odczycie. Bez odczytów zwraca prawdopodobieństwa priora. Nie zmienia słownika `prior`.

Rozkład to słownik {hipoteza: prawdopodobieństwo}, np. `{"fault": 0.01, "healthy": 0.99}`. Hipotezami mogą być dowolne wartości, które da się użyć jako klucze słownika. Wiarygodność to słownik słowników: `likelihood[h][e]` to P(*e* | *h*), np. `likelihood["fault"]["alarm"]`.

Testy sprawdzają:

- `normalize` na przykładach z jedną, dwiema i trzema wartościami, z zerem i z kluczami, które nie są napisami, a także to, że przy samych zerach zgłasza błąd i nie zmienia argumentu;
- `posterior` na przykładach z dwiema i trzema hipotezami, w tym z odczytem równie prawdopodobnym przy każdej hipotezie i z hipotezą o priorze 0, oraz to, że odczyt niemożliwy przy każdej hipotezie kończy się błędem;
- `update_all` po kilku odczytach, bez odczytów i w każdej kolejności tych samych odczytów, zgodność z Twoją funkcją `posterior` stosowaną odczyt po odczycie, a także to, że nie zmienia priora.

`task.py` nie importuje `introai.probability.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/06_uncertainty/01_bayes_rule
```

Zacznij od `normalize`, potem napisz `posterior`, a na końcu `update_all`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić na częstościach naturalnych, dlaczego po jednym alarmie usterkę ma tylko około 16% robotów.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu liczenia w `update_all`.** Możesz aktualizować odczyt po odczycie, pomnożyć najpierw wszystkie wiarygodności albo dodawać logarytmy. Liczy się wynik.
- **Rodzaju błędu przy samych zerach**, o ile to `ValueError` albo `ZeroDivisionError`.
- **Założenia o niezależności odczytów.** Kod przyjmuje je zawsze. Czy w danej sytuacji wolno, musisz ocenić sam (eksperyment 3).
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, skąd się bierze 16%.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.probability.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak prawdopodobieństwo usterki po alarmie zależy od częstości bazowej, dla trzech czujników?
2. Ile alarmów pod rząd trzeba, żeby prawdopodobieństwo usterki przekroczyło 0,99?
3. Co się dzieje, gdy błędy czujnika się powtarzają (brudna soczewka)?
4. Twoja kolej: własny czujnik i własne odczyty.

## Pytania kontrolne

1. Czujnik wykrywa 99% usterek i daje 1% fałszywych alarmów. Czy po jednym alarmie można być pewnym usterki? Od czego to zależy?
2. Serwisant mówi: „czujnik wykrywa 95% usterek, więc alarm oznacza usterkę na 95%”. Jaki błąd popełnia? Jak przekonasz go na liczbach robotów?
3. Dwa odczyty są niezależne pod warunkiem stanu robota, ale bez tego warunku zależne. Wyjaśnij na przykładzie alarmów, skąd ta zależność.
4. Hipoteza ma prior 0. Co się z nią dzieje po dowolnej liczbie odczytów? Co to oznacza przy wybieraniu priora?
5. Dlaczego normalizacja daje ten sam wynik co dzielenie przez P(*e*) we wzorze Bayesa? Kiedy normalizacja jest wygodniejsza?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: normalize</summary>

Policz `total = sum(dist.values())`. Jeśli `total == 0`, zgłoś `ValueError`. W przeciwnym razie zwróć nowy słownik `{key: value / total for key, value in dist.items()}`.

</details>

<details>
<summary>Podpowiedź 2: posterior</summary>

Przejdź po kluczach priora. Dla każdej hipotezy `h` policz iloczyn `prior[h] * likelihood[h][observation]` i zbierz iloczyny w słowniku. Potem wywołaj na nim `normalize`.

</details>

<details>
<summary>Podpowiedź 3: update_all</summary>

Zacznij od kopii priora, `belief = dict(prior)`. Dla każdego odczytu nadpisz `belief` wynikiem `posterior(belief, likelihood, observation)`. Zwróć `belief`.

</details>

## Co zapamiętać

- Prawdopodobieństwo warunkowe to komórka tabeli łącznej podzielona przez sumę jej kolumny albo wiersza.
- Twierdzenie Bayesa: posterior jest proporcjonalny do wiarygodności razy prior. Stałą dobiera normalizacja.
- Przy rzadkiej hipotezie nawet dobry czujnik daje głównie fałszywe alarmy. Częstości naturalne pomagają to zobaczyć.
- Odczyty niezależne pod warunkiem hipotezy można uwzględniać po kolei i w dowolnej kolejności. Posterior jednego odczytu jest priorem następnego.
- Błędy, które się powtarzają, łamią to założenie, a agent staje się zbyt pewny siebie.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/06_uncertainty/01_bayes_rule/](../../../solutions/06_uncertainty/01_bayes_rule/).
- Lekcja 6.2 bierze wiele zmiennych naraz: usterki, objawy i ich zależności. Rozkład łączny rośnie wtedy wykładniczo, a sieć bayesowska zapisuje go zwięźle.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 12 (niepewność, rozkład łączny, niezależność, twierdzenie Bayesa).
- D. Kahneman, A. Tversky, „On the psychology of prediction”, *Psychological Review* 80(4), 1973, s. 237–251 (pomijanie częstości bazowej).
- G. Gigerenzer, U. Hoffrage, „How to improve Bayesian reasoning without instruction: Frequency formats”, *Psychological Review* 102(4), 1995, s. 684–704 (częstości naturalne).
