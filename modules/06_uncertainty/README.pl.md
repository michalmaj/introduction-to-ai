[English](README.md) | **Polski**

# Moduł 6 — Niepewność i prawdopodobieństwo

Agent, który rozumuje tylko logicznie (moduł 5), wie coś na pewno albo nie wie wcale. Prawdziwe czujniki się jednak mylą, a usterki i kałuże są ukryte. Ten moduł daje agentowi miarę przekonania: prawdopodobieństwo. Czujnik usterki podnosi alarm, a agent liczy, jak bardzo zmieniło się jego przekonanie. Serwis diagnozuje robota z kilku objawów naraz, a sieć bayesowska zapisuje zależności między usterkami i objawami bez ogromnej tabeli. Na końcu agent łączy prawdopodobieństwa z kosztami i wybiera naprawę albo trasę, która średnio traci najmniej.

## Cele modułu

Po tym module:

- zastosujesz twierdzenie Bayesa do aktualizacji przekonania po kolejnych odczytach czujnika i wyjaśnisz, dlaczego przy rzadkiej usterce większość alarmów jest fałszywa;
- zapiszesz zależności między usterkami i objawami jako sieć bayesowską i odczytasz z niej niezależności;
- zaimplementujesz wnioskowanie przez wyliczanie i porównasz je z próbkowaniem;
- wybierzesz akcję zgodnie z zasadą maksymalnej oczekiwanej użyteczności i wyprowadzisz próg decyzyjny z kosztów;
- wskażesz ograniczenia modelu probabilistycznego: skąd liczby, założenia o niezależności, koszt wnioskowania i to, kto ponosi ryzyko decyzji.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Lekcje core rób po kolei:

- **6.1** wymaga tylko lekcji 0.1. Twoja aktualizacja Bayesa pokazuje, co znaczy alarm czujnika przy rzadkiej usterce;
- **6.2** buduje sieć diagnostyki robota z ośmioma zmiennymi. Twoje wyliczanie stawia diagnozy z objawów i liczy, gdzie w hali z kałużami prawdopodobnie stoi woda;
- **6.3** zamienia diagnozę w decyzję: Twoja oczekiwana użyteczność wybiera naprawę robota, a robot w hali ryzykuje tylko wtedy, gdy się to opłaca.

Lekcje opcjonalne, po lekcji 6.3, w dowolnej kolejności:

- **6.4** śledzi robota na pętli korytarza: Twój filtr Bayesa łączy zawodny ruch z zawodnym czujnikiem stacji i pokazuje, kiedy położenia nie da się ustalić;
- **6.5** pyta, czy przed naprawą opłaca się test: Twoja funkcja `best_test` wybiera test, którego wartość najbardziej przewyższa jego koszt;
- **6.6** przechodzi od gotowej sieci do danych: Twój naiwny klasyfikator Bayesa uczy się diagnozy z 2000 robotów i podpowiada naprawę, a eksperymenty porównują go z prawdziwą siecią.

Moduły 5 i 6 można przerabiać w dowolnej kolejności. Lekcje modułu 6 same przedstawiają świat zadań, a do modułu 5 odwołują się tylko w uwagach dla tych, którzy go już zrobili.

## Dokąd to prowadzi

- **[Moduł 7](../07_machine_learning/README.pl.md), uczenie maszynowe.** Tablice sieci diagnostyki trzeba było wymyślić. Moduł 7 uczy modele z danych i wraca do pytania z lekcji 6.1: co znaczy trafność, gdy usterka jest rzadka.
- **[Moduł 8](../08_reinforcement_learning/README.pl.md), uczenie ze wzmocnieniem.** Lekcja 6.3 wybiera jedną akcję. Robot w hali decyduje jednak ruch po ruchu, a wartość ruchu zależy od kolejnych. Moduł 8 zajmuje się takimi ciągami decyzji.
- **[Moduł 9](../09_modern_ai/README.pl.md), współczesna AI i odpowiedzialność.** Model językowy przewiduje następne słowo z prawdopodobieństw warunkowych. Pytanie, kto ustala użyteczności i kto ponosi ryzyko decyzji, wraca tam w pełnej wersji.
