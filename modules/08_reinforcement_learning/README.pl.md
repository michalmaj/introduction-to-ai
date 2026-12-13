[English](README.md) | **Polski**

# Moduł 8 — Uczenie ze wzmocnieniem

W module 2 robot planował trasę, bo znał mapę i wiedział, dokąd prowadzi każdy ruch. W module 7 uczył się z przykładów, przy których ktoś zapisał właściwą odpowiedź. Ten moduł pyta, co zrobić, gdy nie ma ani modelu świata, ani etykiet, a robot może tylko działać i patrzeć, jak to wychodzi. Robot wybiera stację ładowania i dowiaduje się, czy była wolna. Jedzie przez śliską halę i dowiaduje się, ile kosztował przejazd. Z takich nagród uczy się, co robić. Moduł pokazuje, ile kosztuje sprawdzanie nowych możliwości, jak nagrody całych przejazdów zamienić w politykę dla każdego pola i kiedy uczenie z doświadczenia wygrywa z planowaniem. Na końcu pyta, co się dzieje, gdy nagroda nie wyraża tego, czego naprawdę chcemy.

## Cele modułu

Po tym module:

- opiszesz uczenie ze wzmocnieniem: agenta, środowisko, stan, akcję, nagrodę i politykę;
- zaimplementujesz ε-zachłanny wybór i UCB1, zmierzysz żal strategii i wyjaśnisz dylemat eksploracji i eksploatacji;
- opiszesz problem decyzyjny Markowa i równanie Bellmana oraz wyjaśnisz własność Markowa;
- zaimplementujesz Q-learning i porównasz go z A*: kiedy wiedza o modelu wygrywa, a kiedy założenia modelu zawodzą;
- ocenisz koszt eksploracji w prawdziwym magazynie i wyjaśnisz, kto powinien o nim decydować.

Po lekcjach opcjonalnych dodatkowo policzysz najlepszą politykę iteracją wartości, gdy model jest znany, zaprojektujesz nagrodę dla celu opisanego własnościami i zastosujesz kształtowanie nagrody przez potencjał.

## Lekcje

Listę lekcji modułu, ich zależności i stan przygotowania znajdziesz w [mapie kursu](../../COURSE_MAP.pl.md).

Lekcje core rób po kolei:

- **8.1** wymaga lekcji 2.5 i 6.3. Twój robot uczy się, która z pięciu stacji ładowania jest najczęściej wolna, a eksperymenty pokazują, dlaczego strategia zachłanna utyka i ile kosztuje eksploracja;
- **8.2** przechodzi od jednej decyzji do ciągu decyzji: Twój Q-learning uczy robota dojeżdżać do doku w śliskiej hali z kałużami, a eksperymenty porównują go z A* i pokazują, co się dzieje, gdy stan nie ma własności Markowa.

Lekcje opcjonalne, po lekcji 8.2, w dowolnej kolejności:

- **8.3** planuje zamiast się uczyć: Twoja iteracja wartości liczy najlepszą politykę śliskiej hali, gdy model poślizgu jest znany, i odtwarza wartości świata 4 × 3 z podręcznika Russella i Norviga, a eksperymenty porównują ją z Q-learningiem i z planem opartym na błędnym modelu;
- **8.4** pyta, czy nagroda wyraża to, czego chcemy: Twoja nagroda ma prowadzić robota najszybciej do doku i omijać kałuże na każdej hali, także na takich, których nie widzisz, a Twoje kształtowanie przez potencjał przyspiesza naukę, nie zmieniając najlepszej polityki.

## Świat modułu

- **Stacje ładowania** (lekcja 8.1): pięć stacji, każda wolna z innym, nieznanym robotowi prawdopodobieństwem. Stacje i ich szanse są w pakiecie kursu (`introai.reinforcement.bandits`), a lekcja zdradza je dopiero w eksperymencie.
- **Śliska hala** (lekcja 8.2): mapa `data/puddles/strip.txt`, w której znak `W` oznacza kałużę. Robot czasem zsuwa się w bok, a wjazd w kałużę kosztuje 50 i kończy przejazd. Pozostałe znaki są takie jak w module 2.
- **Mapy z modułu 2 i świat paczek z lekcji 1.2** (eksperymenty lekcji 8.2): te same mapy z `data/maps/`, na których A* planował trasy, oraz robot zbierający paczki.
- **Świat 4 × 3** (lekcja 8.3): mały świat z podręcznika Russella i Norviga, z dwoma wyjściami, +1 i −1, w pakiecie kursu jako `introai.reinforcement.gridworld`.
- **Hala z kałużami przy ścianie** (lekcja 8.4): mapa `data/puddles/depot_puddles.txt`, czyli mapa `depot` z modułu 2 z dwiema kałużami przy lewej ścianie.

Lekcje modułu 8 same przedstawiają swój świat, a do wcześniejszych modułów odwołują się tylko w porównaniach.

## Czego ten moduł nie obejmuje

Uczenie ze wzmocnieniem to obszerna dziedzina. Ten moduł pokazuje jego podstawy na małych, w pełni sprawdzalnych przykładach: tabele wartości, a nie sieci neuronowe, i symulatory, a nie prawdziwe roboty. Głębokie uczenie ze wzmocnieniem (DQN, AlphaGo), metody gradientu polityki, uczenie z wieloma agentami i zastosowania w robotyce omawiamy tylko słownie. Więcej znajdziesz np. w R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, oraz w S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 17 i 22.

## Dokąd to prowadzi

- **[Moduł 9](../09_modern_ai/README.pl.md), współczesna AI i odpowiedzialność.** Robot optymalizuje dokładnie tę nagrodę, którą mu policzono. Pytanie, kto ustala nagrodę, kto ponosi koszt eksploracji i kto odpowiada za skutki zachowań, których nikt nie chciał, wraca tam w pełnej wersji. Współczesne modele językowe też są dostrajane nagrodami.
