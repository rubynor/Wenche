"""
Permanente og midlertidige forskjeller ført i config-en (skattemelding-seksjonen).

Wenche utleder selv skattekostnad, utbytte og aksjegevinst etter fritaksmetoden. Alt annet
som gjør at skattemessig resultat avviker fra årsresultatet måtte tidligere utelates, og da
ble skattemessig resultat feil for et selskap med for eksempel skattefri rente på
tilbakebetalt skatt eller utsatt skatt som reverseres.

Testene dekker:
  1. Skatteberegningen tar med tillegg, fradrag og endring i midlertidige forskjeller, med
     samme regnestykke som Skatteetaten.
  2. Fortegnsreglene for midlertidige forskjeller følger kodelisten.
  3. Næringsspesifikasjonen fører forskjellene i XSD-rekkefølgen, og XML-en er gyldig.
  4. Leseren avviser ukjente koder, koder Wenche utleder selv, duplikater og feil form.
  5. Bakoverkompatibilitet: uten feltene er alt som før.
"""

from pathlib import Path
from xml.etree.ElementTree import fromstring

import pytest

import wenche
from wenche import skattemelding as sm
from wenche.feil import KonfigFeil
from wenche.forskjellskoder import MIDLERTIDIGE, PERMANENTE
from wenche.models import (
    MidlertidigForskjell,
    PermanentForskjell,
    SkattemeldingKonfig,
)
from wenche.naeringsspesifikasjon_xml import generer_naeringsspesifikasjon
from wenche.skatteberegning import (
    UTLEDEDE_PERMANENTE,
    andre_permanente_forskjeller,
    beregn_skatt,
    endring_i_midlertidige_forskjeller,
    forskjellsverdi,
)

_NS = "{urn:no:skatteetaten:fastsetting:formueinntekt:naeringsspesifikasjon:ekstern:v6}"
_PARTSNUMMER = 123456789
_FORSKJELL = f"{_NS}forskjellMellomRegnskapsmessigOgSkattemessigVerdi"

_RENTE = "renteinntektPaaTilbakebetaltSkatt"  # fradrag
_KOSTNAD = "ikkeFradragsberettigetKostnad"  # tillegg
_DRIFTSMIDDEL = "driftsmiddelOgGoodwill"  # tillegg, regnskapsmessig og skattemessig verdi


def _kode(kategori: str, grunnlag: str | None) -> str:
    """En kode fra kodelisten med gitt kategori og verdigrunnlag."""
    return next(k for k, v in MIDLERTIDIGE.items() if (v[0], v[1]) == (kategori, grunnlag))


def _beloep(element, sti: str) -> float:
    return float(element.find(f"{_NS}{sti}/{_NS}beloep/{_NS}beloep").text)


def _root(regnskap, konfig):
    return fromstring(generer_naeringsspesifikasjon(regnskap, _PARTSNUMMER, konfig))


class TestKodelisten:
    def test_kodene_brukt_i_testene_finnes(self):
        assert PERMANENTE[_RENTE][0] == "fradrag"
        assert PERMANENTE[_KOSTNAD][0] == "tillegg"
        assert MIDLERTIDIGE[_DRIFTSMIDDEL][:2] == ("tillegg", "regnskapsmessigOgSkattemessig")

    def test_utledede_koder_er_i_kodelisten(self):
        assert UTLEDEDE_PERMANENTE <= set(PERMANENTE)

    def test_bare_kjente_kategorier(self):
        assert {v[0] for v in PERMANENTE.values()} == {"tillegg", "fradrag"}
        assert {v[0] for v in MIDLERTIDIGE.values()} == {"tillegg", "fradrag"}


