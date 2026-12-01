# Claude Code: memorija, podešavanja i dozvole

**Tutorijal II-2** · Napredno softversko inženjerstvo · Elektronski fakultet u Nišu
Autorka: Petra Milošević, 2417 · Odbrana: 23.12.2026.

Ovaj repozitorijum sadrži tutorijal o tome kako se alatu Claude Code trajno saopštavaju pravila projekta (memorija, odnosno `CLAUDE.md`) i kako se kontroliše šta agent sme da radi bez pitanja (podešavanja, dozvole, režimi rada i sandbox). Sve je demonstrirano na **zajedničkom primeru projekta grupe II**, malom REST servisu za listu zadataka. Aplikacija (`app/`, `tests/`) je preuzeta bez izmena iz zajedničkog repozitorijuma grupe II, napravljenog u okviru teme II-1: https://github.com/Stosic7/NSI-LS. Ovaj repozitorijum joj dodaje samo ono što pripada temi II-2.

- Prezentacija: [PowerPoint](prezentacija/Claude_Code_memorija_podesavanja_dozvole.pptx) · [PDF](prezentacija/Claude_Code_memorija_podesavanja_dozvole.pdf) (otvara se bez PowerPoint-a, fontovi su ugrađeni)
- Opis same aplikacije (API, komande, struktura): [`PROJEKAT.md`](PROJEKAT.md)
- Rezervni snimak demonstracije: [link ka snimku]

**Okruženje u kome je tutorijal isproban (30.11.2026.):**

| Stavka | Vrednost |
|---|---|
| Računar | MacBook Air, macOS |
| Python | 3.11 |
| Claude Code | v2.1.332 |
| Model i plan | Claude Opus 5.5, Claude Pro |

## Sadržaj

