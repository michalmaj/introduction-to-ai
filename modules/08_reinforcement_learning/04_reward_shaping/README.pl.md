[English](README.md) | **Polski**

# Lekcja 8.4 — Kształtowanie nagrody i niezamierzone zachowania

**Opcjonalna** · Wymagania: 8.2 MDP i Q-learning (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- wyjaśnisz, dlaczego nagroda jest specyfikacją celu i dlaczego agent optymalizuje to, co zapisano, a nie to, o co nam chodziło;
- zaprojektujesz nagrodę dla celu opisanego własnościami i sprawdzisz ją na halach, których nie znasz;
- rozpoznasz typowe pułapki: zbyt tanią karę, nagrodę, która nie zmusza do pośpiechu, i premię, za którą opłaca się jeździć w kółko;
- zaimplementujesz kształtowanie nagrody przez potencjał i wyjaśnisz, dlaczego nie zmienia ono najlepszej polityki;
- ocenisz, kto ustala nagrodę i kto odpowiada za skutki zachowania agenta.

## Problem

Kierownik magazynu chce, żeby robot w hali z kałużami dojeżdżał do doku jak najszybciej i nigdy nie wjeżdżał w kałużę. Inżynier ma zapisać ten cel jako nagrodę. W lekcji 8.2 nagroda była podana: −1 za ruch i −50 za kałużę. Skąd jednak wiadomo, że 50 wystarczy? W hali `depot_puddles` wystarczy. W długim korytarzu, w którym kałuża jest dwa ruchy od startu, a dok 80 ruchów, robot z karą 50 wjedzie w kałużę, bo to dla niego taniej. Robot nie robi niczego złego. Maksymalizuje dokładnie to, co mu zapisano.

Jest też druga trudność. Gdy nagroda mówi tylko, ile kosztuje ruch, robot na początku nauki błądzi, zanim pierwszy raz trafi do doku. Można mu podpowiadać, np. nagradzać za zbliżanie się do doku. Tylko jak to zrobić, żeby nie zmienić tego, czego robot ma się nauczyć?

## Intuicja

Nagroda przypomina umowę z bardzo dosłownym wykonawcą. Wykonawca nie zna naszych intencji, zna tylko umowę, i zrobi wszystko, co umowa nagradza, także rzeczy, o których autor umowy nie pomyślał. Jeśli za kałużę grozi kara 50, a droga do doku kosztuje 80, umowa mówi wprost, że lepiej wjechać w kałużę. Jeśli za każdy ruch w stronę doku jest premia, a za ruch w drugą stronę nie ma kary, umowa płaci za krążenie.

Dobra nagroda ma więc dwie cechy. Najlepsze zachowanie według nagrody to zachowanie, którego naprawdę chcemy, na każdej hali, nie tylko na tej, na której ją sprawdziliśmy. A podpowiedzi, które przyspieszają naukę, nie mogą zmienić tego, co jest najlepsze.

## Nagroda jako specyfikacja celu

Agent uczący się ze wzmocnieniem nie dostaje opisu celu, tylko liczby. Cel to dla niego wyłącznie maksymalizacja zwrotu. Gdy nagroda pomija coś ważnego albo da się ją zdobyć na skróty, agent znajduje skrót. Takie zachowanie nazywa się **obchodzeniem specyfikacji** (*specification gaming*). Kilka znanych przykładów:

- **Rower.** Randløv i Alstrøm (1998) uczyli agenta jeździć na rowerze do celu. Dostawał nagrodę za każdy fragment drogi, który zbliżał go do celu, ale za oddalanie się nie było kary. Agent nauczył się jeździć w kółko, bo na połowie każdego okręgu zbliżał się do celu.
- **Łódź w CoastRunners.** Amodei i Clark (2016) opisali agenta w grze w wyścigi łodzi, nagradzanego punktami z gry. Zamiast kończyć wyścig, agent krążył w jednej zatoce i zbierał odnawiające się premie. Zdobywał więcej punktów niż ludzie, choć płonął, zderzał się i płynął pod prąd.
- **Świat 4 × 3 z opcjonalnej lekcji 8.3.** Przy nagrodzie −2 za krok agent wjeżdża prosto w wyjście −1. Szybki koniec jest dla niego lepszy niż długa droga do +1.

Ta sama pułapka dotyczy ludzi i instytucji. Prawo Goodharta, w sformułowaniu Marilyn Strathern, mówi: gdy miara staje się celem, przestaje być dobrą miarą.

## Cel hali jako własności

Cel kierownika da się zapisać jako trzy własności najlepszej polityki, bez poślizgu i przy γ = 1. Z każdego pola robot:

1. dojeżdża do doku;
2. nigdy nie wjeżdża w kałużę;
3. dojeżdża w najkrótszym czasie. Ruch i odbicie od ściany trwają 1, a wjazd w strefę wolnej jazdy 3, jak w module 2.

Nagroda ma sprawić, żeby te własności miała najlepsza polityka na **każdej** hali. Czas jako koszt załatwia własności 1 i 3: gdy każdy ruch kosztuje tyle, ile trwa, najlepsza polityka to najszybszy dojazd, a stanie w miejscu kosztuje bez końca. Trudniejsza jest kałuża.

**Pułapka stałej kary.** Kara za kałużę musi być większa niż koszt drogi do doku. Na jednej hali łatwo ją dobrać, ale ta sama liczba na innej hali może nie wystarczyć. W hali `depot_puddles` (mapa `depot` z modułu 2 z dwiema kałużami przy lewej ścianie) z nagrodą −1 za ruch, −3 za wjazd w strefę wolnej jazdy i stałą karą za kałużę najlepszy plan kończy się w kałuży z tylu spośród 150 pól:

| Kara za kałużę | 10 | 20 | 30 | 50 | 60 |
|---|---|---|---|---|---|
| Pola, z których robot jedzie w kałużę | 58 | 35 | 10 | 0 | 0 |

Kara 50 wygląda bezpiecznie, ale tylko dlatego, że w tej hali żadna droga do doku nie trwa dłużej niż 40. W długim korytarzu z kałużą blisko startu ta sama kara jest za tania. Kara musi więc zależeć od hali: ma być większa niż najdłuższy możliwy czas najszybszego dojazdu na tej hali. Jak tę granicę oszacować z tego, co wiadomo o hali, rozstrzygasz w zadaniu.

## Nagroda rzadka i gęsta

Nagroda **rzadka** (*sparse*) pojawia się tylko w kilku miejscach, np. w doku. Nagroda −1 za każdy ruch też nie mówi robotowi, w którą stronę jechać: każdy ruch kosztuje tyle samo, dopóki robot nie trafi do doku i nie zacznie się z tego uczyć. W lekcji 8.2 pierwszy epizod na mapie `depot` trwał setki kroków. Nagroda **gęsta** (*dense*) podpowiada przy każdym kroku, np. dodaje premię za zbliżenie się do doku. Uczy szybciej, ale łatwo ją zepsuć, jak w przykładzie z rowerem.

## Kształtowanie przez potencjał

Ng, Harada i Russell (1999) pokazali, jak dodawać podpowiedzi bez zmieniania najlepszej polityki. Wybieramy **potencjał** Φ(*s*): liczbę dla każdego stanu, która mówi, jak dobrze jest w nim być. Do nagrody za każde przejście z *s* do *s*′ dodajemy

$$F(s, s') = \gamma\, \Phi(s') - \Phi(s),$$

a gdy przejście kończy epizod, Φ(*s*′) liczymy jako 0. Takie **kształtowanie przez potencjał** (*potential-based shaping*) nigdy nie zmienia najlepszej polityki, niezależnie od tego, jaki potencjał wybierzemy.

Dlaczego? Zsumujmy dodatki wzdłuż całego epizodu *s*<sub>0</sub>, *s*<sub>1</sub>, …, *s*<sub>*T*</sub>. Przy γ = 1 kolejne składniki się skracają: Φ(*s*<sub>1</sub>) − Φ(*s*<sub>0</sub>) + Φ(*s*<sub>2</sub>) − Φ(*s*<sub>1</sub>) + … Zostaje tylko Φ(*s*<sub>*T*</sub>) − Φ(*s*<sub>0</sub>), czyli −Φ(*s*<sub>0</sub>), bo stan końcowy liczy się jako 0. Przy γ < 1 skracanie wygląda tak samo, tylko z potęgami γ. Każda droga ze stanu *s* dostaje więc ten sam dodatek −Φ(*s*). Wartości wszystkich akcji w *s* przesuwają się o tyle samo, więc najlepsza akcja się nie zmienia. Nowe wartości to *V*(*s*) − Φ(*s*).

Najlepiej widać to na pętli: krok w stronę doku i krok z powrotem.

<!-- generated:loop-return example=loop_worked lang=pl -->
Robot stoi 6 ruchów od doku (w odległości Manhattan). Każdy ruch to nagroda −1. Naiwna premia dodaje +2 za ruch, który zbliża robota do doku. Potencjał to Φ(*s*) = −(odległość *s* od doku), a kształtowanie dodaje *F* = γ · Φ(*s*′) − Φ(*s*), γ = 1. Robot robi krok w stronę doku, a potem krok z powrotem.

| Ruch | Nagroda | Naiwna premia | *F* z potencjałem |
|---|---|---|---|
| krok bliżej, odległość 6 → 5 | −1 | +2 | 1 · (−5) − (−6) = 1 |
| krok z powrotem, odległość 5 → 6 | −1 | 0 | 1 · (−6) − (−5) = −1 |

Zwrot pętli to nagroda za pierwszy krok plus γ razy nagroda za drugi. Z naiwną premią: (−1 + 2) + (−1 + 0) = 0. Z kształtowaniem przez potencjał: (−1 + 1) + (−1 + (−1)) = −2.
<!-- /generated -->

Naiwna premia płaci za krok bliżej, ale nie zabiera nic za krok z powrotem. Gdy premia przekracza koszt dwóch ruchów, kręcenie się w kółko się opłaca i robot robi to samo co rower Randløva i Alstrøma. Przy γ = 1 kształtowanie przez potencjał zabiera przy powrocie dokładnie tyle, ile dało przy zbliżeniu, więc pętla kosztuje tyle co bez kształtowania.

**Potencjał z heurystyki.** Dobrym potencjałem jest minus heurystyka z lekcji 2.4: Φ(*s*) = −(odległość Manhattan od *s* do doku). Przy γ = 1 ruch w stronę doku dostaje wtedy +1, a ruch od doku −1. Razem z kosztem ruchu −1 krok w dobrą stronę kosztuje 0, a w złą 2. To ten sam rachunek co w A*, który do kosztu drogi dodaje zmianę heurystyki. Robot od początku nauki ciągnie w stronę doku, a najlepsza polityka pozostaje ta sama.

## γ < 1 i potencjał

Gwarancja Nga, Harady i Russella mówi o najlepszej polityce, a nie o tym, jak szybko robot się jej nauczy. Przy γ < 1 odbicie od ściany w polu *s* dostaje dodatek γ · Φ(*s*) − Φ(*s*) = (1 − γ) · *d*, gdzie *d* to odległość od doku. Nagroda za odbicie wynosi więc −1 + (1 − γ) · *d* i jest dodatnia, gdy *d* > 1 / (1 − γ). Przy γ = 0,9 dzieje się tak w każdym polu, którego odległość Manhattan od doku przekracza 10. Na starcie mapy `depot` (*d* = 32) odbicie od ściany daje +2,2 za każdy krok.

Najlepsza polityka nadal jedzie do doku, bo wartości z kształtowaniem to tylko *V* − Φ. Problem w tym, że przy γ = 0,9 dojazd do doku odległego o 38 ruchów jest wart −9,82, a wieczne stanie −10. Przewaga to tylko 0,18. Robot, który uczy się Q-learningiem, w kilkuset epizodach takiej różnicy nie wyczuje. Za to lokalnie widzi, że stanie przy ścianie daje +2,2 za krok, i zostaje. To samo dotyczy pętli: przy γ < 1 krok bliżej i krok z powrotem dostają z kształtowania razem (1 − γ²) · *d*, a nie 0, więc daleko od doku krążenie też może wyglądać na opłacalne. Przy γ = 0,99 odbicie opłaca się dopiero w odległości większej niż 100, czyli na mapie `depot` nigdzie. Dlatego eksperymenty z kształtowaniem w tej lekcji używają γ = 0,99, a eksperyment 4 pokazuje, co dzieje się przy γ = 0,9.

## Kto ustala nagrodę

Nagroda nie bierze się z natury. Ustalają ją ludzie: kierownik, który mówi, czego chce, i inżynier, który zamienia to na liczby. Każda liczba to decyzja o priorytetach. Ile ruchów warte jest ryzyko zwarcia? Czy robot ma omijać ludzi, jeśli to wydłuża drogę? Gdy agent robi coś niezamierzonego, nie ma sensu winić agenta. Za skutki odpowiadają ci, którzy ustalili cel, przetestowali go za słabo i wdrożyli system. Do tych pytań wraca [lekcja 9.2](../../09_modern_ai/02_limits_and_responsibility/README.pl.md).

## Pseudokod

```text
function POTENTIAL-SHAPING(Φ, s, s′, done, γ) returns a number
    if done then after ← 0                                ▷ nothing follows the end
    else after ← Φ(s′)
    return γ × after − Φ(s)

function REWARD(hall, s, s′) returns a number                 ▷ s′ = s: a bump into a wall
    ▷ your design: on every hall without slip, with γ = 1, the best policy for it
    ▷   - reaches the dock from every cell,
    ▷   - never drives into a puddle,
    ▷   - arrives in the shortest time (a move or a bump: 1; entering a slow zone: 3)
```

## Prześledź ręcznie

Przykład rozwiązany jest w tekście wyżej: pętla z naiwną premią +2 i z kształtowaniem przez potencjał. Drugi przykład rozwiązany to trzy projekty nagrody w krótkim korytarzu:

<!-- generated:reward-designs example=designs_worked lang=pl -->
Mapa (`R` to start, `D` dok, `W` kałuża):

```text
############
#W..R.....D#
############
```

Kałuża jest 3 ruchy od `R`, a dok 6. Bez poślizgu, γ = 1. Każdy projekt daje nagrodę za każdy ruch (także odbicie od ściany), a do niej dodaje karę za wjazd w kałużę i premię za dojazd do doku. Robot jedzie według najlepszej polityki z iteracji wartości, a remis rozstrzyga kolejność N, E, S, W.

| Projekt | Ruch | Kałuża | Dok |
|---|---|---|---|
| X | −1 | −2 | 0 |
| Y | +1 | −10 | +10 |
| Z | −1 | −20 | 0 |

Zwroty z pola `R`:

| Projekt | Jazda do kałuży | Jazda do doku | Odbijanie się od ściany bez końca | Co robi robot |
|---|---|---|---|---|
| X | 3 · (−1) + (−2) = −5 | 6 · (−1) + 0 = −6 | −∞ | wjeżdża w kałużę |
| Y | 3 · 1 + (−10) = −7 | 6 · 1 + 10 = 16 | +∞ | nigdy nie dojeżdża: jazda w kółko daje nagrodę bez końca, więc wartości rosną bez ograniczenia |
| Z | 3 · (−1) + (−20) = −23 | 6 · (−1) + 0 = −6 | −∞ | dojeżdża do doku |
<!-- /generated -->

### Twoja kolej

**1. Pętla przy γ = 0,9.** Pętla z inną premią i z innej odległości, tym razem z dyskontowaniem:

<!-- generated:loop-return example=loop_exercise lang=pl show=inputs -->
Robot stoi 9 ruchów od doku (w odległości Manhattan). Każdy ruch to nagroda −1. Naiwna premia dodaje +3 za ruch, który zbliża robota do doku. Potencjał to Φ(*s*) = −(odległość *s* od doku), a kształtowanie dodaje *F* = γ · Φ(*s*′) − Φ(*s*), γ = 0,9. Robot robi krok w stronę doku, a potem krok z powrotem.
<!-- /generated -->

**2. Cztery projekty nagrody.**

<!-- generated:reward-designs example=designs_exercise lang=pl show=inputs -->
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
<!-- /generated -->

Wpisz w `task.py`:

- `LOOP_NAIVE`: zwrot pętli z punktu 1 z naiwną premią;
- `LOOP_POTENTIAL`: zwrot tej pętli z kształtowaniem przez potencjał;
- `INTO_PUDDLE`: literę projektu z punktu 2, w którym robot z `R` wjeżdża w kałużę;
- `NEVER_ARRIVES`: litery projektów, w których robot nigdy nie dojeżdża do doku, jako krotkę.

## Własności

| | Kształtowanie przez potencjał |
|---|---|
| Co dodaje | γ · Φ(*s*′) − Φ(*s*) do nagrody za każde przejście; na końcu epizodu Φ(*s*′) = 0 |
| Gwarancja | ta sama najlepsza polityka dla każdego potencjału; nowe wartości to *V* − Φ |
| Co daje | szybszą naukę, gdy potencjał podpowiada, gdzie jest dobrze |
| Czego nie daje | nie naprawia źle zapisanego celu; przy γ < 1 może spowolnić naukę |
| Dobry potencjał | minus heurystyka z przeszukiwania, np. odległość do celu |

### Ograniczenia

- **Kształtowanie nie naprawia źle zapisanego celu.** Najlepsza polityka się nie zmienia, więc jeśli nagroda nie wyraża tego, o co chodzi, potencjał tego nie poprawi.
- **Gwarancja dotyczy najlepszej polityki, a nie szybkości nauki.** Zły potencjał, a przy γ < 1 nawet dobry, może naukę spowolnić.
- **Potencjał trzeba zaprojektować.** Dobry potencjał to zwykle minus heurystyka z przeszukiwania, a dla nowego problemu trzeba ją wymyślić.
- **Sprawdzenie nagrody jest niepełne.** Sprawdzamy ją w sytuacjach, które przewidzieliśmy. Agent może znaleźć skrót w takiej, której nikt nie sprawdził.

## Częste błędy

1. **Stała kara.** `reward` daje za kałużę stałą karę, np. 50. Na jednej hali wystarcza, ale w długim korytarzu z kałużą blisko startu robot wjeżdża w nią, bo to taniej niż dojazd.
2. **Nic nie zmusza do pośpiechu.** `reward` daje 0 za ruch, a premię tylko za dok. Przy γ = 1 odbicie od ściany jest warte tyle samo co ruch w stronę doku, bo dok zawsze można zdobyć później. Robot może więc odkładać dojazd bez końca.
3. **Ruchy zamiast czasu.** `reward` daje −1 za każdy ruch, także za wjazd w strefę wolnej jazdy. Robot jedzie wtedy najmniejszą liczbą ruchów, a nie w najkrótszym czasie.
4. **Kształtowanie bez γ.** `potential_shaping` liczy Φ(*s*′) − Φ(*s*) bez γ. Przy γ < 1 dodatki nie skracają się wtedy wzdłuż drogi i najlepsza polityka może się zmienić.
5. **Potencjał po końcu.** `potential_shaping` bierze Φ(*s*′) także wtedy, gdy epizod się kończy. Dok i kałuża zaczynają się różnić czymś, czego nie ma w nagrodzie.
6. **Premia bez zwrotu.** `potential_shaping` daje premię za ruch do stanu o wyższym potencjale, ale nic nie zabiera za ruch z powrotem. Pętle zaczynają się opłacać, jak u roweru.
7. **Granica bez stref wolnej jazdy.** `reward` liczy karę za kałużę z rozmiaru hali, ale tak, jakby każdy ruch trwał 1. W hali, w której droga do doku prowadzi przez wiele stref wolnej jazdy, najszybszy dojazd trwa dłużej, niż zakłada taka granica, i robot wybiera kałużę.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Projekt zapisz jako jego literę w cudzysłowie, a kilka projektów jako krotkę takich liter. Testy porównują litery dokładnie, a liczby z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` dwie funkcje:

- `reward(hall, state, next_state)`: nagrodę za ruch z `state` do `next_state` według celu z sekcji „Cel hali jako własności”. `next_state == state` oznacza odbicie od ściany;
- `potential_shaping(potential, state, next_state, done, gamma)`: dodatek *F* według pseudokodu. `potential` to funkcja, która dla stanu zwraca liczbę.

Hala ma zbiory pól `hall.map.puddles` (kałuże) i `hall.map.slow` (strefy wolnej jazdy), pole `hall.dock` i listę pól, na których robot może stać, `hall.states`. Pole to krotka (wiersz, kolumna). Poza tym w nagrodzie wolno wszystko, także −∞.

Testy sprawdzają nagrodę po zachowaniu, a nie po liczbach. Budują halę z Twoją nagrodą, liczą jej najlepszą politykę iteracją wartości z pakietu (γ = 1, bez poślizgu, remisy w kolejności N, E, S, W) i przejeżdżają tę politykę z każdego pola:

- `reward` na mapie `depot_puddles`: z każdego pola robot dojeżdża do doku i nie wjeżdża w kałużę;
- `reward` na mapie `depot_puddles` i na hali, w której najkrótsza droga przecina strefę wolnej jazdy: każdy dojazd trwa tyle, ile najszybsza droga;
- `reward` na trzech halach, których lekcja nie pokazuje (długi korytarz, korytarz ze strefami wolnej jazdy i hala z kałużami pośrodku): wszystkie trzy własności;
- jeśli wartości nie przestają rosnąć albo robot nie dojeżdża, test mówi, co poszło nie tak;
- `potential_shaping`: wartości policzone ręcznie przy γ = 1, 0,9 i 0,5, odbicie od ściany, koniec epizodu i potencjał, który nie jest odległością;
- `potential_shaping` zachowuje najlepszą politykę: wartości z kształtowaniem to *V* − Φ w hali `strip` z poślizgiem 0,1 przy γ = 0,99 (dla dwóch potencjałów) i na mapie `depot` przy γ = 1.

`task.py` nie importuje `introai.reinforcement.rewards`, `introai.reinforcement.planning` ani modułów `reference` z pakietu.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/08_reinforcement_learning/04_reward_shaping
```

Zacznij od `potential_shaping`, a potem zaprojektuj `reward`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz uzasadnić, dlaczego Twoja kara za kałużę działa na każdej hali, a nie tylko na mapach z testów.
- Potrafisz wyjaśnić, dlaczego kształtowanie przez potencjał nie zmienia najlepszej polityki.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Intencji.** Testy sprawdzają zachowanie na pięciu halach. Nagroda dopasowana do tych hal, np. kara dobrana tak, żeby akurat wystarczyła, przejdzie testy, a na innej hali zawiedzie. Dlatego w kryteriach akceptacji jest uzasadnienie.
- **Hal z poślizgiem.** Cel jest określony bez poślizgu. Z poślizgiem „nigdy nie wjeżdża w kałużę” bywa niemożliwe: przy wodzie każdy ruch niesie ryzyko, więc trzeba by ważyć ryzyko i czas, a to inny cel.
- **Bardzo tanich odbić.** Nagroda, w której odbicie od ściany kosztuje setki razy mniej niż ruch, daje dobrą politykę, ale iteracja wartości potrzebuje wtedy ogromnej liczby przebiegów. Testy przerywają ją po 20 000 przebiegów i mówią dlaczego.
- **Szybkości nauki z kształtowaniem.** Testy sprawdzają, że kształtowanie nie zmienia najlepszej polityki. Jak przyspiesza naukę, badasz w eksperymentach.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego stała kara jest pułapką albo kto odpowiada za cel.
- **Obejścia zakazu importu.** Test wykrywa zwykły import z pakietu, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Zbyt tania kara na mapie `depot_puddles`: liczba pól, z których robot jedzie w kałużę, i strzałki przy karze 20.
2. Twoja nagroda na mapie `depot_puddles` i w długim korytarzu: strzałki i czasy dojazdu.
3. Kształtowanie w Q-learningu przy γ = 0,99: bez kształtowania, z Twoim `potential_shaping` i z naiwną premią. Liczba kroków w pierwszym epizodzie i w pierwszych 50 epizodach oraz to, czy robot po nauce dojeżdża do doku.
4. γ = 0,9 z potencjałem: czy robot dojeżdża i ile daje odbicie od ściany w zależności od odległości od doku.
5. Twoja kolej: własny potencjał.

## Pytania kontrolne

1. Dlaczego kara 50 za kałużę wystarcza na mapie `depot_puddles`, a nie wystarcza w długim korytarzu? Jak dobrać karę, która działa na każdej hali?
2. Dlaczego robot z naiwną premią za zbliżanie się do doku jeździ w kółko, a robot z kształtowaniem przez potencjał nie?
3. Kształtowanie przez potencjał przyspiesza naukę, ale nie zmienia najlepszej polityki. Dlaczego to jednocześnie jego zaleta i ograniczenie?
4. Przy γ = 0,9 robot z potencjałem Φ = −odległość stoi przy ścianie zamiast jechać do doku. Dlaczego, skoro najlepsza polityka z kształtowaniem jest taka sama jak bez niego?
5. Magazyn nagradza roboty za liczbę paczek dostarczonych w ciągu godziny. Co może pójść nie tak? Kto powinien ustalać taką nagrodę i kto odpowiada za jej skutki?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: potential_shaping</summary>

Najpierw ustal `after`: 0.0, gdy `done` jest prawdziwe, a w przeciwnym razie `potential(next_state)`. Zwróć `gamma * after - potential(state)`.

</details>

<details>
<summary>Podpowiedź 2: reward, czas</summary>

Zacznij od czasu jako kosztu: odbicie od ściany (`next_state == state`) daje −1, wjazd w pole z `hall.map.slow` daje −3, a każdy inny ruch −1. Taka nagroda spełnia już własności 1 i 3 na halach bez kałuż.

</details>

<details>
<summary>Podpowiedź 3: reward, kałuża</summary>

Najszybsza droga do doku nigdy nie odwiedza dwa razy tego samego pola. Ile pól może więc najwyżej odwiedzić i ile najwyżej kosztuje każde z nich? Kara za kałużę musi być większa od tej granicy, a wszystko, czego do niej potrzebujesz, masz w `hall`.

</details>

## Co zapamiętać

- Nagroda to specyfikacja celu. Agent optymalizuje to, co zapisano, a nie to, o co nam chodziło, i znajduje każdy skrót, który zostawia nagroda.
- Cel warto zapisać jako własności zachowania i sprawdzać nagrodę na sytuacjach, których projektant nie przewidział. Stała kara, która działa na jednej hali, na innej może być za tania.
- Kształtowanie przez potencjał, γ · Φ(*s*′) − Φ(*s*), przyspiesza naukę i nie zmienia najlepszej polityki, bo na każdej drodze dodatki się skracają. Naiwna premia bez zwrotu może sprawić, że opłaca się jeździć w kółko.
- Gwarancja dotyczy najlepszej polityki, a nie szybkości nauki. Przy γ < 1 potencjał może sprawić, że stanie w miejscu wygląda lokalnie na opłacalne.
- Nagrodę ustalają ludzie i to oni odpowiadają za zachowanie, które ona wywołuje.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/08_reinforcement_learning/04_reward_shaping/](../../../solutions/08_reinforcement_learning/04_reward_shaping/).
- To ostatnia lekcja modułu 8. [Moduł 9](../../09_modern_ai/README.pl.md) zajmuje się współczesną AI i odpowiedzialnością: pytanie, kto ustala cel systemu i kto odpowiada za jego skutki, wraca tam w pełnej wersji.

## Bibliografia

- A. Y. Ng, D. Harada, S. Russell, „Policy invariance under reward transformations: theory and application to reward shaping”, *Proceedings of the 16th International Conference on Machine Learning*, 1999, s. 278–287.
- J. Randløv, P. Alstrøm, „Learning to drive a bicycle using reinforcement learning and shaping”, *Proceedings of the 15th International Conference on Machine Learning*, 1998, s. 463–471.
- D. Amodei, J. Clark, „Faulty reward functions in the wild”, blog OpenAI, 2016.
- D. Amodei i in., „Concrete problems in AI safety”, arXiv:1606.06565, 2016.
- M. Strathern, „‘Improving ratings’: audit in the British University system”, *European Review* 5(3), 1997, s. 305–321.
- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, rozdz. 17.4 (projektowanie nagród).
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 22 (uczenie ze wzmocnieniem).
