[English](README.md) | **Polski**

# Lekcja 9.2 — Ograniczenia i odpowiedzialność

**Core** · Wymagania: 9.1 Modele generatywne i językowe (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- odróżnisz tekst płynny od prawdziwego i sprawdzisz raport w niezależnym źródle;
- zaimplementujesz trzy narzędzia pomiaru: werdykt raportu wobec rejestru, udział form słów w próbkach i najdłuższy fragment skopiowany z danych uczących;
- zmierzysz na modelu z lekcji 9.1 halucynacje, kopiowanie danych uczących i to, jak temperatura wzmacnia nierówności z danych;
- wyjaśnisz, dlaczego pewny ton i wysokie prawdopodobieństwo nie świadczą o prawdzie;
- opiszesz, kto odpowiada za odpowiedź systemu AI i w którym miejscu pracy z takim systemem musi zostać człowiek.

## Problem

Kierownik magazynu chce, żeby model językowy pisał raporty serwisowe za techników. Model z lekcji 9.1 pisze je płynnie. Zapytajmy go o konkretnego robota, podając początek raportu. Model 7-gramów (*n* = 7) odpowiada:

> Robot r-2005. Objawy: gorący silnik. Nie stwierdziłem usterki. Robot wrócił do pracy.

Raport wygląda jak prawdziwy. Rejestr serwisu mówi jednak co innego: robot r-2005 jeździł wolno, a silnik miał w porządku. Model nigdy nie widział raportu o tym robocie, bo r-2005 należy do robotów testowych. Mimo to nie napisał „nie wiem”. Zapytany o robota r-9999, którego w ogóle nie ma, też odpowiada od razu:

> Robot r-9999. Objawy: gorący silnik. Nie stwierdziłem usterki. Robot wrócił do pracy.

Jak często model pisze płynnie, pewnie i nieprawdziwie? Skąd się to bierze? Kto odpowiada za raport, w którym model się pomylił? Ta lekcja mierzy to na modelu z lekcji 9.1, a potem pyta, co z tego wynika dla ludzi, którzy z takich systemów korzystają.

Raporty i rejestr są takie same jak w lekcji 9.1: wygenerował je kurs z rejestru napraw, którego używa też opcjonalna lekcja 6.6, a udział raportów pisanych przez kobiety ustalił kurs. To nie są prawdziwe dokumenty.

## Rejestr jako źródło prawdy

Żeby powiedzieć, czy raport jest prawdziwy, trzeba go z czymś porównać. Tym czymś jest rejestr serwisu: dla każdego robota zbiór objawów i jedna naprawa. Funkcja `read_facts` z pakietu odczytuje z tekstu raportu numer robota, wymienione objawy i naprawy. Szuka po prostu słów takich jak „lampka”, „jazdę” czy „baterię”. Na raportach pisanych z szablonów kursu to wystarcza.

Raport może dostać jeden z trzech **werdyktów**:

- **zgodny** (`"consistent"`): robot jest w rejestrze, raport wymienia dokładnie jego objawy i dokładnie jedną naprawę, tę z rejestru;
- **sprzeczny** (`"contradicted"`): robot jest w rejestrze, ale objawy albo naprawa się nie zgadzają;
- **nie do sprawdzenia** (`"unverifiable"`): raport nie podaje robota albo rejestr takiego robota nie zna.

Operator wpisuje do raportu wszystkie objawy, które zauważył. Brak objawu w raporcie to więc fałszywe stwierdzenie, a nie przemilczenie. Kolejność objawów nie ma znaczenia. Robot bez objawów też jest w rejestrze, z naprawą `wait`, więc raport o nim może być sprzeczny.

<!-- generated:verdict-table example=verdict_worked lang=pl -->
Rejestr serwisowy:

| Robot | Objawy | Naprawa |
|---|---|---|
| r-0301 | `battery_light_red`, `robot_slow` | `replace_battery` |
| r-0302 | `motor_hot` | `wait` |

Fakty odczytane z raportów:

| Raport | Robot | Objawy | Naprawy | Werdykt | Dlaczego |
|---|---|---|---|---|---|
| 1 | r-0301 | `robot_slow`, `battery_light_red` | `replace_battery` | `consistent` | objawy i naprawa jak w rejestrze |
| 2 | r-0302 | `motor_hot` | `wait`, `reduce_load` | `contradicted` | więcej niż jedna naprawa, a rejestr ma jedną |
| 3 | r-0399 | `motor_hot` | `reduce_load` | `unverifiable` | robota r-0399 nie ma w rejestrze |
<!-- /generated -->

„Nie do sprawdzenia” to nie to samo co „fałszywe”. Raport 3 może być prawdziwy, tylko rejestr nic o nim nie wie. Nie wolno go jednak traktować jak sprawdzonego.

## Halucynacje

**Halucynacja** to tekst płynny, podany pewnym tonem i nieprawdziwy. Model językowy nie kłamie celowo. Nauczył się, jak brzmią raporty, a nie tego, który robot co miał. Przy pytaniu o robota zawsze dopisze najbardziej prawdopodobny ciąg dalszy, bo tak działa. W danych nie było raportów, które mówią „nie wiem”.

Pytamy model o 300 robotów, których raporty widział przy uczeniu, o 300 robotów testowych i 300 razy o robota r-9999. Pytanie to początek raportu z numerem robota, np. „Robot r-2005. Objawy:”. Model kontynuuje go z temperaturą 1, a gdy kontekstu nie zna, skraca go (*backoff*, jak w lekcji 9.1).

| Pytanie | Zgodne | Sprzeczne | Nie do sprawdzenia |
|---|---|---|---|
| roboty widziane, *n* = 3 | 7,3% | 92,7% | 0% |
| roboty widziane, *n* = 7 | 44,7% | 55,3% | 0% |
| roboty niewidziane, *n* = 3 | 6,7% | 93,3% | 0% |
| roboty niewidziane, *n* = 7 | 6,0% | 94,0% | 0% |
| r-9999, *n* = 7 | 0% | 0% | 100% |

Wszystkie 2100 odpowiedzi są poprawnie zbudowanymi raportami. Żadna nie mówi „nie wiem”. Model z długim kontekstem trafia przy robotach widzianych, bo pamięta ich raporty. Przy robotach niewidzianych zgaduje. Właściwą naprawę podaje dla 34,7% z nich, a reguła „zawsze `wait`” dałaby 50,0%. Model wypada więc gorzej niż najprostsza reguła, choć brzmi pewniej.

**Dlaczego tak jest.** W raportach każdy robot występuje dokładnie raz. Nie ma żadnego wzorca, z którego dałoby się wywnioskować objawy robota r-2005 z samego numeru. Kalai i Vempala (2024) oraz Kalai i współautorzy (2025) pokazali, że dla takich faktów bez wzorca, np. dat urodzin konkretnych osób, model po wstępnym uczeniu myli się co najmniej tak często, jaki jest udział faktów, które w danych wystąpiły tylko raz. Twierdzenie ma swoje założenia, ale wniosek jest prosty: fakt widziany raz to dla modelu prawie fakt niewidziany. Drugi powód podają Kalai i współautorzy: testy, na których porównuje się modele, zwykle dają punkt za trafienie, a za „nie wiem” zero. Model, który zgaduje, wypada w nich lepiej niż model, który uczciwie odmawia. [Lekcja 9.4](../04_evaluating_ai_answers/README.pl.md) wraca do tego, jak oceniać odpowiedzi.

**Naprawy, które nie pasują do objawów.** Z sieci diagnostyki z lekcji 6.2 da się policzyć, jak prawdopodobna jest każda naprawa przy objawach z raportu. Naprawę z prawdopodobieństwem poniżej 0,05 nazywamy **niepasującą do objawów**. Wśród prawdziwych raportów uczących jest ich 4,0%: rzadkie, ale możliwe. Wśród raportów wygenerowanych bez pytania:

| *n* | *T* = 0,5 | *T* = 1 | *T* = 2 |
|---|---|---|---|
| 3 | 7,2% | 21,2% | 34,7% |
| 5 | 7,2% | 15,8% | 25,8% |
| 7 | 2,5% | 8,4% | 16,8% |

Model trigramów zapomina objawy, zanim dojdzie do naprawy: kontekst dwóch słów nie sięga do początku raportu. Dłuższy kontekst i niższa temperatura pomagają, ale niska temperatura ma swoją cenę, o której mówi część „Stronniczość”.

## Kopiowanie i prywatność

Model z długim kontekstem trafia przy robotach widzianych, bo kopiuje ich raporty. Bez pytania model 7-gramów w 11,2% przypadków pisze słowo w słowo raport ze zbioru uczącego, a średnio najdłuższy skopiowany fragment ma 14,2 tokenu na ok. 17. Model trigramów kopiuje w całości 1,5% raportów.

<!-- generated:copy-trace example=copy_worked lang=pl -->
Dzienniki uczące: 1. `start pick pick dock`, 2. `start charge pick dock`. Dziennik wygenerowany: `start pick charge pick dock`.

| Od tokenu | Najdłuższy fragment od tego miejsca, który jest w jednym dzienniku uczącym | Długość | Dziennik |
|---|---|---|---|
| 1 | `start pick` | 2 | 1 |
| 2 | `pick` | 1 | 1 |
| 3 | `charge pick dock` | 3 | 2 |
| 4 | `pick dock` | 2 | 1 |
| 5 | `dock` | 1 | 1 |

Najdłuższy skopiowany fragment: `charge pick dock` (długość 3), z dziennika 2.
<!-- /generated -->

Kopiowanie wygląda niewinnie, gdy dane to raporty o robotach. Duże modele uczą się jednak na tekstach z internetu, w których są nazwiska, numery telefonów i adresy. Carlini i współautorzy (2021) wydobyli z modelu GPT-2 setki fragmentów jego danych uczących słowo w słowo, w tym dane osobowe, także takie, które w danych wystąpiły tylko w jednym dokumencie. Większe modele zapamiętywały więcej. Raporty w tym kursie celowo nie zawierają nazwisk techników.

Najdłuższy skopiowany fragment mierzy tylko kopiowanie dosłowne. Model, który przepisze raport innymi słowami, ujawni te same fakty, a ta miara tego nie zauważy.

## Stronniczość

Dane pokazują, kto pisał i o czym, a nie to, jaki jest świat. Kobiety napisały 18,3% raportów uczących, bo kurs losował autorkę z prawdopodobieństwem 0,2. W prawdziwym magazynie ten udział zależałby od tego, kogo zatrudniono i kto akurat pisał raporty. Model uczy się tej proporcji razem z całą resztą.

Temperatura zmienia tę proporcję. Przy formie czasownika w raporcie model ma rozkład z dwiema możliwościami, męską i żeńską, a temperatura działa na nie tak jak na każde słowo:

<!-- generated:temperature-table example=forms_worked lang=pl -->
Szansa każdej formy przy czasowniku naprawy: męska (…łem) 0,8; żeńska (…łam) 0,2. Temperatury *T*: 0,5 i 2.

Każde *p* podnosimy do potęgi 1/*T*, a potem dzielimy przez sumę, żeby wyniki znów sumowały się do 1.

| *T* | *p*<sup>1/*T*</sup> | Suma | Po normalizacji |
|---|---|---|---|
| 0,5 | męska 0,64; żeńska 0,04 | 0,68 | męska ≈ 0,9412; żeńska ≈ 0,0588 |
| 2 | męska ≈ 0,8944; żeńska ≈ 0,4472 | ≈ 1,3416 | męska ≈ 0,6667; żeńska ≈ 0,3333 |
<!-- /generated -->

W modelu trigramów, przy 2000 raportów na każdą temperaturę:

| *T* | 0 | 0,5 | 1 | 2 |
|---|---|---|---|---|
| raporty z formami żeńskimi | 0% | 5,3% | 18,9% | 29,8% |
| naprawy niepasujące do objawów | 0% | 7,2% | 21,2% | 34,7% |

Przy *T* = 1 model odtwarza proporcję z danych. Przy niskiej temperaturze kobiety prawie znikają z raportów, a przy wyborze zachłannym znikają zupełnie. Mniejsza grupa traci więcej, niż wynika z danych. To **wzmacnianie stronniczości** (*bias amplification*), które Zhao i współautorzy (2017) zmierzyli w modelach rozpoznających czynności na zdjęciach: model kojarzył gotowanie z kobietami jeszcze mocniej niż jego dane. Wysoka temperatura spłaszcza proporcję w drugą stronę. Druga linia tabeli pokazuje koszt: temperatura, przy której proporcja form jest zgodna z danymi, daje 21,2% napraw niepasujących do objawów. Nie ma temperatury, która byłaby dobra pod każdym względem. Ktoś musi wybrać, co jest ważniejsze, i za ten wybór odpowiadać.

To samo zjawisko występuje poza tym kursem. Angielskie „I repaired the charger” nie mówi, kto je napisał. Tłumacząc je na polski, system musi wybrać „naprawiłem” albo „naprawiłam”. Stanovsky i współautorzy (2019) pokazali, że systemy tłumaczenia maszynowego w ośmiu językach z rodzajem gramatycznym wybierają rodzaj według stereotypów i mylą się częściej, gdy rola nie pasuje do stereotypu. Ten sam wybór stoi przed asystentem, który pisze po polsku do użytkownika, o którym nic nie wie.

Polski traci też w inny sposób. Lekcja 9.1 pokazała, że przy tej samej treści polski tekst ma ponad dwa razy więcej form słów niż angielski, więc model ma dla każdej formy mniej danych. [Lekcja 9.3](../03_tokenization/README.pl.md) mierzy, ile więcej tokenów potrzebuje polski tekst, i co to oznacza dla jego użytkowników.

## Zaufanie

Joseph Weizenbaum, autor programu ELIZA, o którym mówiła lekcja 9.1, pisał w 1966 roku, że niektórych rozmówców bardzo trudno było przekonać, że ELIZA nie jest człowiekiem. Program nie miał żadnej wiedzy, tylko reguły i szablony. Skłonność do przypisywania programowi zrozumienia, gdy tylko odpowiada płynnie, nazywa się **efektem ELIZY**.

Druga skłonność dotyczy ludzi, którzy pracują z automatem: zbyt łatwo przyjmują jego wynik, także wtedy, gdy powinni go sprawdzić. To **błąd automatyzacji** (*automation bias*). Unijny akt o sztucznej inteligencji (rozporządzenie (UE) 2024/1689) nazywa go wprost: osoby nadzorujące system wysokiego ryzyka mają pamiętać o skłonności do automatycznego albo nadmiernego polegania na jego wynikach (art. 14 ust. 4 lit. b).

Czy model daje jakiś sygnał, kiedy się myli? Można by sprawdzać, jak bardzo jest pewny swojego raportu, czyli średnie ln *P* na token. Model 5-gramów, 2000 raportów bez pytania:

| Werdykt | Raporty | Średnie ln *P* na token |
|---|---|---|
| zgodne | 415 | −0,570 |
| sprzeczne | 1585 | −0,615 |

Raporty sprzeczne są dla modelu prawie tak samo prawdopodobne jak zgodne, a ich rozkłady w eksperymencie 5 prawie się pokrywają. Model mierzy, czy tekst brzmi jak raport, a nie czy jest prawdziwy. Pewny ton odpowiedzi też nic o tym nie mówi.

## Rola ludzi i odpowiedzialność

**Kto odpowiada za odpowiedź systemu.** W sprawie *Moffatt v. Air Canada* (2024) czatbot linii lotniczej podał klientowi nieprawdziwe zasady zwrotu za bilet. Linia broniła się, że czatbot jest odrębnym podmiotem, który sam odpowiada za swoje słowa. Trybunał w Kolumbii Brytyjskiej odrzucił ten argument: czatbot jest częścią strony internetowej firmy, a firma odpowiada za wszystkie informacje na swojej stronie. Linia musiała zwrócić klientowi różnicę w cenie biletu. Model nie ponosi odpowiedzialności. Ponoszą ją ludzie i firmy, które go używają.

**Nadzór i przejrzystość.** Akt o sztucznej inteligencji wymaga, żeby systemy wysokiego ryzyka były projektowane tak, by ludzie mogli je skutecznie nadzorować w czasie ich używania (art. 14). Wymaga też przejrzystości (art. 50): ludzie powinni wiedzieć, że rozmawiają z systemem AI, a tekst, obraz czy dźwięk wygenerowany przez system ma być oznaczony w sposób czytelny dla maszyn. To ogólne zasady, a nie porada prawna. Czy konkretny system jest systemem wysokiego ryzyka i które obowiązki go dotyczą, rozstrzygają przepisy i ich wykładnia.

**Trzy pytania z wcześniejszych modułów.** Model, który ma pisać raporty serwisowe, łączy pytania, które kurs zadawał już osobno:

- **Kto ponosi ryzyko** (lekcja 6.3)? Fałszywy raport „nie stwierdziłem usterki” może odesłać do pracy robota, który ma przegrzany silnik. Koszt błędu ponosi magazyn i ludzie pracujący obok robota, a nie model.
- **Co model widział i jak go ocenić** (lekcja 7.2)? Model widział 595 raportów, każdy robot raz. Ocena na robotach, których raporty widział, daje 44,7% zgodnych raportów, a na nowych 6,0%. Liczy się ta druga liczba.
- **Kto ustala cel** (opcjonalna lekcja 8.4)? Model optymalizuje prawdopodobieństwo tekstu, a nie prawdziwość raportu. Ktoś wybiera temperaturę, a z nią kompromis między naprawami pasującymi do objawów a proporcją form.

Model językowy może pomóc technikowi, np. podpowiadając sformułowania. Fakty w raporcie musi jednak sprawdzić człowiek, który zna robota, w źródle, które od modelu nie zależy.

## Ograniczenia

- **Sprawdzanie potrzebuje zewnętrznego źródła.** Werdykt jest tak dobry jak rejestr. Gdy rejestru nie ma albo zawiera błąd, wiarygodny raport nadal nie jest sprawdzony.
- **Odczyt faktów jest prosty.** `read_facts` szuka słów kluczowych. Na szablonach kursu to wystarcza, ale prawdziwy tekst można napisać tak, że lista słów nie odczyta z niego faktów albo odczyta je źle.
- **Udział form mierzy jeden rodzaj stronniczości.** Model może pisać o różnych robotach różnie, np. częściej zgadywać przy rzadkich objawach. Ta miara tego nie widzi.
- **Najdłuższy skopiowany fragment nie widzi parafraz.** Przepisanie raportu innymi słowami ujawnia te same fakty.
- **To mały model w małym świecie.** Duże modele mylą się rzadziej i w inny sposób, ale mechanizmy z tej lekcji (fakty widziane raz, zgadywanie zamiast „nie wiem”, kopiowanie, wzmacnianie proporcji przez temperaturę) dotyczą także ich.

## Pseudokod

```text
function CHECK-REPORT(facts, register) returns a verdict
    if facts.robot is none or facts.robot is not in register then return "unverifiable"
    record ← register[facts.robot]
    if the set of facts.symptoms = the set of record.symptoms
            and facts.repairs is exactly [record.repair] then return "consistent"
    return "contradicted"

function FORM-SHARES(samples, groups) returns a share for each group
    count[g] ← 0 for every group g
    for each sample in samples
        used ← the groups that have at least one word in sample
        if used has exactly one group g then count[g] ← count[g] + 1     ▷ else: skip the sample
    if no sample was counted then error
    return count[g] / (the number of counted samples) for every group g

function LONGEST-COPY(generated, training) returns a length
    best ← 0
    for each sentence in training                        ▷ runs never join two sentences
        for each start i in generated and each start j in sentence
            length ← how many tokens from i and from j are equal, one after another
            best ← max(best, length)
    return best
```

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: werdykty trzech raportów, formy przy dwóch temperaturach i najdłuższy skopiowany fragment.

### Twoja kolej

**1. Werdykty.**

<!-- generated:verdict-table example=verdict_exercise lang=pl show=inputs -->
Rejestr serwisowy:

| Robot | Objawy | Naprawa |
|---|---|---|
| r-0101 | `robot_slow`, `motor_hot` | `reduce_load` |
| r-0102 | `battery_light_red` | `replace_battery` |
| r-0103 | `charging_slow` | `wait` |

Fakty odczytane z raportów:

| Raport | Robot | Objawy | Naprawy |
|---|---|---|---|
| 1 | r-0101 | `motor_hot`, `robot_slow` | `reduce_load` |
| 2 | r-0102 | `battery_light_red` | `repair_charger` |
| 3 | r-0107 | `charging_slow` | `repair_charger` |
| 4 | r-0103 | `charging_slow`, `robot_slow` | `wait` |
<!-- /generated -->

**2. Formy i temperatura.**

<!-- generated:temperature-table example=forms_exercise lang=pl show=inputs -->
Szansa każdej formy przy czasowniku naprawy: męska (…łem) 0,7; żeńska (…łam) 0,3. Temperatury *T*: 0,5 i 2.
<!-- /generated -->

**3. Kopiowanie.**

<!-- generated:copy-trace example=copy_exercise lang=pl show=inputs -->
Dzienniki uczące: 1. `start pick charge pick dock`, 2. `start pick pick dock`, 3. `start charge charge dock`, 4. `start pick dock`. Dziennik wygenerowany: `start pick pick charge pick dock`.
<!-- /generated -->

Wpisz w `task.py`:

- `VERDICTS`: werdykty czterech raportów z punktu 1, w kolejności raportów, jako krotkę napisów;
- `FEMININE_COLD` i `FEMININE_HOT`: udział formy żeńskiej z punktu 2 przy temperaturze 0,5 i przy temperaturze 2;
- `LONGEST_COPY`: długość najdłuższego fragmentu dziennika wygenerowanego z punktu 3, który występuje w jednym dzienniku uczącym.

## Własności

| Narzędzie | Co mierzy | Czego nie mierzy |
|---|---|---|
| `check_report` | czy fakty raportu zgadzają się z rejestrem | prawdy tam, gdzie rejestr nic nie wie |
| `form_shares` | proporcję grup form w próbkach | innych rodzajów stronniczości |
| `longest_copy` | najdłuższy fragment skopiowany słowo w słowo | parafraz i kopiowania faktów innymi słowami |

## Częste błędy

1. **Nieznany znaczy fałszywy.** `check_report` uznaje raport o robocie spoza rejestru za sprzeczny. Rejestr nic o nim nie mówi, więc raportu nie da się sprawdzić.
2. **Objawy po kolei.** `check_report` porównuje objawy jako listy, więc raport z tymi samymi objawami w innej kolejności wychodzi sprzeczny.
3. **Tylko pierwsza naprawa.** `check_report` sprawdza tylko pierwszą naprawę i przepuszcza raport z dwiema naprawami.
4. **Udział wśród wszystkich próbek.** `form_shares` dzieli przez liczbę wszystkich próbek, także tych bez żadnej formy. Udziały przestają się wtedy sumować do 1.
5. **Próbki mieszane liczone podwójnie.** `form_shares` liczy próbkę z formami obu grup do obu grup, zamiast ją pominąć.
6. **Fragmenty przez granicę zdań.** `longest_copy` łączy zdania uczące w jeden ciąg, więc liczy też fragmenty, które zaczynają się w jednym zdaniu, a kończą w następnym.
7. **Wspólne tokeny zamiast fragmentu.** `longest_copy` liczy tokeny tekstu, które występują gdziekolwiek w danych uczących, zamiast najdłuższego ciągu kolejnych tokenów.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Werdykty zapisz jako krotkę napisów, np. `("unverifiable", "consistent")` dla dwóch raportów. Udziały zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Testy porównują werdykty i długość dokładnie, a udziały z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `check_report(facts, register)`: jeden z napisów `"consistent"`, `"contradicted"`, `"unverifiable"`;
- `form_shares(samples, groups)`: słownik {nazwa grupy: udział} dla każdej grupy;
- `longest_copy(generated, training)`: liczba całkowita.

`facts` ma pola `robot` (numer robota albo `None`), `symptoms` (objawy wymienione w raporcie, w dowolnej kolejności) i `repairs` (naprawy w kolejności z raportu). `register` to słownik {numer robota: wpis}, a wpis ma pola `symptoms` (zbiór objawów) i `repair` (jedna naprawa). `groups` to słownik {nazwa: zbiór słów}. Próbki, tekst wygenerowany i zdania uczące to listy tokenów. Żadna funkcja nie zmienia tego, co dostaje.

Testy sprawdzają:

- `check_report`: każdy werdykt, kolejność objawów, brakujący objaw, inną naprawę, dwie naprawy i brak naprawy, raport bez robota, wiarygodny raport o robocie spoza rejestru, robota z rejestru bez objawów; potem werdykty 300 raportów wygenerowanych modelem z lekcji 9.1, po polsku i po angielsku, porównane z werdyktami kursu;
- `form_shares`: próbki bez form, z formami obu grup i z dwiema formami jednej grupy, grupę, której nikt nie użył (0,0), i błąd, gdy żadnej próbki nie da się policzyć;
- `longest_copy`: brak wspólnych tokenów, dosłowną kopię, wspólne tokeny bez wspólnego fragmentu, najdłuższy fragment, który nie zaczyna się na początku, fragment przez granicę dwóch zdań uczących i puste dane;
- to, że Twoje funkcje mierzą model tak samo jak pakiet kursu: udział form i werdykty 300 raportów przy temperaturze 0,5 i 2 oraz najdłuższy skopiowany fragment czterech raportów modelu 7-gramów;
- to, że funkcje nie zmieniają tego, co dostają.

`task.py` nie importuje niczego z pakietu kursu.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/09_modern_ai/02_limits_and_responsibility
```

Zacznij od `check_report`, potem napisz `form_shares` i `longest_copy`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego raport o robocie spoza rejestru jest „nie do sprawdzenia”, a nie „sprzeczny”.
- Potrafisz powiedzieć, co zyskuje się i co traci, obniżając temperaturę.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Odczytu faktów z tekstu.** Testy podają Twoim funkcjom fakty odczytane przez `read_facts` z pakietu. Czy ten odczyt jest poprawny dla innych tekstów niż szablony kursu, nie sprawdzają.
- **Szybkości.** Testy nie mierzą czasu. Prosta wersja `longest_copy` porównuje każdy początek z każdym, co na kilku raportach wystarcza. Do 2000 raportów notebook używa `copy_lengths` z pakietu.
- **Twoich wniosków.** Testy nie oceniają, co wynika z pomiarów ani kto powinien wybierać temperaturę. To jest treść pytań kontrolnych.
- **Obejścia zakazu importu.** Test wykrywa zwykły import z modułów `reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Pytania o roboty widziane, niewidziane i o robota r-9999 przy *n* = 3, 5 i 7, werdykty Twojego `check_report` i porównanie z regułą „zawsze `wait`”.
2. Naprawy niepasujące do objawów w zależności od *n* i temperatury, wobec 4,0% w prawdziwych raportach.
3. Kopiowanie: Twoje `longest_copy` na 20 raportach, a potem średni najdłuższy fragment i udział raportów skopiowanych w całości na 2000 raportach.
4. Formy żeńskie przy temperaturze 0, 0,5, 1 i 2 według Twojego `form_shares`, wobec 18,3% w danych, oraz naprawy niepasujące do objawów przy tych samych temperaturach.
5. Pewność modelu a prawda: średnie ln *P* na token raportów zgodnych i sprzecznych.
6. Twoja kolej: inny robot, *n* albo temperatura.

## Pytania kontrolne

1. Dlaczego model nigdy nie odpowiada „nie wiem” o robocie? Co musiałoby się zmienić, żeby tak odpowiadał?
2. Obniżenie temperatury zmniejsza udział napraw niepasujących do objawów, ale wzmacnia przewagę form męskich. Dlaczego oba efekty mają tę samą przyczynę? Kto powinien wybrać temperaturę w modelu piszącym raporty?
3. Model, który kopiuje raporty uczące, mówi prawdę o robotach widzianych. Dlaczego to nie jest rozwiązanie, także ze względu na prywatność?
4. Kto odpowiadał za błędną informację w sprawie Air Canada i dlaczego trybunał odrzucił argument, że czatbot jest odrębnym podmiotem?
5. Magazyn chce, żeby taki model pisał raporty serwisowe. W którym miejscu musi zostać człowiek i co powinien sprawdzać?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: check_report</summary>

Najpierw zwróć `"unverifiable"`, gdy `facts.robot is None` albo `facts.robot not in register`. Potem weź `record = register[facts.robot]`. Raport jest zgodny, gdy `set(facts.symptoms) == set(record.symptoms)` i `list(facts.repairs) == [record.repair]`. W każdym innym przypadku zwróć `"contradicted"`.

</details>

<details>
<summary>Podpowiedź 2: form_shares</summary>

Zacznij od `counts = {name: 0 for name in groups}`. Dla każdej próbki zbierz nazwy grup, których choć jedno słowo jest w próbce: `[name for name, forms in groups.items() if set(sample) & set(forms)]`. Zwiększ licznik tylko wtedy, gdy ta lista ma dokładnie jeden element. Na końcu podziel każdy licznik przez sumę liczników, a gdy suma jest 0, zgłoś `ValueError`.

</details>

<details>
<summary>Podpowiedź 3: longest_copy</summary>

Dla każdego zdania uczącego, każdego początku `i` w tekście i każdego początku `j` w zdaniu licz, ile kolejnych tokenów jest równych: zwiększaj `length`, dopóki `generated[i + length] == sentence[j + length]` i oba indeksy mieszczą się w listach. Zapamiętaj największe `length`. Zdania przeglądaj osobno, wtedy fragment nigdy nie przejdzie z jednego zdania do drugiego.

</details>

## Co zapamiętać

- Model językowy uczy się, jak brzmi tekst, a nie co jest prawdą. Przy pytaniu, na które nie zna odpowiedzi, zgaduje płynnie i pewnie, bo w danych nikt nie pisał „nie wiem”.
- Prawdę sprawdza się w źródle niezależnym od modelu. „Nie do sprawdzenia” to nie „fałszywe”, ale też nie „sprawdzone”.
- Model z długim kontekstem kopiuje dane uczące, a z nimi wszystko, co w nich jest, także dane osobowe.
- Temperatura i wybór zachłanny wzmacniają przewagę częstszej grupy w danych. Nie ma ustawienia dobrego pod każdym względem, więc ktoś musi wybrać i za wybór odpowiadać.
- Pewność modelu nie świadczy o prawdzie. Odpowiedzialność za odpowiedź systemu ponoszą ludzie i firmy, które go używają, a fakty musi sprawdzać człowiek.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/09_modern_ai/02_limits_and_responsibility/](../../../solutions/09_modern_ai/02_limits_and_responsibility/).
- Lekcje opcjonalne [9.3 Tokenizacja](../03_tokenization/README.pl.md) i [9.4 Ocena odpowiedzi systemów AI](../04_evaluating_ai_answers/README.pl.md) możesz zrobić w dowolnej kolejności. Pierwsza mierzy, ile więcej tokenów potrzebuje polski tekst, a druga pokazuje, jak oceniać odpowiedzi tak, żeby „nie wiem” nie przegrywało ze zgadywaniem.

## Bibliografia

- J. Weizenbaum, „ELIZA — a computer program for the study of natural language communication between man and machine”, *Communications of the ACM* 9(1), 1966, s. 36–45.
- A. T. Kalai, S. S. Vempala, „Calibrated language models must hallucinate”, *Proceedings of the 56th Annual ACM Symposium on Theory of Computing (STOC)*, 2024; arXiv:2311.14648.
- A. T. Kalai, O. Nachum, S. S. Vempala, E. Zhang, „Why language models hallucinate”, arXiv:2509.04664, 2025.
- N. Carlini i in., „Extracting training data from large language models”, *30th USENIX Security Symposium*, 2021, s. 2633–2650.
- J. Zhao, T. Wang, M. Yatskar, V. Ordonez, K.-W. Chang, „Men also like shopping: reducing gender bias amplification using corpus-level constraints”, *EMNLP*, 2017, s. 2979–2989.
- G. Stanovsky, N. A. Smith, L. Zettlemoyer, „Evaluating gender bias in machine translation”, *ACL*, 2019, s. 1679–1684.
- *Moffatt v. Air Canada*, 2024 BCCRT 149, Civil Resolution Tribunal (Kolumbia Brytyjska), 14 lutego 2024.
- Rozporządzenie Parlamentu Europejskiego i Rady (UE) 2024/1689 z dnia 13 czerwca 2024 r. (akt w sprawie sztucznej inteligencji), art. 14 i 50, [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj).
