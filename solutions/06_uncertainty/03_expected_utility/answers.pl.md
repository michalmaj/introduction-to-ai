[English](answers.md) | **Polski**

# Lekcja 6.3 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/06_uncertainty/03_expected_utility/README.pl.md).

## Część A

```python
EU_SAFE = -10.0
EU_SHORTCUT = -10.3
BEST = "safe"
BREAK_EVEN = 0.429
```

<!-- generated:eu-table example=shortcut_exercise lang=pl -->
| Stan | P(stan) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0,55 | −10 | −4 |
| `blocked` | 0,45 | −10 | −18 |
| EU | | −10 | −10,3 |

Najbardziej prawdopodobny stan: `open`, P = 0,55. Najlepsza akcja: `safe`, EU = −10.
<!-- /generated -->

EU(skrót) = 0,55 · (−4) + 0,45 · (−18) = −2,2 − 8,1 = −10,3, a bezpieczna trasa zawsze daje −10. Skrót jest częściej przejezdny niż zablokowany, a mimo to wygrywa bezpieczna trasa: zablokowany skrót traci tak dużo czasu, że nie nadrabia go zysk z przejezdnego. Obie trasy są równie dobre, gdy (1 − *p*) · (−4) + *p* · (−18) = −10, czyli *p* = (10 − 4) / (18 − 4) = 6/14 = 3/7 ≈ 0,429. Przy 0,45 jesteśmy tuż nad progiem.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `expected_utility` sumuje iloczyny po stanach rozkładu. `best_action` przechodzi po akcjach w kolejności i zmienia wybór tylko przy ściśle większej oczekiwanej użyteczności. `repair_utility` sprawdza, czy zbiór `faults - repair.fixes` jest pusty.

Alternatywy:

- [best_action_with_max.py](alternatives/best_action_with_max.py) używa `max` z kluczem. `max` zwraca pierwszy z równych elementów, więc reguła remisu zostaje zachowana;
- [repair_utility_with_issubset.py](alternatives/repair_utility_with_issubset.py) pyta, czy usterki robota są podzbiorem usterek usuwanych przez naprawę (`faults <= repair.fixes`). To ten sam warunek zapisany inaczej.

## Pytania kontrolne

### 1. Najlepsza akcja a najbardziej prawdopodobny stan

Akcja najlepsza dla jednego stanu może być bardzo zła w innych, a te też mają swoje prawdopodobieństwo. Przy czerwonej lampce i wolnym ładowaniu najbardziej prawdopodobny jest stan {*charger_fault*} (0,414), ale zużyta bateria jest prawie tak samo prawdopodobna (0,398). Wymiana baterii kosztuje 30 minut, a naprawa ładowarki 60. Szansa, że po naprawie zostanie jakaś usterka, jest dla obu napraw podobna (0,542 i 0,526), więc tańsza naprawa wygrywa: EU = −138,4 wobec −165,3.

Dobra odpowiedź zawiera:

- że EU uwzględnia wszystkie stany, nie tylko najbardziej prawdopodobny;
- przykład liczbowy z lekcji (lampka i ładowanie) albo własny.

### 2. Ogólny próg

(1 − *p*) · (−*t*<sub>szybki</sub>) + *p* · (−*t*<sub>wolny</sub>) = −*t*<sub>bezp</sub> daje

*p*\* = (*t*<sub>bezp</sub> − *t*<sub>szybki</sub>) / (*t*<sub>wolny</sub> − *t*<sub>szybki</sub>).

Skrót opłaca się, gdy *p* < *p*\*. Im dłużej trwa zablokowany skrót, tym większy mianownik i tym niższy próg. Przy bardzo długiej blokadzie nawet mała szansa zablokowania przekreśla skrót. Jeśli przejezdny skrót nie jest szybszy od bezpiecznej trasy, próg jest równy 0 lub ujemny i skrót nigdy się nie opłaca.

Dobra odpowiedź zawiera:

- wzór na *p*\*;
- że próg maleje, gdy *t*<sub>wolny</sub> rośnie.

### 3. Ubezpieczenie

To nie jest nieracjonalne. Zasada MEU dotyczy użyteczności, a nie pieniędzy. Dla magazynu strata całego budynku jest dużo gorsza, niż wynika z jej kwoty: oznacza bankructwo, a nie tylko mniejszy zysk. Użyteczność pieniędzy jest więc wklęsła. Pewna składka obniża ją nieznacznie, a duża strata obniża ją ogromnie. Przy takiej użyteczności ubezpieczenie może mieć wyższą oczekiwaną użyteczność, choć ma niższą oczekiwaną wartość w pieniądzach.

Dobra odpowiedź zawiera:

- rozróżnienie wartości oczekiwanej pieniędzy i oczekiwanej użyteczności;
- wklęsłą użyteczność albo niechęć do ryzyka.

### 4. Reguła zbyt ostrożna

