"""
Enhetstester for wenche.systembruker på HTTP-nivå (Altinn mocket via httpx.get).

Hovedpoeng: hent_systembrukere må følge pagineringen (`links.next`). Uten det ble bare de
første 50 systembrukerne sett, så kunde nr. 51+ ble usynlig for AlreadyApproved-sjekken og
fikk AUTH-00004 ved ny tilkobling (regresjonen som traff org 917576661).
"""

from unittest.mock import MagicMock, patch

import httpx
import pytest

from wenche import systembruker as sb
from wenche.feil import KonfigFeil


def _resp(json_data):
    resp = MagicMock(spec=httpx.Response)
    resp.raise_for_status.return_value = None
    resp.json.return_value = json_data
    return resp


@patch("wenche.systembruker.httpx.get")
def test_hent_systembrukere_foelger_paginering(mock_get):
    """To sider (50 + 4) via links.next slås sammen til alle 54."""
    side1 = {
        "data": [{"reporteeOrgNo": f"{i:09d}"} for i in range(50)],
        "links": {"next": "https://platform.altinn.no/.../bysystem/x?token=SIDE2"},
    }
    side2 = {
        "data": [{"reporteeOrgNo": "917576661"}]
        + [{"reporteeOrgNo": f"{i:09d}"} for i in range(3)],
        "links": {},
    }
    mock_get.side_effect = [_resp(side1), _resp(side2)]

    brukere = sb.hent_systembrukere("token", "922020523")

    assert len(brukere) == 54
    assert any(b["reporteeOrgNo"] == "917576661" for b in brukere)
    # Side 2 ble hentet fra den absolutte next-lenken, ikke det opprinnelige endepunktet.
    assert mock_get.call_count == 2
    assert mock_get.call_args_list[1].args[0].endswith("token=SIDE2")


@patch("wenche.systembruker.httpx.get")
def test_hent_systembrukere_enkelt_side_uten_next(mock_get):
    """Én side (tom links) gir bare den siden, uten ekstra kall."""
    mock_get.return_value = _resp({"data": [{"reporteeOrgNo": "314273818"}], "links": {}})

    brukere = sb.hent_systembrukere("token", "922020523")

    assert brukere == [{"reporteeOrgNo": "314273818"}]
    assert mock_get.call_count == 1


@patch("wenche.systembruker.httpx.get")
def test_hent_systembrukere_flat_liste_uten_wrapper(mock_get):
    """Defensivt: et uventet flatt liste-svar returneres som det er."""
    mock_get.return_value = _resp([{"reporteeOrgNo": "314273818"}])

    assert sb.hent_systembrukere("token", "922020523") == [{"reporteeOrgNo": "314273818"}]


# --- Systemnavn, tittel og beskrivelse fra oppsettet ---

_VARIABLER = [
    f"{navn}{ende}"
    for navn in (
        "WENCHE_SYSTEM_NAVN",
        "WENCHE_SYSTEM_TITTEL",
        "WENCHE_SYSTEM_BESKRIVELSE",
        "WENCHE_SYSTEM_RETURADRESSER",
    )
    for ende in ("", "_TEST", "_PROD")
]


@pytest.fixture
def rent_oppsett(monkeypatch):
    """Ingen WENCHE_SYSTEM_*-variabler fra utviklerens eget miljø."""
    for variabel in _VARIABLER:
        monkeypatch.delenv(variabel, raising=False)
    monkeypatch.setenv("WENCHE_ENV", "test")
    return monkeypatch


def test_standard_er_wenches_eget_system(rent_oppsett):
    """Uten oppsett er system-ID-en, navnet og beskrivelsen som før."""
    payload = sb._bygg_system_payload("922020523", "klient")

    assert sb.system_id("922020523") == "922020523_wenche2"
    assert payload["id"] == "922020523_wenche2"
    assert payload["name"] == {"nb": "Wenche", "nn": "Wenche", "en": "Wenche"}
    assert payload["description"]["nn"].startswith("Enkel innsending av årsrekneskap")


