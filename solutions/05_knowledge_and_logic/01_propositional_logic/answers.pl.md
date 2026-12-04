[English](answers.md) | **Polski**

# Lekcja 5.1 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/05_knowledge_and_logic/01_propositional_logic/README.pl.md).

## Część A

### Ćwiczenie 1: tabela prawdy

```python
KB_TRUE = [False, False, True, False, False, True, False, False]
ENTAILS = {"Q <=> ~P": True, "R": False, "~(P & Q)": True}
```

<!-- generated:truth-table example=truth_table_exercise lang=pl -->
Baza wiedzy KB składa się ze zdań: P ∨ Q; P ⇒ R; ¬(Q ∧ R). Pytania: Q ⇔ ¬P; R; ¬(P ∧ Q).

| P | Q | R | P ∨ Q | P ⇒ R | ¬(Q ∧ R) | KB |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| 0 | 0 | 1 | 0 | 1 | 1 | 0 |
| **0** | **1** | **0** | **1** | **1** | **1** | **1** |
| 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 0 | 1 | 0 |
| **1** | **0** | **1** | **1** | **1** | **1** | **1** |
| 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | 1 | 1 | 1 | 0 | 0 |

Modele KB (pogrubione wiersze, symbole w kolejności P Q R): 010, 101.

| Model KB | Q ⇔ ¬P | R | ¬(P ∧ Q) |
|---|---|---|---|
| 010 | 1 | 0 | 1 |
| 101 | 1 | 1 | 1 |
| Wynika z KB? | tak | nie | tak |
<!-- /generated -->

KB ma dwa modele: 010 i 101. W pierwszym prawdziwe jest tylko *Q*, w drugim *P* i *R*. Zdanie *Q* ⇔ ¬*P* jest prawdziwe w obu, więc wynika z KB. *R* jest fałszywe w modelu 010, więc z KB nie wynika, choć jest możliwe. ¬(*P* ∧ *Q*) jest prawdziwe w obu modelach.

### Ćwiczenie 2: robot w hali 3 × 4

```python
MODELS = 4
SAFE = [(3, 1), (3, 2)]
WATER = [(1, 3)]
```

<!-- generated:hall-models example=hall_exercise lang=pl -->
Hala 3 × 4. Robot odwiedził pola (1, 1), (1, 2), (2, 1), (2, 2) i (2, 3), w tej kolejności.

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | sucho | wilgotno | ? | |
| 2 | sucho | sucho | wilgotno | ? |
| 3 | ? | ? | ? | |

Na każdym z pól granicy (1, 3), (2, 4), (3, 1), (3, 2) i (3, 3) może stać woda albo nie: 32 przypisania.

| W13 | W24 | W31 | W32 | W33 | Zgodne z obserwacjami? |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | nie |
| 0 | 0 | 0 | 0 | 1 | nie |
| 0 | 0 | 0 | 1 | 0 | nie |
| 0 | 0 | 0 | 1 | 1 | nie |
| 0 | 0 | 1 | 0 | 0 | nie |
| 0 | 0 | 1 | 0 | 1 | nie |
| 0 | 0 | 1 | 1 | 0 | nie |
| 0 | 0 | 1 | 1 | 1 | nie |
| 0 | 1 | 0 | 0 | 0 | nie |
| 0 | 1 | 0 | 0 | 1 | nie |
| 0 | 1 | 0 | 1 | 0 | nie |
| 0 | 1 | 0 | 1 | 1 | nie |
| 0 | 1 | 1 | 0 | 0 | nie |
| 0 | 1 | 1 | 0 | 1 | nie |
| 0 | 1 | 1 | 1 | 0 | nie |
| 0 | 1 | 1 | 1 | 1 | nie |
| **1** | **0** | **0** | **0** | **0** | **tak** |
| **1** | **0** | **0** | **0** | **1** | **tak** |
| 1 | 0 | 0 | 1 | 0 | nie |
| 1 | 0 | 0 | 1 | 1 | nie |
| 1 | 0 | 1 | 0 | 0 | nie |
| 1 | 0 | 1 | 0 | 1 | nie |
| 1 | 0 | 1 | 1 | 0 | nie |
| 1 | 0 | 1 | 1 | 1 | nie |
| **1** | **1** | **0** | **0** | **0** | **tak** |
| **1** | **1** | **0** | **0** | **1** | **tak** |
| 1 | 1 | 0 | 1 | 0 | nie |
| 1 | 1 | 0 | 1 | 1 | nie |
| 1 | 1 | 1 | 0 | 0 | nie |
| 1 | 1 | 1 | 0 | 1 | nie |
| 1 | 1 | 1 | 1 | 0 | nie |
| 1 | 1 | 1 | 1 | 1 | nie |

- bezpieczne (bez wody we wszystkich zgodnych przypisaniach): (3, 1), (3, 2)
- na pewno woda: (1, 3)
- nie wiadomo: (2, 4), (3, 3)
<!-- /generated -->

Pola (3, 1) i (3, 2) sąsiadują z suchymi (2, 1) i (2, 2), więc nie ma na nich wody. Pole (1, 2) jest wilgotne, a z jego sąsiadów na (1, 1) i (2, 2) robot już stał, więc woda musi stać na (1, 3). Pole (2, 3) jest wilgotne, ale woda na (1, 3) już to wyjaśnia, więc o (2, 4) i (3, 3) nic nie wiadomo: każde z czterech połączeń „jest woda / nie ma wody” na tych dwóch polach zgadza się z odczytami.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `evaluate` sprawdza typ formuły i wywołuje się rekurencyjnie na jej częściach; `tt_entails` przechodzi po modelach z `itertools.product` i kończy na pierwszym kontrprzykładzie.

