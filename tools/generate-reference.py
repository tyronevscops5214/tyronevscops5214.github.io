#!/usr/bin/env python3
"""Regenerate the public method catalog from a local BepInEx interop assembly."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import tempfile

SITE = Path(__file__).resolve().parents[1]
GROUPS = {
    "Lobby and networking": ("LobbySession LobbyMenu SteamLobbyBackend LobbyListing ClubLobby "
                             "ClubHud ClubNetworkManager TyroneNetworkManager NetClubAvatar"),
    "Progression and shop": ("LifetimePoints PerkMenuUI PerkMenuTabs ClubPerks ClubComputer "
                             "ClubQuests DailyQuests CharacterUnlocks PlayerProfile PlayerCards"),
    "Cosmetics and titles": "Cosmetics CosmeticsDresser MirrorCosmeticsPanel NetCosmetics Titles",
    "Runs and difficulty": ("ThreatLevel ThreatModifiers ClubThreatBoard ClubThreatMenu "
                            "BigGamePlayers MultiplayerSaves MainMenu PauseMenu"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_folder", type=Path)
    parser.add_argument("--version", required=True, help="Game version shown with this index")
    args = parser.parse_args()
    bepinex = args.game_folder.resolve() / "BepInEx"
    core = bepinex / "core"
    groups = {name: group for group, names in GROUPS.items() for name in names.split()}
    assembly = bepinex / "interop" / "Assembly-CSharp.dll"
    with tempfile.TemporaryDirectory() as temp:
        compiler = Path(temp) / "IndexMethods.exe"
        subprocess.run(["mcs", "-r:/usr/lib/mono/4.5/Facades/netstandard.dll",
                        f"-r:{core / 'Mono.Cecil.dll'}", f"-out:{compiler}",
                        str(SITE / "tools" / "IndexMethods.cs")], check=True)
        from os import environ
        extracted = subprocess.check_output(
            ["mono", str(compiler), str(assembly), *groups],
            env={**environ, "MONO_PATH": str(core)}, text=True,
        )
    rows = sorted(
        ([groups[owner], owner, method, signature]
         for owner, method, signature in csv.reader(extracted.splitlines(), delimiter="\t")),
        key=lambda row: (row[0], row[1].casefold(), row[2].casefold(), row[3]),
    )
    if not rows:
        raise SystemExit("No native method wrappers found in the selected classes.")
    payload = json.dumps({"version": args.version, "rows": rows}, ensure_ascii=True)
    (SITE / "assets" / "methods.js").write_text(f"window.methodCatalog = {payload};\n")
    with (SITE / "downloads" / "methods.tsv").open("w", newline="") as output:
        writer = csv.writer(output, delimiter="\t")
        writer.writerow(["Area", "Type", "Method", "Signature"])
        writer.writerows(rows)
    print(f"Generated {len(rows)} methods across {len({row[1] for row in rows})} classes.")


if __name__ == "__main__":
    main()
