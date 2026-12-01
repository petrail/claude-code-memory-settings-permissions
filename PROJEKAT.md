# Zadaci: zajednički primer projekta grupe II

Mali REST servis za listu zadataka (to-do lista), napisan u Python-u (FastAPI). Ovo je **zajednički primer
projekta** za sve teme grupe II (Claude Code) na predmetu Napredno softversko inženjerstvo, da bi se tutorijali
nadovezivali i rezultati mogli porediti.

Aplikacija (`app/`, `tests/`, `requirements.txt`, `pytest.ini`) je preuzeta bez izmena iz zajedničkog
repozitorijuma grupe II, koji je napravljen u okviru teme II-1: https://github.com/Stosic7/NSI-LS

## Preduslovi

- Python 3.11 ili noviji (FastAPI 0.165 ne radi na starijim verzijama)
- Git

## Pokretanje

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                             # očekivano: 12 passed
uvicorn app.main:app --reload
```

Servis radi na http://127.0.0.1:8000, a automatska dokumentacija je na http://127.0.0.1:8000/docs.

`requirements-dev.txt` je dodatak ovog repozitorijuma: osim paketa iz `requirements.txt` instalira i linter
`ruff`, koji je potreban za demonstraciju teme II-2.

## API

| Metod | Putanja | Opis | Odgovor |
|---|---|---|---|
| GET | `/health` | provera da servis radi | 200 |
| POST | `/tasks` | pravi zadatak | 201; 422 za prazan naslov |
| GET | `/tasks` | vraća sve zadatke | 200 |
| GET | `/tasks/{id}` | vraća jedan zadatak | 200; 404 ako ne postoji |
| PATCH | `/tasks/{id}` | menja samo poslata polja zadatka | 200; 404 ako ne postoji |
| DELETE | `/tasks/{id}` | briše zadatak | 204; 404 ako ne postoji |

Zadatak izgleda ovako:

```json
{
  "id": 1,
  "title": "Nauči Scrum",
  "description": "Prezentacija 2",
  "done": false,
  "created_at": "2026-11-30T20:00:00Z"
}
```

## Struktura

```
app/
├── main.py       # API rute
├── models.py     # izgled podataka (TaskCreate, TaskUpdate, Task)
└── storage.py    # skladište zadataka u memoriji (TaskStorage)
tests/
└── test_tasks.py # 12 automatskih testova
```

Zadaci se čuvaju u memoriji, pa nestaju kad se servis ugasi. To je namerno, da primer bude jednostavan.
