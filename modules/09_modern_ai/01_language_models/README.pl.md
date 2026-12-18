[English](README.md) | **Polski**

# Lekcja 9.1 — Modele generatywne i językowe

**Core** · Wymagania: 6.3 Decyzje przy niepewności, 7.3 Perceptron i mała sieć neuronowa (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- wyjaśnisz, czym model generatywny różni się od klasyfikatora;
- policzysz ręcznie prawdopodobieństwa bigramów, z wygładzaniem i bez, wpływ temperatury i perpleksję krótkiego tekstu;
- zaimplementujesz model n-gramowy: zliczenia, rozkład następnego słowa, temperaturę, generowanie i perpleksję;
- zmierzysz, jak długość kontekstu zmienia generowany tekst i perpleksję na tekście, którego model nie widział, po polsku i po angielsku;
- opiszesz, co duży model językowy ma ponad model n-gramowy, a co z nim dzieli.

## Problem

Serwis magazynu prowadzi rejestr napraw. Przy każdym robocie zapisuje objawy, które zgłosił operator, i naprawę, którą wykonał technik. Technik pisze też krótki raport, na przykład:

> Robot r-0005. Objawy: wolna jazda i gorący silnik. Zmniejszyłem obciążenie robota. Do obserwacji.
>
> Robot r-0006. Operator zgłosił wolne ładowanie. Nie stwierdziłem usterki. Do obserwacji.

W archiwum jest 595 takich raportów. Czy program, który je przeczytał, potrafi napisać kolejny? Co musiałby w tym celu wiedzieć?

**Skąd są raporty.** Raporty w tym kursie nie są prawdziwymi dokumentami. Wygenerował je sam kurs z rejestru napraw, którego używa też opcjonalna lekcja 6.6. Jest w nim 3000 robotów wylosowanych z sieci diagnostyki z lekcji 6.2: każdy ma objawy (czerwona lampka baterii, wolne ładowanie, wolna jazda, gorący silnik) i właściwą naprawę z lekcji 6.3. Każdy robot z co najmniej jednym objawem dostał raport złożony z szablonów: jeden z trzech sposobów opisu objawów, zdanie o naprawie i jedno z trzech zakończeń. Pierwsze 2000 robotów daje 595 raportów uczących, a kolejne 1000 daje 304 raporty testowe. Raporty nie podają żadnych nazwisk. Technik pisze w pierwszej osobie, więc po polsku forma czasownika zdradza, czy raport napisała kobieta („wymieniłam”), czy mężczyzna („wymieniłem”). Udział raportów pisanych przez kobiety ustalił kurs: przy każdym raporcie losował płeć autora, kobietę z prawdopodobieństwem 0,2, a mężczyznę z prawdopodobieństwem 0,8. Kobiety napisały 18,3% raportów uczących. Lekcja 9.2 wraca do tego wyboru. Każdy raport ma też wersję angielską o tej samej treści.

Żeby nie zależeć od szablonów kursu, druga część eksperymentów używa prawdziwego tekstu: zamrożonych tekstów lekcji 0–8 tego kursu, po polsku i po angielsku.

## Intuicja

Klasyfikator z lekcji 7.1 odpowiada na pytanie „która etykieta?”. Dostaje robota i zwraca jedną naprawę. **Model generatywny** odpowiada na inne pytanie: „co może być dalej i z jaką szansą?”. Zwraca rozkład prawdopodobieństwa, a z rozkładu da się losować. Losowanie raz po raz daje nowy tekst.

**Model językowy** to model generatywny dla tekstu. Dostaje początek tekstu i zwraca rozkład następnego słowa. Tak działa podpowiadanie słów w klawiaturze telefonu. Po słowach „Nie stwierdziłem” najbardziej prawdopodobne jest „usterki”, a po „Wymieniłem” słowo „baterię”. Żeby napisać cały raport, model losuje pierwsze słowo, dopisuje je, losuje następne i tak dalej, aż wylosuje koniec tekstu.

Skąd wziąć te prawdopodobieństwa? Najprościej je policzyć: sprawdzić w archiwum, co pisano po danych słowach i jak często.

## Model językowy

Tekst to ciąg słów *w*<sub>1</sub>, *w*<sub>2</sub>, …, *w*<sub>*m*</sub>. Jego prawdopodobieństwo rozkłada się na iloczyn prawdopodobieństw kolejnych słów, tak jak rozkład łączny w sieci bayesowskiej z lekcji 6.2. To **reguła łańcuchowa**:

$$P(w_1, \dots, w_m) = \prod_{i=1}^{m} P(w_i \mid w_1, \dots, w_{i-1}).$$

Każdy czynnik zależy od wszystkich wcześniejszych słów, a tak długie początki występują w archiwum najwyżej raz. **Założenie Markowa** skraca je: następne słowo zależy tylko od *n* − 1 słów przed nim. To **model n-gramowy**. Przy *n* = 1 (**unigramy**) słowa nie zależą od niczego, przy *n* = 2 (**bigramy**) od jednego słowa wcześniej, a przy *n* = 3 (**trigramy**) od dwóch.

Dwa tokeny specjalne zaznaczają granice zdania. Każde zdanie dostaje z przodu *n* − 1 tokenów `<s>` (START), żeby pierwsze słowo też miało kontekst, a na końcu token `</s>` (END). Model przewiduje END tak jak każde słowo, bo musi wiedzieć, kiedy skończyć. START nigdy nie jest przewidywany: jest tylko kontekstem. Słownik *V* to słowa z danych uczących razem z END.

**Uczenie to liczenie.** Prawdopodobieństwo słowa *w* po kontekście *c* to część przypadków, w których po *c* było *w*:

$$P(w \mid c) = \frac{\mathrm{liczba}(c, w)}{\mathrm{liczba}(c)}.$$

Najmniejsze przykłady w tej lekcji to dzienniki zdarzeń robota. Każdy dziennik to jedno „zdanie” ze zdarzeniami `start`, `pick` (pobranie paczki), `charge` (ładowanie) i `dock` (powrót do doku):

<!-- generated:ngram-table example=bigram_worked lang=pl -->
Dzienniki zdarzeń robota, każdy to jedno zdanie: `start pick pick dock`, `start charge pick dock`, `start pick dock`. Słownik *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).

