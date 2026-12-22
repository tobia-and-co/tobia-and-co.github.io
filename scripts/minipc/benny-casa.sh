#!/bin/bash
# Benny: gira su un server in Italia (il sito del Ministero blocca i server esteri).
# Ogni mattina scarica i prezzi ufficiali dei carburanti, li prepara e li carica sul sito di Tobia.
set -e
cd /opt/tobia/sito
git fetch -q origin main && git reset -q --hard origin/main  # sempre allineato al sito (anche se la cronologia viene riscritta)
python3 scripts/benny_carburanti.py
# Anche il calendario ufficiale degli scioperi (MIT) blocca i server esteri: lo scarica Benny da qui.
# Un problema con gli scioperi non deve fermare i prezzi.
python3 scripts/benny_scioperi.py || echo "scioperi non scaricati"
git add data/carburanti
git add data/grezzi 2>/dev/null || true
if ! git diff --cached --quiet; then
  git -c user.name="Benny il Benzinaio (Tobia & Co.)" -c user.email="350758677+tobia-and-co@users.noreply.github.com" commit -qm "Benny: prezzi dei carburanti aggiornati [CF-Pages-Skip]"
  git push -q
fi
