[English](README.md) | **Polski**

# Moduł 4 — Algorytmy inspirowane naturą

W module 2 robot zbierał paczki, a A\* znajdował najkrótszą trasę dokładnie. Z każdą kolejną paczką potrzebował jednak mniej więcej dwa razy więcej pracy, a prawdziwe zamówienie w magazynie ma kilkadziesiąt pozycji. Ten moduł zmienia podejście: zamiast szukać trasy krok po kroku, bierzemy od razu całe trasy i je poprawiamy, krzyżujemy albo budujemy wiele naraz. Tracimy gwarancję, że wynik jest najlepszy, ale dostajemy dobre trasy w ułamku sekundy. Część metod podpatrzono w przyrodzie: wyżarzanie metalu, ewolucję i kolonie mrówek. Moduł pokazuje też, jak takie metody uczciwie porównywać, bo „inspirowany naturą” nie znaczy „lepszy”.

## Cele modułu

Po tym module:

- opiszesz problem przez pełny stan, funkcję celu i sąsiedztwo, a nie przez ciąg akcji;
- zaimplementujesz wspinaczkę i symulowane wyżarzanie i wyjaśnisz, czym są optima lokalne;
- zaimplementujesz algorytm genetyczny z krzyżowaniem, które zachowuje trasy, i wyjaśnisz rolę różnorodności populacji;
- zaimplementujesz optymalizację mrowiskową i wyjaśnisz rolę feromonu i jego parowania;
- porównasz metody losowe na tym samym problemie, przy tym samym budżecie i na wielu ziarnach, i wyjaśnisz, dlaczego wynik zależy od sposobu liczenia budżetu.

Po lekcjach opcjonalnych dodatkowo rozwiążesz problem ciągły rojem cząstek i zamienisz ograniczenia twarde na karę w funkcji kosztu.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Wszystkie trzy lekcje core rozwiązują ten sam problem: kolejność odwiedzania pól zamówienia na mapie magazynu z alejkami. Rób je po kolei:

- **4.1** wymaga tylko lekcji 2.5. Twoja wspinaczka i Twoje wyżarzanie poprawiają trasę ruchami 2-opt;
- **4.2** hoduje populację tras algorytmem genetycznym;
- **4.3** buduje trasy koloniami mrówek i kończy się porównaniem wszystkich czterech metod.

Lekcje opcjonalne, po lekcji 4.3:

- **4.4** przenosi poszukiwania do przestrzeni ciągłej: Twój rój cząstek rozstawia stacje ładowania na otwartej hali;
- **4.5** wraca do harmonogramu dostaw z lekcji 3.4–3.5 (wymaga też lekcji 3.5): gotowy algorytm genetyczny z Twoimi funkcjami i karą za złamane reguły układa dzień, w którym ciężarówki przyjeżdżają o różnych porach, tak żeby jak najmniej czekały.

Pozostałe lekcje opcjonalne są w przygotowaniu.

## Dokąd to prowadzi

- **Lekcja opcjonalna 4.7, krytycznie o „zoo metafor”** (w przygotowaniu). Wraca do uczciwego porównywania metod: twierdzenie no free lunch mówi, że uśredniona po wszystkich problemach żadna metoda nie jest lepsza od innej.
- **Moduł 7, uczenie maszynowe.** Lekcja opcjonalna 7.7 dobiera wagi perceptronu algorytmem genetycznym zamiast reguły uczenia.
- **Moduł 8, uczenie ze wzmocnieniem.** Kompromis między eksploracją a eksploatacją, który w tym module regulują temperatura, mutacja i parowanie feromonu, wraca tam jako główny problem uczącego się agenta.