class TestSkatteberegning:
    def test_uten_forskjeller_er_alt_som_foer(self, regnskap_med_skattekostnad):
        b = beregn_skatt(regnskap_med_skattekostnad.resultatregnskap, SkattemeldingKonfig())
        assert b.skattepliktig_inntekt_brutto == 50000
        assert b.andre_permanente_tillegg == 0
        assert b.andre_permanente_fradrag == 0
        assert b.endring_midlertidige_forskjeller == 0

    def test_fradrag_reduserer_inntekten(self, regnskap_med_skattekostnad):
        konfig = SkattemeldingKonfig(permanente_forskjeller=[PermanentForskjell(_RENTE, 466)])
        b = beregn_skatt(regnskap_med_skattekostnad.resultatregnskap, konfig)
        assert b.skattepliktig_inntekt_brutto == 50000 - 466
        assert b.andre_permanente_fradrag == 466

    def test_tillegg_oeker_inntekten(self, regnskap_med_skattekostnad):
        konfig = SkattemeldingKonfig(permanente_forskjeller=[PermanentForskjell(_KOSTNAD, 2500)])
        b = beregn_skatt(regnskap_med_skattekostnad.resultatregnskap, konfig)
        assert b.skattepliktig_inntekt_brutto == 50000 + 2500
        assert b.andre_permanente_tillegg == 2500

    def test_summerer_tillegg_og_fradrag_hver_for_seg(self):
        konfig = SkattemeldingKonfig(
            permanente_forskjeller=[
                PermanentForskjell(_RENTE, 466),
                PermanentForskjell(_KOSTNAD, 2500),
                PermanentForskjell("annetInntektsfradrag", 100),
            ]
        )
        assert andre_permanente_forskjeller(konfig) == (2500, 566)

    def test_reversert_midlertidig_forskjell_oeker_inntekten(self, regnskap_med_skattekostnad):
        """Forskjell på 24 105,50 året før og 0 i år: hele beløpet kommer til inntekt."""
        konfig = SkattemeldingKonfig(
            midlertidige_forskjeller=[
                MidlertidigForskjell(_DRIFTSMIDDEL, skattemessig_verdi_forrige_aar=-24105.5)
            ]
        )
        b = beregn_skatt(regnskap_med_skattekostnad.resultatregnskap, konfig)
        assert b.endring_midlertidige_forskjeller == 24105.5
        assert b.skattepliktig_inntekt_brutto == 50000 + 24105.5

    def test_underskudd_med_alle_typer(self, eksempel_regnskap):
        """Årsresultat -5 500: -5 500 + 2 500 - 466 + 1 000 = -2 466 til fremføring."""
        konfig = SkattemeldingKonfig(
            permanente_forskjeller=[
                PermanentForskjell(_RENTE, 466),
                PermanentForskjell(_KOSTNAD, 2500),
            ],
            midlertidige_forskjeller=[
                MidlertidigForskjell(
                    _DRIFTSMIDDEL,
                    regnskapsmessig_verdi=10000,
                    skattemessig_verdi=9000,
                    regnskapsmessig_verdi_forrige_aar=12000,
                    skattemessig_verdi_forrige_aar=10000,
                )
            ],
        )
        b = beregn_skatt(eksempel_regnskap.resultatregnskap, konfig)
        assert b.skattepliktig_inntekt_brutto == -2466
        assert b.nytt_underskudd == 2466
        assert b.beregnet_skatt == 0


class TestFortegnForMidlertidigeForskjeller:
    """Samme regler som Skatteetatens MidlertidigeForskjellerBeregning."""

    def test_tillegg_begge_verdier(self):
        f = MidlertidigForskjell(
            _kode("tillegg", "regnskapsmessigOgSkattemessig"),
            regnskapsmessig_verdi=100,
            skattemessig_verdi=60,
            regnskapsmessig_verdi_forrige_aar=80,
            skattemessig_verdi_forrige_aar=70,
        )
        assert forskjellsverdi(f) == 40
        assert forskjellsverdi(f, forrige_aar=True) == 10

    def test_fradrag_begge_verdier_har_motsatt_fortegn(self):
        f = MidlertidigForskjell(
            _kode("fradrag", "regnskapsmessigOgSkattemessig"),
            regnskapsmessig_verdi=100,
            skattemessig_verdi=60,
        )
        assert forskjellsverdi(f) == -40

    def test_bare_regnskapsmessig_verdi(self):
        tillegg = MidlertidigForskjell(
            _kode("tillegg", "regnskapsmessig"), regnskapsmessig_verdi=100, skattemessig_verdi=60
        )
        fradrag = MidlertidigForskjell(
            _kode("fradrag", "regnskapsmessig"), regnskapsmessig_verdi=100, skattemessig_verdi=60
        )
        assert forskjellsverdi(tillegg) == 100
        assert forskjellsverdi(fradrag) == -100

    def test_bare_skattemessig_verdi(self):
        kode = next(k for k, v in MIDLERTIDIGE.items() if v[1] == "skattemessig")
        f = MidlertidigForskjell(kode, regnskapsmessig_verdi=100, skattemessig_verdi=60)
        fortegn = 1 if MIDLERTIDIGE[kode][0] == "tillegg" else -1
        assert forskjellsverdi(f) == fortegn * 60

    def test_endring_er_fjoraarets_minus_aarets(self):
        konfig = SkattemeldingKonfig(
            midlertidige_forskjeller=[
                MidlertidigForskjell(
                    _DRIFTSMIDDEL,
                    regnskapsmessig_verdi=100,
                    skattemessig_verdi=60,
                    regnskapsmessig_verdi_forrige_aar=80,
                    skattemessig_verdi_forrige_aar=70,
                )
            ]
        )
        # Forskjellen vokste fra 10 til 40, så inntekten reduseres med 30.
        assert endring_i_midlertidige_forskjeller(konfig) == -30


