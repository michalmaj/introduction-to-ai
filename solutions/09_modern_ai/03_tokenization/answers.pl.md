[English](answers.md) | **Polski**

# Lekcja 9.3 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/09_modern_ai/03_tokenization/README.pl.md).

## Część A

```python
MERGES = (("c", "k"), ("o", "ck"), ("ock", "</w>"))

TOKENS = ("d", "ock", "s", "</w>")

TOKEN_RATIO = 2.571
```

### 1. Scalenia

<!-- generated:bpe-trace example=bpe_exercise lang=pl -->
Słowa z dziennika robota i ich liczby: `dock` 5, `docks` 2, `stock` 3, `stocks` 2, `sock` 1. Liczba scaleń: 3.

Każde słowo zaczyna jako ciąg swoich znaków zakończony `</w>`. W każdym kroku liczymy pary sąsiednich symboli, każdą tyle razy, ile razy występuje jej słowo, i scalamy najczęstszą parę. Przy remisie wybieramy najmniejszą parę: porównujemy lewe symbole, a gdy są równe, prawe, tak jak Python porównuje krotki napisów.

| Krok | Najczęstsze pary (liczba) | Scalamy | Słowa po scaleniu (liczby) |
|---|---|---|---|
| 1 | (`c`, `k`), (`o`, `c`): 13 | `c` + `k` → `ck` | `d o ck </w>` 5, `d o ck s </w>` 2, `s t o ck </w>` 3, `s t o ck s </w>` 2, `s o ck </w>` 1 |
| 2 | (`o`, `ck`): 13 | `o` + `ck` → `ock` | `d ock </w>` 5, `d ock s </w>` 2, `s t ock </w>` 3, `s t ock s </w>` 2, `s ock </w>` 1 |
| 3 | (`ock`, `</w>`): 9 | `ock` + `</w>` → `ock</w>` | `d ock</w>` 5, `d ock s </w>` 2, `s t ock</w>` 3, `s t ock s </w>` 2, `s ock</w>` 1 |

Reguły w kolejności nauki: 1. (`c`, `k`), 2. (`o`, `ck`), 3. (`ock`, `</w>`).
<!-- /generated -->

W kroku 1 pary (`c`, `k`) i (`o`, `c`) są w każdym słowie, więc obie mają 5 + 2 + 3 + 2 + 1 = 13. Remis wygrywa (`c`, `k`), bo „c” jest przed „o”. Kto przy remisie bierze pierwszą znalezioną parę, dostaje (`o`, `c`), bo w `dock` „o” i „c” stoją przed „c” i „k”. W kroku 2 para (`o`, `ck`) znów jest w każdym słowie. W kroku 3 najczęstsza jest (`ock`, `</w>`): w `dock`, `stock` i `sock`, razem 9. Bez ponownego liczenia par drugie i trzecie scalenie wyszłyby (`o`, `c`) i (`k`, `</w>`), czyli pary, których po kroku 1 nie ma już w żadnym słowie. Bez `</w>` wyszłoby (`d`, `ock`) z liczbą 7.

### 2. Podział słowa

<!-- generated:encode-trace example=encode_exercise lang=pl -->
Reguły w kolejności: 1. (`o`, `c`), 2. (`oc`, `k`), 3. (`k`, `s`), 4. (`d`, `oc`). Słowa: `docks`.

Słowo dzielimy na znaki i `</w>`, a potem stosujemy reguły po kolei, każdą w całym słowie, od lewej do prawej.

| Słowo | Krok | Czy zmienia słowo | Symbole |
|---|---|---|---|
| `docks` | podział na znaki | — | `d o c k s </w>` |
| | 1. (`o`, `c`) | tak | `d oc k s </w>` |
| | 2. (`oc`, `k`) | tak | `d ock s </w>` |
| | 3. (`k`, `s`) | nie | `d ock s </w>` |
| | 4. (`d`, `oc`) | nie | `d ock s </w>` |

Tokeny: `docks` → `d`, `ock`, `s`, `</w>`.
<!-- /generated -->

Po regule 2 w słowie nie ma już osobnego `k` ani `oc`, więc reguły 3 i 4 niczego nie zmieniają. Kto szuka najdłuższego znanego kawałka od lewej, dostaje `doc`, `ks`, `</w>`. Oba te kawałki tworzą reguły, ale nie w tej kolejności, w jakiej tokenizer się ich uczył.

### 3. Podatek językowy

