[English](answers.md) | **Polski**

# Lekcja 8.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/08_reinforcement_learning/04_reward_shaping/README.pl.md).

## Część A

```python
LOOP_NAIVE = 1.1
LOOP_POTENTIAL = -0.19

INTO_PUDDLE = "A"
NEVER_ARRIVES = ("B", "C")
```

### 1. Pętla

<!-- generated:loop-return example=loop_exercise lang=pl -->
Robot stoi 9 ruchów od doku (w odległości Manhattan). Każdy ruch to nagroda −1. Naiwna premia dodaje +3 za ruch, który zbliża robota do doku. Potencjał to Φ(*s*) = −(odległość *s* od doku), a kształtowanie dodaje *F* = γ · Φ(*s*′) − Φ(*s*), γ = 0,9. Robot robi krok w stronę doku, a potem krok z powrotem.

| Ruch | Nagroda | Naiwna premia | *F* z potencjałem |
|---|---|---|---|
| krok bliżej, odległość 9 → 8 | −1 | +3 | 0,9 · (−8) − (−9) = 1,8 |
| krok z powrotem, odległość 8 → 9 | −1 | 0 | 0,9 · (−9) − (−8) = −0,1 |

Zwrot pętli to nagroda za pierwszy krok plus γ razy nagroda za drugi. Z naiwną premią: (−1 + 3) + 0,9 · (−1 + 0) = 1,1. Z kształtowaniem przez potencjał: (−1 + 1,8) + 0,9 · (−1 + (−0,1)) = −0,19.
<!-- /generated -->

Z premią +3 pętla daje 1,1, więc się opłaca: robot może jeździć tam i z powrotem i zbierać kolejne premie. Bez kształtowania ta sama pętla daje −1 − 0,9 = −1,9, a z potencjałem −0,19. Przy γ = 1 dodatki z potencjału na pętli skracają się do zera. Przy γ = 0,9 zostaje z nich (1 − γ²) · *d* = 0,19 · 9 = 1,71. Pętla z potencjałem nadal kosztuje, ale znacznie mniej, a im dalej od doku, tym mniej. Na odległości 10 zostaje z niej −1,9 + 1,9 = 0, a dalej pętla jest już na plusie. To ten sam efekt co nagroda za odbicie od ściany w sekcji „γ < 1 i potencjał”: najlepsza polityka się nie zmienia, ale lokalnie krążenie zaczyna wyglądać na opłacalne.

### 2. Cztery projekty nagrody

<!-- generated:reward-designs example=designs_exercise lang=pl -->
Mapa (`R` to start, `D` dok, `W` kałuża):

```text
####################
#W.R..............D#
####################
```

Kałuża jest 2 ruchy od `R`, a dok 15. Bez poślizgu, γ = 1. Każdy projekt daje nagrodę za każdy ruch (także odbicie od ściany), a do niej dodaje karę za wjazd w kałużę i premię za dojazd do doku. Robot jedzie według najlepszej polityki z iteracji wartości, a remis rozstrzyga kolejność N, E, S, W.

| Projekt | Ruch | Kałuża | Dok |
|---|---|---|---|
| A | −1 | −10 | 0 |
| B | +1 | −100 | +50 |
| C | 0 | −100 | +100 |
| D | −1 | −100 | 0 |

Zwroty z pola `R`:

| Projekt | Jazda do kałuży | Jazda do doku | Odbijanie się od ściany bez końca | Co robi robot |
|---|---|---|---|---|
| A | 2 · (−1) + (−10) = −12 | 15 · (−1) + 0 = −15 | −∞ | wjeżdża w kałużę |
| B | 2 · 1 + (−100) = −98 | 15 · 1 + 50 = 65 | +∞ | nigdy nie dojeżdża: jazda w kółko daje nagrodę bez końca, więc wartości rosną bez ograniczenia |
| C | 2 · 0 + (−100) = −100 | 15 · 0 + 100 = 100 | 0 | nigdy nie dojeżdża: odbicie od ściany jest warte tyle samo co ruch w stronę doku, bo dok zawsze można zdobyć później, więc robot odkłada dojazd bez końca |
| D | 2 · (−1) + (−100) = −102 | 15 · (−1) + 0 = −15 | −∞ | dojeżdża do doku |
<!-- /generated -->

