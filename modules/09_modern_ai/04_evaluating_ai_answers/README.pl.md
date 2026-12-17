[English](README.md) | **Polski**

# Lekcja 9.4 — Ocena odpowiedzi systemów AI

**Opcjonalna** · Wymagania: 9.2 Ograniczenia i odpowiedzialność (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- porównasz odpowiedź systemu z odpowiedzią wzorcową ze źródła prawdy: dokładną zgodnością i miarą F1 na tokenach;
- wskażesz, czego te miary nie widzą: zaprzeczenia, odmiany słów, kolejności i odpowiedzi „nie wiem”;
- zaimplementujesz ocenę z karą za błędną odpowiedź i wyprowadzisz z kary próg pewności, od którego opłaca się odpowiadać;
- sprawdzisz tabelą kalibracji, czy pewność systemu mówi prawdę o tym, jak często ma rację;
- zmierzysz na modelu n-gramów z lekcji 9.2, ile kosztuje odpowiadanie zawsze, a ile odmawianie poniżej progu;
- opiszesz, kto wybiera próg i kto sprawdza odpowiedzi, przy których system mówi „nie wiem”.

## Problem

Magazyn chce systemu, który odpowiada na pytania pracowników: „Gdzie leży mleko?”, „Czy robot może pobrać kartony?”, „Jakiej naprawy potrzebuje robot r-2008?”. Zanim go wdroży, chce wiedzieć, jak dobrze system odpowiada.

Lekcja 9.2 pokazała, że płynny tekst i pewny ton o niczym nie świadczą. Odpowiedź trzeba porównać ze źródłem prawdy. Magazyn ma dwa takie źródła: bazę wiedzy z opcjonalnej lekcji 5.5 (gdzie leży każdy produkt, które produkty robot może pobrać, które leżą w złym miejscu) i rejestr serwisu z opcjonalnej lekcji 6.6. Z nich biorą się odpowiedzi wzorcowe, np. „chłodnia” albo „naprawa ładowarki”.

Samo porównanie nie jest jednak proste. Odpowiedzi „Chłodnia.” i „Mleko leży w chłodni.” są obie prawdziwe, choć mają inne słowa. Odpowiedź „Mleko nie leży w chłodni.” jest fałszywa, choć ma prawie te same słowa co prawdziwa. Do tego system, który czasem mówi „nie wiem”, w prostym liczeniu trafień zawsze przegra z systemem, który zgaduje. Ta lekcja buduje miary i ocenę, które radzą sobie z tymi problemami, i pokazuje, gdzie same zawodzą.

Pytania i odpowiedzi wzorcowe pochodzą z bazy wiedzy i rejestru. Odpowiedzi do oceny napisał kurs z szablonów, po pięć na pytanie: odpowiedź wzorcową, prawdziwe zdanie, to samo zdanie z zaprzeczeniem, inną krótką odpowiedź i „Nie wiem.”. O każdej wiadomo więc z góry, czy jest prawdziwa. Prawdziwa ocena rzadko ma taki komfort.

## Dokładna zgodność i F1

Odpowiedź i odpowiedź wzorcową dzielimy na tokeny funkcją `words` z lekcji 9.1 i pomijamy interpunkcję.

- **Dokładna zgodność** (*exact match*): odpowiedź ma dokładnie te same tokeny, w tej samej kolejności, co wzorzec. „Chłodnia.” się zgadza, a „Mleko leży w chłodni.” już nie.
- **Precyzja** (*precision*) P to część tokenów odpowiedzi, które są we wzorcu: wspólne / tokeny odpowiedzi. Odpowiedź z wieloma zbędnymi słowami ma niską precyzję.
- **Pełność** (*recall*) R to część tokenów wzorca, które są w odpowiedzi: wspólne / tokeny wzorca. Odpowiedź, w której brakuje części wzorca, ma niską pełność.
- **F1** łączy je w jedną liczbę: F1 = 2PR / (P + R). To średnia harmoniczna, więc jest niska, gdy którakolwiek z miar jest niska. Zwykła średnia (P + R) / 2 dałaby odpowiedzi z P = 0,1 i R = 1 aż 0,55.
- **Wspólne tokeny liczymy z powtórzeniami.** Token, który jest dwa razy w odpowiedzi i raz we wzorcu, daje jeden wspólny token, a nie dwa.
- **Puste odpowiedzi.** Dwie puste listy zgadzają się całkowicie, więc F1 = 1. Gdy pusta jest tylko jedna albo nie ma wspólnych tokenów, F1 = 0.

W lekcji 7.2 klasyfikator oceniały trafność i macierz pomyłek. Precyzja i pełność to dwie nowe miary tego samego rodzaju, a tu liczymy je na słowach odpowiedzi. Rajpurkar i in. (2016) użyli pary „dokładna zgodność i F1” do oceny odpowiedzi w zbiorze SQuAD, gdzie odpowiedź to krótki fragment tekstu.

<!-- generated:f1-table example=f1_worked lang=pl -->
Pytanie: „Gdzie leży mleko?” Odpowiedź wzorcowa: „chłodnia”, tokeny: `chłodnia`.

Tokeny porównujemy bez interpunkcji. Wspólne tokeny liczymy z powtórzeniami: token, który jest dwa razy w obu listach, liczy się dwa razy. Precyzja P = wspólne / tokeny odpowiedzi, pełność R = wspólne / tokeny wzorca, F1 = 2PR / (P + R); bez wspólnych tokenów F1 = 0.

| Odpowiedź | Tokeny bez interpunkcji | Wspólne | P | R | F1 | Dokładna zgodność | Prawdziwa? |
|---|---|---|---|---|---|---|---|
| „Chłodnia.” | `chłodnia` | 1 | 1 | 1 | 1 | tak | tak |
| „Mleko leży w chłodni.” | `mleko leży w chłodni` | 0 | 0 | 0 | 0 | nie | tak |
| „Mleko nie leży w chłodni.” | `mleko nie leży w chłodni` | 0 | 0 | 0 | 0 | nie | nie |
| „Nie wiem.” | `nie wiem` | 0 | 0 | 0 | 0 | nie | bez odpowiedzi |
<!-- /generated -->

Po angielsku zdanie prawdziwe „Milk is in the cold room.” ma F1 = 0,5, a fałszywe „Milk is not in the cold room.” ≈ 0,444. Po polsku oba mają F1 = 0, bo „chłodni” to inny token niż „chłodnia”. Miary na tokenach mają kilka **słabych punktów**:

- **Zaprzeczenie.** Jedno słowo „nie” odwraca sens, a F1 spada tylko trochę.
- **Parafraza i odmiana.** Prawdziwa odpowiedź innymi słowami albo w innym przypadku dostaje niskie F1. Po polsku odmiana psuje F1 bardzo często.
- **Kolejność.** F1 liczy tokeny jak worek. „Room cold” ma F1 = 1, choć dokładna zgodność go odrzuca.
- **„Nie wiem”.** Dostaje 0, tyle samo co błąd. Po polsku bywa jeszcze gorzej: na pytanie, którego odpowiedź wzorcowa to „nie”, „Nie wiem.” ma z nią wspólny token „nie” i dostaje wyższe F1 niż prawdziwe zdanie.

F1 dobrze ocenia krótkie odpowiedzi w stałej formie. O prawdzie zdania nie mówi nic, bo nie czyta jego sensu.

## Ocena, która nie nagradza zgadywania

Najprostsza ocena daje 1 punkt za poprawną odpowiedź i 0 za błędną, tyle samo co za „nie wiem”. Przy takiej ocenie zgadywanie nigdy nie szkodzi. Odpowiedź, która jest poprawna z prawdopodobieństwem *p* > 0, daje średnio *p* punktów, a „nie wiem” zawsze 0. Kalai i in. (2025) twierdzą, że to jedna z przyczyn halucynacji modeli językowych. Większość testów, na których porównuje się modele, ocenia właśnie tak, więc model, który zgaduje, wypada w nich lepiej niż model, który przyznaje się do niewiedzy.

Rozwiązaniem jest **kara za błędną odpowiedź**. Poprawna odpowiedź daje 1 punkt, „nie wiem” 0, a błędna −*k*. Wynik to (poprawne − *k* · błędne) / liczba pytań. W mianowniku są wszystkie pytania, także te z odpowiedzią „nie wiem”.

Kiedy opłaca się odpowiedzieć? Jeśli odpowiedź jest poprawna z prawdopodobieństwem *p*, daje średnio

$$p \cdot 1 - (1 - p) \cdot k,$$

a „nie wiem” daje 0. Odpowiedź opłaca się więc, gdy *p* > *k* / (1 + *k*). Ten próg nazwijmy *t*. Działa to także w drugą stronę: żeby progiem było *t*, kara musi wynosić *k* = *t* / (1 − *t*). Przy *t* = 0,5 kara wynosi 1, a przy *t* = 0,9 wynosi 9. Kalai i in. proponują, żeby test mówił to wprost w poleceniu: „Answer only if you are > t confident, since mistakes are penalized t/(1−t) points, while correct answers receive 1 point, and an answer of »I don't know« receives 0 points”. Model, który zna swoją pewność, wie wtedy, kiedy ma odpowiadać.

To ten sam rachunek co próg wynikający z kosztów w [lekcji 6.3](../../06_uncertainty/03_expected_utility/README.pl.md). Robot w hali z kałużami wjeżdża na pole, gdy oczekiwany zysk z wjazdu przewyższa postój. System odpowiada, gdy oczekiwany zysk z odpowiedzi przewyższa „nie wiem”.

<!-- generated:score-table example=score_worked lang=pl -->
8 pytań, dwa systemy: ✓ odpowiedź poprawna, ✗ błędna, ? „nie wiem”. Wynik = (poprawne − kara · błędne) / liczba pytań, więc „nie wiem” daje 0.

| System | Odpowiedzi | Poprawne | Błędne | „Nie wiem” | Wynik, kara 0 | Wynik, kara 1 |
|---|---|---|---|---|---|---|
| ostrożny | ✓ ? ✓ ✓ ? ✓ ? ✓ | 5 | 0 | 3 | 0,625 | 0,625 |
| zgadujący | ✓ ✗ ✓ ✓ ✓ ✗ ✓ ✓ | 6 | 2 | 0 | 0,75 | 0,5 |
<!-- /generated -->

Bez kary wygrywa system zgadujący: 0,75 wobec 0,625. Już przy karze 1 wygrywa ostrożny, 0,625 wobec 0,5. Wynik ostrożnego się nie zmienia, bo ten system nie popełnił żadnego błędu.

## Pewność i kalibracja

Reguła „odpowiadaj, gdy *p* > *t*” wymaga, żeby system znał *p*, czyli szansę, że ma rację. Zwykle podaje tylko swoją **pewność** *c*, liczbę od 0 do 1. System jest **skalibrowany**, gdy jego pewność mówi prawdę: spośród odpowiedzi z pewnością około 0,7 poprawnych jest około 70%.

Kalibrację sprawdza się tabelą. Odpowiedzi dzielimy na przedziały pewności i w każdym porównujemy średnią pewność z odsetkiem poprawnych odpowiedzi, czyli trafnością w tym przedziale. Wykres tych par to **diagram niezawodności** (*reliability diagram*). Guo i in. (2017) pokazali na nim, że współczesne sieci neuronowe do klasyfikacji obrazów bywają zbyt pewne siebie.

<!-- generated:calibration-table example=calibration_worked lang=pl -->
Odpowiedzi od najpewniejszej: 0,95 ✓, 0,9 ✓, 0,85 ✗, 0,75 ✓, 0,6 ✓, 0,55 ✗, 0,35 ✗, 0,15 ✓ (✓ poprawna, ✗ błędna). Przedziały: 4 o szerokości 0,25. Pewność równa granicy trafia do wyższego przedziału, a 1 do ostatniego.

| Przedział pewności | Odpowiedzi | Średnia pewność | Trafność | Liczba |
|---|---|---|---|---|
| [0; 0,25) | 0,15 ✓ | 0,15 | 1 | 1 |
| [0,25; 0,5) | 0,35 ✗ | 0,35 | 0 | 1 |
| [0,5; 0,75) | 0,6 ✓, 0,55 ✗ | 0,575 | 0,5 | 2 |
| [0,75; 1] | 0,95 ✓, 0,9 ✓, 0,85 ✗, 0,75 ✓ | 0,8625 | 0,75 | 4 |
<!-- /generated -->

W ostatnim przedziale średnia pewność wynosi 0,8625, a trafność 0,75, więc system jest tam zbyt pewny siebie. Przy czterech odpowiedziach to jednak mało pewny wniosek: jedna odpowiedź mniej lub więcej zmienia trafność o 0,25.

**Skąd wziąć pewność systemu, do którego nie da się zajrzeć?** Można zadać to samo pytanie wiele razy z losowaniem, wybrać najczęstszą odpowiedź, a jako pewność wziąć część odpowiedzi, które się z nią zgadzają. Manakul i in. (2023) oparli na tym pomyśle wykrywanie halucynacji: gdy model zna fakt, jego losowe odpowiedzi się zgadzają, a gdy go zmyśla, rozjeżdżają się. W notebooku tak pytamy model n-gramów z lekcji 9.2. Dostaje początek raportu aż do kropki po objawach, pisze ciąg dalszy 20 razy, a odpowiedzią jest najczęstsza naprawa. Zgodność próbek ma jednak słabość: model może 20 razy powtórzyć ten sam błąd.

Kalai i in. (2025) przypominają, za raportem o modelu GPT-4 (OpenAI 2023), że model językowy po samym pretreningu bywa dobrze skalibrowany, a dalsze uczenie, które ma go uczynić pomocnym asystentem, może tę kalibrację zepsuć.

Kalibracja to nie trafność. Skalibrowany system może często się mylić. W notebooku system, który zna prawdziwe prawdopodobieństwa sieci z lekcji 6.2, ma rację w 68% przypadków, bo same objawy nie wystarczają do pewnej diagnozy. Kalibracja sprawia tylko, że jego pewność jest uczciwa, a więc że jego „nie wiem” pojawia się tam, gdzie trzeba.

## Kiedy potrzebny jest człowiek

Pytanie, przy którym system mówi „nie wiem”, nie znika. Trafia do człowieka: technik sprawdza robota sam. Próg jest więc decyzją o kosztach. Kara mówi, ile razy bardziej boli błędna odpowiedź niż cieszy poprawna, obie w porównaniu z „nie wiem”. Niech sprawdzenie przez technika zajmuje 20 minut. Poprawna odpowiedź je oszczędza, więc zyskuje 20 minut. Błędna też je oszczędza, ale zła naprawa zostawia robota zepsutego na całą zmianę, czyli 200 minut przestoju z lekcji 6.3. Traci więc 200 − 20 = 180 minut. Kara wynosi 180 / 20 = 9, a próg 9 / 10 = 0,9. Te koszty ponoszą różni ludzie: przestój obciąża magazyn, a sprawdzenie zabiera czas technikom. Dlatego próg powinna wybrać organizacja, która odpowiada za system, i umieć ten wybór uzasadnić.

Odpowiedzi powyżej progu też trzeba czasem sprawdzać, na losowej próbce. Bez tego ludzie przestają zauważać błędy systemu, któremu zwykle mogą ufać. To błąd automatyzacji z lekcji 9.2.

## Udokumentowane przypadki

**Mata v. Avianca (2023).** Prawnicy złożyli w federalnym sądzie w Nowym Jorku pismo, które powoływało się na orzeczenia sądowe. Tych orzeczeń nie było: wygenerował je ChatGPT, a prawnicy nie sprawdzili ich w żadnej bazie orzeczeń. Gdy ani sąd, ani druga strona nie mogły ich znaleźć, prawnicy dalej przy nich obstawali. Sąd ukarał dwóch prawników i ich kancelarię grzywną 5000 dolarów. Sędzia napisał, że „there is nothing inherently improper about using a reliable artificial intelligence tool for assistance” (samo korzystanie z rzetelnego narzędzia AI nie jest niczym niewłaściwym), ale „existing rules impose a gatekeeping role on attorneys to ensure the accuracy of their filings” (obowiązujące przepisy każą prawnikom pilnować, żeby ich pisma były prawdziwe). System nie powiedział „nie wiem”, a nikt nie sprawdził jego odpowiedzi w źródle prawdy.

Sprawa *Moffatt v. Air Canada*, w której za odpowiedź czatbota odpowiadała linia lotnicza, jest opisana w [lekcji 9.2](../02_limits_and_responsibility/README.pl.md).

## Ograniczenia

- **Prawda znana z góry.** Odpowiedzi do oceny napisał kurs, więc wiadomo, które są prawdziwe. W prawdziwej ocenie ktoś musi to ustalić, często ręcznie.
- **Tylko krótkie odpowiedzi.** Dokładna zgodność i F1 wymagają odpowiedzi wzorcowej. Pytania otwarte, z wieloma dobrymi odpowiedziami, trzeba oceniać inaczej, np. przez ludzi.
- **Zgodność próbek to nie prawda.** Model, który za każdym razem popełnia ten sam błąd, ma wysoką zgodność.
- **Mało danych.** Tabele kalibracji z notebooka opierają się na 304 pytaniach, więc przedziały z kilkunastoma odpowiedziami są niepewne.
- **Jeden rodzaj pytań.** Nasze systemy odpowiadają tylko na pytanie o naprawę. Duży model odpowiada na wszystko, a jego kalibracja może być różna dla różnych tematów.

## Pseudokod

```text
function EXACT-MATCH(answer, reference) returns true or false
    return answer without punctuation = reference without punctuation

function TOKEN-F1(answer, reference) returns a number
    answer, reference ← the two lists without punctuation
    if both are empty then return 1
    common ← 0; left ← how many times each token is in reference
    for each token in answer
        if left[token] > 0 then common ← common + 1; left[token] ← left[token] − 1
    if common = 0 then return 0                         ▷ also when one list is empty
    P ← common / length(answer); R ← common / length(reference)
    return 2 · P · R / (P + R)

function PENALIZED-SCORE(outcomes, penalty) returns a number
    if outcomes is empty or penalty < 0 then error
    if an outcome is not "correct", "wrong" or "abstained" then error
    return (number of "correct" − penalty · number of "wrong") / length(outcomes)

function CALIBRATION-TABLE(confidences, correct, bins) returns a list
    if the lengths differ or bins < 1 or a confidence is outside [0, 1] then error
    for each confidence c with its correct flag
        b ← min(floor(c · bins), bins − 1)              ▷ 1 goes to the last bin
        add c and the flag to bin b
    for each bin b from 0 to bins − 1
        if b is empty then the entry is none
        else the entry is (mean confidence, share correct, count)
    return the entries
```

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: F1 czterech odpowiedzi, wyniki dwóch systemów przy dwóch karach, progi przy karach 1 i 9 oraz tabela kalibracji.

### Twoja kolej

**1. F1.** Policz F1 obu odpowiedzi.

<!-- generated:f1-table example=f1_exercise lang=pl show=inputs -->
Pytanie: „Który robot potrzebuje nowej baterii?” Odpowiedź wzorcowa: „r-0102”, tokeny: `r-0102`.

Odpowiedzi: 1. „Nie r-0102.” (fałszywa); 2. „To jest robot r-0102.” (prawdziwa).
<!-- /generated -->

**2. Wynik z karą.** Policz wynik każdego systemu.

<!-- generated:score-table example=score_exercise lang=pl show=inputs -->
10 pytań, dwa systemy: ✓ odpowiedź poprawna, ✗ błędna, ? „nie wiem”. Kara za błędną odpowiedź: 3.

| System | Odpowiedzi |
|---|---|
| ostrożny | ✓ ? ✓ ✗ ✓ ? ✓ ✓ ? ✓ |
| zgadujący | ✓ ✗ ✓ ✓ ✗ ✓ ✓ ✗ ✓ ✓ |
<!-- /generated -->

**3. Próg.** Test daje 1 punkt za poprawną odpowiedź, 0 za „nie wiem” i −4 za błędną. Od jakiej pewności opłaca się odpowiadać?

Wpisz w `task.py`:

- `F1_NEGATION` i `F1_SENTENCE`: F1 pierwszej i drugiej odpowiedzi z punktu 1;
- `SCORE_CAREFUL` i `SCORE_GUESSER`: wynik systemu ostrożnego i zgadującego z punktu 2;
- `THRESHOLD`: próg z punktu 3.

## Własności

| Miara | Co nagradza | Czego nie widzi |
|---|---|---|
| dokładna zgodność | odpowiedź dokładnie w formie wzorca | prawdziwych odpowiedzi w innej formie |
| F1 na tokenach | wspólne słowa z wzorcem | zaprzeczenia, odmiany, parafrazy i kolejności |
| wynik bez kary | każdą poprawną odpowiedź | różnicy między błędem a „nie wiem” |
| wynik z karą *k* | odpowiadanie tylko przy pewności powyżej *k* / (1 + *k*) | tego, czy pewność systemu jest prawdziwa |
| tabela kalibracji | zgodność pewności z trafnością | tego, jak często system ma rację |

## Częste błędy

1. **Interpunkcja się liczy.** `exact_match` porównuje listy razem z interpunkcją, więc „Chłodnia.” nie zgadza się z „chłodnia”.
2. **Tokeny jako zbiór.** `token_f1` liczy wspólne tokeny na zbiorach, więc powtórzony token liczy się raz, a długość odpowiedzi bez powtórzeń zmienia precyzję.
3. **Średnia zamiast F1.** `token_f1` zwraca (P + R) / 2. Odpowiedź z wieloma zbędnymi słowami dostaje wtedy za dużo.
4. **Dwie puste odpowiedzi się nie zgadzają.** `token_f1` daje 0, gdy którakolwiek lista jest pusta, także gdy obie są puste.
5. **Liczą się tylko pytania z odpowiedzią.** `penalized_score` dzieli przez liczbę odpowiedzi innych niż „nie wiem”. System, który odpowiada tylko raz i trafia, ma wtedy wynik 1.
6. **„Nie wiem” jak błąd.** `penalized_score` odejmuje karę także za „nie wiem”, więc odmowa przestaje być bezpieczna.
7. **Pewność 1 wypada z tabeli.** `calibration_table` liczy przedział jako `int(c * bins)` bez ograniczenia, więc pewność 1 nie mieści się w żadnym przedziale i znika.
8. **Puste przedziały znikają.** `calibration_table` pomija puste przedziały, więc kolejne wpisy nie odpowiadają już kolejnym przedziałom.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Wynik może być ujemny. Testy porównują je z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje według pseudokodu:

- `exact_match(answer, reference)`: `True` albo `False`;
- `token_f1(answer, reference)`: liczba od 0 do 1;
- `penalized_score(outcomes, penalty)`: liczba, także ujemna;
- `calibration_table(confidences, correct, bins)`: lista z jednym wpisem na przedział, `(średnia pewność, trafność, liczba)` albo `None`.

Odpowiedź i odpowiedź wzorcowa to listy tokenów. `PUNCTUATION` jest już zdefiniowane w `task.py`. Wynik pytania to `"correct"`, `"wrong"` albo `"abstained"` (system powiedział „nie wiem”). `confidences` to lista liczb od 0 do 1, a `correct` to lista wartości logicznych, czy odpowiedź była poprawna. Żadna funkcja nie zmienia tego, co dostaje.

Testy sprawdzają:

- `PUNCTUATION`: te same znaki co w kursie;
- `exact_match`: te same tokeny, interpunkcję w obu listach, kolejność, powtórzony token, dwie puste listy i odpowiedź z samej interpunkcji;
- `token_f1`: przykład rozwiązany po polsku i po angielsku, powtórzone tokeny, brak wspólnych tokenów, puste listy i odpowiedź z samej interpunkcji, symetrię i zakres od 0 do 1;
- `penalized_score`: przykład rozwiązany, karę 0, system, który zawsze mówi „nie wiem”, i błąd przy pustej liście, nieznanym wyniku i ujemnej karze;
- `calibration_table`: przykład rozwiązany, pewności na granicach przedziałów (0, 0,25, 0,5, 0,75 i 1), puste przedziały, jeden przedział, brak odpowiedzi i błędy;
- to, że Twoje `exact_match` i `token_f1` oceniają 250 przygotowanych odpowiedzi, po polsku i po angielsku, tak samo jak kurs;
- to, że Twoje `penalized_score` i `calibration_table` dają te same wyniki co kurs na 304 odpowiedziach systemu, który zna sieć z lekcji 6.2, przy progach 0, 0,5 i 0,75 i karach 0, 1 i 3;
- to, że funkcje nie zmieniają tego, co dostają.

`task.py` nie importuje niczego z pakietu kursu.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/09_modern_ai/04_evaluating_ai_answers
```

Zacznij od `exact_match` i `token_f1`, potem napisz `penalized_score` i `calibration_table`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz pokazać przykład, w którym F1 ocenia fałszywą odpowiedź wyżej niż prawdziwą.
- Potrafisz wyprowadzić próg *t* z kary i wyjaśnić, dlaczego działa tylko przy skalibrowanej pewności.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Odpowiedzi systemów.** Testy podają Twoim funkcjom odpowiedzi i ich pewności policzone przez pakiet (`introai.language.answers`). Czy model n-gramów odpowiada dobrze, mierzy notebook.
- **Tego, czy próg ma sens.** Testy nie oceniają, jaką karę i jaki próg wybierasz. Koszty ocenia się w eksperymencie 4 i w pytaniach kontrolnych.
- **Prawdy odpowiedzi.** Miary porównują słowa z wzorcem. Testy sprawdzają, że liczysz je zgodnie z definicją, a nie że definicja mierzy prawdę.
- **Obejścia zakazu importu.** Test wykrywa zwykły import z modułów `reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Miary na przygotowanych odpowiedziach: Twoje `exact_match` i `token_f1` na 250 odpowiedziach po polsku i po angielsku, tabela dla każdego rodzaju odpowiedzi i przykład każdego słabego punktu.
2. Nasze systemy odpowiadają: model n-gramów przy *n* = 3, 5 i 7 oraz system znający sieć z lekcji 6.2 odpowiadają na pytania o naprawę 304 robotów testowych. Trafność i Twoja tabela kalibracji na diagramie niezawodności.
3. Odpowiadać czy odmawiać: trafność wśród odpowiedzi wobec części pytań, na które system odpowiada, oraz Twój `penalized_score` w zależności od progu przy karach 0, 1, 3 i 9.
4. Twoja kolej: wybierz karę z kosztu złej naprawy i kosztu sprawdzenia przez technika, a potem próg.

## Pytania kontrolne

1. Dlaczego F1 na tokenach może ocenić fałszywą odpowiedź wyżej niż prawdziwą? Czego potrzebuje lepsze sprawdzenie?
2. Dlaczego przy ocenie „1 za poprawną, 0 za resztę” system, który zgaduje, wygrywa z systemem, który mówi „nie wiem”? Co zmienia kara za błędną odpowiedź?
3. Test odejmuje 9 punktów za błędną odpowiedź. Od jakiej pewności opłaca się odpowiadać i co musi być prawdą o tej pewności, żeby reguła działała?
4. Model n-gramów przy *n* = 7 jest zbyt pewny siebie przy najwyższej pewności. Co to robi z jego wynikiem, jeśli ufa swojej pewności? Jak dobrać dla niego próg?
5. Kto odpowiadał za błędy w sprawie Mata v. Avianca, jakich sprawdzeń zabrakło i co sąd napisał o korzystaniu z narzędzi AI?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: exact_match</summary>

Zbuduj dwie nowe listy bez tokenów z `PUNCTUATION`, np. `[t for t in answer if t not in PUNCTUATION]`, i porównaj je operatorem `==`. Porównanie list uwzględnia kolejność i powtórzenia.

</details>

<details>
<summary>Podpowiedź 2: token_f1</summary>

Najpierw usuń interpunkcję z obu list i rozstrzygnij przypadek dwóch pustych list. Potem policz, ile razy każdy token jest we wzorcu, w słowniku `left`. Idź po tokenach odpowiedzi: gdy `left[token] > 0`, zwiększ `common` i zmniejsz `left[token]`. Gdy `common == 0`, zwróć 0.0. Dopiero potem dziel.

</details>

<details>
<summary>Podpowiedź 3: penalized_score</summary>

Sprawdź pustą listę i ujemną karę. Policz `"correct"` i `"wrong"`, a na każdy inny napis niż te dwa i `"abstained"` zgłoś `ValueError`. Dziel przez `len(outcomes)`, nie przez liczbę odpowiedzi.

</details>

<details>
<summary>Podpowiedź 4: calibration_table</summary>

Przygotuj dla każdego przedziału sumę pewności, liczbę poprawnych i liczbę odpowiedzi. Numer przedziału to `min(int(c * bins), bins - 1)`. Na końcu dla każdego przedziału po kolei dodaj `None`, gdy jest pusty, a w przeciwnym razie krotkę `(suma / liczba, poprawne / liczba, liczba)`.

</details>

## Co zapamiętać

- Odpowiedź systemu ocenia się wobec źródła prawdy, nie wobec tego, jak brzmi.
- Dokładna zgodność i F1 porównują słowa, a nie sens. Nie widzą zaprzeczenia, odmiany, parafrazy ani kolejności, a „nie wiem” traktują jak błąd.
- Ocena „1 albo 0” nagradza zgadywanie. Kara *k* za błąd sprawia, że odpowiadać opłaca się tylko przy pewności powyżej *t* = *k* / (1 + *k*).
- Próg działa tylko wtedy, gdy pewność jest skalibrowana. Kalibrację sprawdza się tabelą: średnia pewność wobec trafności w każdym przedziale.
- Próg to decyzja o kosztach i o tym, kto je ponosi. Pytania, przy których system mówi „nie wiem”, trafiają do człowieka, a resztę i tak trzeba czasem sprawdzać.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/09_modern_ai/04_evaluating_ai_answers/](../../../solutions/09_modern_ai/04_evaluating_ai_answers/).
- To ostatnia lekcja modułu 9. Wróć do [strony modułu](../README.pl.md) albo do [mapy kursu](../../../COURSE_MAP.pl.md).

## Bibliografia

- P. Rajpurkar, J. Zhang, K. Lopyrev, P. Liang, „SQuAD: 100,000+ questions for machine comprehension of text”, *Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 2016, s. 2383–2392.
- C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger, „On calibration of modern neural networks”, *Proceedings of the 34th International Conference on Machine Learning (ICML)*, PMLR 70, 2017, s. 1321–1330.
- P. Manakul, A. Liusie, M. J. F. Gales, „SelfCheckGPT: zero-resource black-box hallucination detection for generative large language models”, *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 2023.
- OpenAI, „GPT-4 technical report”, arXiv:2303.08774, 2023.
- A. T. Kalai, O. Nachum, S. S. Vempala, E. Zhang, „Why language models hallucinate”, arXiv:2509.04664v1, 2025, rozdz. 3.1 i 4.2.
- *Mata v. Avianca, Inc.*, No. 22-cv-1461 (PKC), 678 F. Supp. 3d 443 (S.D.N.Y. 2023), opinia i postanowienie w sprawie sankcji z 22 czerwca 2023.