Wersja polska ma 45 · 4 = 180 tokenów, a angielska 56 · 1,25 = 70. Wersja polska ma więc 180 / 70 ≈ 2,571 razy więcej tokenów, choć ma mniej słów. Częsty błąd to podzielenie samych tokenów na słowo, 4 / 1,25 = 3,2, czyli porównanie słowa ze słowem zamiast treści z treścią.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `pair_counts` sumuje liczby wystąpień słów w zwykłym słowniku. `merge_pair` przesuwa indeks o dwa po scaleniu i o jeden w przeciwnym razie. `learn_bpe` po każdym scaleniu liczy pary od nowa i buduje nowy słownik słów, a `encode` stosuje reguły po kolei do jednego słowa. To proste i wystarcza na słowa raportów. Na tekstach kursu notebook używa `learn` i `Tokenizer` z pakietu.

Alternatywy:

- [learn_bpe_with_incremental_counts.py](alternatives/learn_bpe_with_incremental_counts.py) liczy pary raz, a po każdym scaleniu poprawia liczby tylko w słowach, które zawierały scaloną parę: odejmuje ich stare pary i dodaje nowe. Reguły są te same, a na dużym tekście to dużo szybsze. Tak działa `learn` z pakietu;
- [encode_with_ranks.py](alternatives/encode_with_ranks.py) zamiast przechodzić przez wszystkie reguły, od razu szuka najwcześniejszej reguły po ostatnio użytej, której para jest w słowie. Reguła bez swojej pary w słowie niczego nie zmienia, a scalenie nie zostawia w słowie żadnego wystąpienia swojej pary, więc tokeny są takie same. Tak działa `Tokenizer` z pakietu;
- [pair_counts_with_counter.py](alternatives/pair_counts_with_counter.py) sumuje liczby przez `collections.Counter`.

## Pytania kontrolne

### 1. Bez znacznika końca słowa

Bez `</w>` kawałek na końcu słowa nie różni się od tego samego kawałka w środku. W polskich raportach formy „naprawiłem” i „wymieniłem” kończą się na „em”, a to samo „em” mogłoby stać w środku innego słowa. Z `</w>` tokenizer uczy się osobno `em</w>`, końcówki słowa. Bez niego z ciągu tokenów nie da się też odtworzyć, gdzie kończy się słowo: `robot` i `a` mogą być słowem „robota” albo słowami „robot” i „a”. W ćwiczeniu 1 brak znacznika zmienia już trzecie scalenie: (`d`, `ock`) zamiast (`ock`, `</w>`).

Dobra odpowiedź zawiera:

- że znacznik odróżnia kawałek na końcu słowa od tego samego kawałka w środku;
- że bez niego z tokenów nie da się odtworzyć granic słów;
- przykład z raportów, np. końcówki „em” albo „am”.

### 2. Polskie słowa w angielskim tokenizerze

Tokenizer uczy się scaleń tego, co jest częste w jego tekście uczącym. Po angielsku to angielskie słowa i końcówki („the”, „ing”, „ed”). Polskich liter z ogonkami i polskich końcówek prawie tam nie ma, więc polskie słowo dzieli się na litery i krótkie kawałki. W notebooku polski tekst z angielskim tokenizerem przy 1000 scaleń ma 4,15 tokenu na słowo, a z polskim 1,93. Cały polski tekst kursu ma wtedy ok. 2,35 razy więcej tokenów niż ta sama treść po angielsku, choć ma mniej słów. Dla użytkownika płatnej usługi oznacza to wyższy rachunek za tę samą treść, mniej treści w tym samym oknie kontekstu, np. krótszy dokument, który model może przeczytać naraz, i dłuższe czekanie na odpowiedź.

Dobra odpowiedź zawiera:

- wyjaśnienie, że scalenia odzwierciedlają częstości w tekście uczącym tokenizera;
- liczby z notebooka albo ich rząd wielkości;
- co najmniej dwa skutki: koszt, okno kontekstu, czas przetwarzania.

### 3. Model n-gramów na tokenach

Nowe słowo dzieli się na kawałki, które były w tekście uczącym. W najgorszym razie są to pojedyncze litery, a te prawie zawsze się pojawiły. Dlatego nieznanych tokenów jest 0,03%, a nieznanych słów 3,48%. Model coś za to traci. Zdanie ma 22,0 tokenu zamiast 12,5 słowa, więc kontekst *n* − 1 tokenów obejmuje mniej słów i model gorzej „pamięta”, o czym jest zdanie. Może też zmyślać słowa: przy *n* = 3 4,2% słów w próbkach nie ma w tekście uczącym, np. „temperationary” czy „jeżdża”. Przy *n* = 5 to 0,2%, a część z nich to poprawne słowa, np. „uporządkować”.

