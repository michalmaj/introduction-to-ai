[English](answers.md) | **Polski**

# Lekcja 6.1 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/06_uncertainty/01_bayes_rule/README.pl.md).

## Część A

### Ćwiczenie 1: tabela łączna

```python
P_WATER = 0.200
P_READING = 0.260
P_WATER_GIVEN_READING = 0.692
P_WATER_GIVEN_NO_READING = 0.027
```

<!-- generated:joint-table example=joint_exercise lang=pl -->
W: na polu stoi woda. R: czujnik wilgoci pokazuje „mokro”.

| | R | ¬R | Razem |
|---|---|---|---|
| W | 0,18 | 0,02 | 0,2 |
| ¬W | 0,08 | 0,72 | 0,8 |
| Razem | 0,26 | 0,74 | 1 |

- P(W) = P(W, R) + P(W, ¬R) = 0,18 + 0,02 = 0,2
- P(R) = P(W, R) + P(¬W, R) = 0,18 + 0,08 = 0,26
- P(W | R) = P(W, R) / P(R) = 0,18 / 0,26 ≈ 0,692
- P(W | ¬R) = P(W, ¬R) / P(¬R) = 0,02 / 0,74 ≈ 0,027

P(W) · P(R) = 0,2 · 0,26 = 0,052, a P(W, R) = 0,18. Iloczyn różni się od P(W, R), więc W i R nie są niezależne.
<!-- /generated -->

Odczyt „mokro” podnosi prawdopodobieństwo wody z 0,2 do około 0,69, a odczyt „sucho” obniża je do około 0,027. Czujnik się myli, ale niesie dużo informacji. Mimo to po odczycie „mokro” woda stoi tylko na mniej więcej dwóch polach z trzech.

### Ćwiczenie 2: czujnik lidaru

```python
AFTER_ONE_ALARM = 0.308
AFTER_TWO_ALARMS = 0.640
AFTER_ALARM_AND_SILENCE = 0.100
```

<!-- generated:bayes-update example=alarm_exercise lang=pl -->
Hipotezy i model czujnika:

| Hipoteza | P(hipoteza) | P(alarm \| hipoteza) | P(cisza \| hipoteza) |
|---|---|---|---|
| usterka | 0,1 | 0,8 | 0,2 |
| sprawny | 0,9 | 0,2 | 0,8 |

Odczyty po kolei: alarm, alarm.

**Odczyt 1: alarm.**

| Hipoteza | Przed odczytem | P(alarm \| hipoteza) | Iloczyn | Po odczycie |
|---|---|---|---|---|
| usterka | 0,1 | 0,8 | 0,08 | ≈ 0,3077 |
| sprawny | 0,9 | 0,2 | 0,18 | ≈ 0,6923 |
| Suma | | | 0,26 | 1 |

Na 10 000 robotów 1000 ma usterkę i 800 z nich podnosi alarm. Sprawnych jest 9000 i 1800 z nich podnosi alarm. Alarm podnosi więc 800 + 1800 = 2600 robotów, a usterkę ma 800 z nich: 800 / 2600 ≈ 0,308.

**Odczyt 2: alarm.**

| Hipoteza | Przed odczytem | P(alarm \| hipoteza) | Iloczyn | Po odczycie |
|---|---|---|---|---|
| usterka | ≈ 0,3077 | 0,8 | ≈ 0,2462 | 0,64 |
| sprawny | ≈ 0,6923 | 0,2 | ≈ 0,1385 | 0,36 |
| Suma | | | ≈ 0,3846 | 1 |

Po wszystkich odczytach P(usterka) = 0,64.
<!-- /generated -->

Po alarmie i ciszy wracamy do 0,1. Alarm mnoży iloraz P(usterka) / P(sprawny) przez 0,8 / 0,2 = 4, a cisza przez 0,2 / 0,8 = 1/4. Te czynniki się znoszą, bo u tego czujnika trafienie i poprawna cisza są równie częste (po 80%). Iloczyn obu wiarygodności jest wtedy taki sam przy obu hipotezach, więc posterior równa się priorowi.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `normalize` buduje nowy słownik i zgłasza `ValueError`, gdy suma jest zerem. `posterior` normalizuje iloczyny priora i wiarygodności. `update_all` wywołuje `posterior` odczyt po odczycie.

Alternatywy:

- [update_all_in_one_product.py](alternatives/update_all_in_one_product.py) mnoży najpierw wszystkie wiarygodności i normalizuje raz, na końcu. Wynik jest ten sam, bo stałe normalizujące kolejnych kroków tylko skalują wszystkie hipotezy jednakowo;
- [update_all_with_logs.py](alternatives/update_all_with_logs.py) dodaje logarytmy zamiast mnożyć. Przy setkach odczytów iloczyn małych liczb zszedłby do zera w arytmetyce zmiennoprzecinkowej, a suma logarytmów nie. Przed powrotem do prawdopodobieństw odejmuje największy logarytm, żeby `exp` nie dał samych zer.

## Pytania kontrolne

### 1. Czujnik 99% / 1%

Nie. Posterior zależy od częstości bazowej. Przy usterce u 1 robota na 1000 alarm takiego czujnika oznacza usterkę tylko w około 9% przypadków, przy 1 na 100 w 50%, a przy 1 na 10 w około 92% (eksperyment 1). Pewność daje dopiero czujnik bez fałszywych alarmów albo prior równy 1.