P(*w* | kontekst) = (liczba + *k*) / (suma + *k* · |*V*|). Bez wygładzania *k* = 0, z wygładzaniem add-1 *k* = 1.

| Kontekst | Następne zdarzenia (liczby) | Suma | P bez wygładzania | P z add-1 |
|---|---|---|---|---|
| `<s>` | `start` 3 | 3 | `start` 1 | `start` 0,5; każde inne 0,125 |
| `charge` | `pick` 1 | 1 | `pick` 1 | `pick` ≈ 0,3333; każde inne ≈ 0,1667 |
| `dock` | `</s>` 3 | 3 | `</s>` 1 | `</s>` 0,5; każde inne 0,125 |
| `pick` | `dock` 3, `pick` 1 | 4 | `dock` 0,75; `pick` 0,25 | `dock` ≈ 0,4444; `pick` ≈ 0,2222; każde inne ≈ 0,1111 |
| `start` | `pick` 2, `charge` 1 | 3 | `pick` ≈ 0,6667; `charge` ≈ 0,3333 | `pick` 0,375; `charge` 0,25; każde inne 0,125 |
<!-- /generated -->

W kolumnie bez wygładzania kontekst `charge` daje słowu `pick` prawdopodobieństwo 1, a wszystkim innym 0. W trzech dziennikach po ładowaniu zawsze było pobranie paczki, ale to nie znaczy, że inaczej być nie może. Zero jest groźne. Tekst ze zdarzeniem o prawdopodobieństwie 0 dostaje w całości prawdopodobieństwo 0, choćby wszystkie inne słowa pasowały idealnie. Jeśli robiłeś opcjonalną lekcję 6.6, znasz ten problem z naiwnego klasyfikatora Bayesa.

**Wygładzanie add-*k*** dodaje *k* do każdej liczby i *k* · |*V*| do sumy:

$$P(w \mid c) = \frac{\mathrm{liczba}(c, w) + k}{\mathrm{liczba}(c) + k\,|V|}.$$

Przy *k* = 1 to wygładzanie Laplace'a, którego używa też naiwny klasyfikator Bayesa z opcjonalnej lekcji 6.6. Każde słowo dostaje wtedy trochę prawdopodobieństwa, a słowa częste oddają część swojego. Przy dużym słowniku *k* = 1 oddaje rzadkim słowom zbyt dużo, więc dla prawdziwego tekstu używa się małego *k*, np. 0,001. Kontekst, którego w danych nie było, bez wygładzania nie ma żadnego rozkładu (0 / 0). Z wygładzaniem dostaje rozkład jednostajny.

**Z historii.** Claude Shannon w 1948 roku generował tekst właśnie tak, choć bez komputera. Otwierał książkę na przypadkowej stronie, czytał, aż trafił na słowo, które właśnie zapisał, i zapisywał słowo stojące po nim. Potem otwierał inną stronę i szukał tego nowego słowa. Tak powstaje tekst z modelu bigramów, w którym tabelę zliczeń zastępuje sama książka. Kawałki jego angielskiego tekstu brzmią jak urywki prawdziwych zdań, ale całość nie ma sensu. Twoje modele w eksperymentach dadzą to samo.

## Generowanie

Model daje rozkład następnego słowa. Słowo można z niego wybrać na dwa sposoby:

- **losowo**, zgodnie z rozkładem: słowo o prawdopodobieństwie 0,7 wypada w 70% przypadków. Każdy przebieg daje inny tekst;
- **zachłannie**: zawsze najbardziej prawdopodobne słowo. Wynik jest zawsze ten sam, a model powtarza najczęstsze ścieżki z danych.

