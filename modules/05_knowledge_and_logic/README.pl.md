[English](README.md) | **Polski**

# Moduł 5 — Wiedza, logika i wnioskowanie

W modułach 2–4 agent szukał: drogi, ruchu w grze, planu albo dobrej trasy. Zawsze jednak znał swój świat: mapę, zasady gry, listę dostaw. Ten moduł zajmuje się agentem, który wie tylko część i musi z tego wyciągać wnioski. Wiedzę zapisujemy jako zdania logiki albo reguły „jeśli … to …”, a program sam ustala, co z niej wynika. Robot w hali po awarii sprawdza, na które pole może bezpiecznie wjechać. System ekspertowy pyta operatora o objawy i stawia diagnozę z wyjaśnieniem. Moduł pokazuje też, gdzie takie podejście się kończy.

## Cele modułu

Po tym module:

- zapiszesz wiedzę agenta zdaniami logiki zdań i sprawdzisz, co z niej wynika, przez sprawdzanie modeli;
- odróżnisz zdanie, które wynika z wiedzy, od zdania, które jest tylko możliwe, i wyjaśnisz, dlaczego „nie wiem” bywa poprawną odpowiedzią;
- zaimplementujesz wnioskowanie w przód i wstecz dla reguł Horna i porównasz ich koszt;
- zbudujesz mały system ekspertowy, który pyta tylko o potrzebne obserwacje i odpowiada na „dlaczego?” i „jak?”;
- wskażesz ograniczenia podejścia symbolicznego: koszt wnioskowania, kruchość i brak niepewności.

Po lekcjach opcjonalnych dodatkowo udowodnisz wniosek rezolucją, porównasz ją z DPLL i WalkSAT oraz zapiszesz wiedzę o magazynie w logice pierwszego rzędu, z unifikacją zamiast tysięcy reguł.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Lekcje core rób po kolei:

- **5.1** wymaga tylko lekcji 1.3. Twoje sprawdzanie modeli prowadzi robota po hali z ukrytymi kałużami;
- **5.2** zapisuje wiedzę serwisanta jako reguły; Twoje wnioskowanie w przód stawia diagnozy i porusza robota w hali w ułamku milisekundy;
- **5.3** odwraca kierunek: Twoje wnioskowanie wstecz pyta tylko o potrzebne objawy, a program `consult.py` pozwala z nim porozmawiać.

Lekcje opcjonalne, po lekcji 5.3, w dowolnej kolejności:

- **5.4** dowodzi wniosków jedną regułą, rezolucją: Twoja rezolucja prowadzi robota po hali, a DPLL i WalkSAT pokazują, jak szybciej sprawdzać spełnialność;
- **5.5** przechodzi do logiki pierwszego rzędu: Twoja unifikacja napędza wnioskowanie w przód na faktach i regułach o magazynie.

## Dokąd to prowadzi

- **[Moduł 6](../06_uncertainty/README.pl.md), niepewność i prawdopodobieństwo.** Robot z lekcji 5.1 utyka, bo logika nie mówi, które pole jest „prawdopodobnie” suche, a system z lekcji 5.3 jest równie pewny diagnozy po błędnym odczycie czujnika. Prawdopodobieństwo odpowiada na oba problemy.
- **[Moduł 7](../07_machine_learning/README.pl.md), uczenie maszynowe.** Reguły diagnostyczne trzeba było wymyślić i zapisać ręcznie. Moduł 7 wraca do tych samych usterek robota i pokazuje model wyuczony z danych.