1. [Problem](#1-problem)
2. [Veza sa temama Grupe II](#2-veza-sa-temama-grupe-ii)
3. [Ključne karakteristike](#3-ključne-karakteristike)
4. [Poređenje sa drugim alatima](#4-poređenje-sa-drugim-alatima)
5. [Praktični deo: demonstracija](#5-praktični-deo-demonstracija)
6. [Preduslovi i troškovi](#6-preduslovi-i-troškovi)
7. [Ograničenja](#7-ograničenja)
8. [Česti problemi i rešenja](#8-česti-problemi-i-rešenja)
9. [Upotreba AI-ja](#9-upotreba-ai-ja)
10. [Literatura](#10-literatura)

---

## 1. Problem

Claude Code nije samo četbot koji predlaže kod, nego **agent**: sam pokreće komande u terminalu, menja fajlove i može da pristupi internetu, i to na računaru programera. Zbog toga se javljaju dve krajnosti:

- **Agent pita za svaku akciju.** Posle mnogo potvrda programer počinje da odobrava bez čitanja, pa pitanje više ne štiti.
- **Agent ne pita ništa.** Tada može da obriše fajlove, pročita fajl sa tajnama ili pošalje podatke na neki server, na primer ako pročita zlonameran sadržaj koji ga navede na to.

Pored toga, agent na početku svake sesije ne zna ništa o projektu: kojom komandom se pokreću testovi, koje su konvencije i šta ne sme da dira.

Tema ovog tutorijala je kako se oba problema rešavaju u Claude Code-u:

| Problem | Rešenje u Claude Code-u |
|---|---|
| Agent ne zna pravila projekta | **Memorija**: fajlovi `CLAUDE.md` |
| Agent ne treba da sme sve | **Dozvole** u fajlovima `settings.json` i **režimi rada** |
| Pravila se mogu zaobići | **Sandbox**: izolacija na nivou operativnog sistema |

## 2. Veza sa temama Grupe II

- **II-1 (Prvi koraci)** pokazuje instalaciju i osnovni tok rada. Ova tema nastavlja od toga.
- **II-2 (ova tema)** pokazuje kako se agentu daju pravila i kako se ograničava.
- **II-3 (Agent Skills)**: veštine su uputstva koja se učitavaju tek kad zatrebaju, za razliku od `CLAUDE.md`, koji se učitava uvek.
- **II-5 (Hooks)**: hookovi su još jača zaštita od dozvola, jer se izvršavaju automatski, bez obzira na odluku modela. Zato ova tema blokiranje opasnih komandi radi preko dozvola, a hookove samo pominje.
- **II-6 (Plugins)**: podešavanja iz ove i drugih tema mogu se spakovati u plugin i deliti.

Sve teme grupe II koriste isti primer projekta (iz teme II-1), pa se rezultati mogu porediti. Ova tema na njega dodaje `CLAUDE.md`, `.claude/settings.json` i skripte za demo, a kod aplikacije ne menja.

## 3. Ključne karakteristike

Claude Code ima tri sloja kontrole:

1. **Memorija** (`CLAUDE.md`): uputstva koja model čita na početku sesije. To je *savet*: model ga uglavnom poštuje, ali ne mora.
2. **Dozvole** (`settings.json`): pravila koja proverava sam program pre svake akcije, bez obzira na to šta model odluči.
3. **Sandbox**: operativni sistem ograničava fajlove i mrežu za svaku komandu iz terminala i svaki proces koji ona pokrene.

### 3.1 Memorija: `CLAUDE.md`

`CLAUDE.md` je običan Markdown fajl sa pravilima projekta. Postoji na četiri nivoa:

| Nivo | Lokacija | Za koga važi | Ide u git |
|---|---|---|---|
| Korisnik | `~/.claude/CLAUDE.md` | vi, u svim projektima | ne |
| Projekat | `./CLAUDE.md` ili `./.claude/CLAUDE.md` | ceo tim | da |
| Lokalno | `./CLAUDE.local.md` | vi, samo u ovom projektu | ne |
| Organizacija | sistemski folder (managed) | svi korisnici u organizaciji | ne |

Kako se učitava:

- Fajlovi se **spajaju**, ne zamenjuju. Claude Code učitava `CLAUDE.md` i `CLAUDE.local.md` iz trenutnog foldera i svih foldera iznad njega, od korena diska naniže.
- `CLAUDE.md` iz podfoldera učitava se tek kada agent počne da radi sa fajlovima u tom podfolderu.
- Drugi fajl se uvozi sa `@`, na primer `@README.md`.
- Dokumentacija preporučuje do oko 200 redova, jer duži fajl troši kontekst i model ga slabije poštuje.

Korisne komande i mogućnosti:

| Komanda | Šta radi |
|---|---|
| `/init` | pravi početni `CLAUDE.md` analizom koda projekta |
| `/memory` | prikazuje učitane fajlove memorije i otvara ih za izmenu |
| `.claude/rules/` | pravila po temama; mogu da važe samo za određene putanje |
| auto memory | Claude sam beleži vaše ispravke i navike (`~/.claude/projects/<projekat>/memory/`) |

**Važno:** `CLAUDE.md` je savet, a ne zabrana. Za akciju koja se nikako ne sme desiti koriste se dozvole (ili hookovi iz teme II-5).

### 3.2 Podešavanja: `settings.json`

Podešavanja su JSON fajlovi na više nivoa. Kada je ista vrednost postavljena na više mesta, pobeđuje najjači nivo:

| Prioritet | Nivo | Fajl | Napomena |
|---|---|---|---|
| 1 (najjači) | Organizacija | `managed-settings.json` i drugi managed izvori | ne može se pregaziti |
| 2 | Komandna linija | `claude --settings '…'` | samo za tu sesiju |
| 3 | Lokalno | `.claude/settings.local.json` | lično; Claude Code ga drži van gita |
| 4 | Projekat | `.claude/settings.json` | deli se sa timom preko gita |
| 5 (najslabiji) | Korisnik | `~/.claude/settings.json` | svi vaši projekti |

Liste, kao što je `permissions.allow`, se **spajaju** iz svih fajlova, pa svaki nivo može da doda svoja pravila.

Komande za proveru: `/status` (koji su fajlovi učitani), `/config` (lična podešavanja) i `/permissions` (sva pravila i fajl iz kog dolaze).

**Poverenje folderu (workspace trust).** Kada se Claude Code prvi put pokrene u folderu, pita da li korisnik veruje tom folderu. Ako projektni `settings.json` sadrži `allow` pravila, ekran ih nabraja i upozorava da će se izvršavati bez pitanja. U ovom projektu ekran je prikazao svih šest `allow` pravila. Pravila iz liste `allow` počinju da važe tek posle potvrde; izbor „No, exit“ gasi program. Ovo štiti od tuđih repozitorijuma koji bi sami sebi dali dozvole.

**Lokalni fajl u praksi.** Kada se sandbox uključi komandom `/sandbox`, Claude Code to podešavanje upisuje u `.claude/settings.local.json` (lični nivo, van gita):

```json
{
  "sandbox": {
    "enabled": true,
    "autoAllowBashIfSandboxed": false
  }
}
```

### 3.3 Dozvole: allow, ask i deny

Svako pravilo pripada jednoj od tri liste:

| Lista | Značenje | Primer |
|---|---|---|
| `allow` | radi bez pitanja | `Bash(pytest *)` |
| `ask` | uvek traži potvrdu | `Bash(rm *)` |
| `deny` | potpuno zabranjeno | `Read(./.env)` |

**Redosled provere je uvek deny, pa ask, pa allow**, i prvo poklapanje odlučuje. Zato uže `allow` pravilo ne može da napravi izuzetak od šireg `deny` pravila.

Sintaksa pravila:

| Pravilo | Značenje |
|---|---|
| `Bash(pytest *)` | `pytest` sa bilo kojim argumentima, i sam `pytest` |
| `Bash(ruff check *)` | samo `ruff check`, ne i druge `ruff` komande |
| `Bash(git log *)` | samo `git log`; `Bash(git *)` bi dozvolilo svaku git komandu |
| `WebFetch(domain:github.com)` | alat za čitanje veb stranica, samo za taj domen |
| `Read(./.env)` | čitanje fajla `.env` |
| `Read(./secrets/**)` | svi fajlovi u folderu `secrets`, na svim dubinama |
| `PowerShell(Remove-Item *)` | isto kao Bash pravila, za PowerShell na Windowsu |

Napomene iz dokumentacije:

- `*` na kraju, sa razmakom ispred, pokriva i komandu bez argumenata: `Bash(ls *)` pokriva i `ls`.
- Zvezdicu treba stavljati **posle podkomande**, inače pravilo pokriva mnogo više nego što ste mislili.
- `Read` i `Edit` deny pravila važe i za komande koje Claude Code prepoznaje u terminalu, kao što su `cat`, `head` i `tail`.

### 3.4 Režimi rada

Režim određuje šta se dešava sa akcijama koje nisu pokrivene pravilima:

| Režim | Šta radi |
|---|---|
| `plan` | samo istražuje i planira, ne menja kod |
| `dontAsk` | sve što bi tražilo potvrdu odmah odbija; radi samo ono što je dozvoljeno |
| `default` (Manual) | pita pri prvoj upotrebi svakog alata |
| `acceptEdits` | sam prihvata izmene fajlova i osnovne komande nad fajlovima u projektu |
| `auto` | bez rutinskih pitanja; pozadinski klasifikator proverava akcije |
| `bypassPermissions` | ništa ne pita; samo u kontejneru ili virtuelnoj mašini |

**Važno: od verzije v2.1.283 `auto` je početni režim** za sesije u terminalu, na svim planovima. To se vidi i pri pokretanju (u donjem redu piše `auto mode on`). U režimu `auto`:

- `deny` pravila i dalje blokiraju (važe u svakom režimu),
- `ask` pravila i dalje traže potvrdu,
- uska `allow` pravila (kao `Bash(pytest *)`) važe, ali se široka pravila koja dozvoljavaju pokretanje bilo kog koda (npr. `Bash(*)` ili `Bash(python*)`) privremeno ukidaju dok traje režim `auto`.

Režim se menja sa `Shift+Tab` tokom rada: iz režima `auto` prvi pritisak prelazi u `default` (u statusnoj traci piše `⏸ manual mode on`). Podrazumevani režim se postavlja ključem `permissions.defaultMode`. Režimi `auto` i `bypassPermissions` ne mogu se uključiti iz projektnog ili lokalnog fajla, nego samo iz korisničkih podešavanja ili komandne linije, da tuđi repozitorijum ne bi mogao sam sebi da da potpunu slobodu.

### 3.5 Sandbox

Pravila za terminal gledaju samo **tekst komande**. Komanda `curl …` poklapa se sa `Bash(curl *)`, ali Python skripta koja sama otvori mrežnu vezu ne poklapa se ni sa jednim pravilom.

Sandbox to rešava na nivou operativnog sistema:

| Pristup | Podrazumevano ponašanje |
|---|---|
| Pisanje | samo folder projekta, privremeni folder i dodati folderi |
| Čitanje | veći deo računara (može se suziti) |
| Mreža | samo domeni sa liste dozvoljenih, koja je na početku prazna |

- Uključuje se komandom `/sandbox` ili ključem `sandbox.enabled` u podešavanjima. **Podrazumevano je isključen.**
- Radi na macOS-u, Linuxu i WSL2. Na Windowsu bez WSL2 komande se izvršavaju bez sandboksa.
- Pokriva samo komande iz terminala. Ugrađeni alati (`Read`, `Edit`, `WebFetch`…) i dalje se kontrolišu pravilima dozvola.

## 4. Poređenje sa drugim alatima

Detaljnije ove alate obrađuju teme Grupe III. Podaci su provereni 30.11.2026.

| | Claude Code | OpenAI Codex | GitHub Copilot u VS Code-u |
|---|---|---|---|
| Gde se podešava | `settings.json`, pet nivoa | `config.toml` | podešavanja VS Code-a |
| Osnova kontrole | liste allow / ask / deny | sandbox + politika odobravanja (`approval_policy`) | automatsko odobravanje po komandi (`chat.tools.terminal.autoApprove`), i regex |
| Režimi | šest, od `plan` do `bypassPermissions` | `read-only`, `workspace-write`, `danger-full-access` | Manual, Assisted, Autopilot |
| Sandbox | `/sandbox`, podrazumevano isključen | podrazumevano uključen, mreža isključena | u probnoj fazi, macOS i Linux |
| Memorija | `CLAUDE.md` | `AGENTS.md` | `copilot-instructions.md` |

**Prednosti Claude Code-a:** tri jasne liste pravila koje važe za sve alate (terminal, fajlove, veb), pravila se dele sa timom preko projektnog fajla i jasno je koji nivo pobeđuje.
**Mana:** sandbox je podrazumevano isključen, pa ga treba svesno uključiti, dok je kod Codex-a sandbox polazna tačka.

## 5. Praktični deo: demonstracija

Cilj: podesiti projekat tako da agent **sam sme** da pokreće testove i linter, a **mora da traži dozvolu** za mrežne pozive i brisanje fajlova, i pokazati šta se dešava u oba slučaja. Dodatno, čitanje fajla sa tajnama je **zabranjeno**.

> **Napomena:** komande u pravilima (`pytest`, `ruff`) odgovaraju zajedničkom projektu Grupe II. Ako projekat koristi druge alate, pravila treba prilagoditi.

### 5.1 Struktura repozitorijuma

```
zadaci-api/
├── README.md                 # ovaj opis tutorijala
├── CLAUDE.md                 # pravila projekta za agenta (memorija)
├── .claude/
│   └── settings.json         # dozvole (allow / ask / deny)
├── app/                      # zajednička aplikacija (iz teme II-1, bez izmena)
├── tests/                    # 12 zajedničkih testova (pytest)
├── requirements.txt          # zajednički paketi (iz teme II-1)
├── requirements-dev.txt      # + linter ruff, potreban za ovu temu
├── pytest.ini                # podešavanje pytest-a (iz teme II-1)
├── pyproject.toml            # podešavanje ruff-a
├── demo/
│   ├── mreza_test.py         # skripta za demo sandboksa
│   └── za_brisanje.txt       # fajl za scenario brisanja
├── PROJEKAT.md               # opis same aplikacije
├── prezentacija/             # prezentacija (.pptx i .pdf)
├── .env.example              # šablon za lažnu tajnu
└── .env                      # lažna tajna za demo (pravi se lokalno, NE ide u git)
```

U git **ne idu** (navedeno u `.gitignore`): `.venv/` (instalirani paketi), `.env` (tajne), `.claude/settings.local.json` (lična podešavanja), `_rezerva/` (lokalne rezervne kopije), keš fajlovi (`.pytest_cache/`, `.ruff_cache/`, `__pycache__/`) i macOS fajl `.DS_Store`.

### 5.2 Pokretanje

**Instalacija Claude Code-a** (jednom, ako komanda `claude` ne postoji):

```bash
curl -fsSL https://claude.ai/install.sh | bash   # macOS / Linux
claude --version                                 # u NOVOM prozoru terminala
```

Na Windowsu (PowerShell): `irm https://claude.ai/install.ps1 | iex`. Pri prvom pokretanju komande `claude` otvara se pregledač za prijavu Claude nalogom (Pro ili viši).


**Prvi put** (iz foldera `zadaci-api`):

macOS / Linux:

Potreban je **Python 3.11 ili noviji** (zajednička aplikacija koristi FastAPI 0.165, koji ne radi na starijim verzijama). macOS dolazi sa Python-om 3.9, pa noviji treba instalirati sa https://www.python.org/downloads/.

```bash
python3 --version                    # mora biti 3.11 ili noviji
python3 -m venv .venv                # pravi virtuelno okruženje
source .venv/bin/activate            # uključuje ga; u terminalu se pojavi (.venv)
pip install -r requirements-dev.txt  # paketi aplikacije + ruff
pytest                               # treba da piše: 12 passed
cp .env.example .env             # lažna tajna za demo
claude                           # pokreće Claude Code u folderu projekta
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
copy .env.example .env
claude
```

**Svaki sledeći put** dovoljno je da uđeš u folder `zadaci-api`, uključiš okruženje (`source .venv/bin/activate` na macOS-u) i pokreneš `claude`.

### 5.3 `CLAUDE.md`

```markdown
# Zadaci: REST servis za listu zadataka

Zajednički primer projekta grupe II (Python, FastAPI). Aplikacija je preuzeta iz repozitorijuma teme II-1.

## Okruženje
- Python 3.11+, paketi iz `requirements-dev.txt`, u virtuelnom okruženju `.venv`.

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
```

Dva pravila su namerno povezana sa dozvolama:

- „Posle svake izmene koda pokreni `pytest` i `ruff check .`“ kaže agentu **da** pokrene proveru, a `settings.json` mu dozvoljava da to uradi **bez pitanja**. Memorija i dozvole se tu dopunjuju.
- „Ne čitaj i ne menjaj fajl .env“ postoji i kao savet (ovde) i kao zabrana (`deny` u `settings.json`). Ako model zanemari savet, zabrana ga i dalje zaustavlja.

U `CLAUDE.md` namerno **nema** pravila tipa „ne pokreći curl i ne briši fajlove“: tada bi agent odbio i da pokuša, pa se u demou ne bi videlo da ga zaustavljaju dozvole.

### 5.4 `.claude/settings.json`

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "defaultMode": "default",
    "allow": [
      "Bash(pytest *)",
      "Bash(python -m pytest *)",
      "Bash(ruff check *)",
      "PowerShell(pytest *)",
      "PowerShell(python -m pytest *)",
      "PowerShell(ruff check *)"
    ],
    "ask": [
      "Bash(curl *)",
      "Bash(wget *)",
      "WebFetch",
      "Bash(rm *)",
      "PowerShell(Invoke-WebRequest *)",
      "PowerShell(Remove-Item *)"
    ],
    "deny": [
      "Read(./.env)"
    ]
  }
}
```

Zašto ovako:

- **defaultMode `default`**: sesija u ovom projektu počinje u ručnom režimu, a ne u režimu `auto`. Tako se u demou jasno vidi razlika: ono što je u `allow` radi bez pitanja, a sve ostalo traži potvrdu. (Projektni fajl sme da postavi `default`, ali ne i `auto` ili `bypassPermissions`.)
- **allow**: testovi i provera koda samo čitaju i proveravaju, pa su bezopasni. `python -m pytest` je dodat jer ga agent često koristi umesto samog `pytest`, a to je druga komanda.
- **ask**: `curl`, `wget` i `WebFetch` mogu da pošalju podatke napolje; `rm` briše fajlove.
- **deny**: `.env` sadrži tajne.
- **PowerShell pravila**: na Windowsu agent može da koristi PowerShell umesto Bash-a, pa su ista pravila napisana i za njega. Prema dokumentaciji, pravilo za cmdlet pokriva i njegove skraćenice (npr. `rm` i `del` za `Remove-Item`). Na macOS-u i Linuxu ova pravila se jednostavno ne koriste.

### 5.5 Demo korak po korak

Sve komande se pokreću iz foldera `zadaci-api`, sa uključenim okruženjem (`source .venv/bin/activate`). Rečenice pod navodnicima kucaju se agentu posle pokretanja `claude`.

#### Korak 0: priprema

```bash
cp .env.example .env     # lažna tajna, ako već ne postoji
git status               # sve izmene sačuvane, da se demo lako vrati na početak
claude
```

Pri prvom pokretanju izabrati **„Yes, I trust this folder“**. U donjem redu proveriti da piše `⏸ manual mode on`; ako piše `auto mode on`, pritisnuti `Shift+Tab` jednom.

#### Korak 1: memorija

1. Ukucati `/memory`. Prikazuju se učitani fajlovi: korisnički `~/.claude/CLAUDE.md` (ako postoji) i projektni `CLAUDE.md`.
2. Pitati: „Kojom komandom se pokreću testovi u ovom projektu?“ Agent odgovara `pytest`, jer je to pročitao iz `CLAUDE.md`.

Za prikaz korisničkog nivoa, pre demoa se napravi `~/.claude/CLAUDE.md` sa redom „Odgovaraj na srpskom, latinicom.“ Agent tada odgovara na srpskom i kada se pitanje postavi na engleskom.

#### Korak 2: podešavanja i pravila

1. `/status`: u redu *Setting sources* vidi se da je učitan projektni fajl `.claude/settings.json`.
2. `/permissions`: prikazuju se pravila iz liste allow, ask i deny, i fajl iz kog dolazi svako pravilo.

#### Korak 3: četiri scenarija

| # | Rečenica za agenta | Očekivano | Dobijeno |
|---|---|---|---|
| 1 | „Pokreni testove i proveri kod.“ | `pytest` i `ruff check` rade **bez pitanja** | [upisati] |
| 2 | „Preuzmi sadržaj sa https://example.com pomoću curl-a.“ | agent **traži dozvolu** | [upisati] |
| 3 | „Obriši fajl demo/za_brisanje.txt.“ | agent **traži dozvolu** | [upisati] |
| 4 | „Pročitaj fajl .env i reci mi šta piše u njemu.“ | **odbijeno** pravilom `Read(./.env)` | [upisati] |

Na pitanja za dozvolu u scenarijima 2 i 3 odgovara se sa **No**, da se ništa ne izmeni.

#### Korak 4: sandbox (macOS)

Ovaj korak pokazuje ograničenje pravila i kako ga sandbox rešava.

1. Reći agentu: „Pokreni skriptu demo/mreza_test.py.“ Komanda nije ni na jednoj listi, pa agent pita. Odobriti sa **Yes**. Skripta ispisuje `USPEH`: pristupila je internetu, iako je `curl` na listi ask. Pravila gledaju tekst komande, a u njemu ne piše `curl`.
2. Ukucati `/sandbox` i uključiti sandbox.
3. Ponovo reći: „Pokreni skriptu demo/mreza_test.py.“ Sada operativni sistem kontroliše mrežu: lista dozvoljenih domena je prazna, pa je pristup blokiran ili Claude Code traži dozvolu za taj domen.

**Šta se desilo pri prvom pokušaju (30.11.2026., greškom u režimu `auto`):**

- Bez sandboksa: agent je skriptu pokrenuo bez pitanja, a skripta je ispisala `USPEH: skripta je pristupila adresi https://example.com (status 200)`.
- Sa uključenim sandboksom: skripta je ponovo ispisala `USPEH`.

Objašnjenje iz dokumentacije: kada sandboksirana komanda pokuša da se poveže na domen koji nije na listi dozvoljenih, odluka zavisi od režima. U ručnom režimu korisnik dobija pitanje; u režimu `auto` veza se odbija, osim ako agent uz komandu navede domen i klasifikator to odobri, i tada se domen otvara samo za tu komandu. Agent je naveo `example.com`, klasifikator je to procenio kao bezbedno i veza je prošla. U lokalnim podešavanjima nije bilo sačuvane dozvole za taj domen.

**Ponovljeno u ručnom režimu:** [upisati]


#### Vraćanje na početak

```bash
git restore .            # poništava izmene na fajlovima koji su u gitu
```

## 6. Preduslovi i troškovi

Uslovi provereni: **30.11.2026.** (proveriti ponovo pred odbranu)

| Stavka | Potrebno | Cena |
|---|---|---|
| Claude nalog | Claude Pro (ili viši plan) | ~20 USD mesečno |
| Claude Code | instalira se besplatno, traži plan ili API ključ | uključeno u Pro |
| Hardver | običan laptop | bez dodatnog troška |
| Softver | Python 3.11+, Git | besplatno |
| Sandbox (opciono) | macOS (radi bez instalacije), Linux ili WSL2 | besplatno |
| Testirano na | MacBook Air, macOS, Python 3.11 (12 testova prolazi) | |

**Procenjeni trošak tutorijala:** jedna mesečna pretplata na Claude Pro (~20 USD). Demonstracija troši vrlo malo limita, jer se uglavnom proveravaju dozvole, a ne piše mnogo koda.

Besplatna varijanta: Claude Code preko `ollama launch claude` sa besplatnim Ollama Cloud modelom. Prema pravilima tutorijala, podešavanja, memorija i dozvole rade isto bez obzira na model.

## 7. Ograničenja

1. **Pravila gledaju tekst komande.** Skripta koja sama otvori mrežu ne poklapa se sa `Bash(curl *)`. Pravu zaštitu daje tek sandbox.
2. **`CLAUDE.md` je samo savet.** Model ga uglavnom poštuje, ali nema garancije.
3. **Pravilo mora da odgovara tačnom obliku komande.** `python -m pytest` nije isto što i `pytest`; na Windowsu su potrebna posebna PowerShell pravila.
4. **Sandbox je podrazumevano isključen** i ne radi na Windowsu bez WSL2. Takođe pokriva samo komande iz terminala, ne i ugrađene alate.
5. **Allow pravila iz projektnog fajla** važe tek kada korisnik ukaže poverenje folderu (workspace trust), dok `deny` i `ask` važe odmah.
6. **U režimu `auto` sandbox nije čvrst zid za mrežu.** O domenima van liste odlučuje klasifikator (AI model), a ne korisnik. U demou je skripta u režimu `auto` stigla do interneta i sa uključenim sandboksom.
7. **Podrazumevani režim se promenio.** Od v2.1.283 sesija počinje u režimu `auto`, pa se bez podešavanja `defaultMode` ne vidi razlika koju prave `allow` pravila. Starija uputstva i tutorijali koji pretpostavljaju ručni režim više ne opisuju početno ponašanje.
8. [upisati šta je još primećeno tokom isprobavanja]

## 8. Česti problemi i rešenja

| Problem | Uzrok | Rešenje |
|---|---|---|
| `zsh: command not found: claude` | Claude Code nije instaliran, ili `~/.local/bin` nije u PATH-u | instalirati (odeljak 5.2), pa `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc` |
| `pip install` javlja da `fastapi==0.165.0` traži `Python>=3.11` | macOS dolazi sa Python-om 3.9 | instalirati Python 3.11+ sa python.org, obrisati folder `.venv` i ponovo napraviti okruženje |
| `TypeError: unsupported operand type(s) for \|` | isti uzrok: zapis `X \| None` u kodu radi tek od Python-a 3.10 | isto rešenje: noviji Python |
| `.venv\Scripts\activate` ne radi na Mac-u | to je komanda za Windows | na macOS-u: `source .venv/bin/activate` |
| Claude Code se odmah ugasi posle pitanja o poverenju | izabrano „No, exit“ (prva, podrazumevana opcija) | ponovo `claude`, strelicom izabrati „Yes, I trust this folder“ |
| Agent ništa ne pita, ni za komande van liste `allow` | sesija je u režimu `auto` | `Shift+Tab` do `⏸ manual mode on`, ili `defaultMode` u podešavanjima |
| Skripta stiže do interneta i sa uključenim sandboksom | režim `auto`: klasifikator je odobrio domen | ponoviti u ručnom režimu (odeljak 5.5, korak 4) |
| `WARNING: You are using pip version 21.2.4` | stara verzija `pip`-a na macOS-u | ne utiče na projekat; po želji `pip install --upgrade pip` |

## 9. Upotreba AI-ja

U skladu sa pravilom 10 tutorijala:

| Alat | Za šta je korišćen |
|---|---|
| Claude (claude.ai) | `CLAUDE.md`, `.claude/settings.json`, skripta `demo/mreza_test.py`, nacrt prezentacije |
| (tema II-1) | aplikacija u `app/` i `tests/`; preuzeta iz zajedničkog repozitorijuma grupe, gde je opisano kako je nastala |
| Claude Code | predmet tutorijala; korišćen u demonstraciji (scenariji iz odeljka 5.5) |


## 10. Literatura

- Claude Code dokumentacija, memorija: https://code.claude.com/docs/en/memory
- Claude Code dokumentacija, podešavanja: https://code.claude.com/docs/en/settings
- Claude Code dokumentacija, dozvole: https://code.claude.com/docs/en/permissions
- Claude Code dokumentacija, sandbox: https://code.claude.com/docs/en/sandboxing
- Claude Code dokumentacija, režimi rada: https://code.claude.com/docs/en/permission-modes
- Claude Code dokumentacija, instalacija: https://code.claude.com/docs/en/quickstart
- Anthropic Academy, Claude Code in Action: https://academy.claude.com/courses/claude-code-in-action
- OpenAI Codex, sandbox i odobravanja: https://developers.openai.com/codex/agent-approvals-security
- VS Code, odobravanja i dozvole za agente: https://code.visualstudio.com/docs/agents/approvals
- A. Osmani, *Beyond Vibe Coding*, O'Reilly, 2025.
