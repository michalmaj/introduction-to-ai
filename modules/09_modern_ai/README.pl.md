[English](README.md) | **Polski**

# Moduł 9 — Współczesna AI i odpowiedzialność

Duże modele językowe piszą teksty, odpowiadają na pytania i tłumaczą. Wszystkie składniki, z których są zbudowane, pojawiły się już w tym kursie: prawdopodobieństwa warunkowe (moduł 6), uczenie z danych i sieci neuronowe (moduł 7) oraz dostrajanie nagrodą (moduł 8). Ten moduł składa je w model językowy, który napiszesz sam: model n-gramowy uczony na raportach serwisowych robotów i na tekstach lekcji tego kursu. Potem pyta, co taki model wie, a czego nie. Jak często pisze płynnie, pewnie i nieprawdziwie? Co kopiuje z danych? Jak wzmacnia nierówności, które w danych już były? Na końcu pyta o ludzi: kto odpowiada za odpowiedź systemu i gdzie przy pracy z nim musi zostać człowiek.

## Cele modułu

Po tym module:

- wyjaśnisz, czym model generatywny różni się od klasyfikatora, i opiszesz model językowy jako rozkład następnego słowa;
- zaimplementujesz model n-gramowy z wygładzaniem, temperaturą, generowaniem i perpleksją oraz zmierzysz przeuczenie na tekście polskim i angielskim;
- opiszesz, co duży model językowy ma ponad model n-gramowy, a co z nim dzieli;
- zmierzysz halucynacje, kopiowanie danych uczących i wzmacnianie nierówności przez temperaturę, sprawdzając raporty modelu w niezależnym rejestrze;
- wyjaśnisz, dlaczego pewność modelu nie świadczy o prawdzie, i opiszesz, kto odpowiada za odpowiedź systemu AI.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Lekcje core rób po kolei:

- **9.1** wymaga lekcji 6.3 i 7.3. Twój model n-gramowy uczy się pisać raporty serwisowe, a eksperymenty pokazują, jak długość kontekstu i temperatura zmieniają tekst i dlaczego na tekstach lekcji kursu perpleksja testowa rośnie, gdy model pamięta coraz więcej;
- **9.2** pyta Twój model o konkretne roboty. Twoje narzędzia sprawdzają odpowiedzi w rejestrze serwisu, mierzą kopiowanie i udział form żeńskich, a lekcja kończy się pytaniem, kto odpowiada za to, co system napisał.

Lekcje opcjonalne, po lekcji 9.2, są w przygotowaniu:

- **9.3** o tokenizacji: jak dzielić tekst na części słów i ile więcej tokenów potrzebuje polski tekst niż angielski;
- **9.4** o ocenie odpowiedzi systemów AI: jak oceniać odpowiedzi tak, żeby „nie wiem” nie przegrywało ze zgadywaniem.

## Świat modułu

- **Rejestr serwisu** (lekcje 9.1 i 9.2): 3000 robotów z lekcji 6.6, każdy z objawami i właściwą naprawą. W pakiecie kursu to `introai.language.reports.service_register()`.
- **Raporty serwisowe** (lekcje 9.1 i 9.2): 595 raportów uczących i 304 testowe w `data/reports/`, po polsku i po angielsku. Wygenerował je kurs z rejestru, z szablonów. Udział raportów pisanych przez kobiety ustalił kurs: przy każdym raporcie losował płeć autora, kobietę z prawdopodobieństwem 0,2. Raporty nie są prawdziwymi dokumentami i nie zawierają nazwisk.
- **Teksty lekcji kursu** (lekcja 9.1): zamrożone teksty lekcji modułów 0–8 w `data/texts/`, ok. 9000 zdań w każdym języku, o tej samej treści po polsku i po angielsku. Nagłówek plików podaje wersję, z której pochodzą, i zasady czyszczenia.
- **Dzienniki zdarzeń robota** (przykłady do liczenia ręcznie): krótkie ciągi zdarzeń `start`, `pick`, `charge` i `dock`.

Lekcje modułu 9 same przedstawiają swój świat, a do wcześniejszych modułów odwołują się tylko w porównaniach.

## Czego ten moduł nie obejmuje

Ten moduł nie uruchamia ani nie dostraja prawdziwych dużych modeli językowych i nie buduje neuronowych modeli języka w kodzie. Wszystko, co liczysz, liczysz modelem n-gramowym, który da się w pełni sprawdzić, a duże modele opisujemy słownie, ze źródłami. Więcej o modelach języka znajdziesz np. w D. Jurafsky, J. H. Martin, *Speech and Language Processing*, 3rd ed. draft (rozdział o n-gramach i kolejne rozdziały o sieciach neuronowych i Transformerach), oraz w S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 23 i 24.

## Na koniec kursu

To ostatni moduł kursu. Pytania, które kurs zadawał po drodze, łączą się tutaj: jak przedstawić problem, jak szukać rozwiązania, jak rozumować przy niepewności, jak uczyć się z danych i z nagród. Moduł 9 dodaje jeszcze jedno: co z tego wynika dla ludzi, którzy z takich systemów korzystają i za nie odpowiadają.
