#!/usr/bin/env python3
"""
Genererer wenche/forskjellskoder.py fra Skatteetatens kodelister.

Kodelistene ligger i Skatteetatens repo (github.com/Skatteetaten/skattemeldingen, Apache-2.0)
under src/resources/kodeliste/<år>/. Kjør med stien til en lokal kopi av repoet:

    python scripts/generer_forskjellskoder.py /sti/til/skattemeldingen

Bare koder for virksomhetstypen oevrigSelskap tas med (det er den Wenche sender), og koder
som bare gjelder petroleumsvirksomhet utelates. Kjør på nytt når Skatteetaten legger ut
kodelistene for et nytt inntektsår, og legg året til i AAR under.
"""

import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

AAR = (2025, 2026)
NS = {"k": "urn:no:skatteetaten:informasjonsforvaltning:kodeliste:v2"}
UT = Path(__file__).resolve().parent.parent / "wenche" / "forskjellskoder.py"

HODE = '''"""
Skatteetatens kodelister for permanente og midlertidige forskjeller.

GENERERT av scripts/generer_forskjellskoder.py fra kodelistene i
github.com/Skatteetaten/skattemeldingen (Apache-2.0). Ikke rediger for hånd.

Gjelder virksomhetstypen oevrigSelskap, for inntektsårene {aar}. Kategorien avgjør
fortegnet i beregningen av skattemessig resultat:

    skattemessig resultat = årsresultat + sum tillegg - sum fradrag
                            + sum endring i midlertidige forskjeller
"""

# Kode -> (kategori, visningsnavn). Kategori er "tillegg" eller "fradrag".
PERMANENTE: dict[str, tuple[str, str]] = {{
{permanente}
}}

# Kode -> (kategori, verdigrunnlag, visningsnavn). Verdigrunnlaget sier hvilke verdier
# forskjellen regnes fra: "regnskapsmessigOgSkattemessig", "regnskapsmessig", "skattemessig",
# eller None for koder Skatteetaten behandler som «annen forskjell».
MIDLERTIDIGE: dict[str, tuple[str, str | None, str]] = {{
{midlertidige}
}}
'''


def _les(rot: Path, aar: int, navn: str) -> dict[str, dict]:
    fil = rot / "src" / "resources" / "kodeliste" / str(aar) / f"{aar}_{navn}.xml"
    koder: dict[str, dict] = {}
    for kode in ET.parse(fil).getroot().findall("k:kode", NS):
        tillegg = kode.find("k:kodetillegg", NS)
        if tillegg is None:
            continue
        typer = [e.text for e in tillegg.findall("k:virksomhetstype", NS)]
        if "oevrigSelskap" not in typer:
            continue
        if tillegg.findtext("k:forskjellstypeGjelderPetroleum", namespaces=NS) == "kunPetroleum":
            continue
        koder[kode.findtext("k:tekniskNavn", namespaces=NS) or ""] = {
            "kategori": tillegg.findtext("k:kategori", namespaces=NS),
            "grunnlag": tillegg.findtext("k:tilleggskategori", namespaces=NS),
            "tekst": kode.findtext("k:beskrivelse/k:spraakTekst/k:tekst", namespaces=NS) or "",
        }
    return koder


def _samlet(rot: Path, navn: str) -> dict[str, dict]:
    """Unionen av kodene for alle år. Stopper hvis en kode har byttet kategori mellom år."""
    samlet: dict[str, dict] = {}
    for aar in AAR:
        for kode, verdi in _les(rot, aar, navn).items():
            forrige = samlet.get(kode)
            if forrige and (forrige["kategori"], forrige["grunnlag"]) != (
                verdi["kategori"],
                verdi["grunnlag"],
            ):
                raise SystemExit(f"{navn}: {kode} har ulik kategori i {AAR}, må håndteres per år.")
            samlet[kode] = verdi
    return dict(sorted(samlet.items()))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    rot = Path(sys.argv[1])
    permanente = "\n".join(
        f"    {kode!r}: ({v['kategori']!r}, {v['tekst']!r}),"
        for kode, v in _samlet(rot, "permanentForskjellstype").items()
    )
    midlertidige = "\n".join(
        f"    {kode!r}: ({v['kategori']!r}, {v['grunnlag']!r}, {v['tekst']!r}),"
        for kode, v in _samlet(rot, "midlertidigForskjellstype").items()
    )
    UT.write_text(
        HODE.format(
            aar=" og ".join(str(a) for a in AAR), permanente=permanente, midlertidige=midlertidige
        ),
        encoding="utf-8",
    )
    # Samme formatering som resten av koden, så en ny kjøring ikke gir støy i diffen.
    # Fast kommando og en sti skriptet selv har skrevet, ingen inndata utenfra.
    subprocess.run(  # noqa: S603
        [sys.executable, "-m", "ruff", "format", "-q", str(UT)], check=True
    )
    print(f"Skrev {UT}")


if __name__ == "__main__":
    main()
