"""Benny: scarica il calendario ufficiale degli scioperi (il sito del Ministero accetta solo connessioni dall'Italia).
Da dicembre 2026 l'indirizzo è /scioperi, diviso in pagine (?page=2, 3…). Salva una pagina per file in
data/grezzi/scioperi-pagina-N.txt e il canale /feed in data/grezzi/scioperi-feed.txt.
Scrive solo se TUTTE le pagine sono arrivate con una tabella: altrimenti lascia i file di prima
e racconta il problema in data/grezzi/scioperi-diagnosi.txt."""
import pathlib, re, urllib.request

BASE = "https://scioperi.mit.gov.it"
UA = {"User-Agent": "Mozilla/5.0 (TobiaAndCo; dati pubblici)"}
CARTELLA = pathlib.Path("data/grezzi")
DIAGNOSI = CARTELLA / "scioperi-diagnosi.txt"
MAX_PAGINE = 15

def leggi(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read(3_000_000).decode("utf-8", "replace")

def ripulisci(t):
    """Toglie i codici di sessione e i programmi della pagina: cambiano a ogni visita e non sono dati."""
    t = re.sub(r"<script\b.*?</script>", "", t, flags=re.S | re.I)
    t = re.sub(r'<meta[^>]*csrf[^>]*>|<input[^>]*name="_token"[^>]*>', "", t, flags=re.I)
    return re.sub(r'(wire:snapshot|wire:effects)="[^"]*"', "", t)

def scarica():
    pagine = []
    for n in range(1, MAX_PAGINE + 1):
        t = leggi(f"{BASE}/scioperi" + (f"?page={n}" if n > 1 else ""))
        if "<table" not in t or "</table>" not in t:
            raise ValueError(f"pagina {n}: tabella non trovata ({len(t)} caratteri)")
        pagine.append(ripulisci(t))
        if not re.search(rf"[?&;]page={n + 1}\b", t):
            return pagine
    raise ValueError(f"più di {MAX_PAGINE} pagine")

def main():
    CARTELLA.mkdir(parents=True, exist_ok=True)
    try:
        pagine = scarica()
    except Exception as err:
        DIAGNOSI.write_text(f"{BASE}/scioperi: {type(err).__name__}: {err}\n", encoding="utf-8")
        print("scioperi non scaricati, vedi", DIAGNOSI); return
    for vecchio in CARTELLA.glob("scioperi-pagina-*.txt"):
        vecchio.unlink()
    for n, t in enumerate(pagine, 1):
        (CARTELLA / f"scioperi-pagina-{n}.txt").write_text(t, encoding="utf-8")
    DIAGNOSI.unlink(missing_ok=True)
    try:
        (CARTELLA / "scioperi-feed.txt").write_text(leggi(BASE + "/feed"), encoding="utf-8")
    except Exception as err:
        print("feed non scaricato:", type(err).__name__)
    print("scioperi scaricati:", len(pagine), "pagine")

if __name__ == "__main__":
    main()