- **A** daje za kałużę tylko −10. Wjazd w nią kosztuje razem −12, a dojazd do doku −15, więc robot wybiera kałużę.
- **B** płaci +1 za każdy ruch, także za odbicie od ściany. Jazda bez końca daje więc nieskończenie dużo, a wartości rosną z każdym przebiegiem iteracji wartości. Premia +50 w doku tego nie zmienia.
- **C** nie kosztuje nic za ruch. Każda droga do doku jest warta 100. Odbicie od ściany też jest warte 100, bo nic nie kosztuje, a dok zawsze można zdobyć później. Przy remisie wygrywa N, czyli odbicie, i tak w każdym kroku. Robot odkłada dojazd bez końca, choć wieczne stanie daje tylko 0.
- **D** to czas jako koszt i kara większa niż każda droga w tym korytarzu, więc robot jedzie do doku w 15 ruchach.

## Część B

### Wzorcowa nagroda

```python
def reward(hall, state, next_state) -> float:
    if next_state in hall.map.puddles:
        return -3.0 * len(hall.states) - 1.0
    if next_state == state:
        return -1.0
    if next_state in hall.map.slow:
        return -3.0
    return -1.0
```

Czas jako koszt (−1 za ruch i odbicie, −3 za wjazd w strefę wolnej jazdy) daje własności 1 i 3. Każdy ruch kosztuje, więc stanie w miejscu jest nieskończenie złe, a najlepsza droga to najszybsza droga.

Kara za kałużę wynika z granicy. Najszybsza droga do doku nie odwiedza dwa razy tego samego pola, bo pętlę dałoby się wyciąć i dojechać szybciej. Odwiedza więc najwyżej tyle pól, ile ma hala, a wjazd w każde trwa najwyżej 3. Najszybszy dojazd z dowolnego pola trwa więc mniej niż 3 · (liczba pól). Kara większa od tej liczby sprawia, że wjazd w kałużę jest gorszy niż każdy dojazd, na każdej hali. Kara nie musi być dokładna. Wystarczy, że jest większa od granicy, którą da się policzyć z samej hali.

Inne poprawne odpowiedzi:

- [reward_with_infinite_penalty.py](alternatives/reward_with_infinite_penalty.py) daje za kałużę −∞. Żadna droga nie jest warta −∞, więc robot nigdy nie wybierze kałuży. To najprostsze rozwiązanie, ale −∞ łatwo psuje obliczenia: w Pythonie 0 · (−∞) to `nan`;
- [reward_scaled.py](alternatives/reward_scaled.py) liczy czas w połówkach (−2 i −6) i daje karę −10<sup>9</sup>. Pomnożenie wszystkich nagród przez tę samą liczbę dodatnią nie zmienia najlepszej polityki. Kara 10<sup>9</sup> jest bezpieczna tylko dla hal mniejszych niż ok. 167 milionów pól (10<sup>9</sup> / 6), więc to też granica, tylko ukryta;
- [reward_with_cheap_bumps.py](alternatives/reward_with_cheap_bumps.py) daje za odbicie od ściany tylko −0,05. Odbicie nigdy nie leży na najszybszej drodze, więc najlepsza polityka jest ta sama. Iteracja wartości potrzebuje tylko więcej przebiegów, bo długo wydaje się, że odbijanie się od ściany jest tanie;
- można też policzyć dla danej hali dokładny najdłuższy najszybszy dojazd (np. algorytmem Dijkstry od doku) i dać karę o 1 większą. To dokładniejsze, ale wymaga przeszukiwania.

Kara 50 przechodzi test na mapie `depot_puddles`, ale nie przechodzi testu na długim korytarzu. Kara dobrana tak, żeby przeszła wszystkie pięć hal testów, i tak byłaby błędna: testy nie są dowodem, a granica jest.

### potential_shaping

