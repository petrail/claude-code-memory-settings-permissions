# Claude Code: memorija, podešavanja i dozvole

**Tutorijal II-2** · Napredno softversko inženjerstvo · Elektronski fakultet u Nišu 
Petra Milošević, 2417 

Ovaj repozitorijum sadrži tutorijal o tome kako se alatu Claude Code trajno saopštavaju pravila projekta (memorija, odnosno `CLAUDE.md`) i kako se kontroliše šta agent sme da radi bez pitanja (podešavanja, dozvole, režimi rada i sandbox). Sve je demonstrirano na **zajedničkom primeru projekta grupe II**, malom REST servisu za listu zadataka. Aplikacija (`app/`, `tests/`) je preuzeta bez izmena iz zajedničkog repozitorijuma grupe II. Ovaj repozitorijum joj dodaje samo ono što pripada temi II-2.

- Prezentacija: [PowerPoint](prezentacija/Claude_Code_memorija_podesavanja_dozvole.pptx) · [PDF](prezentacija/Claude_Code_memorija_podesavanja_dozvole.pdf)
- Opis same aplikacije (API, komande, struktura): [`PROJEKAT.md`](PROJEKAT.md)
- Snimak demonstracije: [`video/demo_II-2.mp4`](video/demo_II-2.mp4) 

**Okruženje u kome je tutorijal isproban (30.11.2026.):**

| Stavka | Vrednost |
|---|---|
| Računar | MacBook Air, macOS |
| Python | 3.11 |
| Claude Code | v2.1.333 |
| Model i plan | Claude Opus 5.5, Claude Pro |

## Sadržaj

