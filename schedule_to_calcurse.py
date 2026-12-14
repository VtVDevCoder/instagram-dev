#!/usr/bin/env python3
"""Adiciona os posts de um schedule.json como compromissos no calcurse.

Uso:
  python3 schedule_to_calcurse.py schedule.json            # adiciona
  python3 schedule_to_calcurse.py schedule.json --dry-run  # só mostra
  python3 schedule_to_calcurse.py schedule.json --dir ~/.calcurse --duration 45

Roda de novo sem duplicar (ignora linhas que já existem no arquivo apts).
Feche o calcurse antes de rodar (ele sobrescreve o apts ao sair).
"""
import argparse
import json
import os
import shutil
from datetime import datetime, timedelta
from pathlib import Path


def find_dir(explicit):
    if explicit:
        return Path(explicit).expanduser()
    xdg = Path(os.environ.get("XDG_DATA_HOME", "~/.local/share")
               ).expanduser() / "calcurse"
    for p in (xdg, Path("~/.calcurse").expanduser()):
        if (p / "apts").exists():
            return p
    return xdg


def line(item, minutes):
    # o horário do JSON já está no fuso local (-03:00): usamos o relógio como está
    start = datetime.fromisoformat(item["at"]).replace(tzinfo=None)
    end = start + timedelta(minutes=minutes)
    f = "%m/%d/%Y @ %H:%M"
    name = item["path"].split("/")[-1]
    flag = "enviado" if item.get("approved") else "a enviar"
    desc = f"[{item['type']}] {name} ({flag})".replace("|", "/")
    return f"{start.strftime(f)} -> {end.strftime(f)} |{desc}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("schedule")
    ap.add_argument("--dir", help="pasta de dados do calcurse")
    ap.add_argument("--duration", type=int, default=30,
                    help="minutos (padrão 30)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    items = json.loads(Path(a.schedule).read_text(encoding="utf-8"))
    items = [i for i in items if i.get("status") == "scheduled"]
    new = [line(i, a.duration) for i in sorted(items, key=lambda i: i["at"])]

    apts = find_dir(a.dir) / "apts"
    existing = apts.read_text(
        encoding="utf-8").splitlines() if apts.exists() else []
    to_add = [l for l in new if l not in existing]

    print(f"Arquivo: {apts}")
    for l in new:
        print(("  + " if l in to_add else "  = (já existe) ") + l)
    if a.dry_run or not to_add:
        print("Nada gravado." if a.dry_run else "Nada novo para adicionar.")
        return
    apts.parent.mkdir(parents=True, exist_ok=True)
    if apts.exists():
        shutil.copy2(apts, apts.with_name("apts.bak"))
    with apts.open("a", encoding="utf-8") as f:
        if existing and not apts.read_text(encoding="utf-8").endswith("\n"):
            f.write("\n")
        f.write("\n".join(to_add) + "\n")
    print(f"{len(to_add)} compromisso(s) adicionado(s). Backup em apts.bak")


if __name__ == "__main__":
    main()
