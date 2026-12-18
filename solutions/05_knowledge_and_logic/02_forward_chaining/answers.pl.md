[English](answers.md) | **Polski**

# Lekcja 5.2 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/05_knowledge_and_logic/02_forward_chaining/README.pl.md).

## Część A

```python
ORDER = ["a", "b", "d", "c", "e", "f", "g"]
COUNTS = [0, 0, 0, 0, 1, 0, 0]
```

<!-- generated:fc-trace example=fc_exercise lang=pl -->
Reguły:

1. a ⇒ d
2. b ∧ d ⇒ e
3. c ∧ e ⇒ f
4. a ∧ f ⇒ g
5. d ∧ h ⇒ g
6. b ⇒ c
7. e ∧ g ⇒ b

Fakty na początku: a, b.

| Krok | Fakt z agendy | Liczniki, które się zmieniają | Odpalone reguły | Agenda po kroku |
|---|---|---|---|---|
| 1 | a | reguła 1: 0, reguła 4: 1 | 1 | b, d |
| 2 | b | reguła 2: 1, reguła 6: 0 | 6 | d, c |
| 3 | d | reguła 2: 0, reguła 5: 1 | 2 | c, e |
| 4 | c | reguła 3: 1 | — | e |
| 5 | e | reguła 3: 0, reguła 7: 1 | 3 | f |
| 6 | f | reguła 4: 0 | 4 | g |
| 7 | g | reguła 7: 0 | 7 | b |
| 8 | b | już znany, pomijamy | — | — |

Znane fakty, po kolei: a, b, d, c, e, f, g. Liczniki na końcu: 0, 0, 0, 0, 1, 0, 0.
<!-- /generated -->

Dwa miejsca łatwo przeoczyć. Po *b* agenda ma kolejność *d*, *c*, bo *d* trafiło na nią wcześniej (z reguły 1, przy fakcie *a*), a *c* dopiero przy fakcie *b*. Na końcu reguła 7 wyprowadza *b* drugi raz; *b* jest już znane, więc je pomijamy i liczniki się nie zmieniają. Reguła 5 nigdy nie odpala, bo *h* nie jest znane: jej licznik zostaje na 1.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. Znane fakty są na liście, bo wynik ma zachować kolejność.

Alternatywy:

- [saturation_loop.py](alternatives/saturation_loop.py) przegląda wszystkie reguły w kółko, aż nic nowego nie przybędzie. Jest wolniejsza i daje fakty w innej kolejności, ale ten sam zbiór;
- [fc_entails_via_forward_chain.py](alternatives/fc_entails_via_forward_chain.py) sprawdza, czy zapytanie jest w wyniku `forward_chain`.

## Pytania kontrolne

### 1. Reguła jako klauzula Horna

*a* ∧ *b* ⇒ *c* ≡ ¬(*a* ∧ *b*) ∨ *c* ≡ ¬*a* ∨ ¬*b* ∨ *c*. Klauzula ma dokładnie jeden literał bez negacji (*c*), więc jest klauzulą określoną, a zatem klauzulą Horna.

Dobra odpowiedź zawiera przekształcenie przez równoważność implikacji i prawo de Morgana oraz policzenie literałów bez negacji.

### 2. Co dają reguły Horna

Szybkość. Sprawdzanie modeli kosztuje 2<sup>*n*</sup>, a wnioskowanie w przód z indeksem rośnie liniowo z rozmiarem bazy. Płacimy siłą wyrazu: nie zapiszemy alternatywy we wniosku ani negacji. W wielu zastosowaniach (diagnostyka, reguły biznesowe, konfiguracja) wiedza i tak ma postać „jeśli … to …”, więc ta cena jest niska.

Dobra odpowiedź zawiera porównanie kosztów i to, co tracimy.

### 3. Pętla bez końca

Najmniejszy przykład to reguły *a* ⇒ *b* i *b* ⇒ *a* z faktem *a*. Jeśli każdy fakt zdjęty z agendy uruchamia reguły, których wszystkie przesłanki są znane, *a* dodaje *b*, *b* dodaje *a*, *a* znów *b* i tak dalej: agenda nigdy się nie opróżnia. Wersja z licznikami kończy się nawet bez pomijania znanych faktów: każdy licznik przechodzi przez 0 tylko raz, więc każda reguła odpala najwyżej raz. Fakt liczony dwa razy daje w niej jednak błędne wnioski (błąd 3), a fakty powtarzają się w wyniku.

Dobra odpowiedź zawiera przykład z cyklem, mechanizm, który go przerywa (zbiór znanych faktów), i powód, dla którego liczniki same kończą pętlę (każdy przechodzi przez 0 tylko raz).

### 4. Robot na regułach Horna

To nie przypadek. W tej hali pole jest bezpieczne dokładnie wtedy, gdy wynika to z suchego sąsiada: wilgotne pole mówi tylko, że woda stoi gdzieś obok, a woda może stać na kilku polach, więc wskazanie jednej kałuży nie dowodzi suchości innego pola. Reguła Horna „suche pole ⇒ sąsiedzi bezpieczni” wyraża więc całą wiedzę o bezpieczeństwie. Robotowi brakuje umiejętności wskazania wody: to wymaga rozumowania z alternatywą („woda na *W*<sub>1</sub> albo *W*<sub>2</sub>, a *W*<sub>1</sub> odpada”), którego reguły Horna nie wyrażą.

Dobra odpowiedź zawiera:

- dlaczego bezpieczeństwo wynika tylko z suchych sąsiadów;
- czego brakuje: lokalizacji wody i dlaczego to wymaga alternatywy.

### 5. Monotoniczność

Dodanie zdania do bazy może tylko zmniejszyć zbiór jej modeli. Jeśli α było prawdziwe we wszystkich modelach starej bazy, jest prawdziwe także we wszystkich modelach nowej, więc żaden wniosek nie znika. Wyjątek „robot jest sprawny, chyba że…” wymagałby wycofania wniosku po dodaniu nowej informacji. Logika klasyczna tego nie umie; potrzebne są logiki niemonotoniczne, negacja jako porażka (jak w Prologu) albo prawdopodobieństwo.

Dobra odpowiedź zawiera argument o modelach i przykład wyjątku.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Obserwacje: lampka, ładowanie, dioda wyłączona | power_fault, charger_fault, repair_charger |
| Obserwacje: silnik wolny i gorący, ładunek normalny, Wi-Fi przy punkcie dostępowym | motor_overload, radio_fault, motor_worn, replace_radio, repair_motor |
| Robot na regułach Horna: hala 3 × 4 / 4 × 4 / 5 × 5 | 8 / 9 / 12 pól, poniżej 0,001 s |
| Robot ze sprawdzaniem modeli, hala 3 × 4 | 8 pól w 1,2 s, woda na (2, 3) |
| Łańcuch 1000 / 2000 / 4000 / 8000 reguł: bez indeksu | 0,034 / 0,090 / 0,37 / 1,55 s |
| To samo z indeksem | 0,0002 / 0,0004 / 0,0008 / 0,0017 s |
