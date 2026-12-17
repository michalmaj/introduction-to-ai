[English](README.md) | **Polski**

# Lekcja 4.7 — Krytycznie o „zoo metafor”

**Opcjonalna** · Wymagania: 4.4 Optymalizacja rojem cząstek (PSO) (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz krytykę metod optymalizacji opartych na metaforze i wskażesz, czego w nich brakuje;
- przepiszesz „nowy” algorytm na standardową notację i sprawdzisz, co w nim naprawdę nowego;
- policzysz ręcznie twierdzenie no free lunch na najmniejszym przykładzie i powiesz, czego ono nie mówi;
- zaplanujesz uczciwe porównanie dwóch metod: ten sam budżet, wiele ziaren, cały rozkład wyników i usuwanie składników po kolei.

## Problem

Dostawca oprogramowania dla magazynów proponuje nową metodę: **optymalizację stadem wózków widłowych** (*forklift herd optimization*, FHO). Według jego materiałów stado wózków szuka najlepszego miejsca na hali tak, jak robią to doświadczeni magazynierzy: każdy wózek ma swój rozpęd, pamięta swoje ulubione miejsce i słucha sygnału dyspozytora. Do tego „zmęczone” wózki co jakiś czas jadą na ładowanie i wracają w losowe miejsce. Dołączony artykuł podaje, że na funkcji Rastrigina w 10 wymiarach FHO pokonało PSO: najlepszy wynik 3,98 wobec 4,01, mediana z 7 uruchomień 6,07 wobec 6,97.

Czy warto kupić FHO zamiast PSO z lekcji 4.4? Tej lekcji nie interesuje, czy metafora jest ładna. Interesuje ją, co metoda naprawdę robi i czy dowody jej przewagi coś znaczą.

**FHO nie istnieje.** Wymyśliliśmy je na potrzeby tej lekcji, razem z artykułem. Liczby z artykułu są jednak prawdziwe: to wyniki pierwszych 7 ziaren, a spośród kilku sprawdzonych okresów ładowania wybraliśmy ten, przy którym FHO wygrywało z PSO i najlepszym wynikiem, i medianą. Właśnie tak nieostrożny autor sam siebie wprowadza w błąd.

## Intuicja

Algorytmy z lekcji 4.1–4.4 miały swoje metafory: wyżarzanie metalu, ewolucję, mrówki, stado ptaków. Metafora pomogła je wymyślić i łatwiej je zapamiętać. Ocenia się je jednak tak samo jak każdą inną metodę: na problemie, przy tym samym budżecie i na wielu uruchomieniach.

Po sukcesie tych metod pojawiły się setki kolejnych, nazwanych od nietoperzy, świetlików, szarych wilków, wielorybów, kropli wody i harmonii muzycznej. Badacze, którzy je przeanalizowali, zauważyli, że wiele z nich to stare pomysły w nowych słowach. Ta lekcja pokazuje, jak to sprawdzić samodzielnie.

## Model formalny

### Zoo metafor

Sörensen (2015) opisał zjawisko wprost: kolejne „nowe” metaheurystyki opisuje się słownictwem metafory zamiast językiem optymalizacji. Przez to trudno zauważyć, że metoda niczym się nie różni od znanych wcześniej. Przykłady z literatury:

- Weyland (2010) przeanalizował *harmony search* i porównał je ze strategiami ewolucyjnymi, znanymi od lat 60. Tytuł jego pracy mówi, że społeczność badawczą zwiodła „nowa” metodologia;
- Camacho-Villalón, Dorigo i Stützle (2023) rozebrali sześć algorytmów nazwanych od zwierząt: szarych wilków, ćmy i płomienia, wieloryba, świetlika, nietoperza i mrówkolwa. Pięć z nich korzysta z pomysłów PSO, a mrówkolew ze strategii ewolucyjnych. Wcześniej (2020) pokazali to samo dla wilków, świetlików i nietoperzy;
- Aranha i współautorzy (2022) ogłosili w czasopiśmie *Swarm Intelligence*, że prace o nowych metodach opartych na metaforze muszą używać standardowej terminologii, pokazać użyteczną nowość, uzasadnić metaforę naukowo i uczciwie porównać metodę z najlepszymi znanymi.

Metafora sama w sobie nie jest błędem: ACO i PSO też mają metafory. Problem zaczyna się, gdy metafora zastępuje opis metody i dowód, że działa.

### Jak rozebrać „nowy” algorytm

1. Przepisz każdy wzór, zamieniając słowa metafory na standardowe symbole.
2. Porównaj wynik ze znanymi metodami. Co zostało, gdy usuniesz słowa?
3. Dla każdego składnika, który naprawdę jest nowy, zmierz, ile daje: porównaj metodę z nim i bez niego.

Tak wygląda FHO w słowach jego autorów. Każdy wózek ma położenie *L*, rozpęd *M* i ulubione miejsce *F*, czyli najlepsze miejsce, w jakim był. Dyspozytor nadaje sygnał *D*, najlepsze miejsce całego stada. W każdej zmianie wózek losuje dwa nastroje kierowcy, *μ*<sub>1</sub> i *μ*<sub>2</sub>, po jednej liczbie z [0, 1) dla każdej osi, i zmienia rozpęd:

*M* ← zmęczenie · *M* + 2κ · *μ*<sub>1</sub> · (*F* − *L*) + 2κ · *μ*<sub>2</sub> · (*D* − *L*),  zmęczenie = 0,7298, κ = 0,74809.

Potem jedzie: *L* ← *L* + *M*, a wózek, który dojedzie do ściany, przy niej staje. Co 20 zmian wózek z najgorszym ulubionym miejscem jedzie na ładowanie: dostaje losowe położenie i zerowy rozpęd, zapomina ulubione miejsce, a nowe położenie zostaje ocenione.

W ćwiczeniu 2 przepiszesz te wzory na notację PSO z lekcji 4.4.

### No free lunch

Wolpert i Macready (1997) udowodnili twierdzenie, które często się przywołuje i często źle rozumie. Weźmy skończony zbiór punktów i skończony zbiór wartości. Funkcja przypisuje każdemu punktowi wartość, a algorytm ocenia punkty po kolei, nie powtarzając żadnego. Jego wynik po *m* ocenach to najlepsza wartość, jaką widział. **Uśrednione po wszystkich możliwych funkcjach wszystkie takie algorytmy mają ten sam wynik**, także algorytmy, które wybierają kolejny punkt na podstawie tego, co już zobaczyły.

Dlaczego? Wśród wszystkich funkcji każdy ciąg wartości pojawia się w ocenianych punktach równie często, niezależnie od tego, które punkty algorytm wybierze. Wybór punktów zmienia tylko to, na których funkcjach algorytm ma szczęście, a nie na ilu.

Czego twierdzenie **nie** mówi:

- Nie mówi, że na Twoim problemie wszystkie metody są równie dobre. Prawdziwe problemy to nie „wszystkie funkcje”: trasy, harmonogramy i hale mają strukturę, na przykład bliskie rozwiązania mają podobny koszt. Właśnie dlatego rój z lekcji 4.4 był na funkcji Rastrigina w 10 wymiarach wielokrotnie lepszy od przeszukiwania losowego (najlepsze koszty 4,0–15,9 wobec 64,8–89,7).
- Nie mówi, że nie warto szukać lepszych metod. Mówi, że przewaga metody pochodzi z dopasowania do klasy problemów, a nie z niej samej.
- Działa w obie strony: metoda, która jest lepsza na jednej klasie funkcji, musi być gorsza na innej.

Schumacher, Vose i Whitley (2001) podali dokładny warunek: równość zachodzi na zbiorze funkcji wtedy i tylko wtedy, gdy zbiór jest **zamknięty na permutacje**, czyli razem z każdą funkcją zawiera wszystkie jej wersje z poprzestawianymi punktami. Funkcje z dokładnie jednym zerem są takim zbiorem, a funkcje gładkie (sąsiednie punkty różnią się o co najwyżej 1) nie są, bo przestawienie punktów psuje gładkość. W eksperymencie 1 zobaczysz, co to oznacza w liczbach.

Za tym, że FHO jest lepsze od PSO, nie przemawia więc nic poza danymi z eksperymentu. Twierdzenie mówi tylko tyle, że takiej przewagi nie da się zagwarantować z góry.

### Uczciwa ocena metody

- **Ten sam budżet.** Porównuj metody przy tej samej liczbie ocen funkcji kosztu, a nie tej samej liczbie iteracji. FHO ocenia dodatkowo każdy wózek po ładowaniu.
- **Wiele ziaren.** Metody losowe dają różne wyniki przy różnych ziarnach. Siedem uruchomień to za mało, żeby odróżnić przewagę od przypadku.
- **Cały rozkład.** Pokazuj wszystkie wyniki albo przynajmniej medianę i rozrzut. Najlepszy z kilku wyników mówi, co się zdarza w najlepszym razie, a nie czego się spodziewać.
- **Ten sam wysiłek strojenia.** Jeśli nowa metoda dostała kilka prób różnych parametrów, stara też powinna je dostać. Każde ustawienie, które sprawdzono, należy zgłosić.
- **Usuwanie składników po kolei.** Gdy metoda składa się ze znanej części i nowego dodatku, porównaj ją z wersją bez dodatku. Tak samo w lekcji opcjonalnej 4.6 usuwa się po kolei reguły boidów.

## Ograniczenia

- **No free lunch mówi o średniej po wszystkich funkcjach.** Nie mówi nic o konkretnym problemie. Na danej klasie problemów jedna metoda może być wyraźnie lepsza od innej.
- **Przepisanie metody na standardową notację wymaga jej zrozumienia.** Gdy opis jest niejasny, trudno ustalić, co w metodzie jest nowe.
- **Uczciwe porównanie dużo kosztuje.** Wiele ziaren, ten sam budżet ocen i ten sam wysiłek strojenia to dużo obliczeń. Mały eksperyment może wskazać zwycięzcę przypadkiem.

## Prześledź ręcznie

### Przykład rozwiązany

Trzy punkty, każdy z wartością 0 albo 1, i budżet dwóch ocen. Funkcji jest 2<sup>3</sup> = 8: zapisujemy je jako *f*(1) *f*(2) *f*(3), od 000 do 111. Algorytm „3, potem 2” ocenia najpierw punkt 3, potem punkt 2, a jego wynik to mniejsza z dwóch wartości. Funkcje niemalejące to te, których wartości od lewej do prawej nigdy nie spadają.

<!-- generated:nfl-table example=nfl_worked lang=pl -->
Punkty 1, 2, 3, wartości 0 albo 1 (mniejsza jest lepsza), dwie oceny.

| f(1) f(2) f(3) | Niemalejąca? | „3, potem 2” |
|---|---|---|
| 0 0 0 | tak | 0 |
| 0 0 1 | tak | 0 |
| 0 1 0 | nie | 0 |
| 0 1 1 | tak | 1 |
| 1 0 0 | nie | 0 |
| 1 0 1 | nie | 0 |
| 1 1 0 | nie | 0 |
| 1 1 1 | tak | 1 |

- Średnia najlepszej wartości po wszystkich 8 funkcjach: „3, potem 2” 2/8 = 0,25.
- Średnia po 4 funkcjach niemalejących: „3, potem 2” 2/4 = 0,5.
<!-- /generated -->

Wynik 1 wypada tylko tam, gdzie oba oceniane punkty mają wartość 1: na 2 funkcjach z 8. Na funkcjach niemalejących ten sam algorytm wypada gorzej, bo patrzy tam, gdzie wartości są największe.

### Twoja kolej

**Ćwiczenie 1.** Te same funkcje i dwa inne algorytmy: „1, potem 2” i „1, potem 3”.

<!-- generated:nfl-table example=nfl_exercise lang=pl show=inputs -->
Punkty 1, 2, 3, wartości 0 albo 1 (mniejsza jest lepsza), dwie oceny.

| f(1) f(2) f(3) |
|---|
| 0 0 0 |
| 0 0 1 |
| 0 1 0 |
| 0 1 1 |
| 1 0 0 |
| 1 0 1 |
| 1 1 0 |
| 1 1 1 |
<!-- /generated -->

Wpisz w `task.py`:

- `BEST_LEFT` i `BEST_JUMP`: wynik każdego algorytmu na każdej z 8 funkcji, w kolejności z tabeli;
- `MEANS_ALL`: średni wynik każdego algorytmu po wszystkich 8 funkcjach;
- `MEANS_DECREASING`: średni wynik po funkcjach nierosnących, czyli takich, że *f*(1) ≥ *f*(2) ≥ *f*(3).

**Ćwiczenie 2.** Przepisz FHO na notację PSO z lekcji 4.4. W `FHO_AS_PSO` wpisz przy każdym pojęciu FHO symbol PSO, któremu odpowiada: `"x"`, `"v"`, `"p"`, `"g"`, `"w"`, `"c1"`, `"c2"`, `"r1"` albo `"r2"`. W `TWO_KAPPA` wpisz liczbę, która w FHO pełni rolę *c*<sub>1</sub> i *c*<sub>2</sub>.

## Częste błędy

1. **Szukanie zwycięzcy na wszystkich funkcjach.** Średnie po wszystkich funkcjach różnią się dla dwóch algorytmów. Dla algorytmów, które nie powtarzają punktów, to niemożliwe: na tym polega no free lunch.
2. **Punkt, którego algorytm nie ocenił.** Wynik „1, potem 2” jest liczony z wartości w punkcie 3. Algorytm zna tylko wartości w punktach, które ocenił.
3. **Przepisana tabela.** Tabela „1, potem 3” jest kopią tabeli „1, potem 2”. Algorytmy oceniają różne punkty, więc przegrywają na różnych funkcjach.
4. **Pomylone klasy.** Średnie po funkcjach nierosnących są liczone po niemalejących. To dwie różne klasy i średnie na nich są różne.
5. **Czyje najlepsze miejsce.** Ulubione miejsce i sygnał dyspozytora są zamienione. Ulubione miejsce to najlepsze miejsce samego wózka (*p*), a sygnał to najlepsze miejsce całego stada (*g*).
6. **Połowa stałej.** W `TWO_KAPPA` wpisane jest κ = 0,74809. Nastrój mnoży 2κ, nie κ.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: no free lunch i rozbiór FHO

Wypełnij w `task.py` stałe z obu ćwiczeń sekcji „Twoja kolej”. Średnie możesz wpisać jako liczby dziesiętne albo ułamki (`Fraction`); test przyjmuje je z dokładnością do 0,005.

Ta lekcja nie ma części B. Notebook robi pełne wersje obu ćwiczeń: wylicza no free lunch na 16 384 funkcjach i porównuje FHO z Twoim PSO z lekcji 4.4.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/07_metaphor_zoo
```

Każda stała ma osobny test. Gdy coś się nie zgadza, test podaje tylko, ile pozycji jest błędnych, a nie które.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego średnie po wszystkich funkcjach wyszły równe, a po funkcjach nierosnących różne.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Uzasadnień.** Test sprawdza tylko wartości. Czy rozumiesz, *dlaczego* tak jest, sprawdzisz w pytaniach kontrolnych.
- **Wniosków z eksperymentów.** Interpretację wyników porównaj z odpowiedziami w rozwiązaniach.
- **Oceny ładowania w FHO.** Czy ładowanie pomaga, rozstrzyga notebook, nie test.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Czy trzy różne algorytmy mają tę samą średnią na wszystkich 16 384 funkcjach? A na funkcjach gładkich i na funkcjach z jednym zerem?
2. Czy FHO bez ładowania daje te same liczby co PSO?
3. Co pokazuje wymyślony artykuł, a co 20 ziaren?
4. Ile ocen zużywa FHO, a ile PSO?
5. Twoja kolej: czy ładowanie pomaga przy rozmieszczaniu stacji ładowania?

## Pytania kontrolne

1. Według twierdzenia no free lunch, uśrednione po wszystkich funkcjach, wszystkie algorytmy są równe. Dlaczego mimo to w lekcji 4.4 rój był na funkcji Rastrigina w 10 wymiarach wielokrotnie lepszy od przeszukiwania losowego?
2. Na funkcjach gładkich lepsza okazała się kolejność rozproszona niż przeszukiwanie lokalne. Dlaczego?
3. Ktoś pokazuje, że jego metoda wygrała w 7 uruchomieniach na 7. Jakie pytania mu zadasz, zanim w to uwierzysz?
4. Co wnosi ładowanie wózków w FHO? Jak zaprojektować eksperyment, który to rozstrzygnie?
5. Mrówki w ACO, a jeśli znasz lekcję 4.6, także stado boidów, to też metafory. Czym różni się ich użycie od FHO?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: tabela wyników</summary>

Dla funkcji 010 algorytm „1, potem 3” widzi *f*(1) = 0 i *f*(3) = 0, więc jego wynik to 0. Algorytm „1, potem 2” widzi 0 i 1, więc też 0. Wynik 1 wypada tylko wtedy, gdy oba oceniane punkty mają wartość 1.

</details>

<details>
<summary>Podpowiedź 2: funkcje nierosnące</summary>

Wypisz funkcje, w których wartości od lewej do prawej nigdy nie rosną. Są cztery: 000, 100, 110 i 111. Średnią licz tylko po nich.

</details>

<details>
<summary>Podpowiedź 3: rozbiór FHO</summary>

Napisz wzór na rozpęd FHO pod wzorem na prędkość PSO, *v* ← *w* · *v* + *c*<sub>1</sub> · *r*<sub>1</sub> · (*p* − *x*) + *c*<sub>2</sub> · *r*<sub>2</sub> · (*g* − *x*), i dopasuj składniki jeden do jednego.

</details>

## Co zapamiętać

- Metafora może pomóc wymyślić metodę, ale nie zastępuje jej opisu ani dowodu, że działa. Wiele „nowych” metod okazało się znanymi metodami w nowych słowach.
- Żeby ocenić nową metodę, przepisz ją na standardową notację i sprawdź, co zostało nowego.
- No free lunch: uśrednione po wszystkich funkcjach algorytmy, które nie powtarzają punktów, są równe. Przewaga pochodzi z dopasowania do klasy problemów, a twierdzenie nie mówi nic o konkretnym problemie.
- Uczciwe porównanie to ten sam budżet ocen, wiele ziaren, cały rozkład wyników, ten sam wysiłek strojenia i usuwanie składników po kolei.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/07_metaphor_zoo/](../../../solutions/04_nature_inspired/07_metaphor_zoo/).
- To ostatnia lekcja modułu 4. Wróć do [strony modułu](../README.pl.md) albo do [mapy kursu](../../../COURSE_MAP.pl.md).

## Bibliografia

- K. Sörensen, *Metaheuristics — the metaphor exposed*, International Transactions in Operational Research 22(1), 2015, s. 3–18.
- D. Weyland, *A rigorous analysis of the harmony search algorithm: how the research community can be misled by a "novel" methodology*, International Journal of Applied Metaheuristic Computing 1(2), 2010, s. 50–60.
- C. L. Camacho Villalón, T. Stützle, M. Dorigo, *Grey wolf, firefly and bat algorithms: three widespread algorithms that do not contain any novelty*, w: *Swarm Intelligence — ANTS 2020*, LNCS 12421, Springer, 2020, s. 121–133.
- C. L. Camacho-Villalón, M. Dorigo, T. Stützle, *Exposing the grey wolf, moth-flame, whale, firefly, bat, and antlion algorithms: six misleading optimization techniques inspired by bestial metaphors*, International Transactions in Operational Research 30(6), 2023, s. 2945–2971.
- C. Aranha i in., *Metaphor-based metaheuristics, a call for action: the elephant in the room*, Swarm Intelligence 16, 2022, s. 1–6.
- D. H. Wolpert, W. G. Macready, *No free lunch theorems for optimization*, IEEE Transactions on Evolutionary Computation 1(1), 1997, s. 67–82.
- C. Schumacher, M. D. Vose, L. D. Whitley, *The no free lunch and problem description length*, w: *Proceedings of the Genetic and Evolutionary Computation Conference (GECCO-2001)*, Morgan Kaufmann, 2001, s. 565–570.
