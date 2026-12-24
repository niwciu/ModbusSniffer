# Współtworzenie projektu

Zgłaszaj problemy w [GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues)
z wersją programu, systemem, wersją Pythona, adapterem, ustawieniami portu
i opisem reprodukcji. Nie publikuj poufnych danych magistrali.

## Rozwój i testy

Sklonuj repozytorium i przełącz się na `develop`. Zalecany Python 3.12;
CI sprawdza również zgodność z Python 3.10.

```bash
git clone https://github.com/niwciu/ModbusSniffer.git
cd ModbusSniffer
git switch develop
python -m venv .venv
```

Aktywacja Linux: `source .venv/bin/activate`; Windows PowerShell:
`.\.venv\Scripts\Activate.ps1`.

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m flake8 src/modbus_sniffer
python -m pytest -q
```

W środowisku bez ekranu ustaw `QT_QPA_PLATFORM=offscreen` albo użyj
`xvfb-run -a python -m pytest`. Testy korzystają z symulowanych danych.
Dodawaj test regresji przy każdej naprawie. CI sprawdza ponadto start
zainstalowanego pakietu CLI i GUI w Python 3.10/3.12 oraz budowanie binariów.

## Gałęzie i zmiany

1. Utwórz gałąź feature/fix z aktualnego `develop`.
2. Dodaj implementację, testy, dokumentację PL/EN i wpis w **Unreleased**.
   Numer wersji zmieniamy podczas przygotowania wydania.
3. Otwórz PR do `develop` z odniesieniem do issue. Scal po zielonym CI.
4. Zgłoszenie użytkownika zamknij po opublikowaniu wydania.

## Dokumentacja

Źródła MkDocs są w `docs/`. Pliki `.md` i odpowiadające im `.pl.md`
zawierają wersje EN i PL. Nawigacja i motyw: `mkdocs.yaml`.

```bash
python -m pip install -r requirements-docs.txt
python scripts/build_docs.py
```

Skrypt kopiuje changelog, przewodnik współtwórców i licencję, buduje stronę
w trybie strict i sprawdza lokalne linki. Podgląd: zbuduj ponownie z `python scripts/build_docs.py --site-url http://localhost:8000/`, następnie uruchom
`python -m http.server 8000 --directory site`. Zmiana URL zachowuje działanie przełącznika języka w podglądzie, a domyślny build używa adresu GitHub Pages. Sprawdź `/` i `/pl/`,
różne szerokości ekranu i oba motywy. Używaj syntetycznych przykładów.
Nie publikuj dokumentacji rozwojowej.

## Wydanie

- Zakończ poprawki i dokumentację na develop.
- Utwórz gałąź release, uzgodnij changelog i wersję pakietu; uruchom testy
  i walidację dokumentacji.
- Scal release z main i develop, utwórz tag `vX.Y.Z` na wydanym commicie.
  Workflow tagu tworzy GitHub Release i publikuje dokumentację.
- Zbuduj i zweryfikuj paczkę Python. Opublikuj ją przez autoryzowany proces
  opiekuna projektu w [PyPI](https://pypi.org/project/modbus-sniffer/);
  repo nie ma automatycznego workflow PyPI.
- Sprawdź artefakty, instalację z PyPI oraz stronę PL/EN i zamknij powiązane issue.

Filtrowanie, sortowanie, wyszukiwanie, konfigurowalne ścieżki logów,
Modbus TCP i własne kody funkcji pozostają możliwymi kierunkami rozwoju.

[Licencja MIT](https://github.com/niwciu/ModbusSniffer/blob/main/LICENSE).
Podziękowania dla autora pierwowzoru [BADAndrea](https://github.com/BADAndrea)
i współtwórców.
