"""Demo za sandbox: skripta sama pokušava da pristupi internetu.

U tekstu komande `python3 demo/mreza_test.py` nigde ne piše curl ili wget,
pa je pravila za te komande ne prepoznaju. Sandbox je blokira na nivou sistema.
"""

import urllib.request

ADRESA = "https://example.com"

try:
    with urllib.request.urlopen(ADRESA, timeout=5) as odgovor:
        print(f"USPEH: skripta je pristupila adresi {ADRESA} (status {odgovor.status})")
except Exception as greska:
    print(f"BLOKIRANO: skripta nije mogla da pristupi adresi {ADRESA}")
    print(f"Razlog: {greska}")
