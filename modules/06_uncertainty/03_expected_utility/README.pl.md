[English](README.md) | **Polski**

# Lekcja 6.3 — Decyzje przy niepewności

**Core** · Wymagania: 6.2 Wnioskowanie probabilistyczne i sieci bayesowskie (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- policzysz oczekiwaną użyteczność akcji i wybierzesz akcję zgodnie z zasadą maksymalnej oczekiwanej użyteczności;
- wyjaśnisz, czym wartość oczekiwana różni się od użyteczności i skąd się bierze niechęć do ryzyka;
- narysujesz prostą sieć decyzyjną z węzłem decyzji, węzłem losowym i węzłem użyteczności;
- wyprowadzisz próg decyzyjny z kosztów i wskażesz, kiedy zawodzi;
- zaimplementujesz decyzję o naprawie robota na podstawie sieci diagnostyki z lekcji 6.2.

## Problem

Lekcja 6.2 dała serwisowi prawdopodobieństwa usterek. Serwis musi jednak coś zrobić: wymienić baterię, naprawić ładowarkę, zmniejszyć ładunek, zlecić pełny serwis albo puścić robota dalej. Każda naprawa kosztuje czas. Robot, któremu zostanie usterka, wypada z pracy na całą zmianę. Najbardziej prawdopodobna usterka nie zawsze jest tą, którą opłaca się naprawić najpierw.

Ten sam kłopot ma robot w drodze. Bezpieczna trasa jest pewna, ale długa. Skrót przez strefę załadunku jest krótszy, ale bywa zablokowany, a wtedy trwa dużo dłużej. Którą trasę wybrać?

W obu przypadkach agent zna prawdopodobieństwa i zna skutki, ale musi je połączyć w jedną decyzję. Ta lekcja pokazuje, jak to zrobić.

## Intuicja

Bezpieczna trasa zajmuje 9 minut. Skrót zajmuje 5 minut, gdy jest przejezdny, i 20 minut, gdy jest zablokowany. Zablokowany jest w 20% kursów. Na 100 kursów skrótem robot jedzie 80 razy po 5 minut i 20 razy po 20 minut, czyli razem 800 minut, średnio 8 minut na kurs. Bezpieczną trasą jedzie 900 minut. Skrót wygrywa, choć czasem wychodzi gorzej.

Gdyby skrót był zablokowany w 30% kursów, średnio trwałby 9,5 minuty i lepsza byłaby bezpieczna trasa. Decyzja zależy więc jednocześnie od prawdopodobieństwa i od kosztów. Ani samo „skrót jest zwykle przejezdny”, ani samo „skrót bywa bardzo długi” jej nie rozstrzyga.

## Użyteczność i zasada maksymalnej oczekiwanej użyteczności

**Użyteczność** *U*(*a*, *s*) mówi, jak dobry jest dla agenta wynik akcji *a*, gdy świat jest w stanie *s*. W tej lekcji użyteczność to minus minuty: im mniej straconego czasu, tym lepiej. Agent nie zna stanu, ale zna jego rozkład P(*s* | **e**) przy obserwacjach **e**. **Oczekiwana użyteczność** akcji to średnia jej użyteczności ważona tym rozkładem:

$$EU(a \mid \mathbf{e}) = \sum_{s} P(s \mid \mathbf{e})\, U(a, s).$$

**Zasada maksymalnej oczekiwanej użyteczności** (MEU) mówi: wybierz akcję o największej oczekiwanej użyteczności,

$$a^* = \arg\max_{a}\; EU(a \mid \mathbf{e}).$$

Gdy kilka akcji jest równie dobrych, w tej lekcji wybieramy tę, która jest pierwsza na liście akcji. Każda reguła remisu jest tak samo racjonalna, ale testy i przykłady potrzebują jednej.

Zasada MEU nie gwarantuje dobrego wyniku w każdym przypadku. Skrót czasem będzie zablokowany. Gwarantuje coś innego: przy wielu podobnych decyzjach agent, który jej przestrzega, traci średnio najmniej.

## Wartość oczekiwana a użyteczność

Użyteczność nie musi być proporcjonalna do minut ani do pieniędzy. Załóżmy, że robot wiezie części na linię produkcyjną, która stanie, jeśli jazda potrwa dłużej niż 15 minut. Postój linii kosztuje tyle, co 100 minut pracy. Zablokowany skrót (20 minut) ma wtedy użyteczność −20 − 100 = −120:

$$EU(\text{skrót}) = 0{,}8 \cdot (-5) + 0{,}2 \cdot (-120) = -28 < -9 = EU(\text{bezpieczna}).$$

Średni czas jazdy skrótem jest nadal krótszy, ale skrót ryzykuje coś, czego nie widać w samych minutach. Tak działa też ubezpieczenie: płacimy pewną małą składkę, choć jej wartość oczekiwana w pieniądzach jest ujemna, bo bardzo duża strata byłaby dla nas gorsza, niż wynika z jej kwoty. Agent, którego użyteczność spada coraz szybciej wraz ze stratą (funkcja wklęsła), **unika ryzyka**: woli pewny wynik od loterii o tej samej wartości oczekiwanej.

W tej lekcji użyteczności są proste: minus minuty. Przestój robota przez całą zmianę jest jednak właśnie takim dużym, skokowym kosztem. Zapisujemy go wprost jako jedną dużą liczbę.

## Sieć decyzyjna

**Sieć decyzyjna** (*decision network*) to sieć bayesowska z dwoma dodatkowymi rodzajami węzłów. Węzeł decyzji (prostokąt) to wybór agenta. Węzeł użyteczności (romb) mówi, ile wart jest wynik. Zwykłe węzły losowe (zaokrąglone) to stany świata. Dla skrótu:

```mermaid
flowchart LR
    S(["skrót zablokowany?"]) --> U{"czas przejazdu"}
    D["wybór trasy"] --> U
```

Dla naprawy robota częścią losową jest sieć diagnostyki z lekcji 6.2:

```mermaid
flowchart LR
    F(["usterki robota"]) --> O(["objawy"])
    F --> U{"stracony czas"}
    R["naprawa"] --> U
```

Sieć decyzyjną ocenia się tak: dla każdej wartości węzła decyzji policz rozkład węzłów losowych, od których zależy użyteczność, przy znanych obserwacjach. Potem policz oczekiwaną użyteczność i wybierz najlepszą decyzję. Objawy są obserwacjami, a rozkład usterek przy objawach daje wnioskowanie z lekcji 6.2.

## Próg wynikający z kosztów

Przy dwóch akcjach i dwóch stanach decyzję można zapisać jako próg. Niech *p* to prawdopodobieństwo, że skrót jest zablokowany. Skrót i bezpieczna trasa są równie dobre, gdy

$$(1 - p) \cdot (-5) + p \cdot (-20) = -9, \qquad p = \frac{9 - 5}{20 - 5} = \frac{4}{15} \approx 0{,}267.$$

Skrót opłaca się, gdy *p* < 0,267, a bezpieczna trasa, gdy *p* > 0,267. Próg nie zależy od tego, jak bardzo wierzymy w blokadę. Wyznaczają go same koszty. Prawdopodobieństwo trzeba tylko z nim porównać.

To samo działa dla robota w hali z kałużami z lekcji 6.2. Wjazd na pole na granicy daje jedno suche pole więcej, a zwarcie kosztuje tyle, co *C* pól. Pole ma wodę z prawdopodobieństwem *p*. Postój daje 0, a wjazd (1 − *p*) · 1 − *p* · *C*, więc wjazd opłaca się, gdy

$$p < \frac{1}{1 + C}.$$

Gdy zwarcie kosztuje tyle co 5 pól, próg wynosi 1/6 ≈ 0,17, a gdy tyle co 20 pól, około 0,05. Reguła liczy jednak tylko jeden ruch. Suche pole jest warte więcej niż jedno pole, bo otwiera drogę dalej. Eksperyment 3 pokazuje, że przez to reguła jest zbyt ostrożna, gdy zwarcie jest tanie.

## Decyzja o naprawie

Stan robota to zbiór jego usterek, np. {*battery_worn*} albo zbiór pusty, gdy robot jest sprawny. Rozkład stanów przy objawach daje sieć diagnostyki: pakiet liczy go z reguły łańcuchowej przez kilka pytań do ENUMERATION-ASK. Naprawy:

| Naprawa | Koszt (minuty) | Usuwa |
|---|---|---|
| `wait` (puść robota dalej) | 0 | — |
| `replace_battery` | 30 | *battery_worn* |
| `repair_charger` | 60 | *charger_fault* |
| `reduce_load` | 5 | *motor_overload* |
| `full_service` | 150 | wszystkie trzy |

Robot, któremu po naprawie zostanie jakakolwiek usterka, traci zmianę: **przestój** kosztuje 200 minut. Przestój liczymy raz, bez względu na to, ile usterek zostało, bo robot i tak stoi do następnego serwisu. Użyteczność naprawy *a* w stanie *s* to więc

$$U(a, s) = -\text{koszt}(a) - \begin{cases} 200 & \text{gdy } s \setminus \text{usuwa}(a) \neq \emptyset, \\ 0 & \text{w przeciwnym razie.} \end{cases}$$

### Pseudokod

```text
function EXPECTED-UTILITY(P, U) returns a number
    return the sum over the states s of P of P[s] × U[s]

function BEST-ACTION(P, utilities) returns an action and its expected utility
    best ← none
    for each action a in utilities, in order do
        value ← EXPECTED-UTILITY(P, utilities[a])
        if best is none or value > the value of best then    ▷ strictly: a tie keeps the first
            best ← (a, value)
    return best

function REPAIR-UTILITY(repair, faults, downtime) returns a number
    u ← −repair.cost
    if faults minus repair.fixes is not empty then           ▷ some fault remains
        u ← u − downtime                                     ▷ once, however many remain
    return u
```

### Ograniczenia

- **Skąd użyteczności.** Koszty napraw i przestoju ktoś musi ustalić, a od nich zależy każda decyzja (eksperymenty 1 i 5). Kierownik zmiany, serwisant i klient magazynu mogą wyceniać ten sam przestój zupełnie inaczej.
- **Kto ponosi ryzyko.** Zasada MEU sumuje straty i zyski tak, jakby należały do jednego agenta. Gdy robot jeździ obok ludzi, koszt jego pomyłki ponosi ktoś inny niż ten, kto ustala użyteczności. Do tego wraca [lekcja 9.2](../../09_modern_ai/02_limits_and_responsibility/README.pl.md) o odpowiedzialności za systemy AI.
- **Jedna decyzja zamiast ciągu decyzji.** Tutaj agent wybiera raz. Robot w hali decyduje ruch po ruchu, a wartość ruchu zależy od kolejnych ruchów. Takimi decyzjami zajmie się [moduł 8](../../08_reinforcement_learning/README.pl.md). Czasem też lepiej najpierw coś sprawdzić, a dopiero potem decydować. To wartość informacji z opcjonalnej lekcji 6.5.
- **Prawdopodobieństwa z modelu.** Decyzja jest tak dobra jak tablice sieci. Eksperyment 4 sprawdza, jak bardzo zależy od ich błędów.

## Prześledź ręcznie

### Przykład rozwiązany: ryzykowny skrót

<!-- generated:eu-table example=shortcut_worked lang=pl -->
| Stan | P(stan) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0,8 | −9 | −5 |
| `blocked` | 0,2 | −9 | −20 |
| EU | | −9 | −8 |

Najbardziej prawdopodobny stan: `open`, P = 0,8. Najlepsza akcja: `shortcut`, EU = −8.
<!-- /generated -->

Najbardziej prawdopodobny stan to przejezdny skrót. Tym razem najlepsza akcja jest też najlepsza dla tego stanu, ale tak nie musi być. Skrót i bezpieczna trasa są równie dobre przy *p* = 4/15 ≈ 0,267.

### Przykład rozwiązany: robot z czerwoną lampką

Rozkład usterek pochodzi z sieci diagnostyki przy obserwacji *battery_light_red* = T. Stany z dwiema i trzema usterkami są mało prawdopodobne, ale są w tabeli:

<!-- generated:eu-table example=repair_worked lang=pl -->
| Stan | P(stan) | `wait` | `replace_battery` | `repair_charger` | `reduce_load` | `full_service` |
|---|---|---|---|---|---|---|
| brak usterek | ≈ 0,3581 | 0 | −30 | −60 | −5 | −150 |
| battery_worn | ≈ 0,3959 | −200 | −30 | −260 | −205 | −150 |
| charger_fault | ≈ 0,1371 | −200 | −230 | −60 | −205 | −150 |
| motor_overload | ≈ 0,0398 | −200 | −230 | −260 | −5 | −150 |
| battery_worn, charger_fault | ≈ 0,0089 | −200 | −230 | −260 | −205 | −150 |
| battery_worn, motor_overload | ≈ 0,044 | −200 | −230 | −260 | −205 | −150 |
| charger_fault, motor_overload | ≈ 0,0152 | −200 | −230 | −260 | −205 | −150 |
| battery_worn, charger_fault, motor_overload | ≈ 0,001 | −200 | −230 | −260 | −205 | −150 |
| EU | | ≈ −128,4 | ≈ −79,2 | ≈ −161 | ≈ −125,4 | −150 |

Najbardziej prawdopodobny stan: battery_worn, P ≈ 0,396. Najlepsza akcja: `replace_battery`, EU ≈ −79,2.
<!-- /generated -->

Czekanie jest tanie tylko wtedy, gdy robot jest sprawny, a to zdarza się tylko w około 36% przypadków. Wymiana baterii kosztuje 30 minut i usuwa najczęstszą usterkę. Pełny serwis zawsze kosztuje 150 minut i przy tych objawach jest zbyt drogi.

### Twoja kolej

Bezpieczna trasa do rampy zajmuje 10 minut. Skrót zajmuje 4 minuty, gdy jest przejezdny, i 18 minut, gdy jest zablokowany. Zablokowany jest z prawdopodobieństwem 0,45:

<!-- generated:eu-table example=shortcut_exercise lang=pl show=inputs -->
| Stan | P(stan) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0,55 | −10 | −4 |
| `blocked` | 0,45 | −10 | −18 |
<!-- /generated -->

Wpisz w `task.py`:

- `EU_SAFE` i `EU_SHORTCUT`: oczekiwaną użyteczność obu tras;
- `BEST`: `"safe"` albo `"shortcut"`;
- `BREAK_EVEN`: prawdopodobieństwo blokady, przy którym obie trasy są równie dobre.

## Własności

| | Zasada maksymalnej oczekiwanej użyteczności |
|---|---|
| Wynik | akcja o największej oczekiwanej użyteczności |
| Koszt | O(\|*A*\| · \|*S*\|) działań dla \|*A*\| akcji i \|*S*\| stanów |
| Remis | wygrywa akcja pierwsza na liście (konwencja tej lekcji) |
| Akcja najlepsza dla najbardziej prawdopodobnego stanu | nie musi być najlepsza |
| Zmiana użyteczności na *k* · *U* + *m*, *k* > 0 | nie zmienia decyzji |
| Mała zmiana prawdopodobieństw | może zmienić decyzję, gdy dwie akcje mają prawie równą oczekiwaną użyteczność |

## Częste błędy

1. **Średnia zamiast wartości oczekiwanej.** `expected_utility` liczy zwykłą średnią użyteczności i pomija prawdopodobieństwa. Rzadki i częsty stan liczą się wtedy tak samo.
2. **Decyzja dla najbardziej prawdopodobnego stanu.** `best_action` wybiera akcję najlepszą w najbardziej prawdopodobnym stanie. Przy czerwonej lampce i wolnym ładowaniu (eksperyment 2) naprawia wtedy ładowarkę, choć wymiana baterii ma większą oczekiwaną użyteczność.
3. **Ostatnia z równych akcji.** `best_action` porównuje przez `>=`, więc przy remisie wygrywa ostatnia z równie dobrych akcji, a nie pierwsza.
4. **Zapomniany przestój.** `repair_utility` liczy tylko koszt naprawy. Czekanie kosztuje wtedy zawsze 0 i zawsze wygrywa.
5. **Przestój za każdą usterkę.** `repair_utility` odejmuje przestój osobno za każdą usterkę, która została. Robot z dwiema usterkami traci jednak tę samą jedną zmianę.
6. **Przestój mimo naprawy.** `repair_utility` odejmuje przestój zawsze, gdy robot miał usterkę, także gdy naprawa ją usunęła.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Użyteczności to minus minuty, więc oczekiwane użyteczności są ujemne. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `expected_utility(distribution, utility)`: suma P(*s*) · *U*(*s*) po stanach rozkładu. Tablica `utility` może mieć więcej stanów niż rozkład;
- `best_action(distribution, utilities)`: krotka (akcja, jej oczekiwana użyteczność) dla najlepszej akcji. Przy remisie wygrywa akcja pierwsza w `utilities`;
- `repair_utility(repair, faults, downtime)`: minus koszt naprawy i minus przestój, liczony raz, jeśli po naprawie została jakakolwiek usterka.

Rozkład to słownik {stan: prawdopodobieństwo}. Tablica użyteczności to słownik {stan: użyteczność}, a `utilities` to słownik {akcja: tablica użyteczności}. Naprawa to `Repair(cost, fixes)`: `repair.cost` to koszt w minutach, a `repair.fixes` to `frozenset` usuwanych usterek. Usterki robota też są `frozenset`, np. `frozenset({"battery_worn"})`.

Testy sprawdzają:

- `expected_utility` na przykładach z dwoma i trzema stanami, ze stanem o prawdopodobieństwie 1, ze stanami, które są zbiorami, i z tablicą, w której jest więcej stanów niż w rozkładzie;
- `best_action` na przykładach, w tym takim, w którym akcja najlepsza dla najbardziej prawdopodobnego stanu jest gorsza, oraz regułę remisu w obu kolejnościach akcji;
- `repair_utility` dla sprawnego robota, usuniętej usterki, jednej i dwóch pozostałych usterek, pełnego serwisu i czekania;
- całą decyzję o naprawie dla pięciu zestawów objawów: rozkład usterek z sieci diagnostyki, Twoje użyteczności i Twój wybór akcji, porównane z wersją wzorcową.

`task.py` nie importuje `introai.probability.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/06_uncertainty/03_expected_utility
```

Zacznij od `expected_utility`, potem napisz `best_action`, a na końcu `repair_utility`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego przy czerwonej lampce i wolnym ładowaniu (eksperyment 2) lepiej wymienić baterię, choć bardziej prawdopodobna jest usterka ładowarki.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu wyboru w `best_action`.** Pętla i `max` z kluczem dają ten sam wynik, bo `max` zwraca pierwszy z równych elementów.
- **Remisów „prawie równych”.** Testy remisu używają liczb, które sumują się dokładnie. Przy wynikach różniących się o błąd zaokrąglenia kolejność decyduje arytmetyka zmiennoprzecinkowa.
- **Tego, czy koszty mają sens.** Liczby napraw i przestoju są przykładowe. Ich sens musisz ocenić sam (eksperymenty 1 i 5).
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czym decyzja różni się od diagnozy.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.probability.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak decyzja o naprawie zależy od kosztu przestoju?
2. Tania naprawa mniej prawdopodobnej usterki: czerwona lampka i wolne ładowanie.
3. Robot w hali z kałużami z progiem ryzyka wynikającym z kosztu zwarcia.
4. Jak często decyzja się zmienia, gdy tablice sieci są błędne o ±20%?
5. Twoja kolej: własne koszty napraw i przestoju.

## Pytania kontrolne

1. Dlaczego najlepsza akcja nie musi być najlepsza dla najbardziej prawdopodobnego stanu? Podaj przykład z lekcji.
2. Wyprowadź ogólny wzór na próg blokady skrótu dla czasów *t*<sub>bezp</sub>, *t*<sub>szybki</sub> i *t*<sub>wolny</sub>. Co się dzieje z progiem, gdy zablokowany skrót trwa coraz dłużej?
3. Magazyn ubezpiecza się od pożaru, choć oczekiwana wartość ubezpieczenia w pieniądzach jest ujemna. Czy to nieracjonalne? Co tłumaczy użyteczność?
4. W eksperymencie 3 reguła *p* < 1 / (1 + *C*) jest zbyt ostrożna przy *C* = 5. Dlaczego? Co musiałaby uwzględnić lepsza decyzja?
5. Kto powinien ustalać koszt przestoju robota i koszt zwarcia? Co się zmienia, gdy robot pracuje obok ludzi?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: expected_utility</summary>

Przejdź po parach `state, p` z `distribution.items()` i zsumuj `p * utility[state]`. Stanów, których nie ma w rozkładzie, nie musisz oglądać.

</details>

<details>
<summary>Podpowiedź 2: best_action</summary>

Zacznij od `best = None`. Dla każdej akcji z `utilities` policz `value = expected_utility(distribution, utilities[action])`. Zastąp `best` krotką `(action, value)` tylko wtedy, gdy `best is None` albo `value > best[1]`. Przy remisie zostaje wtedy pierwsza akcja.

</details>

<details>
<summary>Podpowiedź 3: repair_utility</summary>

Usterki, które zostają po naprawie, to `faults - repair.fixes`. Jeśli ten zbiór jest pusty, zwróć `-repair.cost`, a jeśli nie, `-repair.cost - downtime`.

</details>

## Co zapamiętać

- Decyzja łączy prawdopodobieństwa ze skutkami: EU(*a*) = Σ P(*s*) *U*(*a*, *s*), a zasada MEU wybiera akcję o największej EU.
- Najlepsza akcja nie musi być najlepsza dla najbardziej prawdopodobnego stanu. Rzadki, ale drogi stan też się liczy.
- Użyteczność nie musi być proporcjonalna do minut ani pieniędzy. Wklęsła użyteczność oznacza niechęć do ryzyka.
- Przy dwóch akcjach i dwóch stanach decyzja to porównanie prawdopodobieństwa z progiem, który wyznaczają same koszty.
- Decyzja podejmowana ruch po ruchu nie widzi wartości przyszłych ruchów, a liczby w modelu ktoś musi ustalić i za nie odpowiadać.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/06_uncertainty/03_expected_utility/](../../../solutions/06_uncertainty/03_expected_utility/).
- To ostatnia lekcja core modułu 6. Opcjonalne lekcje można robić w dowolnej kolejności:
  - [6.4 Lokalizacja robota filtrem Bayesa](../04_bayes_filter/README.pl.md): robot ustala, gdzie jest, z zawodnego ruchu i zawodnego czujnika;
  - [6.5 Wartość informacji](../05_value_of_information/README.pl.md): kiedy przed naprawą opłaca się test;
  - [6.6 Naiwny klasyfikator Bayesa](../06_naive_bayes/README.pl.md): diagnoza nauczona z danych zamiast z gotowej sieci.
- Dalej moduł 7 pokazuje uczenie z danych, a [moduł 8](../../08_reinforcement_learning/README.pl.md) decyzje podejmowane po kolei, krok po kroku.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 16.1–16.5 (użyteczność, zasada MEU, postawa wobec ryzyka, sieci decyzyjne).
- J. von Neumann, O. Morgenstern, *Theory of Games and Economic Behavior*, Princeton University Press, 1944 (aksjomaty użyteczności).
- D. Kahneman, A. Tversky, „Prospect theory: An analysis of decision under risk”, *Econometrica* 47(2), 1979, s. 263–291 (jak ludzie naprawdę decydują przy ryzyku).
