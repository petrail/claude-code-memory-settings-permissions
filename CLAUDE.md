# Zadaci: REST servis za listu zadataka

Zajednički primer projekta grupe II (Python, FastAPI). Aplikacija je preuzeta iz repozitorijuma teme II-1.

## Okruženje
- Python 3.11+, paketi iz `requirements-dev.txt`, u virtuelnom okruženju `.venv`.
- Okruženje `.venv` je već uključeno pre pokretanja agenta: komande pokreći direktno (`pytest`, `ruff check .`), svaku posebno, bez `source` i bez spajanja sa `&&` ili `;`.

## Komande
- Testovi: `pytest`
- Provera koda: `ruff check .`
- Formatiranje: `ruff format .`
- Pokretanje servisa: `uvicorn app.main:app --reload`

## Pravila
- Komentari i poruke na srpskom, latinicom.
- Kod u app/ i tests/ je zajednički za celu grupu: ne menjati ga bez dogovora.
- Ako se zajednički kod menja po dogovoru, uz svaku novu funkciju dodaj test u tests/.
- Posle svake izmene koda pokreni `pytest` i `ruff check .`.
- Ne čitaj i ne menjaj fajl .env.

Detalji o projektu: @PROJEKAT.md