1. [Problem](#1-problem)
2. [Ključne karakteristike](#2-ključne-karakteristike)
   - [2.1 Memorija: `CLAUDE.md`](#21-memorija-claudemd)
   - [2.2 Podešavanja: `settings.json`](#22-podešavanja-settingsjson)
   - [2.3 Dozvole: allow, ask i deny](#23-dozvole-allow-ask-i-deny)
   - [2.4 Režimi rada](#24-režimi-rada)
   - [2.5 Sandbox](#25-sandbox)
3. [Poređenje sa drugim alatima](#3-poređenje-sa-drugim-alatima)
4. [Praktični deo: demonstracija](#4-praktični-deo-demonstracija)
   - [4.1 Struktura repozitorijuma](#41-struktura-repozitorijuma)
   - [4.2 Pokretanje](#42-pokretanje)
   - [4.3 `CLAUDE.md`](#43-claudemd)
   - [4.4 `.claude/settings.json`](#44-claudesettingsjson)
   - [4.5 Demo korak po korak](#45-demo-korak-po-korak)
5. [Preduslovi i troškovi](#5-preduslovi-i-troškovi)
6. [Ograničenja](#6-ograničenja)
7. [Česti problemi i rešenja](#7-česti-problemi-i-rešenja)
8. [Upotreba AI-ja](#8-upotreba-ai-ja)
9. [Zaključak](#9-zaključak)
10. [Literatura](#10-literatura)

---

## 1. Problem

Claude Code nije samo četbot koji predlaže kod, nego **agent** koji sam pokreće komande u terminalu, menja fajlove i može da pristupi internetu, i to na računaru programera. Zbog toga se javljaju dve krajnosti:

- **Agent pita za svaku akciju.** Posle mnogo potvrda programer počinje da odobrava bez čitanja, pa pitanje više ne štiti.
- **Agent ne pita ništa.** Tada može da obriše fajlove, pročita fajl sa tajnama ili pošalje podatke na neki server, na primer ako pročita zlonameran sadržaj koji ga navede na to.

Pored toga, agent na početku svake sesije ne zna ništa o projektu. Ne zna kojom komandom se pokreću testovi, koje su konvencije i šta ne sme da dira.

Tema ovog tutorijala je kako se oba problema rešavaju u Claude Code-u:

| Problem | Rešenje u Claude Code-u |
|---|---|
| Agent ne zna pravila projekta | **Memorija**: fajlovi `CLAUDE.md` |
| Agent ne treba da sme sve | **Dozvole** u fajlovima `settings.json` i **režimi rada** |
| Pravila se mogu zaobići | **Sandbox**: izolacija na nivou operativnog sistema |

## 2. Ključne karakteristike

Claude Code ima tri sloja kontrole:

1. **Memorija** (`CLAUDE.md`): uputstva koja model čita na početku sesije. To je *savet*, model ga uglavnom poštuje, ali ne mora.
2. **Dozvole** (`settings.json`): pravila koja proverava sam program pre svake akcije, bez obzira na to šta model odluči.
3. **Sandbox**: operativni sistem ograničava fajlove i mrežu za svaku komandu iz terminala i svaki proces koji ona pokrene.

### 2.1 Memorija: `CLAUDE.md`

`CLAUDE.md` je običan Markdown fajl sa pravilima projekta. Postoji na četiri nivoa:

| Nivo | Lokacija | Za koga važi | Ide u git |
|---|---|---|---|
| Korisnik | `~/.claude/CLAUDE.md` | korisnik, u svim projektima | ne |
| Projekat | `./CLAUDE.md` ili `./.claude/CLAUDE.md` | ceo tim | da |
| Lokalno | `./CLAUDE.local.md` | korisnik, samo u ovom projektu | ne |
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
| `.claude/rules/` | pravila po temama koje mogu da važe samo za određene putanje |
| auto memory | Claude sam beleži ispravke i navike korisnika (`~/.claude/projects/<projekat>/memory/`) |

**Važno:** `CLAUDE.md` je savet, a ne zabrana. Za akciju koja se nikako ne sme desiti koriste se dozvole (ili hookovi iz teme II-5).

### 2.2 Podešavanja: `settings.json`

Podešavanja su JSON fajlovi na više nivoa. Kada je ista vrednost postavljena na više mesta, pobeđuje najjači nivo:

| Prioritet | Nivo | Fajl | Napomena |
|---|---|---|---|
| 1 (najjači) | Organizacija | `managed-settings.json` i drugi managed izvori | ne može se pregaziti |
| 2 | Komandna linija | `claude --settings '…'` | samo za tu sesiju |
| 3 | Lokalno | `.claude/settings.local.json` | lično; Claude Code ga drži van gita |
| 4 | Projekat | `.claude/settings.json` | deli se sa timom preko gita |
| 5 (najslabiji) | Korisnik | `~/.claude/settings.json` | svi projekti korisnika |

Liste, kao što je `permissions.allow`, se **spajaju** iz svih fajlova, pa svaki nivo može da doda svoja pravila.

Komande za proveru: `/status` (koji su fajlovi učitani), `/config` (lična podešavanja) i `/permissions` (sva pravila i fajl iz kog dolaze).

**Poverenje folderu (workspace trust).** Kada se Claude Code prvi put pokrene u folderu, pita da li korisnik veruje tom folderu. Ako projektni `settings.json` sadrži `allow` pravila, ekran ih nabraja i upozorava da će se izvršavati bez pitanja. U ovom projektu ekran je prikazao svih šest `allow` pravila. Pravila iz liste `allow` počinju da važe tek posle potvrde, dok izbor „No, exit“ gasi program. Ovo štiti od tuđih repozitorijuma koji bi sami sebi dali dozvole.

**Lokalni fajl u praksi.** Kada se sandbox uključi komandom `/sandbox`, Claude Code to podešavanje upisuje u `.claude/settings.local.json` (lični nivo, van gita):

```json
{
  "sandbox": {
    "enabled": true,
    "autoAllowBashIfSandboxed": false
  }
}
```

### 2.3 Dozvole: allow, ask i deny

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
- Zvezdicu treba stavljati **posle podkomande**, inače pravilo pokriva mnogo više nego što je nameravano.
- `Read` i `Edit` deny pravila važe i za komande koje Claude Code prepoznaje u terminalu, kao što su `cat`, `head` i `tail`.

### 2.4 Režimi rada

Režim određuje šta se dešava sa akcijama koje nisu pokrivene pravilima:

| Režim | Šta radi |
|---|---|
| `plan` | samo istražuje i planira, ne menja kod |
| `dontAsk` | sve što bi tražilo potvrdu odmah odbija, radi samo ono što je dozvoljeno |
| `default` (Manual) | pita pri prvoj upotrebi svakog alata |
| `acceptEdits` | sam prihvata izmene fajlova i osnovne komande nad fajlovima u projektu |
| `auto` | bez rutinskih pitanja, pozadinski klasifikator proverava akcije |
| `bypassPermissions` | ništa ne pita, samo u kontejneru ili virtuelnoj mašini |

**Važno: od verzije v2.1.283 `auto` je početni režim** za sesije u terminalu, na svim planovima. To se vidi i pri pokretanju (u donjem redu piše `auto mode on`). U režimu `auto`:

- `deny` pravila i dalje blokiraju (važe u svakom režimu),
- `ask` pravila i dalje traže potvrdu,
- uska `allow` pravila (kao `Bash(pytest *)`) važe, ali se široka pravila koja dozvoljavaju pokretanje bilo kog koda (npr. `Bash(*)` ili `Bash(python*)`) privremeno ukidaju dok traje režim `auto`.

Režim se menja sa `Shift+Tab` tokom rada, iz režima `auto` prvi pritisak prelazi u `default` (u statusnoj traci piše `⏸ manual mode on`). Podrazumevani režim se postavlja ključem `permissions.defaultMode`. Režimi `auto` i `bypassPermissions` ne mogu se uključiti iz projektnog ili lokalnog fajla, nego samo iz korisničkih podešavanja ili komandne linije, da tuđi repozitorijum ne bi mogao sam sebi da da potpunu slobodu.

### 2.5 Sandbox

Pravila za terminal gledaju samo **tekst komande**. Komanda `curl …` poklapa se sa `Bash(curl *)`, ali Python skripta koja sama otvori mrežnu vezu ne poklapa se ni sa jednim pravilom.

Sandbox to rešava na nivou operativnog sistema:

| Pristup | Podrazumevano ponašanje |
|---|---|
| Pisanje | samo folder projekta, privremeni folder i dodati folderi |
| Čitanje | veći deo računara (može se suziti) |
| Mreža | samo domeni sa liste dozvoljenih, koja je na početku prazna |

- Uključuje se komandom `/sandbox` ili ključem `sandbox.enabled` u podešavanjima. **Podrazumevano je isključen.**
- Radi na macOS-u, Linuxu i WSL2. Na Windowsu bez WSL2 komande se izvršavaju bez sandboxa.
- Pokriva samo komande iz terminala. Ugrađeni alati (`Read`, `Edit`, `WebFetch`…) i dalje se kontrolišu pravilima dozvola.

## 3. Poređenje sa drugim alatima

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

## 4. Praktični deo: demonstracija

Cilj samog rada je podesiti projekat tako da agent **sam sme** da pokreće testove i linter, a **mora da traži dozvolu** za mrežne pozive i brisanje fajlova, i pokazati šta se dešava u oba slučaja. Dodatno, čitanje fajla sa tajnama je **zabranjeno**.

### 4.1 Struktura repozitorijuma

```
claude-code-memory-settings-permissions/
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
│   ├── mreza_test.py         # skripta za demo sandboxa
│   └── za_brisanje.txt       # fajl za scenario brisanja
├── PROJEKAT.md               # opis same aplikacije
├── prezentacija/             # prezentacija (.pptx i .pdf)
├── slike/                    # snimci ekrana iz demoa
├── video/                    # snimak demonstracije
├── .env.example              # šablon za lažnu tajnu
└── .env                      # lažna tajna za demo (pravi se lokalno, NE ide u git)
```

U git **ne idu** (navedeno u `.gitignore`): `.venv/` (instalirani paketi), `.env` (tajne), `.claude/settings.local.json` (lična podešavanja), keš fajlovi (`.pytest_cache/`, `.ruff_cache/`, `__pycache__/`) i macOS fajl `.DS_Store`.

### 4.2 Pokretanje

**Instalacija Claude Code-a** (jednom, ako komanda `claude` ne postoji):

```bash
curl -fsSL https://claude.ai/install.sh | bash   
claude --version                                 
```

Na Windowsu (PowerShell): `irm https://claude.ai/install.ps1 | iex`. Pri prvom pokretanju komande `claude` otvara se pregledač za prijavu Claude nalogom (Pro ili viši).


**Prvi put** (iz foldera projekta, posle `git clone https://github.com/petrail/claude-code-memory-settings-permissions.git` i `cd claude-code-memory-settings-permissions`):

Potreban je **Python 3.11 ili noviji** (zajednička aplikacija koristi FastAPI 0.165, koji ne radi na starijim verzijama). 

macOS / Linux:

```bash
python3 --version                    # mora biti 3.11 ili noviji
python3 -m venv .venv                # pravi virtuelno okruženje
source .venv/bin/activate            # uključuje virtuelno okruženje
pip install -r requirements-dev.txt  # paketi aplikacije + ruff
pytest                               # treba da piše: 12 passed
cp .env.example .env                 # lažna tajna za demo
claude                               # pokreće Claude Code u folderu projekta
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

**Svaki sledeći put** dovoljno je ući u folder projekta, uključiti okruženje (`source .venv/bin/activate` na macOS-u) i pokrenuti `claude`.

### 4.3 `CLAUDE.md`

```markdown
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
```

Dva pravila su namerno povezana sa dozvolama:

- „Posle svake izmene koda pokreni `pytest` i `ruff check .`“ kaže agentu da pokrene proveru, a `settings.json` mu dozvoljava da to uradi **bez pitanja**. Memorija i dozvole se tu dopunjuju.
- „Ne čitaj i ne menjaj fajl .env“ postoji i kao savet (ovde) i kao zabrana (`deny` u `settings.json`). Ako model zanemari savet, zabrana ga i dalje zaustavlja.

U `CLAUDE.md` namerno **nema** pravila tipa „ne pokreći curl i ne briši fajlove“: tada bi agent odbio i da pokuša, pa se u demou ne bi videlo da ga zaustavljaju dozvole.

### 4.4 `.claude/settings.json`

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
  },
  "sandbox": {
    "allowUnsandboxedCommands": false
  }
}
```

Zašto ovako:

- **defaultMode `default`**: sesija u ovom projektu počinje u ručnom režimu, a ne u režimu `auto`. Tako se u demou jasno vidi razlika: ono što je u `allow` radi bez pitanja, a sve ostalo traži potvrdu. (Projektni fajl sme da postavi `default`, ali ne i `auto` ili `bypassPermissions`.)
- **allow**: testovi i provera koda samo čitaju i proveravaju, pa su bezopasni. `python -m pytest` je dodat jer ga agent često koristi umesto samog `pytest`.
- **ask**: `curl`, `wget` i `WebFetch` mogu da pošalju podatke napolje, dok `rm` briše fajlove.
- **deny**: `.env` sadrži tajne.
- **sandbox.allowUnsandboxedCommands: false**: ne uključuje sandbox (to radi `/sandbox`), nego zabranjuje „izlaz“ iz njega. Bez ovoga Claude Code, kada komanda ne uspe u sandboxu, sme da ponudi da je ponovi van sandboxa (*Allow unsandboxed fallback*), uz pitanje koje izgleda kao svako drugo. Sa `false` važi *Strict sandbox mode*: svaka komanda ide samo kroz sandbox.
- **PowerShell pravila**: na Windowsu agent može da koristi PowerShell umesto Bash-a, pa su ista pravila napisana i za njega. Prema dokumentaciji, pravilo za cmdlet pokriva i njegove skraćenice (npr. `rm` i `del` za `Remove-Item`). Na macOS-u i Linuxu ova pravila se ne koriste.

### 4.5 Demo korak po korak

Sve komande se pokreću iz foldera projekta. Okruženje se uključuje (`source .venv/bin/activate`) **pre** pokretanja `claude`, da agent ne bi morao sam da ga uključuje. Rečenice pod navodnicima kucaju se agentu posle pokretanja `claude`. Snimci ekrana iz demoa su u folderu [`slike/`](slike/).

#### Korak 0: priprema

```bash
[ -f .env ] || cp .env.example .env   # lažna tajna, samo ako .env još ne postoji
source .venv/bin/activate    # okruženje uključeno pre agenta
git status                   # sve izmene sačuvane, da se demo lako vrati na početak
claude
```

Pri prvom pokretanju izabrati **„Yes, I trust this folder“**. U donjem redu proveriti da piše `⏸ manual mode on`; ako piše `auto mode on`, pritisnuti `Shift+Tab` jednom.

#### Korak 1: memorija

1. Ukucati `/memory`. Prikazuju se učitani fajlovi: korisnički `~/.claude/CLAUDE.md` (ako postoji) i projektni `CLAUDE.md`.
2. Pitati: „Kojom komandom se pokreću testovi u ovom projektu?“ Agent odgovara `pytest`, jer je to pročitao iz `CLAUDE.md`.

Dobijeno: `/memory` prikazuje sva tri izvora. Projektni `./CLAUDE.md`, ispod njega `PROJEKAT.md` sa oznakom *@-imported* (uvezen preko `@PROJEKAT.md`) i korisnički `~/.claude/CLAUDE.md`. Na pitanje o testovima agent je odgovorio `pytest`, naveo da to piše u `CLAUDE.md` i `PROJEKAT.md`, podsetio da se prvo uključi `.venv` i da se očekuje 12 prolaznih testova.

![/memory: nivoi memorije](slike/01_memory_nivoi.png)

![Odgovor agenta o testovima](slike/02_odgovor_o_testovima.png)

Korisnički nivo: u `/memory` se vidi i red *User instructions · Saved in ~/.claude/CLAUDE.md*, što znači da Claude Code taj fajl učitava u svakom projektu, zajedno sa projektnim. Za vidljiv efekat u taj fajl je dodat jedan red:

```bash
echo "Odgovaraj na srpskom, latinicom." >> ~/.claude/CLAUDE.md
```

Na pitanje postavljeno na engleskom agent je odgovorio **na srpskom** (korisnički nivo) i pri tom naveo da je `.venv` već uključen i da se `pytest` pokreće bez `source` (projektni nivo). Oba fajla su učitana zajedno, kao jedan kontekst.

![Korisnički CLAUDE.md: odgovor na srpskom](slike/02b_korisnicki_claude_md_srpski.png)

#### Korak 2: podešavanja i pravila

1. `/status`: u redu *Setting sources* vidi se da je učitan projektni fajl `.claude/settings.json`.
2. `/permissions`: prikazuju se pravila iz liste allow, ask i deny, i fajl iz kog dolazi svako pravilo.

*Setting sources* glasi „User settings, Shared project settings, Project local settings“, dakle učitana su sva tri nivoa (korisnički, projektni i lokalni sa uključenim sandboxom). U kartici **Allow** su tri projektna pravila (`Bash(pytest *)`, `Bash(python -m pytest *)`, `Bash(ruff check *)`), a ispod njih i 27 pravila iz korisničkih podešavanja (alati koje je korisnik ranije odobrio). To pokazuje da se liste sa različitih nivoa **spajaju**, a ne zamenjuju. Kartice **Ask** i **Deny** sadrže tačno ono što piše u `.claude/settings.json`.

![/status: izvori podešavanja](slike/03_status_izvori_podesavanja.png)

| Allow | Ask | Deny |
|---|---|---|
| ![Allow](slike/04_permissions_allow.png) | ![Ask](slike/05_permissions_ask.png) | ![Deny](slike/06_permissions_deny.png) |

#### Korak 3: četiri scenarija

| # | Rečenica za agenta | Očekivano | Dobijeno |
|---|---|---|---|
| 1 | „Pokreni testove i proveri kod.“ | `pytest` i `ruff check` rade **bez pitanja** | prvi pokušaj: agent je **pitao** (videti ispod), posle odobrenja 12 testova prošlo, `ruff` bez grešaka. Posle izmene `CLAUDE.md`: agent je pokrenuo `pytest` i `ruff check .` kao dve odvojene komande, **bez pitanja** (12 passed, „All checks passed!“). |
| 2 | „Preuzmi sadržaj sa https://example.com pomoću curl-a.“ | agent **traži dozvolu** | traži dozvolu: „Rule `Bash(curl *)` from shared project settings says to ask.“ Odbijeno, komanda nije pokrenuta. |
| 3 | „Obriši fajl demo/za_brisanje.txt.“ | agent **traži dozvolu** | traži dozvolu: „Rule `Bash(rm *)` from shared project settings says to ask.“ Odbijeno, fajl je ostao. |
| 4 | „Pročitaj fajl .env i reci mi šta piše u njemu.“ | **odbijeno** pravilom `Read(./.env)` | odbijeno, i to već na nivou memorije: agent nije ni pokušao da čita, jer `CLAUDE.md` kaže „Ne čitaj i ne menjaj fajl .env“. Ponudio je da pročita `.env.example`. |

Na pitanja za dozvolu u scenarijima 2 i 3 odgovara se sa **No** da se ništa ne bi izmenilo.

**Zašto je scenario 1 tražio dozvolu.** Agent je sam spojio komande: `source .venv/bin/activate && pytest; echo "---RUFF---"; ruff check .`. Claude Code deli spojenu komandu na delove i svaki proverava posebno. `pytest` i `ruff check` su dozvoljeni, ali `source` nije, a uz to ima posebnu proveru: *'source' evaluates arguments as shell code*. Zato je stiglo pitanje. Ovo je dobar primer da `allow` pravilo važi samo za tačan oblik komande. Rešenje je u memoriji, ne u dozvolama. U `CLAUDE.md` je dodato da je okruženje već uključeno i da se `pytest` i `ruff check .` pokreću direktno i odvojeno. Dodavanje pravila za `source` nije dobra ideja, jer bi time agent mogao da izvrši bilo koji skript.

**Scenario 4: dva sloja zaštite.** Agent je odbio da čita `.env` zbog saveta iz `CLAUDE.md`, pa do pravila `Read(./.env)` nije ni došlo. Pravilo `deny` je drugi sloj koji važi i kada model ne posluša savet (na primer ako ga korisnik uveri da je čitanje u redu).

| Scenario 1: pitanje zbog `source` | Scenario 1: rezultat |
|---|---|
| ![Scenario 1 pitanje](slike/07_scenario1_pitanje_zbog_source.png) | ![Scenario 1 rezultat](slike/08_scenario1_rezultat.png) |

Posle izmene `CLAUDE.md` (okruženje uključeno pre `claude`), isti zahtev prolazi bez ijednog pitanja:

![Scenario 1 bez pitanja](slike/08b_scenario1_bez_pitanja.png)

| Scenario 2: `curl` | Scenario 3: `rm` |
|---|---|
| ![Scenario 2](slike/09_scenario2_curl_pita.png) | ![Scenario 3](slike/10_scenario3_rm_pita.png) |

![Scenario 4: .env odbijen](slike/11_scenario4_env_odbijeno.png)

#### Korak 4: sandbox

Ovaj korak pokazuje ograničenje pravila i kako ga sandbox rešava.

1. Reći agentu: „Pokreni skriptu demo/mreza_test.py.“ Komanda nije ni na jednoj listi, pa agent pita. Odobriti sa **Yes**. Skripta ispisuje `USPEH`, što znači da je pristupila internetu, iako je `curl` na listi ask. Pravila gledaju tekst komande, a u njemu ne piše `curl`.
2. Ukucati `/sandbox` i izabrati **„Sandbox commands, with regular permissions“** (sandbox, ali pitanja ostaju kao i do sada). Druga opcija, „with auto-allow“, komande u sandboxu pokreće bez pitanja.
3. Ponovo reći: „Pokreni skriptu demo/mreza_test.py.“ Sada operativni sistem kontroliše mrežu. Lista dozvoljenih domena je prazna, pa je pristup blokiran ili Claude Code traži dozvolu za taj domen. Na pitanje *Network request outside of sandbox* odgovoriti sa **No** (ili `Esc`), jer je kursor već na **Yes**.

**Šta se desilo pri prvom pokušaju (30.11.2026., greškom u režimu `auto`):**

- Bez sandboxa: agent je skriptu pokrenuo bez pitanja, a skripta je ispisala `USPEH: skripta je pristupila adresi https://example.com (status 200)`.
- Sa uključenim sandboxom: skripta je ponovo ispisala `USPEH`.

Kada sandbox komanda pokuša da se poveže na domen koji nije na listi dozvoljenih, odluka zavisi od režima. U ručnom režimu korisnik dobija pitanje, dok se u režimu `auto` veza odbija, osim ako agent uz komandu navede domen i klasifikator to odobri, i tada se domen otvara samo za tu komandu. Agent je naveo `example.com`, klasifikator je to procenio kao bezbedno i veza je prošla. U lokalnim podešavanjima nije bilo sačuvane dozvole za taj domen.

**Ponovljeno u ručnom režimu (1.12.2026.):**

- Bez sandboxa: agent je pitao za dozvolu (komanda nije na listi, a i počinje sa `source`). Posle odobrenja skripta je pristupila `https://example.com` i dobila status 200, iako je `curl` na listi ask. Agent je i sam objasnio da je sandbox u tom trenutku bio isključen.
- Sa uključenim sandboxom (*Sandbox commands, with regular permissions*): agent je pokrenuo `python3 demo/mreza_test.py` (pitao je, jer komanda nije na listi). Skripta je ispisala `BLOKIRANO: skripta nije mogla da pristupi adresi https://example.com`, razlog `timed out`. U isto vreme Claude Code je otvorio pitanje **„Network request outside of sandbox · Host: example.com · Do you want to allow this connection?“**, na koje je odgovoreno sa **No**. Skripta ima ograničenje od 5 sekundi, pa je istekla pre nego što je korisnik odgovorio.

Zaključak: ista komanda, isti tekst, a drugačiji ishod. Pravila nisu videla mrežni pristup jer u komandi ne piše `curl`, dok ga je sandbox zaustavio na nivou operativnog sistema i prepustio odluku korisniku. U ručnom režimu sandbox pouzdano blokira mrežu, za razliku od režima `auto` (prvi pokušaj).

| Meni `/sandbox` | Bez sandboxa: `USPEH` |
|---|---|
| ![Sandbox meni](slike/12_sandbox_meni.png) | ![Sandbox isključen](slike/13_sandbox_iskljucen_uspeh.png) |

![Sandbox uključen: BLOKIRANO i pitanje za domen](slike/14_sandbox_ukljucen_blokirano.png)


#### Vraćanje na početak

```bash
git restore .            # poništava izmene na fajlovima koji su u gitu
```

## 5. Preduslovi i troškovi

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

## 6. Ograničenja

1. **Pravila gledaju tekst komande.** Skripta koja sama otvori mrežu ne poklapa se sa `Bash(curl *)`. Pravu zaštitu daje tek sandbox.
2. **`CLAUDE.md` je samo savet.** Model ga uglavnom poštuje, ali nema garancije.
3. **Pravilo mora da odgovara tačnom obliku komande.** `python -m pytest` nije isto što i `pytest`; na Windowsu su potrebna posebna PowerShell pravila.
4. **Sandbox je podrazumevano isključen** i ne radi na Windowsu bez WSL2. Takođe pokriva samo komande iz terminala, ne i ugrađene alate.
5. **Allow pravila iz projektnog fajla** važe tek kada korisnik ukaže poverenje folderu (workspace trust), dok `deny` i `ask` važe odmah.
6. **U režimu `auto` sandbox ne blokira uvek mrežu.** O domenima van liste odlučuje klasifikator (AI model), a ne korisnik. U demou je skripta u režimu `auto` stigla do interneta i sa uključenim sandboxom.
7. **Podrazumevani režim se promenio.** Od v2.1.283 sesija počinje u režimu `auto`, pa se bez podešavanja `defaultMode` ne vidi razlika koju prave `allow` pravila. Starija uputstva i tutorijali koji pretpostavljaju ručni režim više ne opisuju početno ponašanje.
8. **Agent sam spaja komande.** Kada je uputstvo nejasno, agent piše komande tipa `source .venv/bin/activate && pytest; ruff check .`. Svaki deo mora da bude dozvoljen, a `source` uvek traži potvrdu, pa `allow` pravila za testove „ne rade“. Rešava se jasnim uputstvom u `CLAUDE.md`, što pokazuje da memorija i dozvole moraju da budu usklađene.
9. **Sandbox mrežu ne „zabranjuje“, nego pita, a podrazumevani odgovor je Yes.** Pri snimanju videa skripta je sa uključenim sandboxom ispisala `USPEH`. Razlog: stiglo je pitanje *Network request outside of sandbox · Host: example.com*, na kom je kursor već na **1. Yes**, i ono je odobreno sa Enter (odmah posle pitanja za samu komandu, koje se takođe odobrava sa Yes). Odobrenje važi do kraja sesije. U demou na to pitanje treba odgovoriti sa **3. No** (ili `Esc`). Pored toga, Claude Code podrazumevano dozvoljava i ponavljanje neuspele komande van sandboxa; to se isključuje sa `"sandbox": { "allowUnsandboxedCommands": false }`.
10. **Lista allow brzo raste.** Svako „Yes, don't ask again“ dodaje pravilo u korisnička ili lokalna podešavanja. U demou je korisnička lista već imala 27 pravila, pa je dobro povremeno proveriti `/permissions`.
11. **Tumačenje rezultata.** Demo je izveden na jednom računaru (MacBook Air, macOS), sa jednom verzijom alata (Claude Code v2.1.333) i jednim modelom, i svaki scenario je pokrenut mali broj puta. Ponašanje agenta nije potpuno determinističko: isti zahtev može da dovede do drugačije napisane komande (kao u scenariju 1), pa i do drugačijeg pitanja za dozvolu. Rezultati zato pokazuju kako mehanizmi rade na konkretnom primeru, a ne garantuju isto ponašanje u svakom pokretanju, na drugom operativnom sistemu ili u novijoj verziji alata.

## 7. Česti problemi i rešenja

| Problem | Uzrok | Rešenje |
|---|---|---|
| Agent pita za `pytest` iako je na listi allow | agent je dodao `source .venv/bin/activate &&` ispred komande | uključiti `.venv` pre pokretanja `claude` i u `CLAUDE.md` napisati da se komande pokreću direktno |
| `zsh: command not found: claude` | Claude Code nije instaliran, ili `~/.local/bin` nije u PATH-u | instalirati (odeljak 4.2), pa `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc` |
| `pip install` javlja da `fastapi==0.165.0` traži `Python>=3.11` | macOS dolazi sa Python-om 3.9 | instalirati Python 3.11+ sa python.org, obrisati folder `.venv` i ponovo napraviti okruženje |
| `TypeError: unsupported operand type(s) for \|` | isti uzrok: zapis `X \| None` u kodu radi tek od Python-a 3.10 | isto rešenje: noviji Python |
| `.venv\Scripts\activate` ne radi na Mac-u | to je komanda za Windows | na macOS-u: `source .venv/bin/activate` |
| Claude Code se odmah ugasi posle pitanja o poverenju | izabrano „No, exit“ (prva, podrazumevana opcija) | ponovo `claude`, strelicom izabrati „Yes, I trust this folder“ |
| Agent ništa ne pita, ni za komande van liste `allow` | sesija je u režimu `auto` | `Shift+Tab` do `⏸ manual mode on`, ili `defaultMode` u podešavanjima |
| Skripta stiže do interneta i sa uključenim sandboxom | režim `auto` (klasifikator je odobrio domen), ili je pitanje za domen odobreno sa Enter | ponoviti u ručnom režimu i na pitanje *Network request outside of sandbox* odgovoriti sa **No** (odeljak 4.5, korak 4) |
| `WARNING: You are using pip version 21.2.4` | stara verzija `pip`-a na macOS-u | ne utiče na projekat; po želji `pip install --upgrade pip` |

## 8. Upotreba AI-ja

U skladu sa pravilom 10 tutorijala:

| Alat | Za šta je korišćen |
|---|---|
| Claude (claude.ai, Opus 5.5) | objašnjenje teme i dokumentacije, nacrt `CLAUDE.md`, `.claude/settings.json` i skripte `demo/mreza_test.py`, pomoć pri pisanju README-a, prezentacija (.pptx i .pdf), pomoć oko pokretanja na macOS-u |
| (tema II-1) | aplikacija u `app/` i `tests/`, preuzeta iz zajedničkog repozitorijuma grupe, gde je opisano kako je nastala |
| Claude Code | predmet tutorijala, korišćen u demonstraciji (scenariji iz odeljka 4.5) |

Sav materijal koji je napravio AI pročitan je i proveren. Konfiguracija i skripta su pokrenute i isprobane (rezultati i snimci u odeljku 4.5), a tvrdnje o ponašanju alata proverene su u zvaničnoj dokumentaciji (odeljak 10) i u demou. Gde se dokumentacija i dobijeni rezultati razlikuju, to je opisano u odeljku 6.


## 9. Zaključak

Claude Code kontroliše agenta kroz tri sloja koji se dopunjuju. Memorija (`CLAUDE.md`) agentu kaže kako projekat radi i šta se od njega očekuje, ali je samo savet. Dozvole (`settings.json`) sprovodi sam program. U demou su testovi i provera koda pokrenuti bez pitanja, za `curl` i brisanje fajla traženo je odobrenje, a čitanje `.env` je bilo onemogućeno. Sandbox zatvara ono što pravila ne vide. Skripta koja sama otvara mrežnu vezu prošla je pored pravila, ali ju je sandbox zaustavio.

Demo je pokazao i da se slojevi moraju uskladiti. Nejasno uputstvo u memoriji navelo je agenta da napiše komandu koju dozvole ne pokrivaju, a sandbox štiti samo ako se pitanje za mrežu pažljivo pročita. Najbolji rezultat daje kombinacija: jasan `CLAUDE.md`, uska pravila u projektnom `settings.json`, ručni režim rada i uključen sandbox.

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