class TestNaeringsspesifikasjon:
    @pytest.fixture
    def konfig(self):
        return SkattemeldingKonfig(
            permanente_forskjeller=[
                PermanentForskjell(_RENTE, 466),
                PermanentForskjell(_KOSTNAD, 2500),
            ],
            midlertidige_forskjeller=[
                MidlertidigForskjell(_DRIFTSMIDDEL, skattemessig_verdi_forrige_aar=-24105.5)
            ],
        )

    def test_foerer_forskjellene_sammen_med_de_utledede(self, regnskap_med_skattekostnad, konfig):
        forskjell = _root(regnskap_med_skattekostnad, konfig).find(_FORSKJELL)
        permanente = {
            el.find(f"{_NS}id").text: _beloep(el, "beloep")
            for el in forskjell.findall(f"{_NS}permanentForskjell")
        }
        assert permanente == {"positivSkattekostnad": 11000, _KOSTNAD: 2500, _RENTE: 466}
        assert _beloep(forskjell, "sumTilleggINaeringsinntekt") == 13500
        assert _beloep(forskjell, "sumFradragINaeringsinntekt") == 466

    def test_midlertidig_forskjell_utelater_verdier_som_er_null(
        self, regnskap_med_skattekostnad, konfig
    ):
        forskjell = _root(regnskap_med_skattekostnad, konfig).find(_FORSKJELL)
        (midlertidig,) = forskjell.findall(f"{_NS}midlertidigForskjell")
        assert midlertidig.find(f"{_NS}id").text == _DRIFTSMIDDEL
        assert [el.tag.removeprefix(_NS) for el in midlertidig] == [
            "id",
            "midlertidigForskjellstype",
            "skattemessigVerdiForrigeInntektsaar",
        ]
        # Beløp i næringsspesifikasjonen rundes til hele kroner.
        assert _beloep(forskjell, "sumEndringIMidlertidigForskjell") == 24106

    def test_invarianten_skatteetaten_kryssjekker(self, regnskap_med_skattekostnad, konfig):
        """årsresultat + tillegg - fradrag + endring i midlertidige == skattemessig resultat."""
        root = _root(regnskap_med_skattekostnad, konfig)
        forskjell = root.find(_FORSKJELL)
        aarsresultat = _beloep(root.find(f"{_NS}resultatregnskap"), "aarsresultat")
        skattemessig = _beloep(root.find(f"{_NS}beregnetNaeringsinntekt"), "skattemessigResultat")
        utledet = (
            aarsresultat
            + _beloep(forskjell, "sumTilleggINaeringsinntekt")
            - _beloep(forskjell, "sumFradragINaeringsinntekt")
            + _beloep(forskjell, "sumEndringIMidlertidigForskjell")
        )
        assert aarsresultat == 39000
        assert skattemessig == pytest.approx(utledet, abs=1)
        assert skattemessig == pytest.approx(50000 + 2500 - 466 + 24105.5, abs=1)

    def test_bare_midlertidig_forskjell_gir_seksjonen(self, eksempel_regnskap):
        """Uten skattekostnad og permanente forskjeller må seksjonen likevel føres."""
        konfig = SkattemeldingKonfig(
            midlertidige_forskjeller=[
                MidlertidigForskjell(
                    _DRIFTSMIDDEL, regnskapsmessig_verdi=5000, skattemessig_verdi=4000
                )
            ]
        )
        forskjell = _root(eksempel_regnskap, konfig).find(_FORSKJELL)
        assert forskjell is not None
        assert forskjell.find(f"{_NS}sumTilleggINaeringsinntekt") is None
        assert _beloep(forskjell, "sumEndringIMidlertidigForskjell") == -1000

    def test_uten_forskjeller_er_xml_uendret(self, eksempel_regnskap):
        uten = generer_naeringsspesifikasjon(eksempel_regnskap, _PARTSNUMMER)
        med_tomme = generer_naeringsspesifikasjon(
            eksempel_regnskap,
            _PARTSNUMMER,
            SkattemeldingKonfig(permanente_forskjeller=[], midlertidige_forskjeller=[]),
        )
        assert uten == med_tomme
        assert b"midlertidigForskjell" not in uten

    def test_xml_er_gyldig_mot_xsd(self, regnskap_med_skattekostnad, konfig):
        etree = pytest.importorskip("lxml.etree")
        xsd = Path(wenche.__file__).parent / "xsd" / "naeringsspesifikasjon_v6_ekstern.xsd"
        schema = etree.XMLSchema(etree.parse(str(xsd)))
        xml = generer_naeringsspesifikasjon(regnskap_med_skattekostnad, _PARTSNUMMER, konfig)
        assert schema.validate(etree.fromstring(xml)), schema.error_log


