[English](README.md) | **Polski**

# Lekcja 7.7 — Neuroewolucja

**Opcjonalna** · Wymagania: 7.3 Perceptron i mała sieć neuronowa oraz 4.2 Algorytmy genetyczne (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zakodujesz wagi sieci z lekcji 7.3 jako genom i odkodujesz je z powrotem;
- ocenisz sieć po tym, co robi, bez gradientu: stratą na XOR i liczbą straconych minut serwisu;
- zaimplementujesz algorytm genetyczny z lekcji 4.2 dla genów będących liczbami rzeczywistymi;
- porównasz koszt ewolucji (liczbę ocen) z kosztem spadku gradientu (liczbą epok);
- wyjaśnisz, kiedy ewolucja wag ma sens, a kiedy wygrywa spadek gradientu.

## Problem

W lekcjach 7.1–7.3 i 7.5 klasyfikatory uczyły się trafiać w etykiety. Serwis nie płaci jednak za trafność, tylko za czas. Wymiana baterii kosztuje 30 minut pracy, a robot, któremu po naprawie zostaje usterka, traci całą zmianę, 200 minut. Pomyłki nie są więc równie drogie: niepotrzebne zmniejszenie ładunku kosztuje 5 minut, a przeoczone przeciążenie 200.

Chcemy klasyfikatora, który traci jak najmniej minut. Spadek gradientu tu nie pomoże. Klasyfikator wybiera naprawę o największym wyniku, więc mała zmiana wag zwykle nie zmienia żadnej decyzji, a czasem zmienia ją skokowo. Stracone minuty jako funkcja wag są schodkami, a ich pochodna prawie wszędzie wynosi zero. Potrzebna jest metoda, której wystarczy ocena rozwiązania.

## Intuicja

Algorytm genetyczny z lekcji 4.2 nie potrzebował gradientu. Trasy oceniał po długości, a lepsze trasy częściej zostawały rodzicami. To samo da się zrobić z wagami sieci. Lista wag to genom, sieć zbudowana z tych wag to osobnik, a jej przystosowanie mierzy to, co sieć robi: ile minut traci serwis, gdy słucha jej podpowiedzi. Takie uczenie sieci ewolucją nazywa się **neuroewolucją**.

## Wagi jako genom

Sieć z lekcji 7.3 to lista warstw, warstwa to lista neuronów, a neuron to para (wagi, wyraz wolny). Genom to te same liczby w jednej liście: warstwa po warstwie, neuron po neuronie, najpierw wagi neuronu, potem jego wyraz wolny. Neuron w warstwie z *n* wejściami zużywa *n* + 1 genów.

Dla sieci (2, 2, 1), czyli dwóch wejść, dwóch neuronów ukrytych i jednego wyjścia, genom ma 9 liczb: geny 1–3 to neuron ukryty 1, geny 4–6 neuron ukryty 2, a geny 7–9 neuron wyjściowy. **Dekodowanie** zamienia genom z powrotem w sieć. Genom o złej długości to błąd, bo nie da się go jednoznacznie odczytać.

Klasyfikator napraw w tej lekcji to sieć (4, 5) bez warstwy ukrytej: cztery standaryzowane pomiary i pięć neuronów, po jednym na każdą naprawę. Robot dostaje naprawę, której neuron da największy wynik. Ta sieć ma 5 · (4 + 1) = 25 genów.

## Ocena przez działanie

Funkcja celu dostaje genom i zwraca **stratę**: liczbę, którą algorytm minimalizuje.

- **XOR.** Sieć (2, 2, 1) z sigmoidą dostaje cztery wejścia XOR. Strata to suma kwadratów różnic między wyjściem a celem. Sieć rozwiązuje XOR, gdy każde wyjście jest w odległości mniejszej niż 0,1 od celu.
- **Stracone minuty.** Klasyfikator wybiera naprawę dla każdego robota z dziennika uczącego, a strata to średnia liczba straconych minut na robota.

Stracone minuty dla jednego robota zależą od wybranej naprawy i od właściwej naprawy z etykiety:

| Naprawa | Koszt naprawy | Usuwa usterki robota z etykietą |
|---|---|---|
| `wait` | 0 min | żadnych |
| `replace_battery` | 30 min | `replace_battery` |
| `repair_charger` | 60 min | `repair_charger` |
| `reduce_load` | 5 min | `reduce_load` |
| `full_service` | 150 min | wszystkich |

Etykieta `wait` oznacza sprawnego robota, `full_service` robota z co najmniej dwiema usterkami, a każda inna etykieta jedną usterkę. Robot traci koszt naprawy, a jeśli po naprawie zostaje mu usterka, także przestój: 200 minut. Koszty są te same co w lekcji 6.3.

## Algorytm genetyczny na liczbach rzeczywistych

Algorytm z lekcji 4.2 działał na permutacjach miast. Geny wag to liczby rzeczywiste, więc zmieniają się krzyżowanie i mutacja:

- **populacja startowa:** każdy gen losowany z rozkładu normalnego `rng.gauss(0, 1)`;
- **turniej** jak w 4.2: spośród `tournament_size` różnych osobników wylosowanych `rng.sample` wygrywa ten z najmniejszą stratą, a przy remisie pierwszy wylosowany;
- **krzyżowanie równomierne:** każdy gen dziecka pochodzi od jednego z rodziców, każdy z prawdopodobieństwem 1/2;
- **mutacja gaussowska:** każdy gen z prawdopodobieństwem `rate` dostaje dodaną liczbę `rng.gauss(0, scale)`;
- **elityzm:** pierwsze dziecko każdego pokolenia to kopia najlepszego osobnika (przy remisie pierwszego). Dzięki temu najmniejsza strata w populacji nigdy nie rośnie.

Każdy osobnik każdej populacji jest oceniany dokładnie raz, więc *G* pokoleń populacji *P* kosztuje *P* · (*G* + 1) ocen.

### Pseudokod

```
funkcja EVOLVE(strata, rozmiar, rng, P, G, rate, scale, k):
    populacja ← P genomów po `rozmiar` genów gauss(0, 1)
    straty ← [strata(g) dla g w populacji]
    historia ← [min(straty)]
    powtórz G razy:
        dzieci ← [kopia najlepszego genomu]                 (elita; przy remisie pierwszy)
        dopóki dzieci jest mniej niż P:
            a ← TURNIEJ(k);  b ← TURNIEJ(k)                 (najmniejsza strata spośród k różnych)
            dziecko ← każdy gen od a albo od b, po 1/2
            dodaj MUTATE(dziecko, rate, scale) do dzieci
        populacja ← dzieci;  straty ← [strata(g) dla g w populacji]
        dopisz min(straty) do historii
    zwróć najlepszy genom ostatniej populacji, historia
```

## Koszt: oceny a epoki

Na XOR z 20 ziaren (eksperymenty 1 i 2):

| | Rozwiązuje XOR | Potrzebuje (mediana) |
|---|---|---|
| ewolucja, 50 osobników, 200 pokoleń | 13 z 20 przebiegów | 3186 ocen |
| spadek gradientu z lekcji 7.3 | 17 z 20 przebiegów | 238 epok |

Jedna epoka to przejście w przód i wstecz przez cztery wejścia, a jedna ocena to samo przejście w przód. Ewolucja potrzebuje ok. 13 ocen na każdą epokę spadku gradientu. Przy 9 wagach to jeszcze niewiele. Gradient wskazuje jednak naraz kierunek dla wszystkich wag, a ewolucja szuka go po omacku. Im więcej wag, tym większa przewaga gradientu.

Ewolucja też utyka. W przebiegu z ziarnem 4 najmniejsza strata zatrzymuje się na 0,5 i do końca nie spada: sieć daje 0,5 na dwóch wejściach, a żadna mała zmiana wag tego nie poprawia. W przebiegu z ziarnem 1 strata stoi na tym samym poziomie przez ok. 30 pokoleń, a potem mutacja wyprowadza populację z plateau. To ten sam problem minimów lokalnych co we wspinaczce z lekcji 4.1 i w spadku gradientu z lekcji 7.3.

## Kiedy ewolucja ma sens

Ewolucja wag ma sens, gdy:

- **cel nie ma gradientu:** jak stracone minuty, liczba wygranych gier albo wynik decyzji „tak albo nie”;
- **ocena pochodzi z symulacji:** robot jeździ po magazynie, a ocena to wynik całego przejazdu. Tego rodzaju uczeniem z nagród zajmuje się [moduł 8](../../08_reinforcement_learning/README.pl.md);
- **sieć jest mała,** więc liczba ocen jest do przyjęcia.

Spadek gradientu wygrywa, gdy strata jest gładka (np. suma kwadratów albo entropia krzyżowa) i wag jest dużo. Dlatego duże sieci uczy się gradientem.

## Klasyfikator napraw na straconych minutach

Na robotach testowych (eksperyment 3):

| Klasyfikator | Trafność | Zepsute roboty rozpoznane | Stracone minuty na robota |
|---|---|---|---|
| zawsze `wait` | 83,8% | 0% | 32,4 |
| regresja softmax (spadek gradientu na etykietach) | 92,5% | 63,0% | 14,4 |
| ewolucja na straconych minutach, ok. 18 000 ocen | 77,6% | 81,5% | 9,5 |

Klasyfikator z ewolucji myli się częściej, a kosztuje o jedną trzecią mniej. Tablica pomyłek (eksperyment 4) pokazuje dlaczego. Ewolucja wysyła 179 sprawnych robotów na zmniejszenie ładunku: każdy kosztuje tylko 5 minut, a w zamian rozpoznaje 99 ze 102 przeciążonych robotów, z których każdy przeoczony kosztowałby 200 minut. Regresja softmax rozpoznaje tylko 68 z nich. Ewolucja nigdy nie wybiera pełnego serwisu: robotów z dwiema usterkami jest 6 na 1000, a każdy pełny serwis kosztuje 150 minut.

To ta sama myśl co w lekcji 6.3: decyzja powinna zależeć od kosztów błędów, a nie tylko od tego, co najbardziej prawdopodobne. W lekcji 7.2 trafność okazała się złą miarą, gdy usterki są rzadkie. Tu widać, że gdy pomyłki mają różne koszty, można się uczyć wprost na kosztach.

## Ograniczenia

- **Liczba ocen rośnie z liczbą wag.** 25 wag i 18 000 ocen to sekunda. Tysiące wag wymagałyby milionów ocen.
- **Brak gwarancji.** Przebieg może utknąć (ziarno 4 na XOR), a wynik zależy od ziarna. Pomaga kilka przebiegów i wybór najlepszego, jak restarty w lekcji 4.1.
- **Przeuczenie.** Na dzienniku uczącym klasyfikator z ewolucji traci 8,33 minuty na robota, a na robotach testowych 9,5. Strata na dzienniku uczącym, którą widziała ewolucja, jest więc trochę zbyt optymistyczna.
- **Cel ustala człowiek.** Koszty napraw i przestoju to decyzja serwisu. Przy innym przestoju wychodzi inny klasyfikator (eksperyment 5), a gdy koszty się zmienią, trzeba go wyewoluować od nowa.

## Prześledź ręcznie

### Przykład rozwiązany: genom i stracone minuty

Genom sieci (2, 2, 1), w której neurony ukryte przepisują *x*<sub>1</sub> i *x*<sub>2</sub>, a wyjście liczy OR. Sieć działa z funkcją skoku z lekcji 7.3:

<!-- generated:genome-table example=genome_worked lang=pl -->
Sieć (2, 2, 1) ma 9 genów:

| Gen | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Wartość | 1 | 0 | −0,5 | 0 | 1 | −0,5 | 1 | 1 | −0,5 |

Po odkodowaniu każdy neuron bierze swoje wagi, a potem wyraz wolny:

| Neuron | Geny | Wagi | Wyraz wolny |
|---|---|---|---|
| ukryty 1 | 1–3 | (1; 0) | −0,5 |
| ukryty 2 | 4–6 | (0; 1) | −0,5 |
| wyjściowy | 7–9 | (1; 1) | −0,5 |

Sieć na wejściach XOR, z funkcją skoku (1, gdy *z* > 0, inaczej 0):

| *x*₁ | *x*₂ | *z* ukrytego 1 | *h*₁ | *z* ukrytego 2 | *h*₂ | *z* wyjściowego | Wyjście | XOR | Dobrze? |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | −0,5 | 0 | −0,5 | 0 | −0,5 | 0 | 0 | tak |
| 0 | 1 | −0,5 | 0 | 0,5 | 1 | 0,5 | 1 | 1 | tak |
| 1 | 0 | 0,5 | 1 | −0,5 | 0 | 0,5 | 1 | 1 | tak |
| 1 | 1 | 0,5 | 1 | 0,5 | 1 | 1,5 | 1 | 0 | nie |

Błędne wyjścia: 1 z 4.
<!-- /generated -->

Sieć liczy OR, więc myli się tylko na (1, 1), gdzie XOR daje 0.

Cztery roboty: naprawa trafiona, naprawa niepotrzebna, usterka przeoczona i pełny serwis zamiast naprawy ładowarki:

<!-- generated:minutes-table example=minutes_worked lang=pl -->
| Robot | Naprawa | Właściwa naprawa (etykieta) | Koszt naprawy | Usterka zostaje? | Stracone minuty |
|---|---|---|---|---|---|
| 1 | `replace_battery` | `replace_battery` | 30 | nie | 30 |
| 2 | `repair_charger` | `wait` | 60 | nie | 60 |
| 3 | `wait` | `reduce_load` | 0 | tak, + 200 | 200 |
| 4 | `full_service` | `repair_charger` | 150 | nie | 150 |

Średnio (30 + 60 + 200 + 150) / 4 = 110 min na robota.
<!-- /generated -->

Najwięcej kosztuje przeoczona usterka (robot 3). Niepotrzebna naprawa ładowarki (robot 2) i pełny serwis zamiast naprawy ładowarki (robot 4) kosztują tylko swój czas pracy.

### Twoja kolej

Genom sieci (2, 2, 1):

<!-- generated:genome-table example=genome_exercise lang=pl show=inputs -->
Sieć (2, 2, 1) ma 9 genów:

| Gen | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Wartość | 2 | 1 | −1 | 1 | 1 | −2 | 1 | −1 | 0 |
<!-- /generated -->

Pięć robotów:

<!-- generated:minutes-table example=minutes_exercise lang=pl show=inputs -->
| Robot | Naprawa | Właściwa naprawa (etykieta) |
|---|---|---|
| 1 | `reduce_load` | `wait` |
| 2 | `wait` | `replace_battery` |
| 3 | `full_service` | `reduce_load` |
| 4 | `replace_battery` | `full_service` |
| 5 | `reduce_load` | `reduce_load` |
<!-- /generated -->

Wpisz w `task.py`:

- `OUTPUTS`: wyjścia sieci z funkcją skoku (1, gdy *z* > 0, inaczej 0) dla wejść (0, 0), (0, 1), (1, 0), (1, 1), jako krotkę zer i jedynek;
- `WRONG`: na ilu z tych wejść wyjście różni się od XOR;
- `GENES_4_3_5`: liczbę genów sieci (4, 3, 5), czyli klasyfikatora napraw z trzema neuronami ukrytymi;
- `MINUTES_LOST`: średnią liczbę straconych minut pięciu robotów.

## Własności

| | Ewolucja wag | Spadek gradientu |
|---|---|---|
| Czego potrzebuje | tylko oceny genomu | pochodnej straty po każdej wadze |
| Strata | dowolna, także schodkowa (stracone minuty) | gładka (MSE, entropia krzyżowa) |
| Koszt | *P* · (*G* + 1) ocen | epoki, każda z przejściem w przód i wstecz |
| Wiele wag | coraz wolniej | dobrze |
| Losowość | populacja startowa, turnieje, krzyżowanie, mutacja | zwykle tylko wagi startowe |
| Gwarancja postępu | z elityzmem najmniejsza strata nigdy nie rośnie | przy dobrym kroku strata maleje |

## Częste błędy

1. **Wyraz wolny na początku.** `decode` daje każdemu neuronowi najpierw wyraz wolny, a potem wagi. Genom odczytany w innej kolejności to inna sieć: liczby trafiają na złe miejsca i nie zgadzają się z kodowaniem z lekcji ani z klasyfikatorem z pakietu.
2. **Pełny serwis, który nie naprawia.** `minutes_lost` dolicza przestój także po pełnym serwisie.
3. **Zdrowy robot z usterką.** `minutes_lost` traktuje robota z etykietą `wait` jak zepsutego i dolicza mu przestój.
4. **Mutacja każdego genu.** `mutate` zmienia każdy gen i pomija `rate`. Dzieci za bardzo różnią się od rodziców, więc dobre geny giną.
5. **Bez elity.** Wszystkie dzieci pochodzą z turniejów. Najlepszy genom może zginąć, a najmniejsza strata potrafi wzrosnąć.
6. **Elita, która się zmienia.** Krzyżowanie zapisuje dziecko w liście pierwszego rodzica, a elita jest tą samą listą, nie kopią. Elita zmienia się, zanim trafi do nowej populacji.
7. **Elita oceniana dwa razy.** `evolve` ocenia elitę jeszcze raz w każdym pokoleniu. Wynik się nie zmienia, ale oceny to koszt metody, a funkcja celu z symulacji może dawać przy każdej ocenie inny wynik.
8. **Start od zer.** `evolve` zaczyna wszystkie genomy od zer, tak jak reguła perceptronu w lekcji 7.3. Cała populacja startowa jest wtedy jednakowa, a różnorodność daje dopiero mutacja.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Wyjścia zapisz jako krotkę zer i jedynek, liczby genów i błędów jako liczby całkowite, a minuty zaokrąglij do trzech miejsc po przecinku. Testy porównują wyjścia i liczby całkowite dokładnie, a minuty z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje:

- `decode(genome, sizes)`: sieć w formacie z 7.3 dla rozmiarów warstw, np. (2, 2, 1). Genom o złej długości zgłasza `ValueError`;
- `minutes_lost(actions, labels)`: średnia liczba straconych minut na robota, z kosztami `REPAIR_COSTS` i przestojem `DOWNTIME`, które są już w `task.py`. Listy różnej długości albo puste zgłaszają `ValueError`;
- `mutate(genome, rate, scale, rng)`: nowy genom po mutacji gaussowskiej;
- `evolve(fitness, size, rng, population_size, generations, rate, scale, tournament_size=3)`: para (najlepszy genom, historia) według pseudokodu. Historia ma `generations + 1` wartości: najmniejszą stratę populacji startowej i każdej następnej.

Cała losowość pochodzi z przekazanego `rng`. Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `decode` dla genów 0, 1, … w sieciach (2, 2, 1), (2, 3, 1) i (4, 5), w porównaniu z wersją wzorcową, sieć z przykładu rozwiązanego na wejściach XOR i `ValueError` dla genomu za krótkiego i za długiego;
- `minutes_lost` dla każdej pary (naprawa, etykieta), dla przykładu rozwiązanego i dla 40 losowych robotów, w porównaniu z wersją wzorcową, oraz `ValueError` dla list różnej długości i pustych;
- `mutate`: przy `rate` 0 nic się nie zmienia, przy `rate` 1 zmienia się każdy gen, przy innych wartościach zmienia się ok. `rate` genów, o średnio 0 i z rozrzutem ok. `scale`, a to samo ziarno daje ten sam wynik;
- `evolve`: geny populacji startowej o średniej ok. 0 i rozrzucie ok. 1 (przy 0 pokoleń), turniej, który przy `tournament_size` równym wielkości populacji zawsze wybiera najlepszy genom, funkcja celu wywołana dokładnie `population_size · (generations + 1)` razy, historia, która nigdy nie rośnie i zaczyna się od najmniejszej straty populacji startowej, zwrócony genom ze stratą równą ostatniej wartości historii, elita przechodząca bez zmian do następnego pokolenia, minimum funkcji Σ(*x* − 3)² w pięciu genach poniżej 0,05 po 100 pokoleniach, ten sam wynik dla tego samego ziarna, inny dla innego i brak korzystania z globalnego modułu `random`;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/07_neuroevolution
```

Zacznij od `decode` i `minutes_lost`, potem napisz `mutate`, a na końcu `evolve`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego stracone minuty nie mają użytecznego gradientu.
- Potrafisz wyjaśnić, dlaczego klasyfikator z mniejszą trafnością może tracić mniej minut.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Dokładnej sekwencji losowania.** Dwie poprawne implementacje mogą losować w innej kolejności i dawać inne populacje. Testy sprawdzają więc własności `mutate` i `evolve`, a nie konkretne genomy.
- **Krzyżowania.** Testy nie odróżnią krzyżowania równomiernego od innego, np. kopiowania jednego rodzica: każde z nich znajdzie minimum prostej miski. Różnicę zobaczysz w przebiegach w notebooku.
- **Remisów i miejsca elity.** Przy stratach będących liczbami rzeczywistymi dokładne remisy prawie się nie zdarzają, więc testy nie sprawdzają reguły „pierwszy przy remisie” ani w turnieju, ani przy wyborze elity. Nie sprawdzają też, że elita jest pierwszym dzieckiem: wystarczy, że trafi do nowej populacji bez zmian.
- **Doboru parametrów.** Wielkość populacji, liczbę pokoleń, `rate` i `scale` dobierasz w eksperymentach.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, kiedy ewolucja ma przewagę nad gradientem.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. XOR bez gradientu: 20 przebiegów i historia czterech z nich.
2. Oceny a epoki: ewolucja i spadek gradientu na tej samej sieci.
3. Klasyfikator napraw na straconych minutach, regresja softmax i „zawsze czekaj”.
4. Gdzie idą minuty: tablice pomyłek.
5. Twoja kolej: inny przestój albo inne koszty napraw.

## Pytania kontrolne

1. Dlaczego stracone minuty nie mają użytecznego gradientu względem wag klasyfikatora? Co dzieje się ze stratą, gdy jedna waga trochę się zmieni?
2. Przebieg z ziarnem 4 zatrzymał się na stracie 0,5 i do końca nie spadł. Co to może znaczyć dla wyjść sieci? Co zrobiłbyś, żeby rzadziej się to zdarzało?
3. Na XOR ewolucja potrzebuje w medianie 3186 ocen, a spadek gradientu 238 epok. Jak zmieni się ta różnica dla sieci z tysiącem wag? Kiedy mimo to wybrałbyś ewolucję?
4. Klasyfikator z ewolucji ma trafność 77,6% i traci 9,5 minuty na robota, a regresja softmax 92,5% i 14,4 minuty. Który wdrożyłbyś w serwisie? Co powiedziałby technik, widząc 179 sprawnych robotów wysłanych na zmniejszenie ładunku?
5. Przy przestoju 50 minut klasyfikator z ewolucji ma trafność 89,1% i traci 4,1 minuty, a regresja softmax 5,7 minuty. Dlaczego ewolucja zmieniła zachowanie? Kto powinien ustalać koszty, na których uczy się taki klasyfikator?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: decode i minutes_lost</summary>

W `decode` najpierw policz, ile genów potrzeba: suma (*n*<sub>we</sub> + 1) · *n*<sub>wy</sub> po parach kolejnych rozmiarów z `zip(sizes, sizes[1:])`. Potem idź indeksem `k` po genomie: neuron bierze `genome[k : k + n_in]` jako wagi i `genome[k + n_in]` jako wyraz wolny, a `k` rośnie o `n_in + 1`. W `minutes_lost` dla każdej pary dodaj `REPAIR_COSTS[action]`, a `DOWNTIME` tylko wtedy, gdy usterka zostaje: etykieta nie jest `wait`, naprawa nie jest `full_service` i naprawa różni się od etykiety.

</details>

<details>
<summary>Podpowiedź 2: mutate</summary>

Zbuduj nową listę. Dla każdego genu wylosuj `rng.random()`, a gdy wynik jest mniejszy niż `rate`, dodaj do genu `rng.gauss(0, scale)`.

</details>

<details>
<summary>Podpowiedź 3: evolve</summary>

Trzymaj listę strat równoległą do populacji i licz ją raz na pokolenie. Elita to `list(...)` z najlepszego genomu: kopia, żeby nic jej nie zmieniło. Turniej: `rng.sample(range(population_size), tournament_size)` i indeks z najmniejszą stratą, pierwszy przy remisie. Dziecko buduj jako nową listę: `[x if rng.random() < 0.5 else y for x, y in zip(a, b)]`, a potem `mutate`.

</details>

## Co zapamiętać

- Wagi sieci można zapisać jako genom i dobierać algorytmem genetycznym. Wystarczy umieć ocenić sieć po tym, co robi.
- Ewolucja płaci liczbą ocen i przegrywa z gradientem, gdy strata jest gładka, a wag dużo. Wygrywa, gdy celu nie da się różniczkować.
- Uczenie wprost na kosztach (straconych minutach) daje inny klasyfikator niż uczenie na etykietach: mniej trafny, ale tańszy.
- Cel uczenia ustala człowiek. Inne koszty to inny klasyfikator.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/07_neuroevolution/](../../../solutions/07_machine_learning/07_neuroevolution/).
- To ostatnia lekcja modułu 7. [Moduł 8](../../08_reinforcement_learning/README.pl.md) zajmuje się uczeniem ze wzmocnieniem: robot uczy się z nagród za całe przejazdy, a nie z etykiet.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 4.1.4 (algorytmy ewolucyjne) i 21 (uczenie sieci neuronowych).
- D. J. Montana, L. Davis, „Training feedforward neural networks using genetic algorithms”, *Proceedings of IJCAI-89*, 1989, s. 762–767.
- X. Yao, „Evolving artificial neural networks”, *Proceedings of the IEEE* 87(9), 1999, s. 1423–1447.
- T. Salimans, J. Ho, X. Chen, S. Sidor, I. Sutskever, „Evolution strategies as a scalable alternative to reinforcement learning”, arXiv:1703.03864, 2017.
