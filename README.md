# The Floor

Quizowy turniej w sieci lokalnej. Host prowadzi grę na dużym ekranie, gracze (od 2 do 24) używają telefonów.

## Uruchomienie

```
pip install -r requirements.txt
python main.py
```

1. Otwórz `http://127.0.0.1:8000/host`. Inny port ustawisz przez `--port 8080`.
2. Kliknij **Wi-Fi i adres**, wpisz nazwę i hasło sieci. Kody QR odświeżą się od razu.
3. Gracze skanują kod Wi-Fi, potem kod gry i wpisują nick.
4. Kliknij **Zacznij turniej**. Kolejność graczy jest losowa.

### Telefon prowadzącego

W panelu kliknij **Dla prowadzącego** i zeskanuj kod swoim telefonem, zanim przyjdą gracze. Telefon pokazuje:

- przed startem: listę rzeczy do sprawdzenia i najważniejsze zasady,
- w pojedynku: odpowiedź do bieżącego slajdu oraz przyciski **Dobrze** i **Źle**.

Odpowiedzi nie ma na dużym ekranie. Kod daje uprawnienia hosta, więc nie pokazuj go graczom. Działa też po restarcie serwera.

Panel hosta działa bez logowania tylko na komputerze z serwerem. Na innym urządzeniu użyj linku z kluczem, który serwer wypisuje w konsoli.

Jeśli telefony nie mogą się połączyć, sprawdź, czy zapora Windows przepuszcza Pythona w sieci prywatnej.

## Zasady

- Podłoga składa się z pól, a każde pole to kategoria.
- Przed każdym pojedynkiem gra losuje 4 wolne kategorie, a gracz wybiera jedną z nich.
- W pojedynku każdy ma 60 s, a czas płynie tylko w jego turze. Zaczyna rywal osoby, która wybrała kategorię.
- Dobra odpowiedź przekazuje turę. Po złej gracz próbuje dalej na tym samym slajdzie. Pas zmienia slajd i kosztuje 5 s.
- Przegrywa ten, komu skończy się czas. Jeśli skończą się slajdy, wygrywa ten, komu zostało go więcej.
- **Zwycięzca zajmuje pole, gra dalej i wybiera następną kategorię.** Przegrany wraca na koniec kolejki.
- Turniej kończy się po zajęciu wszystkich pól albo gdy host kliknie **Zakończ**.

| Za co | Punkty |
|---|---|
| Dobra odpowiedź | 10 |
| Błyskawica: odpowiedź w 3 s | +5 |
| Trzecia i kolejna dobra odpowiedź z rzędu | +5 |
| Wygrany pojedynek | 50 + pozostałe sekundy |
| Każda kolejna wygrana z rzędu | +25, +50, +75… |
| Detronizacja: pokonanie gracza z serią co najmniej 2 wygranych | +50 |

**Dogrywka** dodaje 5 s w swojej turze. Każdy zaczyna z jedną, a kolejną dostaje za 5 dobrych odpowiedzi z rzędu w pojedynku.

Kto wyszedł z gry, skanuje kod widoczny przy wyborze kategorii (albo pod **Dołącz do gry**) i wybiera swój nick z listy. Punkty zostają.

Host ocenia odpowiedzi przyciskami albo klawiszami `D` (dobrze) i `Z` (źle). Gdy gracz, który ma ruch, straci połączenie, czas staje. Można poczekać albo zakończyć walkowerem.

Czasy i punkty zmienisz w klasie `Rules` w `game.py`.

## Slajdy

Każdy folder w `static/slides/` to kategoria. Obsługiwane formaty: png, jpg, jpeg, webp, gif.

Nowe kategorie (zdjęcia z Wikimedia Commons i emoji) tworzy skrypt `fetch_slides.py` na podstawie list w `new_categories.py`. Dopisz hasło i uruchom go ponownie, a pobierze tylko brakujące zdjęcia:

```
python fetch_slides.py
python fetch_slides.py --only "Rasy psów"
```

Kategoria „Narządy (kształty)” to sylwetki robione z przezroczystych ilustracji (`SILHOUETTES`). „Seriale” to kadry ze zwiastunów z YouTube wybrane ręcznie, więc skrypt ich nie odtworzy, a prawa do nich mają producenci. Dlatego nie ma ich w repozytorium.

W tych kategoriach nazwa pliku jest odpowiedzią. Autorzy i licencje zdjęć są w `ZRODLA_ZDJEC.csv`. Zachowaj ten plik, jeśli będziesz udostępniać grę dalej.

Małe obrazki powiększysz modelem Real-ESRGAN (wymaga `pip install torch numpy`). Skrypt zamienia też `.jfif` na `.jpg` i pomija slajdy już zrobione:

```
python upscale_slides.py
python upscale_slides.py --only Sery KOTY
```

Oryginały nadpisanych plików trafiają do `slides_original/`.

Nie uruchamiaj potem `convert_slides.py` bez `--skip-existing`, bo zastąpi powiększone slajdy starą wersją.

### Podpisywanie slajdów

Nazwa pliku slajdu to odpowiedź, którą prowadzący widzi na telefonie. Podpisy dodasz i poprawisz w aplikacji: **Dla prowadzącego**, potem **Podpisz slajdy** (`/host/sign`). Rób to przed grą albo na telefonie, bo strona pokazuje odpowiedzi.

Stare i nowe nazwy są w `podpisy.csv`. Przy wyłączonej grze `python signing.py --undo` przywraca stare nazwy.

## Testy

```
pip install -r requirements-dev.txt
python -m pytest
```

## Pliki z danymi

Te pliki tworzy gra. Są w `.gitignore`, więc nie trafiają do repozytorium.

- `settings.json`: ustawienia sieci. Hasło Wi-Fi jest zapisane jawnym tekstem, więc nie udostępniaj tego pliku.
- `session.json`: pełny stan gry, zapisywany po każdym ruchu i co sekundę w trakcie pojedynku.
- `host_key.txt`: klucz prowadzącego. Usuń go i uruchom serwer ponownie, żeby odebrać dostęp starym telefonom.

### Restart w trakcie gry

Zamknij serwer (`Ctrl+C` albo okno konsoli) i uruchom go ponownie. Telefony i duży ekran połączą się same, a gra wróci do tego samego slajdu, z tym samym czasem i punktami. Czas stoi, dopóki nie połączy się gracz, który ma ruch.

Nowa rozgrywka z tymi samymi graczami: przycisk **Nowy turniej**.
