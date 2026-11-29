[English](answers.md) | **Polski**

# Lekcja 3.5 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/03_games_and_csp/05_backtracking/README.pl.md).

## Część A

Odpowiedź:

```python
MRV_CHOICE = "LD"
DOMAINS_AFTER_FC = {
    "KP": {"green"},
    "OP": {"red", "green"},
    "SL": {"red"},
    "WP": {"red", "green"},
}
```

**Dziedziny po dwóch przypisaniach.** MZ = czerwony usuwa czerwony z KP, LU, LD, PD, SK i WN. SK = zielony usuwa zielony z LU, LD, MA, PK i SL (MZ jest już przypisane). Zostaje:

| Województwo | Dziedzina | Nieprzypisani sąsiedzi |
|---|---|---|
| lubelskie (LU) | 🟦 | PK, PD: 2 |
| łódzkie (LD) | 🟦 | KP, OP, SL, WP: 4 |
| KP, PD, WN | 🟩🟦 | |
| MA, PK, SL | 🟥🟦 | |
| pozostałe | 🟥🟩🟦 | |

**Wybór MRV.** Po jednej wartości mają LU i LD. Remis rozstrzyga liczba nieprzypisanych sąsiadów: LD ma ich 4, a LU 2, więc MRV wybiera LD. Kto liczy wszystkich sąsiadów, dostaje LD 6 i LU 4, czyli przypadkiem ten sam wynik, ale z błędnego powodu.

**Forward checking po LD = niebieski.** Nieprzypisani sąsiedzi LD to KP, OP, SL i WP. Każdy traci niebieski: KP ma już tylko zielony, OP i WP czerwony albo zielony, a SL tylko czerwony. Najczęstszy błąd to liczenie od pełnych dziedzin zamiast od tych po dwóch przypisaniach. KP i SL wyszłyby wtedy z dwoma kolorami.

## Część B

Rozwiązanie wzorcowe:

- MRV liczy dla każdej nieprzypisanej zmiennej klucz (rozmiar bieżącej dziedziny, minus liczba nieprzypisanych sąsiadów) i bierze `min` po `csp.variables`. `min` zwraca pierwszą z równych, co załatwia ostatnią regułę remisu;
- LCV sortuje `domains[var]` funkcją `sorted` z kluczem „ile wartości ta wartość usunęłaby nieprzypisanym sąsiadom”. `sorted` jest stabilne, więc remisy zachowują kolejność z dziedziny;
- forward checking zaczyna od `dict(domains)`, ustawia przypisanej zmiennej jej jedyną wartość i zwraca `None` przy pierwszej pustej dziedzinie;
- przeszukiwanie to pseudokod z lekcji z funkcją wewnętrzną `backtrack(assignment, domains)`.

Alternatywy:

- [no_redundant_check.py](alternatives/no_redundant_check.py) pomija `csp.consistent`. Przy forward checking to bezpieczne: każda wartość, która została w bieżącej dziedzinie, przeszła już sprawdzenie z każdym przypisanym sąsiadem. Oszczędza część sprawdzeń.
- [functional_backtracking.py](alternatives/functional_backtracking.py) na każdym poziomie tworzy nowy słownik przypisania `{**assignment, var: value}`. Nie trzeba niczego usuwać po nawrocie, bo wywołujący trzyma swoje, krótsze przypisanie.

## Pytania kontrolne

### 1. MRV bez forward checking na hetmanach

MRV porównuje bieżące dziedziny, a bez forward checking nikt ich nie zmienia. Każda kolumna ma *n* wartości do samego końca. Remis rozstrzyga stopień, ale graf hetmanów jest pełny, więc każda nieprzypisana kolumna ma tylu samo nieprzypisanych sąsiadów. Zostaje ostatnia reguła: pierwsza kolumna w kolejności. To dokładnie wybór zwykłego backtrackingu, więc oba przeszukiwania robią te same kroki: 113 przypisań na 8 hetmanach.

Dobra odpowiedź zawiera:

- obserwację, że bez FC dziedziny się nie zmieniają;
- remis także w stopniu, bo graf jest pełny;
- wniosek, że MRV sprowadza się do kolejności zmiennych.

### 2. Najpierw porażka, najpierw sukces

Każdą zmienną trzeba w końcu przypisać, więc kolejność zmiennych nie zmienia tego, co trzeba zrobić, tylko to, kiedy wyjdzie konflikt. Zmienna z najmniejszą dziedziną najszybciej ujawni ślepy zaułek, więc warto zacząć od niej. Wartości wystarczy jedna, więc warto wybrać tę, która zostawia najwięcej możliwości i najpewniej prowadzi do rozwiązania. Obie reguły służą temu samemu: jak najmniejszemu drzewu przeszukiwania.

Dobra odpowiedź zawiera:

