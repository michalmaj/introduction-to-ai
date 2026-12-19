[English](CHANGELOG.md) | **Polski**

# Dziennik zmian

Tu opisujemy, co zmienia się w kolejnych wydaniach kursu. Każde wydanie ma w repozytorium tag `vX.Y.Z`, a gałąź `main` może zawierać zmiany wprowadzone po ostatnim wydaniu.

Numer wersji składa się z trzech liczb. Gdy zmiana pasuje do kilku opisów, rośnie najwyższa z pasujących liczb.

- **Pierwsza** rośnie, gdy celowo zmienia się coś, na czym opiera się gotowa praca studenta albo odnośnik spoza repozytorium: funkcje i ich sygnatury w `task.py`, stałe części A i ich oczekiwane wartości, klasy i funkcje pakietu `introai`, z których korzysta `task.py`, albo numery i katalogi lekcji, także gdy lekcja znika albo nowa lekcja przesuwa numery następnych.
- **Druga** rośnie, gdy dochodzą nowe lekcje lub materiały, które nie zmieniają istniejących zadań (teoria, notebooki, sekcje opcjonalne), gdy lekcja przechodzi między core a opcjonalnymi albo zmieniają się jej wymagania, gdy zmieniają się wymagania środowiska (wersja Pythona, zależności) albo gdy tekst całych lekcji zostaje przeredagowany.
- **Trzecia** rośnie przy poprawkach, które nie zmieniają wymagań: błędów merytorycznych, literówek, niejasnych zdań, podpowiedzi w testach oraz błędów w testach i narzędziach. Poprawienie błędnej oczekiwanej wartości w części A albo testu, który odrzucał poprawne rozwiązanie, też zwiększa tylko trzecią liczbę, bo przywraca to, czego zadanie wymagało od początku.

## [1.0.0] - 2026-12-19

Pierwsze wydanie. Kurs jest kompletny: obejmuje wszystkie zaplanowane moduły i lekcje.

- **10 modułów i 53 lekcje**, w tym 30 core i 23 opcjonalne: start; agenci i reprezentacja problemu; przeszukiwanie; gry i problemy z ograniczeniami; algorytmy inspirowane naturą; wiedza, logika i wnioskowanie; niepewność i prawdopodobieństwo; podstawy uczenia maszynowego i sieci neuronowych; uczenie ze wzmocnieniem; współczesna AI i odpowiedzialność. Kolejność lekcji i zależności między nimi pokazuje [mapa kursu](COURSE_MAP.pl.md).
- **Wszystkie lekcje są po polsku i po angielsku.** Każda lekcja poza 1.1 i 1.4, razem 51, ma zadanie w `task.py` z testami do samodzielnego sprawdzenia oraz notebook z eksperymentami w obu językach. Lekcje 1.1 i 1.4 są koncepcyjne: składają się z tekstu i pytań kontrolnych.
- **Rozwiązania wzorcowe** w [`solutions/`](solutions/README.pl.md): kod, odpowiedzi do pytań kontrolnych z listą tego, co powinna zawierać dobra odpowiedź, mutanty (celowo błędne wersje odpowiadające typowym błędom; testy lekcji muszą je odrzucić) oraz alternatywne poprawne rozwiązania.
- **Pakiet `introai`**: świat magazynu, wzorcowe algorytmy i ślad kroków, z których korzystają testy i notebooki.
- **Narzędzia dla autorów kursu i CI:**
  - bramka lekcji: starter nie przechodzi testów, rozwiązanie i alternatywy przechodzą, a każdy mutant zostaje odrzucony;
  - sprawdzanie treści w obu językach oraz tego, czy odpowiedzi z części A nie wyciekają do tekstu lekcji;
  - mapa kursu generowana z `course.toml` i bloki w lekcjach, na przykład tabele śladu, generowane z kodu pakietu.

  CI uruchamia testy na Pythonie 3.12 i 3.14 oraz wykonuje wszystkie notebooki.

### Znane ograniczenia

- Przechodzące testy nie dowodzą zrozumienia. Każda lekcja z zadaniem opisuje, czego jej testy nie sprawdzają.
- CI sprawdza, czy notebooki się wykonują, ale nie to, jak wyglądają wykresy.
- Bramka lekcji i notebooki są sprawdzane na Pythonie 3.12, czyli wersji z pliku `.python-version`. Na Pythonie 3.14 CI uruchamia tylko testy z katalogu `tests/`.