Reguła liczy, że wjazd daje jedno pole. Suche pole otwiera jednak drogę do kolejnych pól, często wielu. Prawdziwy zysk z wjazdu jest więc większy niż 1 i próg też powinien być wyższy. W eksperymencie 3 przy *C* = 5 reguła daje próg około 0,17. Pola z granicy mają ryzyko 0 albo co najmniej 0,2, więc z tym progiem robot nie ryzykuje wcale i zdobywa średnio 10,1 nowego pola. Próg 0,33 daje wynik 11,9. Przy *C* = 20 i 100 zwarcie jest tak drogie, że nawet zysk wielu pól go nie równoważy, i reguła ma rację. Lepsza decyzja musiałaby oszacować wartość przyszłych ruchów, czyli liczyć ciąg decyzji, a nie jedną. Tym zajmuje się [moduł 8](../../../modules/08_reinforcement_learning/README.pl.md).

Dobra odpowiedź zawiera:

- że reguła liczy jeden ruch i nie widzi pól, do których wjazd otwiera drogę;
- że przy drogim zwarciu to nie ma znaczenia;
- co musiałaby uwzględnić lepsza decyzja: przyszłe ruchy.

### 5. Kto ustala koszty

Koszt przestoju najlepiej zna kierownictwo magazynu, które wie, ile kosztuje utracona zmiana. Koszt zwarcia to nie tylko zepsuty robot: może oznaczać zagrożenie dla ludzi i przerwę w pracy innych. Gdy robot pracuje obok ludzi, ich bezpieczeństwa nie da się uczciwie przeliczyć na minuty, a ci, którzy ponoszą ryzyko, zwykle nie ustalają liczb w modelu. Wtedy zamiast samej sumy oczekiwanych strat stosuje się twarde ograniczenia (np. „nigdy nie wjeżdżaj na pole z ryzykiem powyżej 1%, gdy w pobliżu są ludzie”), a decyzje muszą być przejrzyste i ktoś musi za nie odpowiadać. Do tego wróci moduł 9.

Dobra odpowiedź zawiera:

- kto zna koszty i kto ponosi ryzyko, i że to nie zawsze te same osoby;
- że zagrożenia dla ludzi nie da się po prostu dodać do minut;
- ograniczenia albo odpowiedzialność jako uzupełnienie zasady MEU.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, wolna jazda i czerwona lampka: najlepsza naprawa | `wait` do ok. 59 min przestoju, `replace_battery` od ok. 59 do ok. 338 min, `full_service` powyżej |
| Eksperyment 2, P(stan) przy czerwonej lampce i wolnym ładowaniu | {*charger_fault*} 0,414; {*battery_worn*} 0,398; brak usterek 0,060; pozostałe stany razem 0,128 |
| Eksperyment 2, EU: `wait` / `replace_battery` / `repair_charger` / `reduce_load` / `full_service` | −188,0 / −138,4 / −165,3 / −191,7 / −150,0 |
| Eksperyment 3, `best_action` dla wjazdu: wjeżdża, dopóki *p* ≤ … przy *C* = 2 / 5 / 20 / 100 | 0,333 / 0,166 / 0,047 / 0,009 (reguła 1 / (1 + *C*): 0,333 / 0,167 / 0,048 / 0,010) |
| Eksperyment 3, 200 hal 5 × 5, próg 0 (albo 0,010–0,167) | 10,1 nowego pola, nie tonie |
| Eksperyment 3, próg 0,2 / 0,333 / 0,5 / 1 | 11,5 / 14,1 / 14,5 / 14,6 pola; tonie w 16% / 44% / 52% / 64% hal |
| Eksperyment 3, najlepszy wynik dla *C* = 2 / 5 / 20 / 100 | próg 0,5 (13,4) / 0,333 (11,9) / 0 (10,1) / 0 (10,1) |
| Eksperyment 4, decyzja zmienia się w 200 sieciach zmienionych o ±20% | czerwona lampka 0; lampka i wolne ładowanie 28 (na `repair_charger` albo `full_service`); wolna jazda 0; wolna jazda i lampka 0; wszystkie cztery objawy 0 |
| Czas wykonania notebooka | ok. 16 s na wersję językową |

W eksperymencie 1 punkty zmiany wynikają z rozkładu usterek. Czekanie i wymiana baterii różnią się tylko w stanie {*battery_worn*} (P ≈ 0,511), więc wymiana zaczyna się opłacać, gdy 0,511 · przestój > 30 minut. W eksperymencie 4 zmienia się tylko decyzja, w której dwie naprawy mają bliską oczekiwaną użyteczność (eksperyment 2). Niepewna decyzja nie jest przez to zła. Oznacza tylko, że przy tych objawach wybór między naprawami niewiele zmienia, a lepsze tablice albo dodatkowy test mogłyby go rozstrzygnąć (wartość informacji, lekcja 6.5).