- różnicę: wszystkie zmienne muszą zostać przypisane, a z wartości potrzebna jest jedna;
- wniosek, że obie heurystyki zmniejszają drzewo.

### 3. LCV na trudnym sudoku

LCV to heurystyka: ocenia wartość po tym, ile usuwa sąsiadom w tej chwili, a nie po tym, czy prowadzi do rozwiązania. Wartość, która dziś ogranicza najmniej, może prowadzić do dużego poddrzewa bez rozwiązania. Wystarczy jeden taki wybór wysoko w drzewie, żeby przeszukiwanie spędziło w ślepym zaułku tysiące przypisań. Na sudoku `hard` LCV robi 3 039 przypisań zamiast 1 383. Do tego każda ocena wartości kosztuje sprawdzenia, więc sprawdzeń jest prawie cztery razy więcej. Podobnie w dniu `peak`: 2 076 przypisań zamiast 16.

Dobra odpowiedź zawiera:

- uwagę, że LCV ocenia lokalnie i może się mylić;
- skutek jednego złego wyboru wysoko w drzewie;
- koszt samej oceny wartości.

### 4. Dlaczego trzy kolory nie wystarczą

Wielkopolskie graniczy z siedmioma województwami: ZP, PM, KP, LD, OP, DS i LB. One same tworzą cykl: ZP–PM–KP–LD–OP–DS–LB–ZP. Cyklu o nieparzystej długości nie da się pokolorować dwoma kolorami, bo kolory musiałyby się przeplatać, a siódme województwo trafiłoby na kolor pierwszego. Na ten cykl potrzeba więc trzech kolorów, a WP graniczy z każdym z nich i potrzebuje czwartego.

Dobra odpowiedź zawiera:

- cykl siedmiu sąsiadów WP;
- argument, że cykl nieparzysty wymaga trzech kolorów;
- wniosek, że WP potrzebuje czwartego.

### 5. Skok wstecz

Zwykły backtracking po porażce wraca do ostatnio przypisanej zmiennej, nawet jeśli nie miała nic wspólnego z konfliktem, i przegląda jej pozostałe wartości. Skok wstecz zapisuje, które przypisania spowodowały konflikt (zbiór konfliktu), i wraca od razu do najpóźniejszego z nich. Zmienne pomiędzy nim a miejscem porażki zostają pominięte, bo zmiana ich wartości i tak by nie pomogła.

Dobra odpowiedź zawiera:

- zbiór konfliktu, czyli przypisania odpowiedzialne za porażkę;
- powrót do najpóźniejszego z nich z pominięciem zmiennych niezwiązanych.

## Eksperymenty

Wyniki implementacji wzorcowej. W trybie `"mine"` tabela może się różnić, jeśli Twoje funkcje rozstrzygają remisy albo liczą koszty inaczej.

- **Eksperyment 1.** Tam, gdzie problemy pokrywają się z tabelą z lekcji, liczby są te same. Wyjątek to FC na 20 hetmanach i sudoku `medium`: notebook ma limit 300 000 zdarzeń i pokazuje „> limit”, a w lekcji te dwie komórki zmierzono bez limitu. Kolumny „plain” i „MRV” są identyczne dla hetmanów z powodu z pytania 1. Na mapie MRV pomaga nawet bez FC, bo remisy rozstrzyga stopień, a ten zmienia się z każdym przypisaniem. LCV zmniejsza liczbę przypisań na hetmanach (75 → 39 na ośmiu, 145 → 31 na dwudziestu), ale zwiększa liczbę sprawdzeń, bo ocena wartości też je kosztuje. Wzorcowe `backtracking_search` robi tyle samo sprawdzeń co kolumna „MRV+FC+LCV”. Własna wersja może robić ich trochę więcej albo mniej, na przykład gdy pomija `csp.consistent`.
- **Eksperyment 2.** Przy limicie miliona zdarzeń zwykły backtracking dochodzi do *n* = 17, a samo FC do *n* = 19. MRV + FC i MRV + FC + LCV dochodzą do 40 i zwykle potrzebują od kilkudziesięciu do kilkuset przypisań. Linie są poszarpane, bo liczba przypisań zależy od tego, jak wcześnie w kolejności przeszukiwania leży pierwsze rozwiązanie, a to zmienia się z *n* nieregularnie. LCV nie pomaga zawsze: dla ponad połowy wartości *n* (na przykład 11, 13 i 36) robi więcej przypisań niż samo MRV + FC.
- **Eksperyment 3.** Cztery kolory przeszukiwanie znajduje od razu, bez nawrotów: 16 przypisań. Dowód, że trzy kolory nie wystarczą, kosztuje 45 przypisań i 429 sprawdzeń. Przeszukiwanie nie widzi cyklu wokół WP, tylko po kolei sprawdza przypadki: po przypisaniu WP każdy wybór kolorów na cyklu kończy się wyczerpaniem którejś dziedziny.