def test_eget_systemnavn_og_egen_tittel(rent_oppsett):
    """En leverandør med eget navn får egen system-ID, og kunden ser leverandørens navn."""
    rent_oppsett.setenv("WENCHE_SYSTEM_NAVN", "haas")
    rent_oppsett.setenv("WENCHE_SYSTEM_TITTEL", "HaaS")
    rent_oppsett.setenv("WENCHE_SYSTEM_BESKRIVELSE", "Regnskap for holdingselskap.")

    payload = sb._bygg_system_payload("997444345", "klient")

    assert payload["id"] == "997444345_haas"
    assert payload["name"] == {"nb": "HaaS", "nn": "HaaS", "en": "HaaS"}
    assert set(payload["description"].values()) == {"Regnskap for holdingselskap."}


def test_miljoendelsen_gaar_foran(rent_oppsett):
    """Test og prod kan ha hvert sitt system, slik Maskinporten-variablene har."""
    rent_oppsett.setenv("WENCHE_SYSTEM_NAVN", "haas")
    rent_oppsett.setenv("WENCHE_SYSTEM_NAVN_TEST", "rubynor_haas")

    assert sb.system_id("997444345") == "997444345_rubynor_haas"

    rent_oppsett.setenv("WENCHE_ENV", "prod")
    assert sb.system_id("997444345") == "997444345_haas"


def test_ugyldig_systemnavn_avvises(rent_oppsett):
    """Mellomrom og skråstrek ville gitt en ugyldig system-ID og en ødelagt adresse."""
    rent_oppsett.setenv("WENCHE_SYSTEM_NAVN", "mitt system/2")

    with pytest.raises(KonfigFeil) as feil:
        sb.system_id("997444345")

    assert feil.value.felt == "WENCHE_SYSTEM_NAVN"


def test_returadresser_registreres_paa_systemet(rent_oppsett):
    """Altinn sender bare kunden tilbake til adresser som er registrert på systemet."""
    assert sb._bygg_system_payload("997444345", "klient")["allowedRedirectUrls"] == []

    rent_oppsett.setenv(
        "WENCHE_SYSTEM_RETURADRESSER", "https://haas.no/tilbake, https://test.haas.no/tilbake"
    )
    payload = sb._bygg_system_payload("997444345", "klient")
    assert payload["allowedRedirectUrls"] == [
        "https://haas.no/tilbake",
        "https://test.haas.no/tilbake",
    ]

    rent_oppsett.setenv("WENCHE_SYSTEM_RETURADRESSER_TEST", "https://test.haas.no/tilbake")
    assert sb.system_returadresser() == ["https://test.haas.no/tilbake"]


def test_returadresse_uten_https_avvises(rent_oppsett):
    """Altinn avviser hele registreringen hvis én adresse ikke har https (AUTH.VLD-00005)."""
    rent_oppsett.setenv(
        "WENCHE_SYSTEM_RETURADRESSER", "https://haas.no/tilbake,http://localhost:8000/tilbake"
    )

    with pytest.raises(KonfigFeil) as feil:
        sb.system_returadresser()

    assert feil.value.felt == "WENCHE_SYSTEM_RETURADRESSER"


@patch("wenche.systembruker.httpx.post")
def test_foresporselen_bruker_systemnavn_og_tittel(mock_post, rent_oppsett):
    """Forespørselen kunden godkjenner, peker på samme system og viser samme navn."""
    rent_oppsett.setenv("WENCHE_SYSTEM_NAVN", "haas")
    rent_oppsett.setenv("WENCHE_SYSTEM_TITTEL", "HaaS")
    svar = _resp({"id": "abc", "status": "New", "confirmUrl": "https://altinn.example/godkjenn"})
    svar.is_success = True
    mock_post.return_value = svar

    sb.opprett_forespoersel("token", "997444345", "314174755")

    sendt = mock_post.call_args.kwargs["json"]
    assert sendt["systemId"] == "997444345_haas"
    assert sendt["integrationTitle"] == "HaaS"