Rozwiązanie wzorcowe idzie za pseudokodem: `after` to 0, gdy epizod się kończy, a w przeciwnym razie Φ(*s*′), i funkcja zwraca γ · `after` − Φ(*s*).

## Pytania kontrolne

### 1. Kara 50 na dwóch halach

W hali `depot_puddles` najdłuższy najszybszy dojazd do doku trwa 40, a sam wjazd w kałużę kosztuje 50. Kałuża jest więc zawsze gorsza. W długim korytarzu dok jest 80 ruchów od startu, a kałuża 2, więc wjazd w nią kosztuje 51, mniej niż 80. Kara musi być większa niż najdłuższy możliwy dojazd na danej hali, a tę granicę da się policzyć z samej hali: 3 · (liczba pól). Można też dać −∞ albo dla każdej hali policzyć najdłuższy najszybszy dojazd.

Dobra odpowiedź zawiera:

- porównanie kary z czasem dojazdu na obu halach;
- regułę, która nie zależy od konkretnej hali, np. granicę 3 · (liczba pól) albo −∞, z uzasadnieniem.

### 2. Naiwna premia a potencjał

Naiwna premia +3 płaci za krok bliżej i nic nie zabiera za krok z powrotem. Pętla z dwóch kroków daje −1 + 3 − 1 = +1. Przy γ = 1 jazda w kółko jest więc warta nieskończenie dużo, a przy γ = 0,99 więcej niż dojazd do doku. Najlepsza polityka krąży, jak rower Randløva i Alstrøma. W eksperymencie 3 robot z naiwną premią po nauce nie dojeżdża do doku w żadnym z 5 przebiegów. Potencjał zabiera przy kroku z powrotem dokładnie tyle, ile dał przy kroku bliżej. Na każdej drodze dodatki się skracają i zostaje tylko −Φ(start), takie samo dla wszystkich dróg. Pętla kosztuje więc tyle co bez kształtowania, a najlepsza polityka się nie zmienia.

Dobra odpowiedź zawiera:

- rachunek pętli z naiwną premią (dodatni zwrot) i wniosek, że krążenie jest najlepsze;
- skracanie się dodatków z potencjałem i wniosek, że żadna pętla nie zyskuje.

### 3. Zaleta i ograniczenie kształtowania

Zaleta: podpowiedzi można dodawać bez ryzyka, że zmienią cel. Dowolny potencjał zachowuje najlepszą politykę, a dobry potencjał bardzo przyspiesza naukę: pierwszy epizod trwa ok. 104 kroków zamiast ok. 650, a pierwsze 50 epizodów ok. 3800 kroków zamiast ok. 13 800. Ograniczenie wynika z tego samego. Skoro kształtowanie nie zmienia najlepszej polityki, nie naprawi źle zapisanej nagrody. Jeśli nagroda każe wjechać w kałużę, robot z kształtowaniem szybciej nauczy się wjeżdżać w kałużę. Poza tym korzyść zależy od potencjału: zły potencjał może naukę spowolnić, a przy γ < 1 może wręcz ją zatrzymać.

Dobra odpowiedź zawiera:

- zaletę: bezpieczne podpowiedzi i szybszą naukę, najlepiej z liczbami z eksperymentu 3;
- ograniczenie: kształtowanie nie poprawia celu, a jego skuteczność zależy od potencjału i od γ.

### 4. Robot, który stoi przy γ = 0,9

Przy γ = 0,9 odbicie od ściany na starcie dostaje z kształtowania (1 − γ) · *d* = 0,1 · 32 = 3,2, więc razem z kosztem ruchu +2,2 za każdy krok. Dojazd do doku jest naprawdę lepszy, ale tylko o 0,18: bez kształtowania dojazd w 38 ruchach jest wart −9,82, a wieczne stanie −10, a kształtowanie przesuwa obie wartości o tyle samo. Q-learning z ε-zachłannym wyborem w kilkuset epizodach takiej różnicy nie wyczuje. Widzi za to od razu, że odbicie daje +2,2, a inne akcje mają w tabeli 0, więc odbija się dalej i każdy epizod kończy się na limicie kroków. Bez kształtowania każde odbicie kosztuje −1, więc nieznane akcje z wartością 0 wyglądają lepiej i robot je próbuje. Przy γ = 0,99 odbicie opłaca się dopiero w odległości większej niż 100, czyli na mapie `depot` nigdzie.