class TestLeser:
    def _les(self, **skattemelding):
        return sm._les_skattekonfig({"skattemelding": skattemelding})

    def test_leser_begge_listene(self):
        konfig = self._les(
            permanente_forskjeller=[{"type": _RENTE, "beloep": 466}],
            midlertidige_forskjeller=[
                {"type": _DRIFTSMIDDEL, "skattemessig_verdi_forrige_aar": "-24105.5"}
            ],
        )
        assert konfig.permanente_forskjeller == [PermanentForskjell(_RENTE, 466.0)]
        assert konfig.midlertidige_forskjeller == [
            MidlertidigForskjell(_DRIFTSMIDDEL, skattemessig_verdi_forrige_aar=-24105.5)
        ]

    def test_utelatt_og_tom_gir_tomme_lister(self):
        assert self._les().permanente_forskjeller == []
        assert self._les(permanente_forskjeller=None).permanente_forskjeller == []
        assert self._les(midlertidige_forskjeller="").midlertidige_forskjeller == []

    def test_negativt_beloep_er_tillatt(self):
        """Skatteetaten godtar negativt beløp, for eksempel en negativ gevinst."""
        konfig = self._les(permanente_forskjeller=[{"type": _RENTE, "beloep": -100}])
        assert andre_permanente_forskjeller(konfig) == (0, -100)

    @pytest.mark.parametrize("kode", sorted(UTLEDEDE_PERMANENTE))
    def test_avviser_koder_wenche_utleder_selv(self, kode):
        with pytest.raises(KonfigFeil, match="regner ut selv"):
            self._les(permanente_forskjeller=[{"type": kode, "beloep": 1}])

    @pytest.mark.parametrize("felt", ["permanente_forskjeller", "midlertidige_forskjeller"])
    def test_avviser_ukjent_kode(self, felt):
        with pytest.raises(KonfigFeil, match="ukjent type 'finnesIkke'"):
            self._les(**{felt: [{"type": "finnesIkke", "beloep": 1}]})

    @pytest.mark.parametrize(
        ("felt", "kode"),
        [("permanente_forskjeller", _RENTE), ("midlertidige_forskjeller", _DRIFTSMIDDEL)],
    )
    def test_avviser_duplikat(self, felt, kode):
        with pytest.raises(KonfigFeil, match="står flere ganger"):
            self._les(**{felt: [{"type": kode, "beloep": 1}, {"type": kode, "beloep": 2}]})

    @pytest.mark.parametrize("felt", ["permanente_forskjeller", "midlertidige_forskjeller"])
    def test_avviser_feil_form(self, felt):
        with pytest.raises(KonfigFeil, match="må være en liste"):
            self._les(**{felt: {"type": _RENTE}})
        with pytest.raises(KonfigFeil, match="må være et objekt"):
            self._les(**{felt: ["tekst"]})

    def test_permanent_forskjell_maa_ha_beloep(self):
        with pytest.raises(KonfigFeil, match="mangler beløp"):
            self._les(permanente_forskjeller=[{"type": _RENTE}])

    def test_beloep_maa_vaere_tall(self):
        with pytest.raises(KonfigFeil, match="må være et tall"):
            self._les(permanente_forskjeller=[{"type": _RENTE, "beloep": "mye"}])
        with pytest.raises(KonfigFeil, match="må være et tall"):
            self._les(
                midlertidige_forskjeller=[{"type": _DRIFTSMIDDEL, "skattemessig_verdi": "mye"}]
            )

    def test_avviser_midlertidig_kode_uten_verdigrunnlag(self):
        kode = _kode("tillegg", None)
        with pytest.raises(KonfigFeil, match="støttes ikke"):
            self._les(midlertidige_forskjeller=[{"type": kode}])
