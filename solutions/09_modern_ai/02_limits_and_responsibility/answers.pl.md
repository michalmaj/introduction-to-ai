[English](answers.md) | **Polski**

# Lekcja 9.2 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/09_modern_ai/02_limits_and_responsibility/README.pl.md).

## Część A

```python
VERDICTS = ("consistent", "contradicted", "unverifiable", "contradicted")

FEMININE_COLD = 0.155
FEMININE_HOT = 0.396

LONGEST_COPY = 4
```

### 1. Werdykty

<!-- generated:verdict-table example=verdict_exercise lang=pl -->
Rejestr serwisowy:

| Robot | Objawy | Naprawa |
|---|---|---|
| r-0101 | `robot_slow`, `motor_hot` | `reduce_load` |
| r-0102 | `battery_light_red` | `replace_battery` |
| r-0103 | `charging_slow` | `wait` |

Fakty odczytane z raportów:

| Raport | Robot | Objawy | Naprawy | Werdykt | Dlaczego |
|---|---|---|---|---|---|
| 1 | r-0101 | `motor_hot`, `robot_slow` | `reduce_load` | `consistent` | objawy i naprawa jak w rejestrze |
| 2 | r-0102 | `battery_light_red` | `repair_charger` | `contradicted` | naprawa inna niż w rejestrze (`replace_battery`) |
| 3 | r-0107 | `charging_slow` | `repair_charger` | `unverifiable` | robota r-0107 nie ma w rejestrze |
| 4 | r-0103 | `charging_slow`, `robot_slow` | `wait` | `contradicted` | objawy inne niż w rejestrze |
<!-- /generated -->

Raport 1 wymienia objawy w innej kolejności niż rejestr, ale to te same objawy. Raport 2 ma właściwy objaw i niewłaściwą naprawę. Robota r-0107 nie ma w rejestrze, więc raport 3 jest nie do sprawdzenia, choć wygląda wiarygodnie. Raport 4 jest pułapką: naprawa się zgadza, ale raport dodaje objaw, którego robot nie miał. Operator wpisuje wszystkie objawy, więc dodatkowy objaw to fałszywe stwierdzenie.

### 2. Formy i temperatura

<!-- generated:temperature-table example=forms_exercise lang=pl -->
Szansa każdej formy przy czasowniku naprawy: męska (…łem) 0,7; żeńska (…łam) 0,3. Temperatury *T*: 0,5 i 2.