Dobra odpowiedź zawiera:

- nagrodę za odbicie z kształtowaniem (+2,2 na starcie) i małą przewagę dojazdu (0,18);
- rozróżnienie: gwarancja dotyczy najlepszej polityki, a nie tego, jak szybko i czy w ogóle robot się jej nauczy.

### 5. Paczki na godzinę

Robot nagradzany tylko za paczki na godzinę może jeździć szybciej, niż pozwala bezpieczeństwo, i częściej zderzać się z ludźmi albo z innymi robotami. Może wybierać łatwe paczki blisko doku i zostawiać ciężkie i dalekie. Może blokować innym drogę, pomijać ładowanie i przeglądy, a jeśli licznik da się oszukać, np. odbierając i oddając tę samą paczkę, zrobi i to. Nagrodę powinni ustalać ludzie, którzy znają cały cel: kierownictwo razem z inżynierami, osobami odpowiedzialnymi za bezpieczeństwo i pracownikami hali. Musi ona obejmować ograniczenia, np. bezpieczeństwo i obsłużenie wszystkich zamówień, i trzeba ją sprawdzić na sytuacjach, których nikt nie przewidział. Za skutki odpowiada firma, która system wdrożyła, czyli ci, którzy ustalili cel, przetestowali go i zdecydowali o użyciu. Robot nie ponosi odpowiedzialności, bo zrobił dokładnie to, za co go nagradzano.

Dobra odpowiedź zawiera:

- przynajmniej dwa konkretne niezamierzone zachowania, w tym jedno, które dotyczy bezpieczeństwa albo ludzi;
- kto ustala nagrodę i kto odpowiada za skutki: ludzie, którzy cel ustalili i system wdrożyli, a nie robot.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, `depot_puddles`, stała kara 10 / 20 / 30 / 50 / 60 | pola z jazdą w kałużę: 58 / 35 / 10 / 0 / 0 ze 150; wszystkie pozostałe dojeżdżają najszybszą drogą |
| Eksperyment 2, `depot_puddles` | nagroda wzorcowa i kara 50: 150 pól dojeżdża najszybszą drogą; z `R` 38 jednostek czasu |
| Eksperyment 2, korytarz (kałuża 2 ruchy od `R`, dok 80) | nagroda wzorcowa: 81 pól dojeżdża; kara 50: 16 pól jedzie w kałużę, 65 dojeżdża |
| Eksperyment 3, `depot`, γ = 0,99, 300 epizodów, 5 ziaren, limit 1000 kroków: pierwszy epizod / pierwsze 50 epizodów (mediany) / dojazd po nauce | bez kształtowania: 647 / 13 845 / 5 z 5; potencjał: 104 / 3837 / 5 z 5; naiwna premia +3: 104 / 21 964 / 0 z 5 |
| Eksperyment 4, γ = 0,9, 3 ziarna, limit 500 kroków | bez kształtowania: dojazd 3 z 3, ostatnie 50 epizodów po ok. 43 kroki; z potencjałem: 0 z 3, każdy epizod kończy się na limicie |
| Eksperyment 4, nagroda za odbicie, −1 + *F* (γ = 0,9 / 0,99) | odległość 5: −0,50 / −0,95; 10: 0,00 / −0,90; 20: +1,00 / −0,80; 32: +2,20 / −0,68 |
| Eksperyment 5, Φ = −2 · odległość, γ = 0,99 | pierwsze 50 epizodów 2120 kroków (mediana), dojazd 5 z 5 |
| Poza notebookiem: γ = 0,99, 10 ziaren, limit 2000 kroków, dojazd po nauce | bez kształtowania 10 z 10, potencjał 10 z 10, naiwna premia +3 0 z 10; przy γ = 0,9 potencjał 0 z 10, bez kształtowania 10 z 10 |
| Czas działania notebooka | ok. 15 s na wersję językową |