**Temperatura** *T* przesuwa wybór między tymi skrajnościami. Każde prawdopodobieństwo podnosimy do potęgi 1/*T* i normalizujemy:

$$P_T(w) = \frac{P(w)^{1/T}}{\sum_{v} P(v)^{1/T}}.$$

Przy *T* = 1 rozkład się nie zmienia. Przy *T* < 1 częste słowa stają się jeszcze częstsze, a przy *T* → 0 zostaje sam wybór zachłanny. Dlatego *T* = 0 oznacza w tej lekcji wybór zachłanny, bez losowania. Przy *T* > 1 rozkład się spłaszcza, a rzadkie słowa dostają większą szansę.

<!-- generated:temperature-table example=temperature_worked lang=pl -->
Rozkład następnego zdarzenia po `start`: `pick` ≈ 0,6667; `charge` ≈ 0,3333. Temperatury *T*: 0,5 i 2.

Każde *p* podnosimy do potęgi 1/*T*, a potem dzielimy przez sumę, żeby wyniki znów sumowały się do 1.

| *T* | *p*<sup>1/*T*</sup> | Suma | Po normalizacji |
|---|---|---|---|
| 0,5 | `pick` ≈ 0,4444; `charge` ≈ 0,1111 | ≈ 0,5556 | `pick` 0,8; `charge` 0,2 |
| 2 | `pick` ≈ 0,8165; `charge` ≈ 0,5774 | ≈ 1,3938 | `pick` ≈ 0,5858; `charge` ≈ 0,4142 |
<!-- /generated -->

Ten sam wzór da się zapisać jako *P*<sub>*T*</sub>(*w*) ∝ exp(ln *P*(*w*) / *T*). To **softmax** logarytmów prawdopodobieństw podzielonych przez *T*. Taką postać ma też symulowane wyżarzanie z lekcji 4.1: tam gorszy ruch jest przyjmowany z prawdopodobieństwem exp(−Δ / *T*). W obu przypadkach wysoka temperatura daje gorszym możliwościom większą szansę, a niska prowadzi do zachłannego wyboru najlepszej. Nazwa pochodzi z fizyki statystycznej.

**Czego temperatura nie zmienia.** Słowo o prawdopodobieństwie 0 ma 0 przy każdej temperaturze. Kolejność słów od najbardziej do najmniej prawdopodobnego też się nie zmienia. Temperatura zmienia tylko to, jak często wypadają słowa, które model już zna. Nie dodaje mu wiedzy. Model, który nie wie, jaką naprawę dostał robot, przy żadnej temperaturze się tego nie dowie.

## Ocena: perpleksja

Jak sprawdzić, czy model językowy jest dobry? Dobry model daje wysokie prawdopodobieństwo tekstom, których nie widział, ale które są podobne do danych uczących. Prawdopodobieństwo całego tekstu szybko spada z jego długością, więc porównuje się średnią na słowo. **Perpleksja** (*perplexity*) to:

$$\mathrm{PP} = \exp\Bigl(-\frac{1}{N} \sum_{i=1}^{N} \ln P(w_i \mid \text{kontekst}_i)\Bigr),$$

gdzie suma idzie po wszystkich przewidywanych tokenach tekstu testowego, razem z END, a *N* to ich liczba. START nie wchodzi do sumy, bo go nie przewidujemy.

Perpleksję czyta się jako **średnią liczbę równie prawdopodobnych możliwości**, spośród których model wybiera kolejne słowo. Model, który każdemu słowu słownika daje tę samą szansę 1/|*V*|, ma perpleksję |*V*|. Model, który zawsze zgaduje bezbłędnie, ma perpleksję 1. Im niższa, tym lepiej.

<!-- generated:perplexity-trace example=perplexity_worked lang=pl -->
Model: bigramy z dzienników `start pick pick dock`, `start charge pick dock`, `start pick dock`; słownik ma 5 słów razem z `</s>`. Dzienniki testowe: `start pick dock` bez wygładzania, `start dock` bez wygładzania, `start dock` z add-1.

Perpleksja to exp(−średnia ln P) po wszystkich przewidywanych tokenach, razem z `</s>`, bez `<s>`.

**`start pick dock`, bez wygładzania**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `pick` | ≈ 0,6667 | ≈ −0,4055 |
| 3 | `pick` | `dock` | 0,75 | ≈ −0,2877 |
| 4 | `dock` | `</s>` | 1 | 0 |

Suma ln P ≈ −0,6931, średnia ≈ −0,1733, perpleksja = exp(−średnia) ≈ 1,189.

**`start dock`, bez wygładzania**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `dock` | 0 | −∞ |

P = 0, więc perpleksja jest nieskończona.

**`start dock`, add-1**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 0,5 | ≈ −0,6931 |
| 2 | `start` | `dock` | 0,125 | ≈ −2,0794 |
| 3 | `dock` | `</s>` | 0,5 | ≈ −0,6931 |

Suma ln P ≈ −3,4657, średnia ≈ −1,1552, perpleksja = exp(−średnia) ≈ 3,175.
<!-- /generated -->

Jeden token o prawdopodobieństwie 0 daje perpleksję nieskończoną. Dlatego na tekście testowym perpleksję liczy się z wygładzaniem.

**Perpleksja i przeuczenie.** Perpleksję liczy się na tekście, którego model nie widział, z tego samego powodu co błąd w lekcji 7.2. Na danych uczących im dłuższy kontekst, tym lepiej model je pamięta. Teksty lekcji kursu (90% zdań do uczenia, 10% do testu, *k* = 0,001) dają:

| *n* | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| polski, zdania uczące | 604,3 | 32,0 | 12,8 | 11,8 | 11,9 |
| polski, zdania testowe | 802,5 | 376,1 | 952,6 | 1949,0 | 2618,7 |
| angielski, zdania uczące | 305,4 | 31,4 | 9,2 | 6,5 | 6,3 |
| angielski, zdania testowe | 335,0 | 139,7 | 294,6 | 636,4 | 923,4 |

Na zdaniach uczących perpleksja spada wraz z *n* aż do *n* = 4, a dalej prawie się nie zmienia. Na testowych najniższa jest przy *n* = 2, a potem rośnie. Model z długim kontekstem pamięta zdania uczące, ale w nowym zdaniu większość trójwyrazów jest dla niego nowa: po polsku 61,4% trigramów zdań testowych nie wystąpiło w zdaniach uczących. To przeuczenie z lekcji 7.2.

Wybór *k* też ma znaczenie. Przy *k* = 0,01 i ok. 9000 słów w słowniku każdy kontekst dostaje *k* · |*V*| ≈ 92 wyimaginowane wystąpienia. W rzadkich kontekstach przeważają one nad prawdziwymi, więc krzywa zdań uczących przestaje spadać już po *n* = 2. Eksperyment 4 pozwala to sprawdzić.

Polski ma wyższą perpleksję niż angielski przy tej samej treści. Polski tekst kursu ma 91 686 słów i 9216 różnych form słów, a angielski 111 397 słów i tylko 4168 form. Przez odmianę jedno słowo ma po polsku wiele form („robot”, „robota”, „robotowi”, „robotem”), a model liczy każdą formę osobno. Po polsku 33,4% bigramów zdań testowych nie wystąpiło w zdaniach uczących, a po angielsku 19,7%. [Lekcja 9.3](../03_tokenization/README.pl.md) pokazuje, jak tokenizacja na części słów zmniejsza ten problem i co kosztuje.

Na raportach serwisowych tego nie widać. Raporty powstały z kilku szablonów, więc gdy numer robota zastąpimy jednym tokenem `<id>`, trigram z raportu testowego prawie zawsze wystąpił już w raportach uczących. Nawet przy *n* = 6 perpleksja to 1,41 na raportach uczących i 1,49 na testowych. Dlatego przeuczenie mierzymy na prawdziwym tekście.

## Od n-gramów do dużych modeli

Duże modele językowe, takie jak te w czatach z asystentami AI, robią to samo co Twój model: dostają początek tekstu, zwracają rozkład następnego tokenu, losują go z temperaturą, dopisują i powtarzają. Różnią się tym, skąd biorą rozkład.

```mermaid
flowchart LR
    A["tekst do tej pory"] --> B["model: rozkład następnego tokenu"]
    B --> C["temperatura i losowanie"]
    C --> D["nowy token"]
    D -->|"dopisz i powtórz"| A
    B -.- E["n-gramy: tabela zliczeń<br/>dla ostatnich n − 1 tokenów"]
    B -.- F["duży model: sieć neuronowa<br/>z uwagą na cały tekst"]
```

- **Sieć zamiast tabeli.** Tabela zliczeń traktuje każdy kontekst osobno. Wie, co było po „wymieniłem baterię”, ale nic z tego nie przenosi na „wymieniłam baterię”. Bengio i współautorzy (2003) zastąpili tabelę siecią neuronową, taką jak w lekcji 7.3. Każde słowo dostaje w niej wektor liczb, a słowa używane w podobnych kontekstach dostają podobne wektory. To, czego sieć nauczy się o jednym kontekście, przenosi się wtedy na podobne konteksty, także takie, których w danych nie było.
- **Uwaga i Transformer.** Model n-gramowy widzi tylko *n* − 1 ostatnich tokenów, a zwiększanie *n* kończy się przeuczeniem. Architektura **Transformer** (Vaswani i in., 2017) zastępuje stały kontekst **uwagą** (*attention*): przy każdym tokenie sieć sama ustala, na które wcześniejsze tokeny tekstu patrzeć i z jaką wagą. Kontekst może mieć wtedy tysiące tokenów.
- **Ogrom danych.** Duży model uczy się przewidywać następny token na ogromnych zbiorach tekstu. Minimalizuje przy tym średnią z −ln *P* następnego tokenu, czyli logarytm perpleksji. Twoja miara jakości jest więc jego celem uczenia.
- **Dostrajanie nagrodą.** Model, który tylko kontynuuje tekst, nie odpowiada na pytania tak, jak chce użytkownik. Ouyang i współautorzy (2022) dostrajali go więc w dwóch krokach. Najpierw na przykładach dobrych odpowiedzi napisanych przez ludzi. Potem ludzie oceniali kilka odpowiedzi modelu, osobna sieć uczyła się z tych ocen przewidywać nagrodę, a model był dostrajany uczeniem ze wzmocnieniem (uczeniem z nagród za własne działania, moduł 8), żeby tę nagrodę zwiększać. Model optymalizuje więc nagrodę wyuczoną z ocen ludzi, a nie to, czego ludzie naprawdę chcieli. Jeśli robiłeś opcjonalną lekcję 8.4, znasz ten problem: agent zdobywa nagrodę, ale nie robi tego, o co chodziło.

Co zostaje takie samo? Model wciąż przewiduje następny token na podstawie danych, wciąż losuje z temperaturą i wciąż wie tylko to, co dało się odczytać z tekstu. Lekcja 9.2 pokazuje, co z tego wynika.

**Złudzenie zrozumienia.** Program ELIZA (Weizenbaum, 1966), o którym mówi opcjonalna lekcja 1.4, nie miał żadnych prawdopodobieństw. Szukał w zdaniu użytkownika słów kluczowych i składał odpowiedź z gotowego szablonu. Mimo to rozmówcy przypisywali mu zrozumienie. Twój model n-gramowy też niczego nie rozumie, a pisze raporty, które wyglądają jak prawdziwe. To, że tekst brzmi dobrze, nie mówi nic o tym, czy jest prawdziwy.

## Ograniczenia

- **Krótka pamięć.** Model n-gramowy widzi tylko *n* − 1 ostatnich tokenów. Przy *n* = 2 po kropce zapomina, czy w raporcie były już objawy i naprawa. Dlatego pisze raporty z dwiema naprawami albo bez żadnej.
- **Forma bez faktów.** Model liczy, jakie słowa występują po sobie. Nie wie, jaką naprawę dostał robot r-1097, chyba że zapamiętał akurat jego raport. Lekcja 9.2 mierzy, jak często model pisze płynnie i nieprawdziwie.
- **Mały, regularny świat.** Raporty powstały z kilku szablonów, więc model n-gramowy odtwarza je prawie bez błędów. Prawdziwy tekst jest dużo bardziej różnorodny, co pokazują teksty lekcji.
- **Zera i wygładzanie.** Bez wygładzania model nie umie ocenić żadnego nowego zdania z nowym n-gramem, a add-*k* rozdziela prawdopodobieństwo po równo między wszystkie nowe słowa, także absurdalne.

## Pseudokod

```text
function NGRAM-COUNTS(sentences, n) returns counts
    if n < 1 then error
    counts ← empty dictionary
    for each sentence in sentences
        tokens ← (n − 1) × [START] + sentence + [END]
        for i from n − 1 to the last position of tokens         ▷ positions from 0
            context ← the n − 1 tokens before tokens[i], as a tuple    ▷ () for n = 1
            counts[context][tokens[i]] ← counts[context][tokens[i]] + 1
    return counts

function NEXT-WORD-PROBS(counts, context, vocabulary, k) returns a distribution
    following ← counts[context] (empty if the context was never seen)
    total ← the sum of the counts in following
    if total = 0 and k = 0 then error                    ▷ no distribution: 0 / 0
    for each word w in vocabulary, in its order
        P[w] ← (following[w] + k) / (total + k × |vocabulary|)    ▷ following[w] = 0 if absent
    return P

function WITH-TEMPERATURE(P, T) returns a distribution
    if T ≤ 0 then error
    for each word w in P: Q[w] ← P[w] ^ (1 / T)
    return Q[w] / (the sum of Q) for each word w, in the same order

function GENERATE(counts, n, vocabulary, rng, T, prompt, max_words) returns words
    history ← (n − 1) × [START] + prompt; words ← a copy of prompt
    repeat at most max_words times
        context ← the last n − 1 tokens of history, as a tuple   ▷ () for n = 1
        P ← NEXT-WORD-PROBS(counts, context, vocabulary, 0)
        if T = 0 then w ← the word with the largest P            ▷ a tie: the first in vocabulary
        else w ← one word drawn from WITH-TEMPERATURE(P, T) with rng
        if w = END then stop                                     ▷ END is not returned
        append w to words and to history
    return words

function PERPLEXITY(counts, n, sentences, vocabulary, k) returns a number
    if sentences is empty or a word is not in vocabulary then error
    total ← 0; N ← 0
    for each sentence in sentences
        tokens ← (n − 1) × [START] + sentence + [END]
        for i from n − 1 to the last position of tokens
            p ← NEXT-WORD-PROBS(counts, the n − 1 tokens before tokens[i], vocabulary, k)[tokens[i]]
            if p = 0 then return ∞                               ▷ at once: ask nothing more
            total ← total + ln p; N ← N + 1
    return exp(−total / N)
```

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: bigramy z wygładzaniem i bez, temperatura i perpleksja trzech krótkich dzienników.

### Twoja kolej

**1. Bigramy.** Inne dzienniki zdarzeń:

<!-- generated:ngram-table example=bigram_exercise lang=pl show=inputs -->
Dzienniki zdarzeń robota, każdy to jedno zdanie: `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`. Słownik *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).
<!-- /generated -->

**2. Temperatura.**

<!-- generated:temperature-table example=temperature_exercise lang=pl show=inputs -->
Rozkład następnego zdarzenia po `start`: `pick` 0,75; `charge` 0,25. Temperatury *T*: 0,5 i 2.
<!-- /generated -->

**3. Perpleksja.**

<!-- generated:perplexity-trace example=perplexity_exercise lang=pl show=inputs -->
Model: bigramy z dzienników `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`; słownik ma 5 słów razem z `</s>`. Dzienniki testowe: `start charge pick dock` bez wygładzania, `start dock` z add-1.
<!-- /generated -->

Wpisz w `task.py`:

- `P_DOCK_AFTER_PICK`: P(`dock` | `pick`) w dziennikach z punktu 1, bez wygładzania;
- `P_PICK_AFTER_CHARGE_SMOOTHED`: P(`pick` | `charge`) w tych samych dziennikach z wygładzaniem add-1;
- `P_PICK_COLD` i `P_PICK_HOT`: prawdopodobieństwo `pick` z punktu 2 przy temperaturze 0,5 i przy temperaturze 2;
- `PERPLEXITY`: perpleksję pierwszego dziennika testowego z punktu 3, bez wygładzania;
- `PERPLEXITY_SMOOTHED`: perpleksję drugiego dziennika testowego z punktu 3, z add-1.

## Własności

| | Model n-gramowy |
|---|---|
| Uczenie | jedno przejście przez dane: zliczanie |
| Kontekst | *n* − 1 ostatnich tokenów |
| Pamięć | jeden wpis na każdy n-gram z danych; rośnie z *n* |
| Nowy kontekst | bez wygładzania brak rozkładu; z add-*k* rozkład jednostajny |
| Ocena | perpleksja na tekście, którego model nie widział |
| Generowanie | token po tokenie, losowo z temperaturą albo zachłannie |

## Częste błędy

1. **Bez END.** `ngram_counts` nie dopisuje END na końcu zdania. Model nigdy nie przewiduje wtedy końca, więc generowanie trwa aż do `max_words`, a kontekst, który w danych stał tylko na końcu zdania, nie ma żadnego rozkładu.
2. **Jeden START dla każdego *n*.** `ngram_counts` dopisuje z przodu jeden START zamiast *n* − 1. Przy *n* = 3 pierwsze słowo zdania ma wtedy krótszy kontekst niż pozostałe.
3. **Wygładzanie bez słownika.** `next_word_probs` dodaje do sumy *k* zamiast *k* · |*V*|. Prawdopodobieństwa przestają się wtedy sumować do 1.
4. **T zamiast 1/T.** `with_temperature` podnosi *p* do potęgi *T*. Niska temperatura spłaszcza wtedy rozkład, zamiast go wyostrzać.
5. **Remis dla ostatniego słowa.** `generate` przy temperaturze 0 wybiera z równie prawdopodobnych słów ostatnie, a nie pierwsze w słowniku.
6. **Temperatura policzona i nieużyta.** `generate` wywołuje `with_temperature`, ale losuje z pierwotnego rozkładu.
7. **END w tekście.** `generate` dopisuje END do zwracanych słów, zanim przerwie pętlę.
8. **Perpleksja bez END.** `perplexity` nie przewiduje END na końcu zdania. Model, który nie umie kończyć zdań, wygląda wtedy lepiej, niż jest.
9. **Globalny random.** `generate` losuje funkcją `random.random()` zamiast generatorem `rng`, więc ten sam `rng` nie daje tego samego tekstu.
10. **Logarytm zera.** `perplexity` liczy ln *p*, zanim sprawdzi, czy *p* = 0, albo najpierw zbiera wszystkie prawdopodobieństwa i dopiero na końcu szuka zera. W pierwszym przypadku `math.log(0)` zgłasza błąd, a w drugim funkcja pyta jeszcze o konteksty po zerze, których mogło nie być w danych.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Testy porównują je z błędem do 0,002. Potęgi i pierwiastki policz kalkulatorem albo w Pythonie.

### Część B: implementacja

Zaimplementuj w `task.py` pięć funkcji według pseudokodu:

- `ngram_counts(sentences, n)`: słownik {kontekst: {słowo: liczba}}, gdzie kontekst to krotka *n* − 1 tokenów;
- `next_word_probs(counts, context, vocabulary, k=0.0)`: słownik {słowo: prawdopodobieństwo} dla każdego słowa słownika, w jego kolejności;
- `with_temperature(probs, temperature)`: nowy rozkład w tej samej kolejności;
- `generate(counts, n, vocabulary, rng, temperature=1.0, prompt=(), max_words=50)`: lista słów, najpierw początek `prompt`, potem nowe słowa;
- `perplexity(counts, n, sentences, vocabulary, k=0.0)`: liczba, `math.inf` przy prawdopodobieństwie 0.

Zdanie to lista tokenów bez START i END. Słownik to lista: słowa z danych uczących w kolejności alfabetycznej, a na końcu END. `START` i `END` są już zdefiniowane w `task.py`. Całą losowość daje `rng`, czyli `random.Random`. Żadna funkcja nie zmienia list ani słowników, które dostaje.

Testy sprawdzają:

- `ngram_counts`: zliczenia bigramów z przykładu rozwiązanego, unigramy (kontekst `()`, END liczony, START nigdy), trigramy (dwa tokeny START), puste zdanie i błąd przy *n* < 1;
- `next_word_probs`: liczby z przykładu rozwiązanego bez wygładzania i z add-1, kolejność słownika, kontekst podany jako lista, nowy kontekst: błąd przy *k* = 0 i rozkład jednostajny przy *k* > 0;
- `with_temperature`: *T* = 1 bez zmian, liczby z przykładu rozwiązanego przy *T* = 0,5 i *T* = 2, zera, *T* = 0,1 przy bliskich prawdopodobieństwach i błąd przy *T* ≤ 0;
- `generate`: przy temperaturze 0 te same raporty co rozwiązanie wzorcowe, bez losowania, z remisem dla pierwszego słowa słownika; przy temperaturze 1 i 0,5 częstości pierwszego słowa w 20 000 losowaniach; koniec na END, limit `max_words`, początek `prompt` i błąd przy kontekście, którego nie było; tylko podany `rng`;
- `perplexity`: liczby z przykładu rozwiązanego, `math.inf` przy zerze (także zanim pojawi się kontekst, którego nie było), END liczony i START nie, błąd przy słowie spoza słownika i pustej liście zdań, perpleksję |*V*| przy bardzo dużym *k*;
- to, że funkcje nie zmieniają tego, co dostają.

`task.py` nie importuje modułów `reference` z pakietu.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/09_modern_ai/01_language_models
```

Zacznij od `ngram_counts` i `next_word_probs`, potem napisz `with_temperature`, `generate` i `perplexity`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego model bigramów pisze raporty z dwiema naprawami, a model trigramów nie.
- Potrafisz powiedzieć, co zmienia temperatura, a czego nie.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Kolejności losowań.** Testy sprawdzają, jak często wypadają słowa, a nie które liczby losowe zużywa `generate`. Losowanie przez `rng.choices` też przechodzi.
- **Jakości tekstu.** Testy nie oceniają, czy wygenerowane raporty są sensowne. To robisz sam w eksperymentach, a lekcja 9.2 mierzy to dokładniej.
- **Bardzo małych temperatur.** Przy *T* = 0,001 potęga *p*<sup>1000</sup> spada do zera nawet dla najczęstszego słowa i sumy nie da się podzielić. Testy sprawdzają tylko *T* = 0,1. Jak tego uniknąć, pokazuje alternatywa w rozwiązaniach.
- **Szybkości.** Testy nie mierzą czasu. Twoje funkcje liczą pełny rozkład dla każdego słowa, więc do dużych pomiarów notebook używa szybkiego modelu z pakietu, który najpierw porównuje z Twoimi funkcjami.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, co mierzy perpleksja ani dlaczego rośnie na tekście testowym.
- **Obejścia zakazu importu.** Test wykrywa zwykły import z modułów `reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Raporty z modeli o *n* = 1, 2 i 3, po polsku i po angielsku, oraz udział raportów źle zbudowanych dla *n* od 1 do 5.
2. Temperatura: rozkład słowa po objawach i raporty przy *T* = 0, 0,5 i 2.
3. Teksty lekcji kursu: zdania z modelu trigramów, liczba form słów, nowe n-gramy i perpleksja na zdaniach uczących i testowych.
4. Twoja kolej: inne *n*, *k*, temperatura albo początek raportu.

Do dużych pomiarów notebook używa modelu `NgramModel` z pakietu. Liczy to samo co Twoje funkcje, ale szybciej, a dla kontekstu, którego nie było w danych, umie skrócić kontekst (*backoff*). W perpleksji tekstów kursu słowo, którego nie było w zdaniach uczących, liczy jako jedno dodatkowe słowo słownika, `<unk>`. Twoje `perplexity` zgłosiłoby dla takiego słowa błąd. Druga komórka kodu, ta z importami, sprawdza, że model daje te same zliczenia, raporty i perpleksję co Twój kod.

## Pytania kontrolne

1. Model bigramów pisze raporty z dwiema naprawami albo bez żadnej, a model trigramów prawie nigdy. Dlaczego? Po angielsku model trigramów wciąż pisze co trzeci raport źle. Co jest w angielskich raportach takiego, czego nie ma w polskich?
2. Co zmienia temperatura w generowanych raportach, a czego nie może zmienić? Czy model przy niskiej temperaturze wie więcej?
3. Polski i angielski tekst kursu mają tę samą treść, a po polsku jest dużo więcej bigramów, których model nie widział. Dlaczego?
4. Dlaczego perpleksja na zdaniach testowych rośnie z *n*, choć na zdaniach uczących spada? Jak to się łączy z lekcją 7.2?
5. Co duży model językowy ma, czego nie ma model n-gramowy? Co mają wspólnego?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: ngram_counts</summary>

Dla każdego zdania zbuduj `tokens = [START] * (n - 1) + list(sentence) + [END]`. Pętla `for i in range(n - 1, len(tokens))` przechodzi po tokenach po dopełnieniu, a `tuple(tokens[i - n + 1 : i])` to ich kontekst (przy *n* = 1 to `tokens[i:i]`, czyli pusta krotka). Zwiększ `counts[context][tokens[i]]`, tworząc brakujące słowniki.

</details>

<details>
<summary>Podpowiedź 2: next_word_probs i with_temperature</summary>

`following = counts.get(tuple(context), {})` i `total = sum(following.values())`. Jeśli `total == 0 and k == 0`, zgłoś `ValueError`. W przeciwnym razie zwróć `{w: (following.get(w, 0) + k) / (total + k * len(vocabulary)) for w in vocabulary}`. W `with_temperature` policz `p ** (1 / temperature)` dla każdego słowa i podziel przez sumę.

</details>

<details>
<summary>Podpowiedź 3: generate</summary>

Trzymaj dwie listy: `history` (z tokenami START) i `words` (bez nich). Kontekst to `history[len(history) - (n - 1):]`, a przy *n* = 1 pusta lista. Przy temperaturze 0 `max(vocabulary, key=lambda w: probs[w])` zwraca pierwsze z równie prawdopodobnych słów. W przeciwnym razie wylosuj `r = rng.random()` i przechodź po słowach, sumując prawdopodobieństwa, aż suma przekroczy `r`. Jeśli przez zaokrąglenia suma nie przekroczy `r` aż do końca, weź ostatnie słowo o prawdopodobieństwie większym od 0. Sprawdź END, zanim dopiszesz słowo.

</details>

<details>
<summary>Podpowiedź 4: perplexity</summary>

Najpierw sprawdź, czy lista zdań nie jest pusta i czy każde słowo jest w słowniku. Potem przejdź po tokenach jak w `ngram_counts`: dla każdego weź `p = next_word_probs(...)[tokens[i]]`. Gdy `p == 0`, od razu zwróć `math.inf`. Inaczej dodaj `math.log(p)` do sumy i zwiększ licznik. Na końcu zwróć `math.exp(-suma / licznik)`.

</details>

## Co zapamiętać

- Model językowy przewiduje rozkład następnego słowa. Tekst powstaje przez losowanie słowo po słowie, aż do END.
- Model n-gramowy zakłada, że liczy się tylko *n* − 1 ostatnich słów, i uczy się przez liczenie. Wygładzanie chroni przed zerami.
- Temperatura wyostrza albo spłaszcza rozkład, ale nie dodaje wiedzy. Temperatura 0 to wybór zachłanny.
- Perpleksja to średnia liczba równie prawdopodobnych możliwości. Liczy się ją na tekście, którego model nie widział, bo na danych uczących dłuższy kontekst zawsze wygląda lepiej.
- Duże modele językowe też przewidują następny token. Mają sieć z uwagą zamiast tabeli zliczeń, ogromne dane i dostrajanie nagrodą, ale tekst, który dobrze brzmi, wciąż nie musi być prawdziwy.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/09_modern_ai/01_language_models/](../../../solutions/09_modern_ai/01_language_models/).
- Lekcja 9.2 pyta Twój model o konkretne roboty i mierzy, jak często odpowiada płynnie, pewnie i nieprawdziwie.

## Bibliografia

- C. E. Shannon, „A mathematical theory of communication”, *Bell System Technical Journal* 27, 1948, s. 379–423 i 623–656.
- Y. Bengio, R. Ducharme, P. Vincent, C. Jauvin, „A neural probabilistic language model”, *Journal of Machine Learning Research* 3, 2003, s. 1137–1155.
- A. Vaswani i in., „Attention is all you need”, *Advances in Neural Information Processing Systems* 30, 2017.
- L. Ouyang i in., „Training language models to follow instructions with human feedback”, *Advances in Neural Information Processing Systems* 35, 2022.
- J. Weizenbaum, „ELIZA — a computer program for the study of natural language communication between man and machine”, *Communications of the ACM* 9(1), 1966, s. 36–45.
- D. Jurafsky, J. H. Martin, *Speech and Language Processing*, 3rd ed. draft, rozdz. „N-gram Language Models”.
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 23 (przetwarzanie języka naturalnego) i 24 (głębokie uczenie dla języka).
