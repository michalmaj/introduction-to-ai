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

Po lekcjach opcjonalnych dodatkowo pogrupujesz dane bez etykiet, zbudujesz drzewo decyzyjne, dopasujesz model regresji spadkiem gradientu i dobierzesz wagi sieci algorytmem genetycznym.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Lekcje core rób po kolei:

- **7.1** wymaga lekcji 5.3. Twój kNN podpowiada naprawę z czterech pomiarów i pokazuje, że jednostki potrafią zmienić odpowiedź;
- **7.2** pyta, jak uczciwie ocenić model: Twoja walidacja krzyżowa dobiera *k* bez zaglądania do zbioru testowego, a eksperymenty porównują kNN z regułami technika zapisanymi jak w lekcji 5.2;
- **7.3** buduje model z kilku wag: Twój perceptron uczy się bramek logicznych i rozpoznaje przeciążony silnik, a Twoje przejście w przód uruchamia sieć, która rozwiązuje XOR.

Lekcje opcjonalne, po lekcji 7.3, w dowolnej kolejności:

- **7.4** uczy się bez etykiet: Twój k-means grupuje 600 pobrań towaru z hali i wybiera miejsca stanowisk pakowania, a eksperymenty pokazują minima lokalne, łokieć i różnicę między linią prostą a drogą między regałami;
- **7.5** wraca do dziennika serwisu: Twoje drzewo decyzyjne uczy się reguł w rodzaju tych, które pisał technik, a eksperymenty zapisują je w jego formacie i porównują z kNN;
- **7.6** przewiduje liczbę zamiast etykiety: Twój model liniowy szacuje energię trasy dostawy ze wzoru i spadkiem gradientu, a eksperymenty pokazują krok uczenia, standaryzację i reszty, które wskazują brakującą cechę;
- **7.7** wymaga też lekcji 4.2: Twój algorytm genetyczny dobiera wagi sieci bez gradientu, najpierw dla XOR, a potem dla klasyfikatora napraw uczonego wprost na straconych minutach.

## Dziennik serwisu

Dane leżą w `data/robots/`: `measurements_train.csv` (2000 robotów do uczenia), `measurements_test.csv` (1000 innych do sprawdzenia) i `technician.txt` (reguły technika). Roboty wylosowano raz z sieci diagnostyki z lekcji 6.2, z tymi samymi usterkami i naprawami co w lekcji 6.6, a pomiary zależą od usterek z losowym szumem. Dzięki temu da się sprawdzać wyniki, ale prawdziwy dziennik byłby bardziej nieporządny: z błędami pomiaru, brakami i pomyłkami w etykietach. Lekcje modułu 7 same przedstawiają roboty i ich usterki, więc moduł 6 nie jest wymagany.

Lekcja 7.4 używa innego dziennika: `data/picks/picks.csv` to 600 pobrań towaru na mapie hali `picking` z modułu 4. Pobrania też wylosowano raz, z kilkoma miejscami, w których towar pobiera się częściej. Lekcja 7.6 używa tras dostaw: `data/routes/routes_train.csv` (300 tras do uczenia) i `routes_test.csv` (200 innych), z długością, ładunkiem i zużytą energią, losowanych ze wzoru z szumem pomiaru. Lekcja 7.7 wraca do dziennika serwisu.

## Czego ten moduł nie obejmuje

Uczenie maszynowe to obszerna dziedzina. Ten moduł pokazuje jego miejsce w AI: uczenie jako sposób na zdobycie wiedzy, której nie da się albo nie opłaca się wpisać ręcznie. Wszystkie metody piszemy od zera w czystym Pythonie, bez bibliotek uczenia maszynowego. Głębokie sieci, wyprowadzenie propagacji wstecznej, praca na dużych, prawdziwych danych i dobór metod do konkretnych zastosowań to tematy osobnych przedmiotów i podręczników, np. I. Goodfellow, Y. Bengio, A. Courville, *Deep Learning*, MIT Press, 2016, oraz T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009.

## Dokąd to prowadzi

- **[Moduł 8](../08_reinforcement_learning/README.pl.md), uczenie ze wzmocnieniem.** W tym module każdy przykład ma etykietę. Robot, który uczy się jeździć po magazynie, dostaje tylko nagrody i kary za swoje ruchy. Moduł 8 pokazuje, jak uczyć się z takich sygnałów, i porównuje to z planowaniem z modułu 2.
- **[Moduł 9](../09_modern_ai/README.pl.md), współczesna AI i odpowiedzialność.** Duże modele językowe to modele wyuczone z ogromnych danych. Pytania z lekcji 7.2 (co model widział przy uczeniu, jak go ocenić, kto odpowiada za jego błędy) wracają tam w pełnej wersji.
