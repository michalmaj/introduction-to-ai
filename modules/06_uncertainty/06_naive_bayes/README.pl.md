[English](README.md) | **Polski**

# Lekcja 6.6 — Naiwny klasyfikator Bayesa

**Opcjonalna** · Wymagania: 6.3 Decyzje przy niepewności (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz klasyfikację jako wnioskowanie: wybór etykiety na podstawie P(etykieta | objawy);
- wyjaśnisz założenie naiwnego klasyfikatora Bayesa i to, co ono pomija;
- nauczysz klasyfikator z danych przez liczenie, z wygładzaniem Laplace’a;
- policzysz rozkład etykiet na logarytmach, tak żeby setki objawów nie dawały zer;
- porównasz klasyfikator z regułą, która zawsze wybiera najczęstszą etykietę, i odróżnisz najbardziej prawdopodobną etykietę od najlepszej decyzji;
- zaimplementujesz uczenie i klasyfikację naiwnym Bayesem.

## Problem

W lekcji 6.2 sieć diagnostyki była gotowa: ktoś narysował zależności i wpisał wszystkie tablice. W prawdziwym magazynie częściej jest inaczej. Serwis ma rejestr napraw: przy każdym robocie zapisano objawy i to, która naprawa okazała się właściwa. Nikt nie zna tablic sieci, ale robotów w rejestrze są tysiące. Czy z takich danych można nauczyć się podpowiadać naprawę?

W tej lekcji rejestr ma 2000 robotów do uczenia i 1000 innych do sprawdzenia. Każdy robot ma cztery objawy (czerwona lampka, wolne ładowanie, wolna jazda, gorący silnik) i etykietę: właściwą naprawę z lekcji 6.3. Etykieta to `wait`, gdy robot jest sprawny, naprawa jego jedynej usterki, gdy ma jedną, albo `full_service`, gdy ma dwie lub więcej. Dane wylosowano raz z sieci diagnostyki i zapisano w `data/robots/`. Dzięki temu możemy porównać klasyfikator z prawdziwą siecią.

## Intuicja

Policz, jak często każda naprawa była właściwa: `wait` w 84% przypadków, `reduce_load` w 9%, `replace_battery` w 4,5% i tak dalej. To prawdopodobieństwa a priori etykiet. Potem policz, jak często przy każdej etykiecie świeciła czerwona lampka. Przy `replace_battery` zdarza się to często, przy `wait` rzadko. Nowy robot ma czerwoną lampkę? Twierdzenie Bayesa z lekcji 6.1 mówi, jak połączyć to, jak częsta jest etykieta, z tym, jak dobrze pasuje do objawu.

Przy kilku objawach naiwny klasyfikator mnoży te dopasowania, jakby objawy były od siebie niezależne. Zwykle tak nie jest, a mimo to klasyfikator często wybiera dobrą etykietę.

## Klasyfikacja jako wnioskowanie

Etykieta *L* jest nieznana, a objawy *s*<sub>1</sub>, …, *s*<sub>*k*</sub> są znane. Klasyfikator wybiera etykietę o największym prawdopodobieństwie przy objawach. Z twierdzenia Bayesa

$$P(L \mid s_1, \dots, s_k) \propto P(L) \cdot P(s_1, \dots, s_k \mid L).$$

Znak ∝ oznacza „proporcjonalne do”: na końcu normalizujemy, jak w lekcji 6.1.

## Założenie naiwnego Bayesa

Pełna tablica P(*s*<sub>1</sub>, …, *s*<sub>*k*</sub> | *L*) ma 2<sup>*k*</sup> wierszy dla każdej etykiety. Przy czterech objawach to 16 wierszy, przy 40 objawach ponad bilion, a na każdy wiersz trzeba by mieć dane. **Naiwny klasyfikator Bayesa** zakłada, że objawy są niezależne przy danej etykiecie:

$$P(s_1, \dots, s_k \mid L) = \prod_{i=1}^{k} P(s_i \mid L).$$

Wtedy na każdą etykietę wystarczy *k* liczb. Jako sieć bayesowska to etykieta z krawędzią do każdego objawu i bez krawędzi między objawami:

```mermaid
flowchart TD
    L["etykieta (naprawa)"] --> A["battery_light_red"]
    L --> B["charging_slow"]
    L --> C["robot_slow"]
    L --> D["motor_hot"]
```

W sieci diagnostyki z lekcji 6.2 to założenie jest fałszywe. Usterka zasilania wywołuje i czerwoną lampkę, i wolną jazdę, a nie pojawia się zawsze, nawet przy zużytej baterii. Przy etykiecie `replace_battery` lampka i wolna jazda nie są więc niezależne: obie zależą od tego, czy wystąpiła usterka zasilania. Do tego etykieta `full_service` łączy różne pary usterek. Eksperyment 3 sprawdza, ile kosztuje to uproszczenie, i oddziela je od skutków małej liczby przykładów.

## Uczenie przez liczenie

Z *n* robotów, wśród których *n*<sub>*L*</sub> ma etykietę *L*:

$$P(L) = \frac{n_L}{n}, \qquad P(s \mid L) = \frac{n_{L,s} + \alpha}{n_L + 2\alpha},$$

gdzie *n*<sub>*L*,*s*</sub> to liczba robotów z etykietą *L*, u których objaw *s* wystąpił. Objaw ma dwie wartości, więc w mianowniku jest 2α. P(brak objawu | *L*) = 1 − P(*s* | *L*).

Bez α (czyli przy α = 0) objaw, który nigdy nie wystąpił przy etykiecie *L*, ma P(*s* | *L*) = 0. Jeden taki objaw u nowego robota wyklucza wtedy etykietę *L* całkowicie, bez względu na pozostałe objawy, choć to tylko przypadek w małej próbie. **Wygładzanie Laplace’a** z α = 1 dodaje każdemu licznikowi po jednym wyimaginowanym robocie z objawem i bez niego. Prawdopodobieństwo nigdy nie jest wtedy równe 0 ani 1, a przy dużej liczbie robotów α prawie nic nie zmienia.

## Logarytmy

Przy wielu objawach iloczyn prawdopodobieństw szybko robi się bardzo mały. Iloczyn 600 czynników równych 0,2 to około 10<sup>−420</sup>, a najmniejsza dodatnia liczba, jaką zapisze typ `float`, to około 5 · 10<sup>−324</sup>, więc wynik staje się zerem. Gdy tak się dzieje przy każdej etykiecie, normalizacja dzieli 0 przez 0. Dlatego zamiast mnożyć, dodajemy logarytmy:

$$\text{wynik}(L) = \log P(L) + \sum_i \log P(s_i \mid L),$$

gdzie dla nieobecnego objawu bierzemy log(1 − P(*s*<sub>*i*</sub> | *L*)). Żeby wrócić do prawdopodobieństw, odejmujemy największy wynik, bierzemy exp i normalizujemy. Odjęcie stałej nie zmienia proporcji, a największy wynik staje się zerem, więc exp nie daje zera dla wszystkich etykiet. Czynnik równy 0 (możliwy przy α = 0) nie ma logarytmu: taka etykieta jest niemożliwa i dostaje prawdopodobieństwo 0. Gdy niemożliwe są wszystkie etykiety, klasyfikator nie ma odpowiedzi.

### Pseudokod

```
funkcja TRAIN(przykłady, α):
    dla każdej etykiety L w kolejności pierwszego wystąpienia:
        P(L) ← (liczba przykładów z L) / (liczba przykładów)
        dla każdego objawu s:
            P(s | L) ← (liczba przykładów z L i s = T + α) / (liczba przykładów z L + 2α)
    zwróć P(·), P(· | ·)

funkcja CLASS-POSTERIOR(P(·), P(· | ·), objawy):
    dla każdej etykiety L:
        czynniki ← [P(L)] + [P(s | L), gdy s = T, albo 1 − P(s | L), gdy s = F]
        wynik[L] ← −∞, jeśli któryś czynnik jest 0, a inaczej suma logarytmów czynników
    m ← największy wynik
    jeśli m = −∞: zgłoś błąd (każda etykieta jest niemożliwa)
    zwróć normalizację exp(wynik[L] − m) po etykietach

funkcja CLASSIFY(P(·), P(· | ·), objawy):
    zwróć etykietę o największym prawdopodobieństwie z CLASS-POSTERIOR (przy remisie pierwszą)
```

Uczenie to jedno przejście po danych. Klasyfikacja jednego robota kosztuje O(*c* · *k*) działań dla *c* etykiet i *k* objawów.

## Trafność i częstość bazowa

**Trafność** to odsetek robotów testowych, którym klasyfikator dał właściwą etykietę. Na naszych danych naiwny Bayes trafia w 90,6% robotów. Brzmi dobrze, ale reguła „zawsze czekaj”, która nic nie liczy, trafia w 84,5%, bo tyle robotów jest sprawnych. Trafność trzeba więc porównywać z najczęstszą etykietą, a do tego sprawdzać osobno rzadkie etykiety. Wśród 155 zepsutych robotów klasyfikator rozpoznaje 46,5%. Najczęściej myli przeciążony silnik z brakiem usterki. Przeciążenie często daje tylko jeden z dwóch swoich objawów, wolną jazdę albo gorący silnik, a jeden objaw nie przeważa tego, że sprawnych robotów jest dużo więcej (eksperyment 1).

## Etykieta a decyzja

Klasyfikator odpowiada na pytanie „co temu robotowi jest?”. Serwis potrzebuje odpowiedzi na inne pytanie: „co z nim zrobić?”. Jak w lekcji 6.3, najlepsza naprawa to ta o największej oczekiwanej użyteczności, a nie naprawa najbardziej prawdopodobnej usterki. Rozkład P(etykieta | objawy) z klasyfikatora wystarczy, żeby ją policzyć. Na robotach testowych naprawa według najbardziej prawdopodobnej etykiety traci średnio 18,4 minuty na robota, a naprawa o największej oczekiwanej użyteczności tylko 9,2 minuty, tyle samo co przy prawdziwym rozkładzie z sieci (eksperyment 4). Tania naprawa, zmniejszenie ładunku, opłaca się nawet wtedy, gdy przeciążenie nie jest najbardziej prawdopodobne.

## Ograniczenia

- **Założenie o niezależności.** Gdy objawy zależą od siebie, klasyfikator liczy ten sam dowód kilka razy i jego prawdopodobieństwa bywają zbyt pewne siebie. Wybór etykiety psuje się rzadziej niż same prawdopodobieństwa: w eksperymencie 3 klasyfikator z dokładnymi liczbami z sieci wybiera inną etykietę niż sieć tylko dla 1,3% robotów testowych.
- **Dane.** Nasze roboty wylosowano z modelu, więc dane są czyste. W prawdziwym rejestrze objawy bywają źle zapisane albo nieznane, a etykieta „właściwa naprawa” sama jest czyjąś oceną.
- **Rzadkie etykiety.** `repair_charger` i `full_service` mają w danych uczących tylko 33 i 11 robotów, więc ich prawdopodobieństwa są oszacowane z niewielu przykładów. Na robotach testowych klasyfikator nie wybiera `repair_charger` ani razu, a `full_service` 7 razy na 1000 (eksperyment 1). Mała liczba przykładów odpowiada też za większość różnic z prawdziwą siecią w eksperymencie 3: przy dokładnych liczbach znika 15 z 24 takich różnic.
- **Ten sam rozkład.** Klasyfikator zakłada, że nowe roboty są takie jak te z rejestru. Gdy zmieni się flota albo sposób pracy, trzeba uczyć go od nowa.

Jeśli zajmujesz się tekstem: naiwny Bayes to klasyczny filtr antyspamowy. Objawami są słowa wiadomości, a etykietami „spam” i „nie spam”. Słów są tysiące, więc logarytmy i wygładzanie są tam niezbędne.

## Prześledź ręcznie

### Przykład rozwiązany: osiem robotów

Osiem robotów z dwoma objawami: `light` (czerwona lampka) i `slow` (wolna jazda). Klasyfikujemy dwa nowe roboty:

<!-- generated:nb-table example=nb_worked lang=pl -->
Roboty uczące:

| Robot | `light` | `slow` | Etykieta |
|---|---|---|---|
| 1 | T | T | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | F | `wait` |
| 6 | F | T | `reduce_load` |
| 7 | F | F | `wait` |
| 8 | F | F | `wait` |

Nowe roboty: (`light` = T, `slow` = T) i (`light` = T, `slow` = F).

Wygładzanie Laplace’a z α = 1: P(objaw | etykieta) = (roboty z objawem + 1) / (roboty z etykietą + 2).

| Etykieta | Roboty | P(etykieta) | z `light` | P(`light` \| etykieta) | z `slow` | P(`slow` \| etykieta) |
|---|---|---|---|---|---|---|
| `replace_battery` | 2 | 0,25 | 2 | (2 + 1) / (2 + 2) = 0,75 | 1 | (1 + 1) / (2 + 2) = 0,5 |
| `reduce_load` | 2 | 0,25 | 0 | (0 + 1) / (2 + 2) = 0,25 | 2 | (2 + 1) / (2 + 2) = 0,75 |
| `wait` | 4 | 0,5 | 0 | (0 + 1) / (4 + 2) ≈ 0,1667 | 0 | (0 + 1) / (4 + 2) ≈ 0,1667 |

**Nowy robot 1:** `light` = T, `slow` = T.

| Etykieta | P(etykieta) · czynniki objawów | Iloczyn | P(etykieta \| objawy) |
|---|---|---|---|
| `replace_battery` | 0,25 · 0,75 · 0,5 | ≈ 0,0938 | ≈ 0,607 |
| `reduce_load` | 0,25 · 0,25 · 0,75 | ≈ 0,0469 | ≈ 0,303 |
| `wait` | 0,5 · 0,1667 · 0,1667 | ≈ 0,0139 | ≈ 0,09 |
| Suma | | ≈ 0,1545 | 1 |

Najbardziej prawdopodobna etykieta: `replace_battery`, P ≈ 0,607.

**Nowy robot 2:** `light` = T, `slow` = F. Brak objawu wnosi 1 − P(objaw | etykieta).

| Etykieta | P(etykieta) · czynniki objawów | Iloczyn | P(etykieta \| objawy) |
|---|---|---|---|
| `replace_battery` | 0,25 · 0,75 · (1 − 0,5) | ≈ 0,0938 | ≈ 0,524 |
| `reduce_load` | 0,25 · 0,25 · (1 − 0,75) | ≈ 0,0156 | ≈ 0,087 |
| `wait` | 0,5 · 0,1667 · (1 − 0,1667) | ≈ 0,0694 | ≈ 0,388 |
| Suma | | ≈ 0,1788 | 1 |

Najbardziej prawdopodobna etykieta: `replace_battery`, P ≈ 0,524.
<!-- /generated -->

Pierwszy nowy robot ma oba objawy. Wymiana baterii wygrywa, bo lampka przy niej jest częsta, a przy pozostałych etykietach rzadka. Drugi robot ma lampkę, ale jeździ normalnie. Brak wolnej jazdy mocno podnosi szansę `wait`, bo sprawne roboty rzadko jeżdżą wolno, a obniża szansę `reduce_load`. Przy wymianie baterii wolna jazda zdarza się w połowie przypadków, więc jej brak niczego tu nie zmienia. Wymiana baterii nadal wygrywa, ale już z prawdopodobieństwem 0,524 zamiast 0,607.

### Twoja kolej

Dziesięć robotów z objawami `light` (czerwona lampka) i `hot` (gorący silnik). Naucz klasyfikator z wygładzaniem α = 1:

<!-- generated:nb-table example=nb_exercise lang=pl show=inputs -->
Roboty uczące:

| Robot | `light` | `hot` | Etykieta |
|---|---|---|---|
| 1 | T | F | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | T | `reduce_load` |
| 6 | F | F | `wait` |
| 7 | T | T | `replace_battery` |
| 8 | F | F | `wait` |
| 9 | F | T | `reduce_load` |
| 10 | F | T | `wait` |

Nowe roboty: (`light` = T, `hot` = T) i (`light` = F, `hot` = T).
<!-- /generated -->

Wpisz w `task.py`:

- `PRIOR_WAIT`: P(`wait`);
- `P_LIGHT_GIVEN_BATTERY`: P(`light` | `replace_battery`);
- `P_HOT_GIVEN_WAIT`: P(`hot` | `wait`);
- `FIRST` i `SECOND`: najbardziej prawdopodobne etykiety pierwszego i drugiego nowego robota.

## Własności

| | Naiwny klasyfikator Bayesa |
|---|---|
| Model | P(*L*) i P(*s* \| *L*) dla każdej etykiety i objawu: *c* · (*k* + 1) liczb |
| Uczenie | liczenie, jedno przejście po danych |
| Klasyfikacja | O(*c* · *k*) działań na robota |
| Wygładzanie | α > 0: żadne prawdopodobieństwo nie jest równe 0 ani 1 |
| Logarytmy | konieczne przy wielu objawach, nie zmieniają wyniku |
| Remis | wygrywa etykieta pierwsza w kolejności pierwszego wystąpienia |
| Założenie | objawy niezależne przy danej etykiecie; zwykle fałszywe, a wybór etykiety często i tak dobry |

## Częste błędy

1. **Brak wygładzania.** `train` liczy zwykłe udziały i pomija α. Objaw, który nie wystąpił przy etykiecie, wyklucza ją wtedy całkowicie.
2. **Wygładzanie tylko w liczniku.** `train` dodaje α w liczniku i tylko α w mianowniku. Objaw ma dwie wartości, więc w mianowniku musi być 2α, inaczej P(*s* | *L*) i P(brak *s* | *L*) nie sumują się do 1.
3. **Pominięte nieobecne objawy.** `class_posterior` mnoży tylko czynniki objawów, które są. Brak objawu też coś mówi: wnosi 1 − P(*s* | *L*).
4. **Zapomniany prior.** `class_posterior` pomija P(*L*). Rzadkie etykiety są wtedy wybierane tak samo chętnie jak częste.
5. **Zwykłe iloczyny.** `class_posterior` mnoży prawdopodobieństwa bez logarytmów. Przy setkach objawów wszystkie iloczyny stają się zerami.
6. **Ostatnia z równych etykiet.** `classify` porównuje przez `>=`, więc przy remisie wygrywa ostatnia z równych etykiet, a nie pierwsza.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Prawdopodobieństwa zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną, a etykiety jako napisy, np. `"wait"`. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `train(examples, alpha=1.0)`: para (`priors`, `likelihoods`). `priors` to słownik {etykieta: P(etykieta)} z etykietami w kolejności pierwszego wystąpienia, a `likelihoods` to słownik {etykieta: {objaw: P(objaw = T | etykieta)}} z wygładzaniem. Bez przykładów funkcja zgłasza `ValueError`;
- `class_posterior(priors, likelihoods, symptoms)`: słownik {etykieta: P(etykieta | objawy)}, liczony na logarytmach. Etykieta z czynnikiem 0 ma prawdopodobieństwo 0, a gdy niemożliwe są wszystkie, funkcja zgłasza `ValueError`;
- `classify(priors, likelihoods, symptoms)`: etykieta o największym prawdopodobieństwie, przy remisie pierwsza w `priors`.

Przykład to para (objawy, etykieta): objawy to słownik {objaw: `True` albo `False`}, a etykieta to napis. Wszystkie przykłady mają te same objawy. Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `train` na trzynastu robotach przy α = 1, 2 i 0, na dziewięciu z nich i na danych z jedną etykietą, w tym kolejność etykiet;
- że wygładzanie daje objawowi, który nigdy nie wystąpił albo wystąpił zawsze, prawdopodobieństwo różne od 0 i 1, oraz że `train` bez przykładów zgłasza błąd;
- `class_posterior` na przykładach, w tym z samymi nieobecnymi objawami i z objawem jednakowo prawdopodobnym przy każdej etykiecie;
- `class_posterior` przy 600 objawach, gdzie zwykłe iloczyny dają zera;
- `class_posterior` przy α = 0: etykiety wykluczone przez jeden objaw i błąd, gdy wykluczone są wszystkie;
- `classify` na przykładach i remis w obu kolejnościach etykiet;
- cały klasyfikator na danych robotów: Twój `train` na 2000 robotach i Twój `classify` na 1000 robotach testowych, robot po robocie, porównane z wersją wzorcową;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.probability.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/06_uncertainty/06_naive_bayes
```

Zacznij od `train`, potem napisz `class_posterior`, a na końcu `classify`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego trafność 90% nie musi oznaczać dobrego klasyfikatora.
- Potrafisz wyjaśnić, dlaczego naprawa o największej oczekiwanej użyteczności traci mniej minut niż naprawa najbardziej prawdopodobnej usterki.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu liczenia.** Liczniki w słownikach, `collections.Counter` i normalizacja przez log-sum-exp dają ten sam wynik. Testy przyjmują wszystkie.
- **Remisów „prawie równych”.** Testy remisu używają etykiet o identycznych liczbach. Na danych robotów żadna kombinacja objawów nie daje dwóch etykiet o prawie równym prawdopodobieństwie, więc każda poprawna wersja wybiera tak samo.
- **Tego, czy dane są dobre.** Dane pochodzą z modelu. Czy klasyfikator nauczony na prawdziwym rejestrze napraw byłby równie dobry, testy nie powiedzą.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czym etykieta różni się od decyzji.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.probability.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Trafność wobec reguły „zawsze czekaj”, trafność na zepsutych robotach i tabela pomyłek.
2. Krzywa uczenia z wygładzaniem i bez niego.
3. Naiwny Bayes a prawdziwa sieć: ile kosztuje założenie o niezależności.
4. Najbardziej prawdopodobna etykieta a naprawa o największej oczekiwanej użyteczności: stracone minuty na robota.
5. Twoja kolej: mniej objawów albo inne α.

## Pytania kontrolne

1. Klasyfikator A ma trafność 90%, a reguła „zawsze czekaj” 84,5%. Klasyfikator B ma trafność 86%, ale rozpoznaje 80% zepsutych robotów. Który jest lepszy dla serwisu? Od czego to zależy?
2. Dlaczego przy α = 0 i małej liczbie robotów klasyfikator często nie ma odpowiedzi? Co się dzieje z tym problemem, gdy robotów przybywa?
3. Objaw `light` i objaw `slow` mają wspólną przyczynę: usterkę zasilania. Co robi z tymi dwoma objawami naiwny klasyfikator, a co prawdziwa sieć? Kiedy to prowadzi do innej etykiety?
4. Dlaczego odjęcie największego wyniku przed exp nie zmienia rozkładu etykiet? Co by się stało bez tego odjęcia przy 600 objawach?
5. Klasyfikator nauczony na rejestrze z jednego magazynu trafia do drugiego, w którym roboty wożą cięższe ładunki. Co może pójść źle? Kto powinien to sprawdzić przed wdrożeniem?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: train</summary>

Przejdź raz po przykładach. W słowniku `counts` licz roboty z każdą etykietą, a w słowniku `true_counts[label][symptom]` roboty z daną etykietą, u których objaw jest `True`. Nową etykietę dodawaj przy pierwszym wystąpieniu, a zwykły słownik zachowa kolejność. Na końcu policz `counts[label] / len(examples)` i `(true_counts[label][s] + alpha) / (counts[label] + 2 * alpha)`.

</details>

<details>
<summary>Podpowiedź 2: class_posterior</summary>

Dla każdej etykiety zbierz czynniki: `prior` oraz `p` albo `1 - p` dla każdego objawu. Jeśli któryś czynnik jest równy 0, wynik etykiety to `-math.inf`, a inaczej suma `math.log` czynników. Weź `top = max(wyniki)`. Jeśli `top == -math.inf`, zgłoś `ValueError`. Policz `math.exp(wynik - top)` dla każdej etykiety i podziel przez sumę.

</details>

<details>
<summary>Podpowiedź 3: classify</summary>

Policz rozkład przez `class_posterior`. Przejdź po etykietach w kolejności `priors` i zmieniaj wybór tylko wtedy, gdy prawdopodobieństwo jest ściśle większe.

</details>

## Co zapamiętać

- Klasyfikacja to wnioskowanie: P(*L* | objawy) ∝ P(*L*) · P(objawy | *L*).
- Naiwny Bayes zakłada niezależność objawów przy danej etykiecie. Założenie bywa fałszywe, ale wybór etykiety często i tak jest dobry.
- Uczenie to liczenie. Wygładzanie Laplace’a chroni przed zerami z małej próby, a logarytmy przed niedomiarem przy wielu objawach.
- Trafność trzeba porównywać z najczęstszą etykietą i sprawdzać osobno na rzadkich etykietach.
- Najbardziej prawdopodobna etykieta to nie to samo co najlepsza decyzja. Rozkład z klasyfikatora wystarcza, żeby policzyć najlepszą decyzję.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/06_uncertainty/06_naive_bayes/](../../../solutions/06_uncertainty/06_naive_bayes/).
- To ostatnia lekcja modułu 6. [Moduł 7](../../07_machine_learning/README.pl.md) zaczyna od uczenia z danych i metody kNN. Wraca do robotów wylosowanych z tej samej sieci, ale opisanych czterema pomiarami zamiast objawów „tak albo nie”.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 12.6 (modele naiwnego Bayesa, klasyfikacja tekstu) i 20.2.2 (uczenie modeli naiwnego Bayesa).
- T. M. Mitchell, *Machine Learning*, McGraw-Hill, 1997, rozdz. 6 (uczenie bayesowskie, naiwny klasyfikator Bayesa).
- P. Domingos, M. Pazzani, „On the optimality of the simple Bayesian classifier under zero-one loss”, *Machine Learning* 29, 1997, s. 103–130.
