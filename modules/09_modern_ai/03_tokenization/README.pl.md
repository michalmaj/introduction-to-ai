[English](README.md) | **Polski**

# Lekcja 9.3 — Tokenizacja

**Opcjonalna** · Wymagania: 9.2 Ograniczenia i odpowiedzialność (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- wyjaśnisz, czym jest token i dlaczego model językowy nie widzi ani słów, ani liter, tylko tokeny;
- zaimplementujesz kodowanie par bajtów (BPE) na znakach: liczenie par, scalanie, uczenie reguł i dzielenie nowego słowa;
- zmierzysz na tekstach kursu, ile tokenów na słowo daje tokenizer w zależności od języka tekstu i od tekstu, na którym się uczył;
- sprawdzisz, co się dzieje z modelem n-gramów z lekcji 9.1, gdy zamiast słów dostaje tokeny;
- ocenisz, kogo dotyka „podatek językowy” w usługach, które liczą tokeny.

## Problem

W lekcjach 9.1 i 9.2 tokenem było słowo. Na tekstach kursu ten wybór sporo kosztował:

- 3,5% słów polskiego tekstu testowego nie wystąpiło w tekście uczącym (po angielsku 1,1%). Model nie ma dla nich żadnego prawdopodobieństwa, więc zamienialiśmy je na `<unk>`;
- polski tekst uczący ma ok. 8800 różnych słów, a angielski ok. 4000, choć to te same lekcje;
- każda forma słowa jest osobnym słowem. „Robot”, „robota”, „robotem” i „robotowi” model poznaje osobno, a to, co wie o „naprawiłem”, nic mu nie mówi o „naprawiłam”.

Można zejść do pojedynczych znaków. Nieznanych tokenów wtedy prawie nie ma, bo nowe słowo składa się ze znaków, które model już widział. Zdania robią się jednak długie: polskie słowo tekstu kursu ma średnio 5,4 znaku, więc kontekst kilku tokenów modelu n-gramów obejmuje ledwie kawałek słowa.

Duże modele językowe wybierają coś pośredniego. Częste słowa są jednym tokenem, a rzadkie składają się z kilku kawałków. Jak wybrać te kawałki? Ta lekcja buduje taki tokenizer od zera, metodą kodowania par bajtów, i mierzy, co z tego wynika dla tekstu po polsku.

## Intuicja

Weź wszystkie słowa tekstu, każde podzielone na litery, i sprawdź, które dwa sąsiednie symbole występują razem najczęściej. Sklej je w jeden symbol i policz jeszcze raz. Po kilkuset takich krokach najczęstsze słowa są już jednym symbolem. Częste początki i końcówki, np. „na…” albo „…em”, też, a rzadkie słowa zostają podzielone na kilka kawałków. Lista sklejeń, w kolejności, w jakiej je znajdowaliśmy, to cały tokenizer.

## Kodowanie par bajtów

Philip Gage opisał kodowanie par bajtów (*byte pair encoding*, BPE) w 1994 roku jako metodę kompresji: najczęstszą parę bajtów w pliku zastępuje się jednym bajtem, którego plik nie używa, i powtarza się to, dopóki się opłaca. Sennrich, Haddow i Birch (2016) przenieśli ten pomysł na słowa, żeby system tłumaczenia maszynowego radził sobie z rzadkimi słowami. Zamiast bajtów pliku sklejali znaki słów. Tę wersję piszemy w lekcji.

- **Symbol** to kawałek tekstu, na początku jeden znak. Każde słowo zaczyna jako ciąg swoich znaków zakończony **znacznikiem końca słowa** `</w>`: „dock” to `d o c k </w>`.
- **Znacznik końca słowa** odróżnia kawałek na końcu słowa od tego samego kawałka w środku: `k</w>` kończy słowo, a `k` nie. Dzięki niemu z tokenów da się odtworzyć granice słów.
- **Pary liczymy z wagą.** Tekst daje słowa i liczbę wystąpień każdego z nich. Para sąsiednich symboli w słowie, które występuje 4 razy, liczy się 4 razy.
- **Krok uczenia.** Znajdź najczęstszą parę, zapisz ją jako regułę i scal ją we wszystkich słowach. Potem policz pary od nowa, bo scalenie tworzy nowe pary, np. (`ck`, `</w>`), a niektóre stare usuwa.
- **Scalanie** idzie od lewej do prawej, a wystąpienia pary nie nachodzą na siebie: `a a a` z parą (`a`, `a`) daje `aa a`. Porównujemy całe symbole. W `ca b` nie ma pary (`a`, `b`), choć tekst „cab” zawiera „ab”.
- **Remis.** Gdy kilka par ma tę samą liczbę, wybieramy najmniejszą tak, jak Python porównuje krotki napisów: najpierw lewe symbole, a gdy są równe, prawe. Znak `<`, od którego zaczyna się `</w>`, jest w tym porządku przed literami. To reguła kursu, żeby wyniki dało się powtórzyć. Inne implementacje rozstrzygają remisy inaczej, a na dużym tekście remisy zdarzają się rzadko.
- **Koniec.** Uczenie kończy się po zadanej liczbie scaleń albo wcześniej, gdy każde słowo jest już jednym symbolem.

Przykład: słowa z dziennika robota, `pick` (pobierz) i `dock` (zadokuj) w dwóch formach.

<!-- generated:bpe-trace example=bpe_worked lang=pl -->
Słowa z dziennika robota i ich liczby: `pick` 4, `picked` 3, `dock` 3, `docked` 2. Liczba scaleń: 3.

Każde słowo zaczyna jako ciąg swoich znaków zakończony `</w>`. W każdym kroku liczymy pary sąsiednich symboli, każdą tyle razy, ile razy występuje jej słowo, i scalamy najczęstszą parę. Przy remisie wybieramy najmniejszą parę: porównujemy lewe symbole, a gdy są równe, prawe, tak jak Python porównuje krotki napisów.

| Krok | Najczęstsze pary (liczba) | Scalamy | Słowa po scaleniu (liczby) |
|---|---|---|---|
| 1 | (`c`, `k`): 12 | `c` + `k` → `ck` | `p i ck </w>` 4, `p i ck e d </w>` 3, `d o ck </w>` 3, `d o ck e d </w>` 2 |
| 2 | (`ck`, `</w>`), (`i`, `ck`), (`p`, `i`): 7 | `ck` + `</w>` → `ck</w>` | `p i ck</w>` 4, `p i ck e d </w>` 3, `d o ck</w>` 3, `d o ck e d </w>` 2 |
| 3 | (`p`, `i`): 7 | `p` + `i` → `pi` | `pi ck</w>` 4, `pi ck e d </w>` 3, `d o ck</w>` 3, `d o ck e d </w>` 2 |

Reguły w kolejności nauki: 1. (`c`, `k`), 2. (`ck`, `</w>`), 3. (`p`, `i`).
<!-- /generated -->

Para (`c`, `k`) jest w każdym słowie, więc w kroku 1 ma 4 + 3 + 3 + 2 = 12. W kroku 2 trzy pary mają po 7: (`ck`, `</w>`) w `pick` i `dock`, a (`i`, `ck`) i (`p`, `i`) w `pick` i `picked`. Wygrywa (`ck`, `</w>`), bo „ck” jest przed „i” i „p”. Para (`ck`, `</w>`) powstała dopiero po kroku 1, więc bez ponownego liczenia nie dałoby się jej znaleźć. Po kroku 3 słowo `pick` ma już tylko dwa symbole, `pi` i `ck</w>`.

## Kodowanie nowego słowa

Reguły w kolejności nauki to tokenizer. Słowo dzielimy na znaki i `</w>`, a potem stosujemy reguły po kolei, każdą w całym słowie, tak samo jak przy uczeniu.

<!-- generated:encode-trace example=encode_worked lang=pl -->
Reguły w kolejności: 1. (`c`, `k`), 2. (`ck`, `</w>`), 3. (`p`, `i`). Słowa: `picking`, `dock`.

Słowo dzielimy na znaki i `</w>`, a potem stosujemy reguły po kolei, każdą w całym słowie, od lewej do prawej.

| Słowo | Krok | Czy zmienia słowo | Symbole |
|---|---|---|---|
| `picking` | podział na znaki | — | `p i c k i n g </w>` |
| | 1. (`c`, `k`) | tak | `p i ck i n g </w>` |
| | 2. (`ck`, `</w>`) | nie | `p i ck i n g </w>` |
| | 3. (`p`, `i`) | tak | `pi ck i n g </w>` |
| `dock` | podział na znaki | — | `d o c k </w>` |
| | 1. (`c`, `k`) | tak | `d o ck </w>` |
| | 2. (`ck`, `</w>`) | tak | `d o ck</w>` |
| | 3. (`p`, `i`) | nie | `d o ck</w>` |

Tokeny: `picking` → `pi`, `ck`, `i`, `n`, `g`, `</w>`; `dock` → `d`, `o`, `ck</w>`.
<!-- /generated -->

Słowa `picking` nie było wśród słów, na których tokenizer się uczył, a i tak dzieli się na znane kawałki i pojedyncze litery. W `picking` po `ck` nie ma `</w>`, więc reguła 2 niczego nie zmienia. Znak, którego nie zna żadna reguła, np. „ż” w tokenizerze uczonym na angielskim tekście, zostaje osobnym tokenem.

Kolejność reguł ma znaczenie, bo późniejsza reguła może potrzebować symbolu zrobionego przez wcześniejszą: (`ck`, `</w>`) potrzebuje `ck`. Inna kolejność albo szukanie najdłuższego znanego kawałka daje inne tokeny niż te, na których uczył się model.

Stosowanie wszystkich reguł po kolei jest proste, ale wolne, bo przy 2000 reguł każde słowo przechodzi przez wszystkie. Tokenizer w pakiecie kursu (`introai.language.bpe`) od razu przeskakuje do następnej reguły, która zmienia słowo, i daje te same tokeny.

## Znaki i bajty

W tej lekcji początkowe symbole to znaki, czyli napisy Pythona. Tokenizery dużych modeli często zaczynają od bajtów kodowania UTF-8. W nim litera bez znaków diakrytycznych zajmuje jeden bajt, a „ą”, „ł” czy „ż” zajmują dwa. Radford i in. (2019) opisali taki tokenizer na bajtach dla modelu GPT-2.

Tokenizer na bajtach zaczyna od 256 symboli, po jednym na każdy możliwy bajt. Nigdy więc nie spotyka nieznanego symbolu: każdy tekst w każdym języku, także z emoji, jest ciągiem bajtów. Ceną jest długość. Polska litera z ogonkiem zaczyna jako dwa symbole i dopiero scalenia mogą je połączyć. Jeśli tokenizer uczył się głównie na tekście angielskim, scaleń dotyczących polskich liter jest mało, a polskie słowa rozpadają się na więcej kawałków.

## Podatek językowy

Liczba tokenów na słowo zależy od języka tekstu i od tekstu, na którym uczył się tokenizer. Tokenizer uczony po angielsku zna angielskie słowa i końcówki. Polskie słowa, z literami z ogonkami i wieloma formami, dzieli na drobne kawałki. Petrov i in. (2023) porównali tokenizery znanych modeli na tym samym tekście przetłumaczonym na wiele języków. Długości po tokenizacji różniły się między językami nawet 15 razy.

To ma praktyczne skutki:

- usługi z dużymi modelami językowymi pobierają opłatę za tokeny, więc ta sama treść kosztuje więcej w języku, który daje więcej tokenów;
- okno kontekstu, czyli to, ile tekstu model widzi naraz, liczy się w tokenach, więc w takim języku mieści się w nim mniej treści;
- dłuższy ciąg tokenów dłużej się przetwarza.

Jak to zmierzyć? Tokeny tej samej treści to liczba słów razy średnia liczba tokenów na słowo. Tokeny na słowo trzeba mierzyć na tekście, którego tokenizer nie widział przy uczeniu, bo na swoim tekście uczącym wypada lepiej. Przykład: ta sama instrukcja ma po polsku 30 słów, a po angielsku 40. Tokenizer daje 3,5 tokenu na polskie słowo i 1,5 tokenu na angielskie. Wersja polska ma 30 · 3,5 = 105 tokenów, a angielska 40 · 1,5 = 60. Wersja polska kosztuje więc 105 / 60 = 1,75 razy więcej tokenów, choć ma mniej słów. Notebook mierzy to samo na tekstach kursu.

## Tokeny w modelu językowym

Model n-gramów z lekcji 9.1 może liczyć tokeny zamiast słów. Zdanie staje się wtedy ciągiem kawałków słów, a w modelu zmieniają się trzy rzeczy:

- nieznane słowa prawie znikają, bo nowe słowo dzieli się na znane kawałki;
- kontekst *n* − 1 tokenów obejmuje mniej słów, bo słowo ma średnio więcej niż jeden token;
- model może napisać słowo, którego nie ma w danych, sklejając kawałki w nowy sposób. Czasem to poprawna forma, której model nie widział, częściej nic nieznaczący wyraz.

Notebook mierzy wszystkie trzy.

## Ograniczenia

- **Mały tekst i znaki.** Tokenizer uczy się na tekstach kursu: ok. 80 tys. słów po polsku i 100 tys. po angielsku. Tokenizery dużych modeli uczą się na ogromnych zbiorach tekstów w wielu językach i często zaczynają od bajtów.
- **Podział tekstu na słowa jest uproszczony.** Tokenizery dużych modeli najpierw dzielą tekst własnymi regułami (spacje, interpunkcja, cyfry) i często doklejają spację do początku słowa zamiast znacznika końca słowa. U nas słowa daje funkcja `words` z lekcji 9.1, która zmienia litery na małe i pomija cyfry.
- **BPE nie zna gramatyki.** Kawałki są częste, a nie sensowne. Nie muszą być rdzeniami ani końcówkami: polski tokenizer kursu dzieli „robotem” na `robo` i `tem`, a nie na „robot” i „em”.
- **Reguła remisu jest umowna.** Inna reguła daje na małym tekście trochę inne reguły scalania.

## Pseudokod

```text
function PAIR-COUNTS(words) returns {pair: count}
    counts ← an empty map
    for each (symbols, count) in words
        for each pair of neighbouring symbols (left, right) in symbols
            counts[(left, right)] ← counts[(left, right)] + count     ▷ 0 when not there yet
    return counts

function MERGE-PAIR(symbols, pair) returns symbols
    out ← an empty list; i ← 0
    while i < length(symbols)
        if i + 1 < length(symbols) and (symbols[i], symbols[i + 1]) = pair then
            append symbols[i] + symbols[i + 1] to out; i ← i + 2     ▷ occurrences never overlap
        else
            append symbols[i] to out; i ← i + 1
    return out

function LEARN-BPE(word-counts, merges) returns a list of rules
    if merges < 0 then error
    words ← {the characters of w followed by END-OF-WORD: count} for each (w, count)
    rules ← an empty list
    repeat merges times
        counts ← PAIR-COUNTS(words)                    ▷ again after every merge
        if counts is empty then stop                   ▷ every word is one symbol
        best ← the pair with the largest count; ties: the smallest pair
        append best to rules
        replace each symbols in words by MERGE-PAIR(symbols, best)
    return rules

function ENCODE(word, rules) returns tokens
    symbols ← the characters of word followed by END-OF-WORD
    for each rule in rules, in order
        symbols ← MERGE-PAIR(symbols, rule)
    return symbols
```

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: trzy scalenia na słowach z dziennika, podział dwóch słów i rachunek podatku językowego.

### Twoja kolej

**1. Scalenia.** Wypisz trzy pierwsze reguły scalania.

<!-- generated:bpe-trace example=bpe_exercise lang=pl show=inputs -->
Słowa z dziennika robota i ich liczby: `dock` 5, `docks` 2, `stock` 3, `stocks` 2, `sock` 1. Liczba scaleń: 3.
<!-- /generated -->

**2. Podział słowa.** Podziel słowo na tokeny.

<!-- generated:encode-trace example=encode_exercise lang=pl show=inputs -->
Reguły w kolejności: 1. (`o`, `c`), 2. (`oc`, `k`), 3. (`k`, `s`), 4. (`d`, `oc`). Słowa: `docks`.
<!-- /generated -->

**3. Podatek językowy.** Instrukcja obsługi robota ma po polsku 45 słów, a po angielsku 56. Tokenizer daje średnio 4 tokeny na polskie słowo i 1,25 tokenu na angielskie. Ile razy więcej tokenów ma wersja polska niż angielska?

Wpisz w `task.py`:

- `MERGES`: trzy pierwsze reguły z punktu 1, w kolejności nauki, jako krotkę par napisów;
- `TOKENS`: tokeny słowa z punktu 2 jako krotkę napisów, razem z `</w>` tam, gdzie się znajdzie;
- `TOKEN_RATIO`: liczbę tokenów wersji polskiej podzieloną przez liczbę tokenów wersji angielskiej z punktu 3.

## Własności

| Własność | BPE na znakach |
|---|---|
| Nieznane symbole | tylko znaki, których nie było w tekście uczącym; w BPE na bajtach żadnych |
| Słowo → tokeny | zawsze te same tokeny dla tych samych reguł |
| Odwracalność | sklejone tokeny bez `</w>` dają z powrotem słowo |
| Liczba scaleń | wybór projektanta: więcej scaleń daje mniej tokenów na słowo i większy słownik tokenów |
| Słownik tokenów | znaki tekstu uczącego i co najwyżej jeden nowy symbol na każde scalenie |
| Koszt uczenia (prosta wersja) | każde scalenie liczy pary we wszystkich słowach od nowa |

## Częste błędy

1. **Każde słowo raz.** `pair_counts` liczy pary każdego słowa raz, a nie tyle razy, ile razy to słowo występuje. Słowo, które w tekście pojawia się sto razy, waży wtedy tyle samo co słowo użyte raz.
2. **Scalanie tekstu zamiast symboli.** `merge_pair` skleja symbole spacjami i zamienia tekst pary. Wtedy `ca b` z parą (`a`, `b`) staje się `cab`, choć symbolu `a` tam nie ma.
3. **Scalanie od prawej.** `merge_pair` przegląda symbole od końca, więc `a a a` z parą (`a`, `a`) daje `a aa` zamiast `aa a`.
4. **Remis dla pierwszej znalezionej pary.** `learn_bpe` przy remisie bierze parę, którą znalazło jako pierwszą, więc wynik zależy od kolejności słów.
5. **Liczenie par tylko raz.** `learn_bpe` liczy pary raz, przed pierwszym scaleniem. Nie widzi wtedy par nowych symboli, takich jak (`ck`, `</w>`), a pary, które scalenie usunęło, dalej uważa za częste.
6. **Bez znacznika końca słowa.** `learn_bpe` dzieli słowa na same znaki, bez `</w>`. Kawałek na końcu słowa nie różni się wtedy od tego samego kawałka w środku, a z tokenów nie da się odtworzyć granic słów.
7. **Najdłuższy znany kawałek.** `encode` tnie słowo od lewej na najdłuższe kawałki, jakie tworzą reguły, zamiast stosować reguły po kolei. Daje to inne tokeny niż te, na których uczył się model.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Reguły zapisz jako krotkę par napisów, np. `(("x", "y"), ("xy", "z"))` dla dwóch reguł, a tokeny jako krotkę napisów, np. `("ab", "c</w>")`. Stosunek zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Testy porównują reguły i tokeny dokładnie, a stosunek z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje według pseudokodu:

- `pair_counts(words)`: słownik {(lewy, prawy): liczba};
- `merge_pair(symbols, pair)`: krotka symboli po scaleniu;
- `learn_bpe(word_counts, merges)`: lista reguł w kolejności nauki, każda jako krotka dwóch napisów;
- `encode(word, rules)`: lista tokenów.

`words` to słownik {krotka symboli: liczba wystąpień}, a `word_counts` to słownik {słowo: liczba wystąpień}. `END_OF_WORD` jest już zdefiniowane w `task.py`. Żadna funkcja nie zmienia tego, co dostaje.

Testy sprawdzają:

- `END_OF_WORD`: ten sam napis co w kursie;
- `pair_counts`: wagę słów, tę samą parę w dwóch słowach, dwie pary (`a`, `a`) w `a a a`, słowa z jednym symbolem i pierwszy krok przykładu rozwiązanego;
- `merge_pair`: kilka wystąpień pary, `a a a` i `a a a a`, porównanie całych symboli (`ca b`), słowo bez tej pary i listę zamiast krotki;
- `learn_bpe`: najpierw Twoje `pair_counts` i `merge_pair`, potem znacznik końca słowa, remis, w którym pierwsza znaleziona, największa i najmniejsza para są różne, ponowne liczenie par po scaleniu, przykład rozwiązany, 0 scaleń, błąd przy ujemnej liczbie scaleń i koniec uczenia, gdy każde słowo jest jednym symbolem;
- `encode`: najpierw Twoje `merge_pair`, potem przykład rozwiązany, znak, którego nie zna żadna reguła, brak reguł i przypadek, w którym kolejność reguł daje inne tokeny niż najdłuższy znany kawałek; a także to, że tokeny każdego słowa raportów serwisowych sklejają się z powrotem w to słowo;
- to, że Twoje `learn_bpe` uczy się na słowach polskich i angielskich raportów serwisowych tych samych 100 reguł co tokenizer kursu, a `encode` dzieli każde z tych słów tak samo jak on;
- to, że funkcje nie zmieniają tego, co dostają.

`task.py` nie importuje niczego z pakietu kursu.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/09_modern_ai/03_tokenization
```

Zacznij od `pair_counts` i `merge_pair`, potem napisz `learn_bpe` i `encode`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, po co jest `</w>` i dlaczego pary trzeba liczyć od nowa po każdym scaleniu.
- Potrafisz wyjaśnić, od czego zależy, ile tokenów ma ta sama treść w różnych językach.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Pomiarów na tekstach kursu.** Testy porównują Twoje funkcje z kursem na słowach raportów serwisowych, których jest ok. 40 w każdym języku. Na tekstach kursu notebook używa szybszego tokenizera z pakietu (`introai.language.bpe`), który najpierw porównuje z Twoimi funkcjami.
- **Szybkości.** Prosta wersja `learn_bpe` po każdym scaleniu liczy pary we wszystkich słowach. Na 9000 słów i 2000 scaleń trwałoby to długo. Testy nie mierzą czasu.
- **Twoich wniosków.** Testy nie oceniają, co wynika z pomiarów dla użytkowników różnych języków. To jest treść pytań kontrolnych.
- **Obejścia zakazu importu.** Test wykrywa zwykły import z modułów `reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Twoje BPE na raportach serwisowych: 30 scaleń ze słów polskich i angielskich raportów, pierwsze reguły, tokeny form „naprawiłem” i „naprawiłam” oraz tokeny na słowo.
2. Sprawdzenie: tokenizer pakietu wobec Twoich funkcji na słowach raportów, przy 100 scaleniach.
3. Tokeny na słowo a liczba scaleń (od 0 do 2000) na tekstach kursu, dla tekstu w każdym języku z tokenizerem uczonym w tym samym i w drugim języku.
4. Podatek językowy: ile tokenów ma cały tekst kursu po polsku i po angielsku przy 1000 scaleń.
5. Odmiana: formy słów „robot” i „naprawić” oraz „przeszukiwanie” i „searching” w obu tokenizerach.
6. Tokeny w modelu n-gramów: nieznane słowa wobec nieznanych tokenów, próbki modelu przy *n* = 3 i 5 zamienione z powrotem na słowa i udział słów zmyślonych.
7. Twoja kolej: inna liczba scaleń, tokenizer uczony na obu językach naraz albo inne słowa.

## Pytania kontrolne

1. Co by się zmieniło, gdyby tokenizer nie dodawał znacznika końca słowa? Posłuż się przykładem z raportów serwisowych.
2. Dlaczego tokenizer uczony na tekście angielskim dzieli polskie słowa na wiele kawałków? Co to oznacza dla polskiego użytkownika płatnej usługi z ograniczonym oknem kontekstu?
3. Dlaczego model n-gramów na tokenach prawie nie ma nieznanych tokenów i co przy tym traci?
4. Dlaczego tokenizer na bajtach nigdy nie spotyka nieznanego znaku i dlaczego polska litera kosztuje w nim więcej niż angielska?
5. Firma wybiera tokenizer dla asystenta, który ma rozmawiać po polsku. Co trzeba zmierzyć przed wyborem i na jakim tekście?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: pair_counts</summary>

Zacznij od pustego słownika `counts`. Dla każdej pary `symbols, count` z `words.items()` przejdź po sąsiednich symbolach: `zip(symbols, symbols[1:])` daje krotki `(lewy, prawy)`. Do `counts[(lewy, prawy)]` dodaj `count`, a nie 1. Słowo z jednym symbolem nie da żadnej pary.

</details>

<details>
<summary>Podpowiedź 2: merge_pair</summary>

Idź indeksem `i` od lewej. Gdy `symbols[i]` i `symbols[i + 1]` to para, dodaj do wyniku ich sklejenie i przesuń `i` o 2. W przeciwnym razie dodaj `symbols[i]` i przesuń `i` o 1. Porównuj symbole, nie tekst: nie sklejaj wszystkiego w jeden napis.

</details>

<details>
<summary>Podpowiedź 3: learn_bpe</summary>

Zbuduj `words = {tuple(word) + (END_OF_WORD,): count ...}`. W pętli policz `counts = pair_counts(words)` i przerwij, gdy jest pusty. Najczęstszą parę z najmniejszą przy remisie daje `min(counts, key=lambda pair: (-counts[pair], pair))`. Zapisz ją, a potem zbuduj nowy słownik `words`, w którym każde słowo przeszło przez `merge_pair`.

</details>

<details>
<summary>Podpowiedź 4: encode</summary>

Zacznij od `tuple(word) + (END_OF_WORD,)` i dla każdej reguły po kolei zastąp symbole wynikiem `merge_pair(symbols, rule)`. Na końcu zwróć listę. Nie szukaj najdłuższego kawałka: o tokenach decyduje kolejność reguł.

</details>

## Co zapamiętać

- Model językowy widzi tokeny. Od ich wyboru zależy, ile nieznanych słów ma model, jak długie są zdania i ile kosztuje tekst.
- BPE zaczyna od znaków i skleja najczęstszą parę, licząc pary od nowa po każdym scaleniu. Częste słowa stają się jednym tokenem, a rzadkie dzielą się na kawałki, więc nieznane słowa prawie znikają.
- Tokenizer to lista reguł w kolejności nauki. Nowe słowo dzieli się, stosując je po kolei.
- Liczba tokenów zależy od języka i od tekstu, na którym uczył się tokenizer. Język słabo reprezentowany w tym tekście płaci więcej: wyższy rachunek, mniej treści w oknie kontekstu, dłuższe przetwarzanie.
- Kawałki BPE są częste, a nie sensowne: nie muszą odpowiadać rdzeniom ani końcówkom.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/09_modern_ai/03_tokenization/](../../../solutions/09_modern_ai/03_tokenization/).
- Lekcja opcjonalna [9.4 Ocena odpowiedzi systemów AI](../04_evaluating_ai_answers/README.pl.md) pokazuje, jak sprawdzać odpowiedzi systemu w źródle prawdy i jak je oceniać, żeby „nie wiem” nie przegrywało ze zgadywaniem.

## Bibliografia

- P. Gage, „A new algorithm for data compression”, *The C Users Journal* 12(2), 1994, s. 23–38.
- R. Sennrich, B. Haddow, A. Birch, „Neural machine translation of rare words with subword units”, *Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics*, 2016, s. 1715–1725.
- A. Radford, J. Wu, R. Child, D. Luan, D. Amodei, I. Sutskever, „Language models are unsupervised multitask learners”, raport techniczny OpenAI, 2019.
- A. Petrov, E. La Malfa, P. H. S. Torr, A. Bibi, „Language model tokenizers introduce unfairness between languages”, *Advances in Neural Information Processing Systems 36 (NeurIPS)*, 2023; arXiv:2305.15425.
