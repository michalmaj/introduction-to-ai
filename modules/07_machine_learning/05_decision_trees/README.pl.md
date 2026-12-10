[English](README.md) | **Polski**

# Lekcja 7.5 — Drzewa decyzyjne

**Opcjonalna** · Wymagania: 7.3 Perceptron i mała sieć neuronowa (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- przeczytasz drzewo decyzyjne jako zestaw reguł „jeśli…, to…” i porównasz je z regułami pisanymi ręcznie;
- policzysz entropię w bitach i zysk informacyjny podziału;
- zaimplementujesz zachłanne budowanie drzewa z progami dla cech liczbowych i regułami remisów;
- pokażesz, jak głębokość drzewa prowadzi do przeuczenia;
- zamienisz wyuczone drzewo w reguły technika i ocenisz, co daje, a czego nie daje w porównaniu z kNN.

## Problem

W lekcji 7.2 technik sam napisał reguły: „jeśli silnik jest cieplejszy niż 56 °C i robot jedzie wolniej niż 1,45 m/s, to zmniejsz ładunek”. Progi wziął z doświadczenia. Reguły dało się przeczytać i sprawdzić, ale trafiały rzadziej niż kNN. kNN z kolei trafiał częściej, ale nie umiał powiedzieć, dlaczego.

Czy da się nauczyć reguł z dziennika serwisu? Czyli wybrać pytania i progi tak, żeby jak najlepiej rozdzielały naprawy, i dostać wynik, który technik może przeczytać? To robi drzewo decyzyjne. Dziennik jest ten sam co w lekcjach 7.1–7.2: 2000 robotów z czterema pomiarami i właściwą naprawą.

## Intuicja

Pomyśl o grze w dwadzieścia pytań. Dobry gracz nie pyta najpierw „czy to żyrafa?”, tylko o coś, co dzieli możliwości na dwie podobne części. Drzewo decyzyjne robi to samo z robotami. Najpierw zadaje pytanie o jeden pomiar, które najlepiej rozdziela naprawy, np. „czy silnik ma najwyżej 58 °C?”. Potem osobno dla każdej odpowiedzi szuka kolejnego najlepszego pytania, aż w grupie zostaje jedna naprawa albo kończy się limit pytań.

## Drzewo jako reguły

Drzewo składa się z węzłów dwóch rodzajów:

- **pytanie** (`Split`): „czy pomiar *f* ≤ próg *t*?”. Odpowiedź „tak” prowadzi w lewo, „nie” w prawo;
- **liść** (`Leaf`): odpowiedź, czyli naprawa.

Żeby sklasyfikować robota, zaczynamy od korzenia i idziemy w lewo albo w prawo, aż dojdziemy do liścia. Każda ścieżka od korzenia do liścia to jedna reguła, np. „temperatura > 58,45 i prędkość ≤ 1,425 i napięcie > 23,785, więc `reduce_load`”. To ten sam rodzaj reguły co w lekcji 5.2, tylko progi wybrał algorytm, a nie człowiek.

## Entropia

Żeby wybrać najlepsze pytanie, trzeba zmierzyć, jak bardzo grupa robotów jest „wymieszana”. Taką miarą jest **entropia** Shannona. Jeśli etykiety mają udziały *p*<sub>1</sub>, …, *p*<sub>*m*</sub>, to

$$H = -\sum_{i} p_i \log_2 p_i.$$

Entropię mierzy się w **bitach**. Jedna etykieta w grupie daje H = 0: nie ma czego zgadywać. Dwie etykiety po połowie dają 1 bit, a cztery po ćwierci 2 bity: tyle pytań „tak albo nie” trzeba średnio, żeby poznać etykietę. W dzienniku serwisu 83% robotów ma `wait`, więc entropia wszystkich 2000 etykiet to tylko 0,888 bita, choć etykiet jest pięć (pięć równie częstych dałoby log₂ 5 ≈ 2,32 bita).

## Zysk informacyjny

Pytanie dzieli grupę na lewą część *L* (odpowiedź „tak”) i prawą *R*. **Zysk informacyjny** to spadek entropii po podziale:

$$\text{zysk} = H(\text{całość}) - \left(\frac{|L|}{n} H(L) + \frac{|R|}{n} H(R)\right).$$

Entropie obu części waży się ich udziałem w grupie. Mała, czysta część nie może sama zrobić dobrego podziału, jeśli duża pozostaje wymieszana. Zysk jest zawsze ≥ 0, a równy 0, gdy podział niczego nie porządkuje.

## Progi dla pomiarów

Pomiary są liczbami, więc pytanie „czy *f* ≤ *t*?” ma nieskończenie wiele możliwych progów. Liczą się jednak tylko te, które dzielą roboty inaczej. Wystarczy więc posortować różne wartości pomiaru i wziąć progi w połowie między sąsiednimi wartościami. W przykładzie rozwiązanym niżej prędkości to 1,33, 1,36, 1,38, 1,47, 1,50 i 1,52, więc progi to 1,345, 1,37, 1,425, 1,485 i 1,51. Robot o wartości równej progowi idzie w lewo, bo pytanie brzmi „≤”.

## Zachłanne budowanie

Drzewo buduje się od góry. W każdym węźle wybiera się pytanie o największym zysku i dzieli roboty. Potem ten sam algorytm buduje osobno lewe i prawe poddrzewo. Algorytm nie wraca do wcześniejszych decyzji: jest **zachłanny**, jak wspinaczka z lekcji 4.1, i tak jak ona może utknąć w rozwiązaniu, które nie jest najlepsze.

Reguły, które muszą być ustalone, żeby dwie poprawne implementacje budowały to samo drzewo:

- progi leżą w połowie między kolejnymi różnymi wartościami pomiaru;
- pomiary sprawdza się po kolei, a progi od najmniejszego, i najlepszy podział zmienia się tylko przy ściśle większym zysku: przy równym zysku wygrywa wcześniejszy pomiar, a potem mniejszy próg;
- węzeł staje się liściem, gdy skończył się limit głębokości, wszystkie roboty mają tę samą etykietę albo żaden podział nie ma zysku większego od 0;
- liść dostaje najczęstszą etykietę, a przy remisie tę, która pierwsza pojawia się w danych.

### Pseudokod

```
funkcja BEST-SPLIT(przykłady):
    najlepszy ← brak
    dla każdego pomiaru f, po kolei:
        dla każdego progu t (w połowie między kolejnymi różnymi wartościami f), od najmniejszego:
            g ← ZYSK(przykłady, f, t)
            jeśli g > 0 i (najlepszy = brak albo g > zysk najlepszego): najlepszy ← (f, t, g)
    zwróć najlepszy

funkcja BUILD-TREE(przykłady, głębokość):
    jeśli nie ma przykładów: zgłoś błąd
    jeśli głębokość = 0 albo wszystkie etykiety są równe: zwróć LIŚĆ(najczęstsza etykieta)
    podział ← BEST-SPLIT(przykłady)
    jeśli podział = brak: zwróć LIŚĆ(najczęstsza etykieta)
    (f, t, _) ← podział
    lewe ← przykłady z f ≤ t;  prawe ← przykłady z f > t
    zwróć PYTANIE(f, t, BUILD-TREE(lewe, głębokość − 1), BUILD-TREE(prawe, głębokość − 1))
```

Taki `best_split` liczy entropię od nowa dla każdego progu. Na 300 robotach drzewo o głębokości 4 powstaje i tak w setnych częściach sekundy. Na całym dzienniku notebook używa szybszej wersji z pakietu kursu: sortuje każdy pomiar raz na węzeł i przesuwa roboty kolejno z prawej części do lewej, aktualizując liczności etykiet.

## Głębokość a przeuczenie

Każde pytanie dzieli roboty na mniejsze grupy. Głębokie drzewo potrafi więc wydzielić każdego robota osobno, także tego z błędnym albo nietypowym pomiarem. Na dzienniku serwisu (eksperyment 2):

| Głębokość | 1 | 3 | 6 | 10 | 15 | bez limitu |
|---|---|---|---|---|---|---|
| liście | 2 | 8 | 44 | 136 | 180 | 182 |
| trafność na dzienniku uczącym | 88,4% | 91,5% | 94,3% | 98,0% | 99,9% | 100% |
| trafność na robotach testowych | 88,0% | 88,9% | 91,5% | 90,0% | 89,6% | 89,5% |

Pełne drzewo trafia w każdego robota uczącego, jak 1-NN w lekcji 7.2, a na nowych robotach wypada gorzej niż drzewo o głębokości 6. Głębokość to parametr, który wybiera się walidacją, jak *k* w kNN.

W drzewie o głębokości 3 z eksperymentu 1 (300 robotów) pytanie `speed <= 1.385` prowadzi do dwóch liści z tą samą naprawą `wait`. Zysk informacyjny mierzy, o ile podział porządkuje etykiety, a nie, czy zmienia odpowiedź. Taki podział zmienia proporcje (po jednej stronie jest więcej usterek niż po drugiej), więc ma zysk, choć większość po obu stronach to wciąż `wait`. Głębsze pytania mogą z tego skorzystać.

## Drzewo jako reguły technika

Ścieżki drzewa można zapisać w formacie technika z lekcji 7.2. Każde pytanie daje dwie obserwacje (`<=` i `>`), a każdy liść, który nie jest `wait`, daje regułę. Drzewo o głębokości 3 wyuczone z całego dziennika ma cztery takie reguły:

```
motor_temp_at_most_58_45 & speed_at_most_1_385 & voltage_at_most_24_47 => replace_battery
motor_temp_above_58_45 & speed_at_most_1_425 & voltage_at_most_23_785 => full_service
motor_temp_above_58_45 & speed_at_most_1_425 & voltage_above_23_785 => reduce_load
motor_temp_above_58_45 & speed_above_1_425 & motor_temp_above_67_65 => reduce_load
```

Wnioskowanie w przód z modułu 5 daje dla każdego robota testowego tę samą naprawę co drzewo (eksperyment 3). Trzecia reguła to prawie reguła technika „gorący i wolny, więc zmniejsz ładunek”, tylko z progami 58,45 °C i 1,425 m/s zamiast 56 °C i 1,45 m/s. Druga przypomina jego regułę pełnego serwisu: gorący, wolny i z niskim napięciem.

Na robotach testowych (eksperyment 4):

| | Drzewo, głębokość 6 | Reguły technika | kNN, *k* = 15 |
|---|---|---|---|
| trafność | 91,5% | 88,7% | 92,1% |
| zepsute roboty rozpoznane | 56,8% | 51,9% | 58,6% |
| sprawne roboty wysłane do naprawy | 15 z 838 | 35 z 838 | 12 z 838 |
| `full_service` rozpoznane | 1 z 6 | 5 z 6 | 0 z 6 |

Drzewo jest prawie tak trafne jak kNN, a do tego można je przeczytać i sprawdzić jak reguły technika. Rzadkich przypadków nie łapie lepiej: w dzienniku jest tylko 17 robotów z pełnym serwisem, za mało, żeby zachłanne pytania je wydzieliły. Technik po prostu wiedział, że dwie usterki naraz to pełny serwis.

## Ograniczenia

- **Zachłanność.** Najlepsze pierwsze pytanie nie musi prowadzić do najlepszego drzewa. Dla XOR z lekcji 7.3 żadne pojedyncze pytanie nie ma zysku, choć dwa pytania razem rozdzielają punkty bezbłędnie, więc zachłanne drzewo w ogóle nie zacznie.
- **Pytania o jeden pomiar.** Granice drzewa są równoległe do osi. Granica ukośna, np. „temperatura minus 50 razy prędkość”, wymaga wielu schodków.
- **Niestabilność.** Przy małej liczbie robotów inny wybór kilku przykładów potrafi zmienić pierwsze pytanie, a z nim całe drzewo.
- **Prawie równe zyski.** Gdy dwa podziały mają matematycznie ten sam zysk, kolejność dodawania liczb może rozstrzygnąć remis inaczej w dwóch poprawnych programach. Dlatego testy używają danych, w których najlepszy podział wygrywa wyraźnie.

## Prześledź ręcznie

### Przykład rozwiązany: sześć robotów

Sześć robotów z prędkością i czasem ładowania. Porównujemy dwa pytania:

<!-- generated:split-table example=split_worked lang=pl -->
| Robot | `speed` | `charge_minutes` | Etykieta |
|---|---|---|---|
| 1 | 1,5 | 58 | `wait` |
| 2 | 1,38 | 104 | `repair_charger` |
| 3 | 1,47 | 62 | `wait` |
| 4 | 1,33 | 96 | `repair_charger` |
| 5 | 1,52 | 66 | `wait` |
| 6 | 1,36 | 60 | `replace_battery` |

Podziały do porównania: `speed` ≤ 1,425 i `charge_minutes` ≤ 81.

W węźle jest 6 robotów: `wait` 3, `repair_charger` 2, `replace_battery` 1. H = −(3/6 · log₂ 3/6 + 2/6 · log₂ 2/6 + 1/6 · log₂ 1/6) ≈ 1,4591.

| Podział | Lewa strona (≤) | H lewej | Prawa strona (>) | H prawej | Średnia ważona | Zysk |
|---|---|---|---|---|---|---|
| `speed` ≤ 1,425 | `repair_charger` 2, `replace_battery` 1 | ≈ 0,9183 | `wait` 3 | 0 | 3/6 · 0,9183 + 3/6 · 0 ≈ 0,4591 | 1 |
| `charge_minutes` ≤ 81 | `wait` 3, `replace_battery` 1 | ≈ 0,8113 | `repair_charger` 2 | 0 | 4/6 · 0,8113 + 2/6 · 0 ≈ 0,5409 | ≈ 0,9183 |

Większy zysk ma podział `speed` ≤ 1,425.
<!-- /generated -->

Pytanie o prędkość oddziela trzy sprawne roboty od trzech zepsutych, więc prawa część jest czysta, a lewa ma tylko usterki ładowarki i baterii. Pytanie o czas ładowania wydziela czysto dwie zepsute ładowarki, ale zostawia wymieszaną większą część. Prędkość wygrywa: zysk 1 bit wobec 0,918.

### Twoja kolej

Osiem robotów z temperaturą silnika i napięciem baterii:

<!-- generated:split-table example=split_exercise lang=pl show=inputs -->
| Robot | `motor_temp` | `voltage` | Etykieta |
|---|---|---|---|
| 1 | 45 | 25,2 | `wait` |
| 2 | 62 | 25 | `reduce_load` |
| 3 | 48 | 24 | `replace_battery` |
| 4 | 64 | 25,1 | `reduce_load` |
| 5 | 44 | 25,3 | `wait` |
| 6 | 50 | 24,1 | `replace_battery` |
| 7 | 47 | 25 | `wait` |
| 8 | 63 | 24,9 | `wait` |

Podziały do porównania: `motor_temp` ≤ 56 i `voltage` ≤ 24,5.
<!-- /generated -->

Wpisz w `task.py`:

- `ENTROPY_ROOT`: entropię ośmiu etykiet w bitach;
- `GAIN_TEMP`: zysk podziału `motor_temp` ≤ 56;
- `GAIN_VOLTAGE`: zysk podziału `voltage` ≤ 24,5;
- `BEST_FEATURE`: nazwę pomiaru w lepszym z tych dwóch podziałów, np. `"speed"`.

## Własności

| | Drzewo decyzyjne |
|---|---|
| Model | pytania o progi pojedynczych pomiarów i naprawy w liściach |
| Uczenie | zachłanne: w każdym węźle podział o największym zysku informacyjnym |
| Odpowiedź | jedna ścieżka od korzenia do liścia, najwyżej tyle pytań, ile wynosi głębokość |
| Wyjaśnienie | ścieżka to reguła, którą można przeczytać i zapisać w formacie technika |
| Skala pomiarów | bez znaczenia: pytania dotyczą jednego pomiaru, standaryzacja niepotrzebna |
| Przeuczenie | rośnie z głębokością; głębokość wybiera się walidacją |
| Remisy | wcześniejszy pomiar, mniejszy próg; w liściu etykieta pierwsza w danych |

## Częste błędy

1. **Naty zamiast bitów.** `entropy` używa `math.log` zamiast `math.log2`. Dwie równe etykiety dają wtedy 0,693 zamiast 1.
2. **Części bez wag.** `information_gain` bierze zwykłą średnią entropii obu części, a nie średnią ważoną ich wielkością.
3. **Próg na wartości.** `best_split` stawia próg na wartości pomiaru zamiast w połowie do następnej. Roboty z dziennika dzielą się tak samo, ale nowy robot między tymi wartościami trafia na drugą stronę.
4. **Ostatni z równych podziałów.** `best_split` zmienia najlepszy podział także przy równym zysku, więc wygrywa ostatni, a nie wcześniejszy pomiar i mniejszy próg.
5. **Brak limitu głębokości.** `build_tree` rośnie, aż liście są czyste, i nie patrzy na `max_depth`.
6. **Remis rozstrzygany nazwą.** Przy równej liczbie robotów liść wybiera etykietę pierwszą w alfabecie, a nie tę, która pierwsza pojawia się w danych.
7. **Podział bez zysku.** `best_split` zwraca `None` tylko wtedy, gdy wszystkie etykiety są równe, a poza tym oddaje najlepszy podział, nawet z zyskiem 0. Dla XOR drzewo zadaje wtedy pytania, które niczego nie porządkują, zamiast zwrócić liść.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną, a pomiar jako napis z jego nazwą. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje według pseudokodu:

- `entropy(labels)`: entropia w bitach, 0,0 dla pustej listy;
- `information_gain(examples, feature, threshold)`: zysk podziału na `features[feature] <= threshold` i resztę;
- `best_split(examples)`: trójka (pomiar, próg, zysk) z regułami remisów albo `None`, gdy żaden podział nie ma zysku większego od 0;
- `build_tree(examples, max_depth)`: `Leaf` albo `Split` z `introai.learning.tree`, budowane zachłannie. Bez przykładów funkcja zgłasza `ValueError`.

Przykład to para (pomiary, etykieta), jak w lekcji 7.1. Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `entropy` na przykładach (jedna etykieta, połowy, ćwiartki, pusta lista) i na 2000 robotach z dziennika;
- `information_gain` na przykładach, w tym robota dokładnie na progu i podział, który niczego nie dzieli;
- `best_split` na przykładach i na czterech podzbiorach dziennika, w których najlepszy podział wygrywa wyraźnie, w porównaniu z wersją wzorcową;
- remisy w `best_split`: dwa identyczne pomiary, równe zyski dwóch progów i ten sam podział przez dwa pomiary;
- że `best_split` zwraca `None`, gdy nie ma czego dzielić albo żaden podział nie ma zysku (XOR);
- `build_tree` dla głębokości 0–3 na przykładach i 1–3 na dwóch podzbiorach dziennika, remisy w liściach, XOR i błąd bez przykładów;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/05_decision_trees
```

Zacznij od `entropy`, potem napisz `information_gain` i `best_split`, a na końcu `build_tree`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego pełne drzewo ma 100% na danych uczących, a mniej na nowych robotach.
- Potrafisz przeczytać ścieżkę drzewa jako regułę i porównać ją z regułą technika.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Prawie równych zysków na danych z dziennika.** Gdy dwa podziały mają matematycznie ten sam zysk, Twoja kolejność dodawania może rozstrzygnąć remis inaczej niż wersja wzorcowa. Testy na dzienniku używają tylko węzłów, w których najlepszy podział wygrywa wyraźnie, a reguły remisów sprawdzają na danych, w których remis jest dokładny.
- **Szybkości.** Liczenie entropii od nowa dla każdego progu i przesuwanie robotów między częściami dają to samo drzewo. Testy przyjmują oba sposoby.
- **Doboru głębokości.** Testy porównują drzewo z wersją wzorcową dla podanej głębokości. To, która głębokość działa najlepiej na nowych robotach, pokazuje dopiero eksperyment 2.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego zachłanne drzewo nie radzi sobie z XOR.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Pierwsze pytanie i drzewo o głębokości 3 z Twoich funkcji, na 300 robotach.
2. Głębokość a trafność na dzienniku uczącym i na robotach testowych.
3. Drzewo jako reguły technika: te same odpowiedzi i uzasadnienie dla jednego robota.
4. Drzewo, technik i kNN obok siebie.
5. Twoja kolej: inna głębokość albo mniej pomiarów.

## Pytania kontrolne

1. Entropia etykiet 2000 robotów to 0,888 bita, choć napraw jest pięć. Dlaczego tak mało? Ile wynosiłaby, gdyby wszystkie pięć napraw było równie częstych?
2. W drzewie z eksperymentu 1 pytanie `speed <= 1.385` prowadzi do dwóch liści z `wait`. Dlaczego algorytm je wybrał, skoro odpowiedź się nie zmienia?
3. Pełne drzewo ma 100% na dzienniku uczącym i 89,5% na robotach testowych, a drzewo o głębokości 6 ma 91,5%. Wyjaśnij tę różnicę. Jak wybrałbyś głębokość uczciwie?
4. Drzewo o głębokości 6 jest prawie tak trafne jak kNN (91,5% wobec 92,1%), ale rozpoznaje tylko 1 z 6 robotów z pełnym serwisem, a technik 5. Co drzewo daje serwisowi, czego nie daje kNN? Którego rozwiązania byś użył?
5. Dla danych XOR z lekcji 7.3 (dwa wejścia 0 i 1) żaden pojedynczy podział nie ma zysku większego od 0. Co zwróci `build_tree` z dowolnym limitem głębokości? Co to mówi o zachłannym budowaniu?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: entropy i information_gain</summary>

W `entropy` najpierw obsłuż pustą listę. Policz etykiety w słowniku, potem dodaj `-(c / n) * math.log2(c / n)` dla każdej liczności `c`. W `information_gain` zbuduj listy etykiet `left` (pomiar ≤ próg) i `right`, policz entropię całości i odejmij `len(left) / n * entropy(left) + len(right) / n * entropy(right)`.

</details>

<details>
<summary>Podpowiedź 2: best_split</summary>

Dla każdego pomiaru `f` weź `sorted({features[f] for features, _ in examples})`. Dla każdej pary sąsiednich wartości `a, b` próg to `(a + b) / 2`. Pamiętaj najlepszą trójkę i zmieniaj ją tylko przy zysku większym od 0 i ściśle większym od dotychczasowego.

</details>

<details>
<summary>Podpowiedź 3: build_tree</summary>

Najpierw sprawdź pustą listę i trzy warunki liścia. Najczęstszą etykietę z remisem do pierwszej w danych znajdziesz tak: policz liczności, weź największą i przejdź po etykietach w kolejności przykładów, zwracając pierwszą z tą licznością. Potem podziel przykłady i wywołaj `build_tree` dla obu części z `max_depth - 1`.

</details>

## Co zapamiętać

- Drzewo decyzyjne to pytania o progi pojedynczych pomiarów; każda ścieżka to reguła.
- Entropia mierzy w bitach, jak bardzo etykiety są wymieszane; zysk informacyjny to jej spadek po podziale, z wagami części.
- Drzewo buduje się zachłannie, od góry. Głębokie drzewo się przeucza, więc głębokość wybiera się walidacją.
- Wyuczone drzewo można zapisać jako reguły technika: jest prawie tak trafne jak kNN i da się je przeczytać, ale rzadkie przypadki wciąż lepiej zna człowiek.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/05_decision_trees/](../../../solutions/07_machine_learning/05_decision_trees/).
- [Lekcja 7.6](../06_linear_regression/README.pl.md) przewiduje liczbę zamiast etykiety, a [lekcja 7.7](../07_neuroevolution/README.pl.md) uczy klasyfikator napraw wprost na straconych minutach.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 19.3 (uczenie drzew decyzyjnych).
- J. R. Quinlan, „Induction of decision trees”, *Machine Learning* 1(1), 1986, s. 81–106.
- L. Breiman, J. Friedman, R. Olshen, C. Stone, *Classification and Regression Trees*, Wadsworth, 1984.
- C. E. Shannon, „A mathematical theory of communication”, *Bell System Technical Journal* 27, 1948, s. 379–423 i 623–656.