Alternatywy:

- [evaluate_with_match.py](alternatives/evaluate_with_match.py) wybiera przypadek instrukcją `match`;
- [tt_entails_recursive.py](alternatives/tt_entails_recursive.py) to TT-CHECK-ALL z podręcznika: ustala wartość jednego symbolu i wywołuje się dla reszty; operator `and` kończy przeszukiwanie na pierwszym kontrprzykładzie;
- [iff_as_two_implications.py](alternatives/iff_as_two_implications.py) zapisuje regułę wilgoci jako dwie implikacje, które razem znaczą to samo co równoważność.

## Pytania kontrolne

### 1. Sprzeczna baza wiedzy

Z KB wynika α, jeśli α jest prawdziwe w każdym modelu KB. Sprzeczna baza nie ma modeli, więc warunek jest spełniony dla każdego α: nie istnieje model, który byłby kontrprzykładem. Gdyby czujnik robota raz się pomylił (np. pokazał *sucho* obok wody, którą inne odczyty już wskazały), baza stałaby się sprzeczna. Wtedy z bazy „wynikałoby”, że każde pole jest bezpieczne, i robot mógłby wjechać prosto w wodę. Logika zdań nie ma sposobu na uwzględnienie tego, że obserwacja może być błędna. Tym zajmie się moduł 6.

Dobra odpowiedź zawiera:

- że sprzeczna baza nie ma modeli, więc nie ma kontrprzykładu;
- skutek dla robota: każde pole „bezpieczne”;
- uwagę, że logika nie wyraża niepewności obserwacji.

### 2. Robot, który utknął

To nie błąd. Sprawdzanie modeli jest poprawne i zupełne: odpowiada „tak” dokładnie wtedy, gdy zdanie wynika z bazy. Dla pól (2, 4) i (3, 3) w hali 4 × 4 istnieją modele bazy z wodą i bez wody, więc bezpieczeństwo nie wynika z wiedzy robota. Żeby ruszyć dalej, robot potrzebowałby więcej obserwacji, a te mógłby zdobyć tylko na polach, których bezpieczeństwa nie zna. Człowiek oszacowałby ryzyko: które pole jest najprawdopodobniej suche. Logika zdań tego nie umie; potrzebne jest prawdopodobieństwo (moduł 6).

Dobra odpowiedź zawiera:

- że wnioskowanie jest poprawne i zupełne, więc odpowiedź „nie wiem” jest prawdziwa;
- że oba warianty (z wodą i bez) są zgodne z wiedzą;
- co mogłoby pomóc: więcej obserwacji albo prawdopodobieństwo.

### 3. Dlaczego równoważność

Robot najczęściej korzysta z suchych pól: odczyt ¬*D* ma mu powiedzieć, że sąsiednie pola są suche. Z równoważności *D* ⇔ (*W*<sub>1</sub> ∨ *W*<sub>2</sub> ∨ …) i ¬*D* wynika ¬(*W*<sub>1</sub> ∨ *W*<sub>2</sub> ∨ …), czyli brak wody u każdego sąsiada. Z samej implikacji *D* ⇒ (…) przy ¬*D* nie wynika nic, bo implikacja z fałszywym poprzednikiem jest prawdziwa niezależnie od reszty. Robot z taką regułą nie udowodni bezpieczeństwa żadnego pola i nie ruszy ze startu.

Dobra odpowiedź zawiera:

- co wynika z ¬*D* przy równoważności;
- dlaczego implikacja z fałszywym poprzednikiem nic nie mówi;
- skutek: robot stoi w miejscu.

### 4. Pytanie z 40 symbolami

40 symboli to 2<sup>20</sup> razy więcej modeli niż 20 symboli. Jeśli 20 symboli to sekunda, 40 symboli to około miliona sekund, czyli prawie 12 dni na jedno pytanie.

Dobra odpowiedź zawiera rachunek 2<sup>40</sup> / 2<sup>20</sup> = 2<sup>20</sup> ≈ 10<sup>6</sup> i wynik w dniach.

### 5. Baza wiedzy a model świata

Agent z modelem z lekcji 1.3 trzymał stan wewnętrzny, np. odwiedzone pola, a reguły jego działania napisał programista z myślą o jednym zadaniu. Baza wiedzy trzyma wiedzę jako zdania, a odpowiedzi daje ogólny mechanizm wnioskowania. Zyskujemy:

- oddzielenie wiedzy od wnioskowania: nowe fakty to nowe zdania, a nie nowy kod;
- możliwość zadania dowolnego pytania (ASK), także takiego, o którym programista nie pomyślał;
- odpowiedź, która jest dowodem, a więc da się ją sprawdzić.

Płacimy kosztem wnioskowania.

Dobra odpowiedź zawiera co najmniej dwie z tych korzyści i koszt.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Sprawdzanie modeli, łańcuch implikacji: 10 / 14 / 16 / 18 / 20 symboli | 0,001 / 0,013 / 0,052 / 0,22 / 0,90 s |
| Hala 4 × 4: odwiedzone pola | 9 z 13 suchych, potem robot utyka |
| Hala 4 × 4: pytania | 22 pytania; do 22 symboli; najdłuższe 2,2 s; całość z szukaniem wody ok. 18 s |
| Hala 4 × 4: woda | zlokalizowana na (1, 4) i (4, 2); (2, 4) i (3, 3) nierozstrzygnięte |
| Hala 5 × 5, najwyżej 20 symboli w pytaniu | robot zatrzymuje się po 8 polach; o 5 pól z granicy nie zapytał |
