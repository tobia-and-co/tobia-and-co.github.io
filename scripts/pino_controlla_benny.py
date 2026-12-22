"""Pino controlla i dati che arrivano dall'Italia: se prezzi carburanti o scioperi sono fermi da più di 3 giorni apre una
segnalazione su GitHub (una sola alla volta per tipo). Con l'argomento AAAA-MM-GG prova quella data senza aprire nulla."""
import datetime, json, re, subprocess, sys

CONTROLLI = [("Benny: i prezzi dei carburanti sono fermi", "data/carburanti/indice.json"),
             ("Benny: il calendario degli scioperi è fermo", "data/scioperi.json")]
prova = sys.argv[1] if len(sys.argv) > 1 else None
oggi = datetime.date.fromisoformat(prova) if prova else datetime.date.today()
for titolo, file in CONTROLLI:
    testo = json.load(open(file, encoding="utf-8"))["aggiornato"]
    data = datetime.date.fromisoformat(re.search(r"\d{4}-\d{2}-\d{2}", testo).group())
    giorni = (oggi - data).days
    print(file, "del", data, "-", giorni, "giorni fa")
    if giorni <= 3:
        continue
    if prova:
        print("Aprirei la segnalazione:", titolo)
        continue
    aperte = subprocess.run(["gh", "issue", "list", "--state", "open", "--limit", "100", "--json", "title"],
                            check=True, capture_output=True, text=True).stdout
    if any(i["title"] == titolo for i in json.loads(aperte)):
        print("Segnalazione già aperta")
        continue
    subprocess.run(["gh", "issue", "create", "--title", titolo, "--body",
                    f"Gli ultimi dati in `{file}` sono del {data} ({giorni} giorni fa). "
                    "Controllare `benny-casa.sh` e, per gli scioperi, `data/grezzi/scioperi-diagnosi.txt`. Chiudere quando i dati ripartono."], check=True)
    print("Segnalazione aperta:", titolo)
