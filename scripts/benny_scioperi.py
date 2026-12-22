"""Benny: scarica il calendario ufficiale degli scioperi (il sito del Ministero accetta solo connessioni dall'Italia).
Salva la pagina solo se contiene davvero la tabella; se non la trova scrive data/grezzi/scioperi-diagnosi.txt
con le risposte ricevute e i collegamenti visti, così si capisce dove è stata spostata."""
import pathlib, re, urllib.error, urllib.parse, urllib.request

BASE = "https://scioperi.mit.gov.it"
PROVA = [BASE + "/mit2/public/scioperi", BASE + "/mit2/public/index.php/scioperi", BASE + "/mit2/public/", BASE + "/mit2/",
         BASE + "/scioperi", BASE + "/public/scioperi", BASE + "/"]
UA = {"User-Agent": "Mozilla/5.0 (TobiaAndCo; dati pubblici)"}
OUT, DIAGNOSI = pathlib.Path("data/grezzi/scioperi-mit.txt"), pathlib.Path("data/grezzi/scioperi-diagnosi.txt")
OUT.parent.mkdir(parents=True, exist_ok=True)

def main():
    note, coda, visti = [], list(PROVA), set()
    while coda and len(visti) < 15:
        url = coda.pop(0)
        if url in visti:
            continue
        visti.add(url)
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40)
            stato, finale, testo = r.status, r.geturl(), r.read(3_000_000).decode("utf-8", "replace")
        except urllib.error.HTTPError as err:
            note.append(f"{url} -> {err.code}"); continue
        except Exception as err:
            note.append(f"{url} -> {type(err).__name__}"); continue
        if 'id="scioperiLarge"' in testo and "</table>" in testo:
            OUT.write_text(testo, encoding="utf-8"); DIAGNOSI.unlink(missing_ok=True)
            print("scioperi scaricati da", finale); return
        titolo = re.search(r"<title>(.*?)</title>", testo, re.S)
        note.append(f"{url} -> {stato} {finale} | {len(testo)} caratteri | {titolo[1].strip()[:100] if titolo else ''}")
        for h in re.findall(r'(?:href|src|action|content)="([^"]{1,300})"', testo)[:80]:
            pieno = urllib.parse.urljoin(finale, h.replace("&amp;", "&"))
            if pieno.startswith("http") and not re.search(r"\.(css|png|jpe?g|svg|ico|woff2?)(\?|$)", pieno):
                note.append("   " + pieno)
                if pieno.startswith(BASE) and "scioper" in pieno[len(BASE):].lower() and not re.search(r"\.js|rss", pieno):
                    coda.append(pieno)
    DIAGNOSI.write_text("\n".join(note) + "\n", encoding="utf-8")
    print("scioperi: tabella non trovata, vedi", DIAGNOSI)

if __name__ == "__main__":
    main()