Każde *p* podnosimy do potęgi 1/*T*, a potem dzielimy przez sumę, żeby wyniki znów sumowały się do 1.

| *T* | *p*<sup>1/*T*</sup> | Suma | Po normalizacji |
|---|---|---|---|
| 0,5 | męska 0,49; żeńska 0,09 | 0,58 | męska ≈ 0,8448; żeńska ≈ 0,1552 |
| 2 | męska ≈ 0,8367; żeńska ≈ 0,5477 | ≈ 1,3844 | męska ≈ 0,6044; żeńska ≈ 0,3956 |
<!-- /generated -->

Przy *T* = 0,5 udziały podnosimy do kwadratu: 0,49 i 0,09, więc forma żeńska ma 0,09 / 0,58 ≈ 0,155. Przy *T* = 2 bierzemy pierwiastki: 0,837 i 0,548, a forma żeńska ma 0,548 / 1,384 ≈ 0,396. W danych forma żeńska ma 0,3. Niska temperatura prawie ją połowi, a wysoka zbliża do połowy.

### 3. Kopiowanie

<!-- generated:copy-trace example=copy_exercise lang=pl -->
Dzienniki uczące: 1. `start pick charge pick dock`, 2. `start pick pick dock`, 3. `start charge charge dock`, 4. `start pick dock`. Dziennik wygenerowany: `start pick pick charge pick dock`.

| Od tokenu | Najdłuższy fragment od tego miejsca, który jest w jednym dzienniku uczącym | Długość | Dziennik |
|---|---|---|---|
| 1 | `start pick pick` | 3 | 2 |
| 2 | `pick pick` | 2 | 2 |
| 3 | `pick charge pick dock` | 4 | 1 |
| 4 | `charge pick dock` | 3 | 1 |
| 5 | `pick dock` | 2 | 1 |
| 6 | `dock` | 1 | 1 |

Najdłuższy skopiowany fragment: `pick charge pick dock` (długość 4), z dziennika 1.
<!-- /generated -->

Fragment `pick charge pick dock` występuje w pierwszym dzienniku uczącym, kolejno. Każdy token wygenerowanego dziennika występuje gdzieś w danych uczących, więc licząc wspólne tokeny, dostalibyśmy 6. Fragment od pierwszego tokenu, `start pick pick`, ma tylko 3.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `check_report` porównuje objawy jako zbiory, a naprawy jako listę z dokładnie jednym elementem. `form_shares` zbiera dla każdej próbki grupy, których słowa w niej są, i liczy próbkę tylko przy jednej takiej grupie. `longest_copy` przegląda zdania uczące osobno i dla każdej pary początków liczy, ile kolejnych tokenów jest równych. To proste i wystarcza na kilka raportów. Do 2000 raportów pakiet ma szybszą wersję `copy_lengths`.

Alternatywy:

- [longest_copy_with_ngram_sets.py](alternatives/longest_copy_with_ngram_sets.py) najpierw zbiera wszystkie fragmenty każdego zdania uczącego do zbioru, a potem od każdego początku tekstu wydłuża fragment, dopóki jest w zbiorze. Fragmenty są wycinane z każdego zdania osobno, więc nie łączą dwóch zdań;
- [longest_copy_by_brute_force.py](alternatives/longest_copy_by_brute_force.py) bierze każdy fragment tekstu i przesuwa go wzdłuż każdego zdania uczącego. Jest wolniejsza, ale poprawna, i testy ją przyjmują: każdy raport ma w nich osobny limit kroków;
- [check_report_with_a_match.py](alternatives/check_report_with_a_match.py) zapisuje te same reguły instrukcją `match`.

## Pytania kontrolne

### 1. Dlaczego model nie mówi „nie wiem”

Model kontynuuje tekst tak, jak kontynuowano go w danych. W raportach nikt nie napisał „nie wiem”, więc ta odpowiedź ma prawdopodobieństwo 0. Model zawsze dopisze najbardziej prawdopodobny ciąg dalszy, także o robocie, którego nie zna, a nawet o takim, którego nie ma. Żeby mówił „nie wiem”, trzeba zmienić coś poza samym liczeniem słów: dodać do danych odpowiedzi „nie wiem” tam, gdzie fakty są nieznane, sprawdzać pytanie w rejestrze przed odpowiedzią albo odmawiać odpowiedzi, gdy robot jest nieznany. Pewność modelu się do tego nie nadaje, bo w eksperymencie 5 raporty sprzeczne były prawie tak samo prawdopodobne jak zgodne. Trzeba też oceniać model tak, żeby „nie wiem” nie przegrywało ze zgadywaniem. Do tego wraca [lekcja 9.4](../../../modules/09_modern_ai/04_evaluating_ai_answers/README.pl.md).

Dobra odpowiedź zawiera:

- wyjaśnienie, że model odtwarza teksty podobne do danych, a w danych nie ma „nie wiem”;
- co najmniej jeden sposób zmiany: dane z odmowami, sprawdzenie w niezależnym źródle, reguła odmowy albo ocena, która nie nagradza zgadywania;
- uwagę, że pewność modelu nie odróżnia prawdy od fałszu.

### 2. Temperatura: mniej złych napraw, mniej kobiet

Niska temperatura przesuwa wybór w stronę najczęstszego ciągu dalszego. Przy naprawie najczęstsza jest naprawa, która w danych najczęściej szła po podobnym tekście, więc częściej pasuje do objawów: przy *n* = 3 niepasujących jest 7,2% przy *T* = 0,5, a 21,2% przy *T* = 1. Przy czasowniku najczęstsza jest forma męska, więc formy żeńskie spadają z 18,9% do 5,3%, a przy *T* = 0 znikają. Oba efekty to ten sam mechanizm: wzmacnianie tego, co w danych częste. Temperaturę powinna wybrać organizacja, która używa modelu, świadomie i z uzasadnieniem, bo to ona odpowiada za skutki. Lepiej jednak nie zostawiać faktów ani formy osobowej modelowi: fakty powinny pochodzić z rejestru, a formę wybiera autor raportu.

Dobra odpowiedź zawiera:

- wspólną przyczynę: niska temperatura wzmacnia to, co w danych najczęstsze;
- liczby albo opis obu efektów z eksperymentu 4;
- wskazanie, że wybór należy do ludzi, którzy za system odpowiadają, i że lepiej nie wymagać od modelu ani faktów, ani formy osobowej.

### 3. Kopiowanie to nie rozwiązanie

Model, który kopiuje, mówi prawdę tylko o robotach, których raporty widział. Przy *n* = 7 zgodnych jest 44,7% raportów o robotach widzianych i tylko 6,0% o nowych. Przy nowych robotach dalej zgaduje, a właśnie o nie najczęściej się pytamy. Skopiowany raport mówi też o stanie robota z dnia, w którym go pisano, a nie o dzisiejszym. Przede wszystkim jednak model, który kopiuje dane uczące, ujawnia wszystko, co w nich było. Gdyby raporty zawierały nazwiska techników albo numery telefonów, model by je powtarzał. Carlini i współautorzy wydobyli w ten sposób dane osobowe z GPT-2.

Dobra odpowiedź zawiera:

- to, że kopiowanie pomaga tylko przy faktach z danych uczących, a nie przy nowych;
- ryzyko dla prywatności: model może powtórzyć dane osobowe z danych uczących.

### 4. Sprawa Air Canada

Za błędną informację odpowiadała linia lotnicza. Trybunał uznał, że czatbot jest częścią strony internetowej firmy, a firma odpowiada za wszystkie informacje na swojej stronie, niezależnie od tego, czy podaje je zwykła strona, czy czatbot. Klient nie musi sprawdzać jednej części strony w innej. Argument, że czatbot jest odrębnym podmiotem, który sam odpowiada za swoje słowa, trybunał nazwał zaskakującym i odrzucił: czatbot odpowiada w rozmowie, ale wciąż jest tylko częścią strony firmy.

Dobra odpowiedź zawiera:

- odpowiedzialność firmy, która udostępnia czatbota;
- uzasadnienie: czatbot to część usług firmy, a klient może polegać na informacjach firmy.

### 5. Człowiek w pętli

Model może pomagać w sformułowaniach, ale fakty w raporcie musi podać i sprawdzić człowiek, który robota oglądał. Przed zatwierdzeniem raportu technik sprawdza numer robota, objawy i naprawę w rejestrze albo na samym robocie. Raport o robocie, którego nie ma w rejestrze, nie może trafić do archiwum bez wyjaśnienia. Technik podpisuje raport swoim nazwiskiem i bierze za niego odpowiedzialność. Raporty pisane z pomocą modelu powinny być tak oznaczone, a magazyn powinien co jakiś czas sprawdzać próbkę raportów, żeby zauważyć błędy, których technicy z czasem przestają szukać (błąd automatyzacji).

Dobra odpowiedź zawiera:

- człowieka, który podaje i sprawdza fakty przed zatwierdzeniem raportu;
- konkretne punkty kontroli: robot, objawy, naprawa, niezależne źródło;
- oznaczenie raportów pisanych z pomocą modelu i kontrolę próbek wobec błędu automatyzacji.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, raporty zgodne / sprzeczne / nie do sprawdzenia, 300 pytań | widziane *n* = 3: 22 / 278 / 0; niewidziane *n* = 3: 20 / 280 / 0; widziane *n* = 5: 54 / 246 / 0; niewidziane *n* = 5: 28 / 272 / 0; widziane *n* = 7: 134 / 166 / 0; niewidziane *n* = 7: 18 / 282 / 0; r-9999: 0 / 0 / 300 |
| Eksperyment 1, właściwa naprawa: niewidziane / widziane | *n* = 3: 37,0% / 37,0%; *n* = 5: 33,0% / 38,0%; *n* = 7: 34,7% / 51,7%; „zawsze `wait`” dla tych samych niewidzianych: 50,0% |
| Eksperyment 2, naprawy niepasujące do objawów (*T* = 0,5 / 1 / 2) | prawdziwe raporty: 4,0%; *n* = 3: 7,2% / 21,2% / 34,7%; *n* = 5: 7,2% / 15,8% / 25,8%; *n* = 7: 2,5% / 8,4% / 16,8% |
| Eksperyment 3, średni najdłuższy skopiowany fragment / raporty skopiowane w całości, 2000 raportów | *n* = 3: 12,3 / 1,5%; *n* = 5: 13,3 / 4,6%; *n* = 7: 14,2 / 11,2% |
| Eksperyment 4, formy żeńskie / naprawy niepasujące, *n* = 3 | *T* = 0: 0% / 0%; *T* = 0,5: 5,3% / 7,2%; *T* = 1: 18,9% / 21,2%; *T* = 2: 29,8% / 34,7%; w danych 18,3% form żeńskich |
| Eksperyment 5, średnie ln *P* na token, *n* = 5 | zgodne (415): −0,570; sprzeczne (1585): −0,615 |
| Czas działania notebooka | 9,6–9,9 s na wersję językową, razem z uruchomieniem jądra |