Dobra odpowiedź zawiera:

- wyjaśnienie, że nowe słowo składa się ze znanych kawałków;
- co najmniej jedną stratę: krótszy kontekst w słowach albo zmyślone słowa.

### 4. Tokenizer na bajtach

Tokenizer na bajtach zaczyna od wszystkich 256 możliwych bajtów, a każdy tekst w UTF-8 to ciąg bajtów. Nie ma więc znaku, którego nie dałoby się zapisać jego symbolami. Litera bez znaków diakrytycznych to w UTF-8 jeden bajt, a „ą” czy „ł” to dwa. Polska litera zaczyna więc jako dwa symbole, a połączyć je może dopiero scalenie. Takich scaleń jest dużo tylko wtedy, gdy polski tekst był częsty w danych uczących tokenizera.

Dobra odpowiedź zawiera:

- że 256 bajtów pokrywa każdy tekst;
- że polska litera z ogonkiem to dwa bajty, więc zaczyna jako dwa symbole;
- że to, czy scalenia je połączą, zależy od danych uczących tokenizera.

### 5. Wybór tokenizera dla polskiego asystenta

Trzeba zmierzyć liczbę tokenów na słowo, a lepiej liczbę tokenów tej samej treści, na polskim tekście, którego tokenizer nie widział przy uczeniu. Tekst powinien być podobny do tego, który asystent będzie dostawał: rozmowy, dokumenty firmy, słownictwo branżowe, z odmianą i polskimi literami. Warto porównać kilka tokenizerów na tym samym tekście i na jego tłumaczeniu na angielski, żeby zobaczyć podatek językowy. Warto też sprawdzić, jak tokenizer dzieli ważne słowa (nazwy produktów, terminy) i formy jednego słowa, oraz ile kosztuje i ile mieści się w oknie kontekstu typowy dokument.

Dobra odpowiedź zawiera:

- pomiar tokenów na słowo albo tokenów na treść;
- tekst polski, podobny do docelowego i niewidziany przy uczeniu tokenizera;
- porównanie kilku tokenizerów albo z wersją angielską.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, słowa raportów i tokeny na słowo przed scaleniami / po 30 | polskie: 44 różne słowa, 6835 razem, 7,32 / 4,31; angielskie: 40 różnych słów, 9153 razem, 5,36 / 2,94 |
| Eksperyment 1, pierwsze reguły raportów | polskie: ob, er, ni, ot, obot, robot, i`</w>`, y`</w>`, e`</w>`, robot`</w>`; „naprawiłem” → n a p r a w ił em`</w>`, „naprawiłam” → n a p r a w ił a m`</w>` |
| Eksperyment 3, tokeny na słowo przy 0 / 100 / 250 / 500 / 1000 / 2000 scaleń | tekst polski, tokenizer polski: 6,36 / 3,74 / 2,94 / 2,40 / 1,93 / 1,54; tekst polski, tokenizer angielski: 6,36 / 4,98 / 4,64 / 4,48 / 4,15 / 3,93; tekst angielski, tokenizer angielski: 5,40 / 2,81 / 2,21 / 1,80 / 1,45 / 1,18; tekst angielski, tokenizer polski: 5,40 / 4,03 / 3,56 / 3,13 / 2,86 / 2,50 |
| Eksperyment 4, tokeny całego tekstu kursu, 1000 scaleń | słowa: polskie 91 686, angielskie 111 397; polski z polskim tokenizerem 177 070, polski z angielskim 380 186, angielski z angielskim 161 707, angielski z polskim 318 427; polski z angielskim / angielski z angielskim: 2,35; polski z polskim / angielski z angielskim: 1,10 |
| Eksperyment 5, tokeny w tokenizerze polskim / angielskim | „robotem”: robo tem`</w>` / robo te m`</w>`; „naprawiłem”: na pra wi ł em`</w>` / n ap ra wi ł e m`</w>`; „przeszukiwanie”: 1 token / 11 tokenów; „searching”: 5 tokenów / 3 tokeny |
| Eksperyment 6, nieznane słowa / nieznane tokeny w części testowej | polski: 3,48% / 0,03%; angielski: 1,06% / 0,01%; zdanie testowe: polskie 12,5 słowa i 22,0 tokenu, angielskie 14,5 słowa i 20,1 tokenu |
| Eksperyment 6, słowa zmyślone w 300 próbkach | *n* = 3: 128 z 3013 (4,2%); *n* = 5: 5 z 3060 (0,2%) |
| Czas działania notebooka | 13,0–13,4 s na wersję językową, razem z uruchomieniem środowiska i jądra |
