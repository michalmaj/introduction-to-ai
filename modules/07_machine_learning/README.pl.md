[English](README.md) | **Polski**

# Moduł 7 — Podstawy uczenia maszynowego i sieci neuronowych

W modułach 5 i 6 wiedzę o robotach ktoś zapisał ręcznie: reguły diagnostyki i tablice sieci bayesowskiej. Ten moduł pyta, co zrobić, gdy takiej wiedzy nikt nie potrafi spisać, ale są dane. Serwis magazynu ma dziennik: przy każdym robocie zmierzono napięcie baterii, czas ładowania, prędkość i temperaturę silnika, a potem zapisano, jaka naprawa okazała się właściwa. Z takiego dziennika uczy się klasyfikator, który podpowiada naprawę nowym robotom. Moduł pokazuje też, jak sprawdzić, czy model naprawdę się nauczył, czy tylko zapamiętał, i porównuje model wyuczony z regułami technika.

## Cele modułu

Po tym module:

- opiszesz uczenie nadzorowane, nienadzorowane i ze wzmocnieniem oraz nazwiesz przykłady, cechy i etykiety;
- zaimplementujesz klasyfikator *k* najbliższych sąsiadów i wyjaśnisz, dlaczego cechy trzeba standaryzować;
- ocenisz model na danych, których nie widział, rozpoznasz przeuczenie i dobierzesz parametr walidacją krzyżową;
- zaimplementujesz perceptron i przejście sieci w przód oraz wyjaśnisz, dlaczego do XOR potrzebna jest warstwa ukryta;
- porównasz model wyuczony z danych z regułami pisanymi ręcznie: trafność, rzadkie przypadki, wyjaśnienie, utrzymanie i odpowiedzialność.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Lekcje core rób po kolei:

- **7.1** wymaga lekcji 5.3. Twój kNN podpowiada naprawę z czterech pomiarów i pokazuje, że jednostki potrafią zmienić odpowiedź;
- **7.2** pyta, jak uczciwie ocenić model: Twoja walidacja krzyżowa dobiera *k* bez zaglądania do zbioru testowego, a eksperymenty porównują kNN z regułami technika zapisanymi jak w lekcji 5.2;
- **7.3** buduje model z kilku wag: Twój perceptron uczy się bramek logicznych i rozpoznaje przeciążony silnik, a Twoje przejście w przód uruchamia sieć, która rozwiązuje XOR.

Lekcje opcjonalne są w przygotowaniu: grupowanie k-means (7.4), drzewa decyzyjne (7.5), regresja liniowa (7.6) i neuroewolucja (7.7), która wymaga też lekcji 4.2.

## Dziennik serwisu

Dane leżą w `data/robots/`: `measurements_train.csv` (2000 robotów do uczenia), `measurements_test.csv` (1000 innych do sprawdzenia) i `technician.txt` (reguły technika). Roboty wylosowano raz z sieci diagnostyki z lekcji 6.2, z tymi samymi usterkami i naprawami co w lekcji 6.6, a pomiary zależą od usterek z losowym szumem. Dzięki temu da się sprawdzać wyniki, ale prawdziwy dziennik byłby bardziej nieporządny: z błędami pomiaru, brakami i pomyłkami w etykietach. Lekcje modułu 7 same przedstawiają roboty i ich usterki, więc moduł 6 nie jest wymagany.

## Czego ten moduł nie obejmuje

Uczenie maszynowe to obszerna dziedzina. Ten moduł pokazuje jego miejsce w AI: uczenie jako sposób na zdobycie wiedzy, której nie da się albo nie opłaca się wpisać ręcznie. Wszystkie metody piszemy od zera w czystym Pythonie, bez bibliotek uczenia maszynowego. Głębokie sieci, wyprowadzenie propagacji wstecznej, praca na dużych, prawdziwych danych i dobór metod do konkretnych zastosowań to tematy osobnych przedmiotów i podręczników, np. I. Goodfellow, Y. Bengio, A. Courville, *Deep Learning*, MIT Press, 2016, oraz T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009.

## Dokąd to prowadzi

- **Moduł 8, uczenie ze wzmocnieniem.** W tym module każdy przykład ma etykietę. Robot, który uczy się jeździć po magazynie, dostaje tylko nagrody i kary za swoje ruchy. Moduł 8 pokazuje, jak uczyć się z takich sygnałów, i porównuje to z planowaniem z modułu 2.
- **Moduł 9, współczesna AI i odpowiedzialność.** Duże modele językowe to modele wyuczone z ogromnych danych. Pytania z lekcji 7.2 (co model widział przy uczeniu, jak go ocenić, kto odpowiada za jego błędy) wracają tam w pełnej wersji.