Dobra odpowiedź zawiera:

- że posterior zależy od częstości bazowej, a nie tylko od czujnika;
- przykład liczbowy dla co najmniej dwóch częstości bazowych.

### 2. Błąd serwisanta

To pomijanie częstości bazowej: serwisant myli P(alarm | usterka) = 0,95 z P(usterka | alarm). Wystarczy policzyć roboty. Na 10 000 robotów przy usterce u 1% jest 95 prawdziwych i 495 fałszywych alarmów, więc alarm oznacza usterkę w 95 / 590 ≈ 16% przypadków.

Dobra odpowiedź zawiera:

- rozróżnienie P(alarm | usterka) i P(usterka | alarm);
- rachunek na częstościach naturalnych z częstością bazową.

### 3. Skąd zależność odczytów

Oba odczyty zależą od wspólnej przyczyny, czyli stanu robota. Pierwszy alarm podnosi prawdopodobieństwo usterki, a usterka podnosi prawdopodobieństwo drugiego alarmu. Dla czujnika z przykładu rozwiązanego P(alarm) = 0,059, ale P(drugi alarm | pierwszy alarm) ≈ 0,195. Gdy stan robota jest znany, ta droga się zamyka: przy znanej usterce drugi odczyt zależy już tylko od przypadkowego błędu czujnika.

Dobra odpowiedź zawiera:

- wspólną przyczynę: stan robota;
- że po ustaleniu stanu odczyty przestają od siebie zależeć;
- najlepiej liczbowy przykład.

### 4. Prior równy 0

Zostaje przy 0 na zawsze: każdy posterior to prior razy wiarygodność, a 0 razy cokolwiek daje 0. Agent z priorem 0 nigdy nie uwierzy w tę hipotezę, choćby dostał tysiąc pasujących odczytów. Dlatego hipotezom, które są możliwe, nawet bardzo rzadkim, daje się mały, ale dodatni prior.

Dobra odpowiedź zawiera:

- że prior 0 daje posterior 0 przy każdych odczytach;
- wniosek: możliwym hipotezom nie dajemy priora 0.

### 5. Normalizacja a P(*e*)

Suma liczników P(*e* | *h*) P(*h*) po wszystkich hipotezach to z prawa prawdopodobieństwa całkowitego dokładnie P(*e*). Dzielenie przez tę sumę to więc dzielenie przez P(*e*). Normalizacja jest wygodniejsza, gdy P(*e*) nie znamy wprost, gdy hipotez jest wiele albo gdy liczniki znamy tylko z dokładnością do wspólnego czynnika (wtedy czynnik i tak się skraca).

Dobra odpowiedź zawiera:

- że suma liczników to P(*e*) (prawdopodobieństwo całkowite);
- co najmniej jedną sytuację, w której normalizacja jest wygodniejsza.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach. Cały notebook wykonuje się w około 3 s.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, czujnik 95% / 5%, P(usterka \| alarm) przy częstości bazowej 0,001 / 0,01 / 0,05 / 0,2 / 0,5 | 0,019 / 0,161 / 0,500 / 0,826 / 0,950 |
| Eksperyment 1, czujnik 99% / 1%, te same częstości | 0,090 / 0,500 / 0,839 / 0,961 / 0,990 |
| Eksperyment 1, czujnik 70% / 30%, te same częstości | 0,002 / 0,023 / 0,109 / 0,368 / 0,700 |
| Eksperyment 2, alarmy potrzebne do 0,99 przy częstości bazowej 0,001 / 0,01 / 0,1 / 0,2 | 95% / 5%: 4 / 4 / 3 / 3; 99% / 1%: 3 / 2 / 2 / 2; 70% / 30%: 14 / 11 / 9 / 8; 60% / 40%: 29 / 23 / 17 / 15 |
| Eksperyment 3, zmierzony wskaźnik fałszywych alarmów jednego odczytu | 0,144 |
| Eksperyment 3, po 1 / 2 / 3 / 4 / 5 alarmach: `update_all` | 0,247 / 0,672 / 0,927 / 0,988 / 0,998 |
| Eksperyment 3, po 1 / 2 / 3 / 4 / 5 alarmach: naprawdę z usterką | 0,246 / 0,296 / 0,278 / 0,258 / 0,239 |

W eksperymencie 1 czujnik 70% / 30% przy częstości 0,5 daje dokładnie 0,7: iloraz priorów to 1, a alarm mnoży go przez 7/3, więc posterior to 7 / 10. W eksperymencie 2 każdy alarm mnoży iloraz P(usterka) / P(sprawny) przez stosunek trafień do fałszywych alarmów: 19 dla czujnika 95% / 5%, 99 dla 99% / 1%, 7/3 dla 70% / 30% i tylko 1,5 dla 60% / 40%. W eksperymencie 3 po pierwszym alarmie obie linie się zgadzają, bo wskaźnik fałszywych alarmów zmierzono na pojedynczych odczytach. Potem `update_all` rośnie do pewności, a roboty z brudną soczewką, które podnoszą każdy alarm, utrzymują prawdziwy odsetek usterek poniżej 0,3.
