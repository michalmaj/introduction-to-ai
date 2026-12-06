[English](README.md) | **Polski**

# Lekcja 5.1 — Reprezentacja wiedzy i logika zdań

**Core** · Wymagania: 1.3 Typy agentów i sformułowanie problemu (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zapiszesz wiedzę agenta zdaniami logiki zdań i odczytasz takie zdania;
- policzysz tabelę prawdy i odróżnisz zdanie spełnialne, tautologię i sprzeczność;
- sprawdzisz, czy zdanie wynika z bazy wiedzy, i wyjaśnisz, czym wynikanie różni się od prawdziwości w jednym modelu;
- zaimplementujesz wnioskowanie przez sprawdzanie modeli i zmierzysz, jak szybko rośnie jego koszt;
- wyjaśnisz, dlaczego „nie wiem” jest dla agenta poprawną odpowiedzią.

## Problem

Po awarii instalacji na części pól hali magazynu stoi woda. Robot, który wjedzie na mokre pole, ulega zwarciu. Nie widzi wody z daleka, ale ma czujnik wilgoci: na polu, obok którego stoi woda (w górę, w dół, w lewo albo w prawo), czujnik pokazuje *wilgotno*. Woda na polu, na którym robot stoi, się nie liczy, bo robot nigdy nie wjeżdża na mokre pole.

Robot zaczyna w lewym górnym rogu hali. Zanim ruszy, chce mieć **pewność**, że następne pole jest suche. Nie wystarczy mu, że „chyba jest suche”. Musi to **wynikać** z tego, co już wie.

W lekcji 1.3 agent z modelem pamiętał, co zobaczył. Tutaj robot pamięta to w postaci, z której da się wyciągać wnioski: jako zdania logiki.

## Intuicja

Robot stoi na polu (1, 1) i czujnik pokazuje *sucho*. Robot rozumuje tak: „Gdyby na którymś sąsiednim polu stała woda, czujnik pokazałby wilgoć. Nie pokazuje, więc oba sąsiednie pola są suche i mogę na nie wjechać”.

Później na polu (1, 3) czujnik pokazuje *wilgotno*. Woda stoi na (1, 2), (1, 4) albo (2, 3). Na (1, 2) robot już był, więc tam jej nie ma. Pozostają dwa pola i robot nie wie, które. Żeby to rozstrzygnąć, musi zebrać więcej informacji z innych pól.

Takie rozumowanie da się zapisać tak dokładnie, że wykona je program. Do tego służy logika.

## Agent oparty na wiedzy

**Agent oparty na wiedzy** ma **bazę wiedzy** (*knowledge base*, KB): zbiór zdań w języku formalnym. Używa jej przez dwie operacje:

- TELL: dopisz do bazy nowe zdanie, np. to, co pokazał czujnik;
- ASK: zapytaj, czy jakieś zdanie wynika z bazy, np. „na polu (2, 1) nie ma wody”.

Robot w każdym kroku mówi bazie (TELL), co zobaczył, pyta ją (ASK), które pole jest bezpieczne, i wykonuje ruch. Wiedza jest oddzielona od mechanizmu wnioskowania: ten sam mechanizm zadziała dla innej hali, a nawet dla zupełnie innego problemu.

## Logika zdań

### Składnia

Najprostsze zdania to **symbole**, np. *W*<sub>23</sub> („na polu (2, 3) stoi woda”) albo *D*<sub>12</sub> („na polu (1, 2) jest wilgotno”). Każdy symbol jest albo prawdziwy, albo fałszywy. Ze zdań budujemy dłuższe zdania za pomocą **spójników**:

| Spójnik | Zapis | W kodzie | Czytamy |
|---|---|---|---|
| negacja | ¬*P* | `~P` | nie *P* |
| koniunkcja | *P* ∧ *Q* | `P & Q` | *P* i *Q* |
| alternatywa | *P* ∨ *Q* | `P \| Q` | *P* lub *Q* (albo oba) |
| implikacja | *P* ⇒ *Q* | `P => Q` | jeśli *P*, to *Q* |
| równoważność | *P* ⇔ *Q* | `P <=> Q` | *P* wtedy i tylko wtedy, gdy *Q* |

Kolejność działań jest jak w arytmetyce: najpierw ¬, potem ∧, ∨, ⇒ i na końcu ⇔. Zdanie ¬*P* ∧ *Q* ⇒ *R* czytamy więc jako ((¬*P*) ∧ *Q*) ⇒ *R*. Nawiasy można zawsze dopisać, żeby było czytelniej.

### Semantyka

**Model** to przypisanie wartości logicznej każdemu symbolowi, np. {*P* = 1, *Q* = 0} (1 to prawda, 0 to fałsz). Wartość dłuższego zdania w modelu wyznaczają tabele prawdy spójników:

| *P* | *Q* | ¬*P* | *P* ∧ *Q* | *P* ∨ *Q* | *P* ⇒ *Q* | *P* ⇔ *Q* |
|---|---|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 0 | 1 | 1 |
| 0 | 1 | 1 | 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1 | 1 | 0 | 1 | 1 | 1 | 1 |

Najwięcej kłopotu sprawia implikacja. *P* ⇒ *Q* jest fałszywa tylko wtedy, gdy *P* jest prawdziwe, a *Q* fałszywe. Gdy *P* jest fałszywe, implikacja jest prawdziwa niezależnie od *Q*. Obietnica „jeśli będzie padać, wezmę parasol” nie zostaje złamana w dzień bez deszczu.

Zdanie z *n* symbolami ma 2<sup>*n*</sup> modeli, czyli tyle wierszy w tabeli prawdy. Zdanie jest:

- **spełnialne**, jeśli jest prawdziwe w co najmniej jednym modelu;
- **tautologią**, jeśli jest prawdziwe w każdym modelu, np. *P* ∨ ¬*P*;
- **sprzeczne**, jeśli nie jest prawdziwe w żadnym modelu, np. *P* ∧ ¬*P*.

Dwa zdania są **równoważne** (≡), jeśli mają tę samą wartość w każdym modelu. Na przykład *P* ⇒ *Q* ≡ ¬*P* ∨ *Q*, a prawa de Morgana mówią, że ¬(*P* ∧ *Q*) ≡ ¬*P* ∨ ¬*Q* i ¬(*P* ∨ *Q*) ≡ ¬*P* ∧ ¬*Q*.

### Wynikanie

Baza wiedzy to koniunkcja wszystkich jej zdań: KB jest prawdziwa w modelu, gdy prawdziwe są w nim wszystkie zdania bazy. Modele, w których KB jest prawdziwa, nazywamy **modelami KB**. To wszystkie możliwe światy zgodne z tym, co agent wie.

Zdanie α **wynika** z KB (KB ⊨ α), jeśli α jest prawdziwe w każdym modelu KB. Innymi słowy: nie da się pomyśleć świata zgodnego z wiedzą agenta, w którym α byłoby fałszywe. Dwie uwagi:

- Wynikanie to więcej niż prawdziwość w jakimś modelu. To, że α jest prawdziwe w jednym modelu KB, oznacza tylko, że α jest możliwe.
- Ze sprzecznej bazy (bez modeli) wynika każde zdanie, bo warunek „w każdym modelu KB” jest wtedy spełniony automatycznie.

**Wnioskowanie** to algorytm, który dla KB i α odpowiada, czy α wynika z KB. Algorytm jest **poprawny**, jeśli odpowiada „tak” tylko wtedy, gdy α naprawdę wynika z KB. Jest **zupełny**, jeśli odpowiada „tak” zawsze wtedy, gdy α wynika.

### Sprawdzanie modeli

Najprostsze wnioskowanie wynika wprost z definicji: przejrzyj wszystkie modele i sprawdź, czy w każdym modelu KB zapytanie jest prawdziwe. To algorytm TT-ENTAILS z podręcznika Russella i Norviga. Jest poprawny i zupełny. Wystarczy jeden model KB, w którym zapytanie jest fałszywe, żeby odpowiedzieć „nie”, więc przeszukiwanie kończy się na pierwszym takim modelu.

Ma jednak wadę: modeli jest 2<sup>*n*</sup>. W naszej implementacji 20 symboli to milion modeli i prawie sekunda; każde 5 symboli więcej mnoży czas przez 32.

### Hala w logice

Dla każdego pola (*r*, *k*) mamy dwa symbole: *W*<sub>*rk*</sub> („na polu stoi woda”) i *D*<sub>*rk*</sub> („czujnik na tym polu pokazuje wilgoć”). Po wizycie na polu robot dopisuje do bazy trzy zdania. Dla pola (1, 2) w hali o trzech kolumnach i co najmniej dwóch wierszach są to:

- ¬*W*<sub>12</sub>: na polu, na którym robot stoi, nie ma wody;
- *D*<sub>12</sub> ⇔ (*W*<sub>11</sub> ∨ *W*<sub>13</sub> ∨ *W*<sub>22</sub>): reguła wilgoci, z sąsiadami leżącymi w hali;
- *D*<sub>12</sub> albo ¬*D*<sub>12</sub>, zależnie od tego, co pokazał czujnik.

Reguła wilgoci musi działać w obie strony (⇔). Gdyby robot zapisał tylko *D*<sub>12</sub> ⇒ (*W*<sub>11</sub> ∨ …), sucha podłoga nie mówiłaby mu nic o sąsiadach.

Pole jest **bezpieczne**, jeśli z bazy wynika ¬*W* dla tego pola. Robot pyta o pola z **granicy**, czyli nieodwiedzone pola sąsiadujące z odwiedzonymi, po kolei wierszami. Jedzie na pierwsze, którego bezpieczeństwo wynika z bazy. Zatrzymuje się, gdy żadnego pola z granicy nie da się udowodnić jako bezpieczne.

Pomysł pochodzi ze świata wumpusa z podręcznika Russella i Norviga: tam agent w jaskini czuje przeciąg obok jam. Nasza hala zostawia z tego tylko to, co potrzebne do logiki: ukryte zagrożenia i lokalny czujnik.

### Pseudokod

```text
function TT-ENTAILS(KB, α) returns true or false
    symbols ← the symbols of KB and of α
    for each assignment of true/false to symbols do          ▷ 2^n models
        if KB is true in the model and α is false in it then
            return false                                     ▷ a counter-model: stop
    return true

function EVALUATE(formula, model) returns true or false
    if formula is a symbol then return model[symbol]
    if formula is ¬A then return not EVALUATE(A)
    if formula is A ∧ B ∧ … then return true if every part is true
    if formula is A ∨ B ∨ … then return true if some part is true
    if formula is A ⇒ B then return (not EVALUATE(A)) or EVALUATE(B)
    if formula is A ⇔ B then return EVALUATE(A) = EVALUATE(B)

function DESCRIBE-CELL(hall, cell, damp) returns a list of sentences
    return [ ¬W(cell),
             D(cell) ⇔ (W(n1) ∨ W(n2) ∨ …) for the neighbours n of cell inside the hall,
             D(cell) if damp else ¬D(cell) ]
```

### Ograniczenia

- **Koszt wykładniczy.** Każde nowe pole dodaje symbole. Robot w hali 4 × 4 dochodzi do 22 symboli i pytania trwającego ponad 2 s; w hali 5 × 5 jedno pytanie potrzebowałoby kilku minut. Lekcja 5.2 pokaże wnioskowanie, które działa w czasie liniowym, choć tylko dla prostszych zdań.
- **„Nie wiem” jest poprawną odpowiedzią.** Jeśli ani ¬*W*, ani *W* nie wynika z bazy, robot nie wie. W hali 4 × 4 zatrzymuje się, choć zostały jeszcze bezpieczne pola: z jego wiedzy nie da się tego udowodnić. [Moduł 6](../../06_uncertainty/README.pl.md) pokaże, jak w takiej sytuacji policzyć prawdopodobieństwo.
- **Tylko prawda i fałsz.** Logika zdań nie wyraża „prawdopodobnie” ani „czujnik czasem się myli”.

## Prześledź ręcznie

### Przykład rozwiązany: tabela prawdy

<!-- generated:truth-table example=truth_table_worked lang=pl -->
Baza wiedzy KB składa się ze zdań: P ⇒ Q; Q ∨ R; ¬R. Pytania: Q; P; Q ∧ ¬R.

| P | Q | R | P ⇒ Q | Q ∨ R | ¬R | KB |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| **0** | **1** | **0** | **1** | **1** | **1** | **1** |
| 0 | 1 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| **1** | **1** | **0** | **1** | **1** | **1** | **1** |
| 1 | 1 | 1 | 1 | 1 | 0 | 0 |

Modele KB (pogrubione wiersze, symbole w kolejności P Q R): 010, 110.

| Model KB | Q | P | Q ∧ ¬R |
|---|---|---|---|
| 010 | 1 | 0 | 1 |
| 110 | 1 | 1 | 1 |
| Wynika z KB? | tak | nie | tak |
<!-- /generated -->

Q wynika z KB, bo ¬*R* i *Q* ∨ *R* razem wymuszają *Q*. P nie wynika: istnieje model KB (010), w którym *P* jest fałszywe. Zdanie *Q* ∧ ¬*R* jest prawdziwe w obu modelach, więc wynika.

### Przykład rozwiązany: co wie robot

<!-- generated:hall-models example=hall_worked lang=pl -->
Hala 3 × 3. Robot odwiedził pola (1, 1), (1, 2), (1, 3) i (2, 2), w tej kolejności.

| | 1 | 2 | 3 |
|---|---|---|---|
| 1 | sucho | sucho | wilgotno |
| 2 | ? | wilgotno | ? |
| 3 | | ? | |

Na każdym z pól granicy (2, 1), (2, 3) i (3, 2) może stać woda albo nie: 8 przypisań.

| W21 | W23 | W32 | Zgodne z obserwacjami? |
|---|---|---|---|
| 0 | 0 | 0 | nie |
| 0 | 0 | 1 | nie |
| **0** | **1** | **0** | **tak** |
| **0** | **1** | **1** | **tak** |
| 1 | 0 | 0 | nie |
| 1 | 0 | 1 | nie |
| 1 | 1 | 0 | nie |
| 1 | 1 | 1 | nie |

- bezpieczne (bez wody we wszystkich zgodnych przypisaniach): (2, 1)
- na pewno woda: (2, 3)
- nie wiadomo: (3, 2)
<!-- /generated -->

Tę trasę wybraliśmy ręcznie, żeby pokazać wszystkie trzy przypadki. Robot z tej lekcji po (1, 3) pojechałby na (2, 1), pierwsze bezpieczne pole w kolejności wierszy, ale i tutaj każdy ruch był bezpieczny w chwili wykonania.

Do tabeli wystarczą pola z granicy. Pozostałe symbole bazy mają wartości wymuszone: na odwiedzonych polach nie ma wody, bo robot na nich stał, a ich wilgotność robot zmierzył. Pola dalej od granicy w bazie się nie pojawiają. Funkcja `tt_entails` przegląda wszystkie symbole, ale modelami bazy są tylko przypisania z tymi wymuszonymi wartościami. Pole (1, 3) jest wilgotne, a na jego sąsiedzie (1, 2) robot już stał, więc woda musi stać na (2, 3). Pole (2, 2) jest wilgotne, ale to już wyjaśnia woda na (2, 3), więc o (3, 2) nic nie wiadomo. Pole (2, 1) sąsiaduje z suchym (1, 1), więc jest bezpieczne.

### Twoja kolej

**Ćwiczenie 1.** Tabela prawdy:

<!-- generated:truth-table example=truth_table_exercise lang=pl show=inputs -->
Baza wiedzy KB składa się ze zdań: P ∨ Q; P ⇒ R; ¬(Q ∧ R). Pytania: Q ⇔ ¬P; R; ¬(P ∧ Q).
<!-- /generated -->

Wpisz w `task.py`:

- `KB_TRUE`: czy KB jest prawdziwa w każdym z 8 wierszy (w kolejności *P* *Q* *R* = 000, 001, …, 111);
- `ENTAILS`: czy z KB wynika każde z trzech pytań.

**Ćwiczenie 2.** Robot w hali 3 × 4:

<!-- generated:hall-models example=hall_exercise lang=pl show=inputs -->
Hala 3 × 4. Robot odwiedził pola (1, 1), (1, 2), (2, 1), (2, 2) i (2, 3), w tej kolejności.

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1 | sucho | wilgotno | ? | |
| 2 | sucho | sucho | wilgotno | ? |
| 3 | ? | ? | ? | |
<!-- /generated -->

Wpisz w `task.py`:

- `MODELS`: ile przypisań wody polom z granicy zgadza się ze wszystkimi odczytami czujnika;
- `SAFE`: pola z granicy, na których na pewno nie ma wody;
- `WATER`: pola z granicy, na których na pewno stoi woda.

## Własności

| | Sprawdzanie modeli |
|---|---|
| Poprawne | tak |
| Zupełne | tak |
| Czas | O(2<sup>*n*</sup>) ocen bazy dla *n* symboli |
| Pamięć | jeden model naraz |
| Odpowiedź „nie” | gdy znajdzie model KB, w którym zapytanie jest fałszywe |

## Częste błędy

1. **Implikacja czytana od końca.** *P* ⇒ *Q* liczona jak *Q* ⇒ *P*. Wtedy z *P* ⇒ *Q* i *Q* „wynikałoby” *P*.
2. **Równoważność działająca w jedną stronę.** *P* ⇔ *Q* liczona jak *P* ⇒ *Q*. Zdanie jest wtedy prawdziwe także wtedy, gdy *P* = 0 i *Q* = 1.
3. **Jakiś model zamiast każdego.** `tt_entails` zwraca prawdę, gdy zapytanie jest prawdziwe w jakimś modelu KB. To sprawdzanie, czy zapytanie jest możliwe, a nie czy wynika.
4. **Zapomniane symbole zapytania.** Modele są wyliczane tylko dla symboli KB, więc w modelu brakuje symbolu, który występuje tylko w zapytaniu.
5. **Reguła wilgoci działająca w jedną stronę.** *D* ⇒ (*W* ∨ …) zamiast *D* ⇔ (*W* ∨ …). Sucha podłoga nic wtedy nie mówi o sąsiadach i robot nie ruszy z miejsca.
6. **Sąsiedzi po przekątnej.** Reguła wilgoci obejmuje pola po skosie, choć czujnik czuje wodę tylko w górę, w dół, w lewo i w prawo.
7. **Zapomniane własne pole.** Robot nie mówi bazie, że na polu, na którym stoi, nie ma wody. Baza dopuszcza wtedy modele, w których robot stoi w wodzie.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z obu ćwiczeń sekcji „Twoja kolej”. Pola zapisuj jako pary (wiersz, kolumna), numerowane od 1 od lewego górnego rogu.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `evaluate(formula, model)`: wartość formuły w modelu, rekurencyjnie po drzewie formuły;
- `describe_cell(hall, cell, is_damp)`: lista trzech zdań, które robot dopisuje do bazy po wizycie na polu;
- `tt_entails(kb, query)`: czy zapytanie wynika z bazy, przez sprawdzenie wszystkich modeli. Przeszukiwanie kończy się na pierwszym modelu KB, w którym zapytanie jest fałszywe.

Formuły są drzewami z modułu `introai.logic.formula`: `Symbol(name)`, `Not(operand)`, `And(*operands)`, `Or(*operands)`, `Implies(antecedent, consequent)` i `Iff(left, right)`. Model to słownik {nazwa symbolu: True albo False}. Przydadzą się:

- `symbols(formula)`, czyli zbiór nazw symboli;
- `water(cell)` i `damp(cell)`, czyli symbole pola;
- `hall.neighbours(cell)`, czyli sąsiedzi pola leżący w hali.

Zdania w `describe_cell` możesz zapisać w dowolnej równoważnej postaci, np. alternatywę w innej kolejności albo równoważność jako dwie implikacje: testy porównują ich znaczenie, a nie zapis.

Testy sprawdzają:

- `evaluate` dla każdego spójnika i dla losowych formuł;
- `describe_cell` dla pól w rogu, na brzegu i w środku hali;
- `tt_entails` na przykładach i na losowych bazach, porównując wynik z drugą metodą (DPLL), oraz to, że przeszukiwanie kończy się na pierwszym kontrprzykładzie;
- czy robot z Twoimi funkcjami odwiedza w małej hali te same pola co robot kursu.

`task.py` nie importuje `introai.logic.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/05_knowledge_and_logic/01_propositional_logic
```

Zacznij od `evaluate`, potem `tt_entails`, na końcu `describe_cell`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić różnicę między „zdanie jest prawdziwe w jakimś modelu KB” a „zdanie wynika z KB”.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Postaci zdań w `describe_cell`.** Liczy się ich znaczenie; dowolny poprawny zapis przechodzi.
- **Kolejności przeglądania modeli.** Każda kolejność jest dobra, jeśli przeszukiwanie kończy się na pierwszym kontrprzykładzie.
- **Szybkości działania kodu**, poza zatrzymaniem na kontrprzykładzie: wolny kod przejdzie, jeśli zmieści się w limicie kroków.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego robot utknął.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.logic.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak rośnie czas sprawdzania modeli z liczbą symboli?
2. Jak daleko dojedzie robot w hali 4 × 4 i jak długo trwają jego pytania?
3. Gdzie zatrzyma się robot w hali 5 × 5, jeśli pytanie może mieć najwyżej 20 symboli?
4. Twoja kolej: własna mapa hali.

## Pytania kontrolne

1. Dlaczego ze sprzecznej bazy wiedzy wynika każde zdanie? Co by to oznaczało dla robota, gdyby jego czujnik raz się pomylił?
2. Robot w hali 4 × 4 zatrzymuje się, choć zostały bezpieczne pola. Czy to błąd algorytmu? Czego mu brakuje?
3. Dlaczego reguła wilgoci musi być równoważnością? Co dokładnie traci robot, gdy zapisze tylko implikację?
4. Sprawdzanie modeli przegląda 2<sup>*n*</sup> modeli. Ile by trwało jedno pytanie z 40 symbolami, jeśli 20 symboli to sekunda?
5. Czym baza wiedzy robota różni się od modelu świata agenta z lekcji 1.3? Co zyskujemy, zapisując wiedzę jako zdania?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: evaluate</summary>

Sprawdź typ formuły przez `isinstance(formula, Symbol)` i tak dalej. Dla `Symbol` zwróć `model[formula.name]`. Dla pozostałych wywołaj `evaluate` na częściach i połącz wyniki: `all(...)` dla koniunkcji, `any(...)` dla alternatywy.

</details>

<details>
<summary>Podpowiedź 2: wyliczanie modeli</summary>

`itertools.product([False, True], repeat=n)` daje wszystkie ciągi *n* wartości. Z listą nazw symboli `names` model to `dict(zip(names, values))`. Nazwy weź z `symbols(kb) | symbols(query)`.

</details>

<details>
<summary>Podpowiedź 3: reguła wilgoci</summary>

Zbierz `[water(n) for n in hall.neighbours(cell)]`. Jeśli sąsiadów jest kilku, połącz ich w `Or(*lista)`; jeśli jeden, użyj go bez `Or`. Reguła to `Iff(damp(cell), alternatywa)`.

</details>

## Co zapamiętać

- Baza wiedzy to zbiór zdań; agent dopisuje do niej obserwacje (TELL) i pyta o wnioski (ASK).
- Model to przypisanie wartości symbolom; tabela prawdy wymienia wszystkie modele.
- KB ⊨ α, gdy α jest prawdziwe w każdym modelu KB. Prawdziwość w jednym modelu oznacza tylko, że α jest możliwe.
- Sprawdzanie modeli jest poprawne i zupełne, ale kosztuje 2<sup>*n*</sup>.
- Agent oparty na logice może odpowiedzieć „nie wiem”, i to jest odpowiedź uczciwa.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/05_knowledge_and_logic/01_propositional_logic/](../../../solutions/05_knowledge_and_logic/01_propositional_logic/).
- Lekcja 5.2 pokazuje reguły i wnioskowanie w przód: szybkie, ale tylko dla prostszych zdań.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 7.1–7.4 (agenci oparci na wiedzy, logika zdań, sprawdzanie modeli, świat wumpusa).
