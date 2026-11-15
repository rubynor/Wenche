"""
Skatteberegning for AS (RF-1028).

Egen modul fordi tallene trengs på tre steder som ellers ikke skal kjenne hverandre:
visningen i skattemelding.py, næringsspesifikasjonens permanente forskjeller, og
forslaget til skattekostnad-feltet i skjemaet. Én implementasjon, ellers ville de
kunne drifte fra hverandre, og et sprik her gir en innsending Skatteetaten avviser.

Modulen har bare modeller som avhengighet, aldri XML-generatorer eller lesere, slik at
den kan importeres fra alle tre uten sykel.
"""

import math
from dataclasses import dataclass

from wenche.forskjellskoder import MIDLERTIDIGE, PERMANENTE
from wenche.models import MidlertidigForskjell, Resultatregnskap, SkattemeldingKonfig

SKATTESATS = 0.22  # 22 % selskapsskatt

# Utbytte er helt fritatt bare når mottakeren eier MER enn ni tideler av aksjene (sktl. § 2-38
# sjette ledd, jf. konsernvilkåret i § 10-4). Nøyaktig 90 % gir altså 3 %-sjablonen.
GRENSE_FULLT_UTBYTTEFRITAK = 90


# Permanente forskjeller Wenche utleder selv fra regnskapet (se _permanente_forskjeller i
# naeringsspesifikasjon_xml). De kan ikke også føres i config-en, for da ville de telt dobbelt.
UTLEDEDE_PERMANENTE = frozenset(
    {
        "positivSkattekostnad",
        "negativSkattekostnad",
        "tilbakefoeringAvInntektsfoertUtbytte",
        "skattepliktigDelAvUtbytterOgUtdelinger",
        "regnskapsmessigGevinstVedRealisasjonAvFinansielleInstrumenter",
        "regnskapsmessigTapVedRealisasjonAvFinansielleInstrumenter",
    }
)


def forskjellsverdi(forskjell: MidlertidigForskjell, forrige_aar: bool = False) -> float:
    """
    Den midlertidige forskjellen for én forskjellstype, i år eller året før.

    Følger Skatteetatens beregning: koden avgjør om forskjellen regnes fra begge verdiene,
    bare den regnskapsmessige eller bare den skattemessige, og en fradragskode får motsatt
    fortegn av en tilleggskode. For den vanlige typen (regnskapsmessig og skattemessig verdi,
    tillegg) er forskjellen regnskapsmessig verdi minus skattemessig verdi.
    """
    kategori, grunnlag, _ = MIDLERTIDIGE[forskjell.type]
    if forrige_aar:
        regnskap = forskjell.regnskapsmessig_verdi_forrige_aar
        skatt = forskjell.skattemessig_verdi_forrige_aar
    else:
        regnskap = forskjell.regnskapsmessig_verdi
        skatt = forskjell.skattemessig_verdi
    if grunnlag == "regnskapsmessig":
        verdi = regnskap
    elif grunnlag == "skattemessig":
        verdi = skatt
    else:
        verdi = regnskap - skatt
    return verdi if kategori == "tillegg" else -verdi


def endring_i_midlertidige_forskjeller(konfig: SkattemeldingKonfig) -> float:
    """
    Sum endring i midlertidige forskjeller: forskjellen året før minus forskjellen i år.

    En forskjell som blir mindre i løpet av året øker skattemessig resultat, en som blir
    større reduserer det. Samme formel som Skatteetaten bruker for
    sumEndringIMidlertidigForskjell.
    """
    return round(
        sum(
            forskjellsverdi(f, forrige_aar=True) - forskjellsverdi(f)
            for f in konfig.midlertidige_forskjeller
        ),
        2,
    )


def andre_permanente_forskjeller(konfig: SkattemeldingKonfig) -> tuple[float, float]:
    """(tillegg, fradrag) for de permanente forskjellene som er ført i config-en."""
    tillegg = sum(
        f.beloep for f in konfig.permanente_forskjeller if PERMANENTE[f.type][0] == "tillegg"
    )
    fradrag = sum(
        f.beloep for f in konfig.permanente_forskjeller if PERMANENTE[f.type][0] == "fradrag"
    )
    return round(tillegg, 2), round(fradrag, 2)


def har_fullt_utbyttefritak(konfig: SkattemeldingKonfig) -> bool:
    """True når utbyttet er helt fritatt, uten 3 %-sjablon. Eneste sted grensen avgjøres."""
    return konfig.eierandel_for_fritaksmetoden > GRENSE_FULLT_UTBYTTEFRITAK


@dataclass(frozen=True)
class Skatteberegning:
    """Resultatet av skatteberegningen (RF-1028). Alle beløp i kroner."""

    utbytte: float  # Mottatt utbytte i alt, før fritaksmetoden
    fritatt_utbytte: float  # Del av utbyttet som er skattefritt
    skattepliktig_utbytte: float  # Del av utbyttet som er skattepliktig (3 %-sjablon)
    skattepliktig_inntekt_brutto: float  # Før fradrag for fremført underskudd
    fradrag_underskudd: float  # Anvendt fremført underskudd
    skattepliktig_inntekt_netto: float  # Grunnlaget for skatten
    nytt_underskudd: float  # Underskudd til fremføring neste år
    beregnet_skatt: float  # 22 % av netto skattepliktig inntekt, avrundet opp
    # Gevinst og tap ved realisasjon av aksjer som fritaksmetoden holder utenfor
    # skattegrunnlaget (sktl. § 2-38). Står sist med standardverdi, så eksisterende
    # kallsteder som bygger Skatteberegning selv ikke knekker.
    fritatt_gevinst_aksjer: float = 0.0  # Gevinst som er skattefri
    ikke_fradragsberettiget_tap_aksjer: float = 0.0  # Tap som ikke gir fradrag
    # Forskjeller ført i config-en (skattemelding.permanente_forskjeller og
    # skattemelding.midlertidige_forskjeller), utover dem Wenche utleder selv.
    andre_permanente_tillegg: float = 0.0
    andre_permanente_fradrag: float = 0.0
    endring_midlertidige_forskjeller: float = 0.0


def beregn_skatt(r: Resultatregnskap, konfig: SkattemeldingKonfig) -> Skatteberegning:
    """
    Beregner selskapsskatten for inntektsåret (RF-1028).

    Skilt ut fra generer() fordi tallet trengs på flere steder: i visningen, som
    forslag til skattekostnad-feltet i skjemaet, og i kontrollen av at ført
    skattekostnad stemmer med beregningen. Én implementasjon, ellers ville
    forslaget og visningen kunne drifte fra hverandre.

    Tar resultatregnskapet, ikke hele årsregnskapet, slik at forslaget kan hentes
    fra et skjema der selskapsopplysningene ennå ikke er fylt ut.

    Merk at beregningen ikke er skattekostnaden i regnskapsmessig forstand: den
    beregner ikke utsatt skatt, og skattekostnaden føres av brukeren (Wenche er
    et innsendingsverktøy, ikke en regnskapsfører). Se skattekostnad-feltet i
    Resultatregnskap. Permanente og midlertidige forskjeller som er ført i
    skattemelding-seksjonen av config-en tas med i den skattepliktige inntekten.
    """
    # Fritaksmetoden (sktl. § 2-38): utbytte fra kvalifiserende selskaper er skattefritt.
    # Ved eierandel på 90 % eller lavere gjelder sjablonregelen (§ 2-38 sjette ledd): 3 % er
    # skattepliktig. Ved eierandel over 90 % er hele utbyttet fritatt (0 % skattepliktig).
    # Merk: dette er basert på faglig vurdering — sjekk alltid mot gjeldende regelverk.
    #
    # Fullt fritak forutsetter konsern (mer enn 90 %), så det kan bare gjelde utbytte fra
    # datterselskap. Utbytte fra andre aksjer får alltid sjablonen, også når utbyttet fra
    # datterselskapet er helt fritatt. Uten utbytte fra andre aksjer er regnestykket som før.
    utbytte = r.finansposter.sum_utbytte
    skattepliktig_utbytte: float
    fritatt_utbytte: float
    if konfig.anvend_fritaksmetoden and utbytte > 0:
        if har_fullt_utbyttefritak(konfig):
            grunnlag_sjablon = r.finansposter.utbytte_fra_andre_aksjer
        else:
            grunnlag_sjablon = utbytte
        skattepliktig_utbytte = math.ceil(grunnlag_sjablon * 0.03) if grunnlag_sjablon else 0
        fritatt_utbytte = utbytte - skattepliktig_utbytte
    else:
        skattepliktig_utbytte = utbytte
        fritatt_utbytte = 0

    # Gevinst ved realisasjon av aksjer innenfor fritaksmetoden er skattefri, og tap gir ikke
    # fradrag (sktl. § 2-38). Sjablonregelen på 3 % gjelder bare utbytte (§ 2-38 sjette
    # ledd), ikke gevinst, så hele gevinsten er fritatt uansett eierandel. Feltene er ment
    # for norske aksjer: aksjer i selskap i lavskatteland utenfor EØS, og fondsandeler med
    # renteandel, er ikke (fullt ut) omfattet, og brukeren må da føre beløpet som andre
    # finansinntekter eller andre finanskostnader.
    gevinst = r.finansposter.gevinst_ved_realisasjon_av_aksjer
    tap = r.finansposter.tap_ved_realisasjon_av_aksjer
    fritatt_gevinst = gevinst if konfig.anvend_fritaksmetoden and gevinst > 0 else 0
    ikke_fradragsberettiget_tap = tap if konfig.anvend_fritaksmetoden and tap > 0 else 0

    # Skattepliktig inntekt før underskuddsfradrag. Grunnlaget er postene før
    # skatt: skattekostnaden er ikke fradragsberettiget (sktl. § 6-1).
    skattepliktig_inntekt_brutto = (
        r.driftsresultat
        + skattepliktig_utbytte
        + r.finansposter.andre_finansinntekter
        + gevinst
        - fritatt_gevinst
        - (r.finansposter.sum_kostnader - ikke_fradragsberettiget_tap)
    )

    # Forskjeller brukeren har ført selv. Samme regnestykke som Skatteetaten:
    # årsresultat + tillegg - fradrag + endring i midlertidige forskjeller.
    andre_tillegg, andre_fradrag = andre_permanente_forskjeller(konfig)
    endring_midlertidige = endring_i_midlertidige_forskjeller(konfig)
    skattepliktig_inntekt_brutto += andre_tillegg - andre_fradrag + endring_midlertidige

    # Fradrag for fremførbart underskudd (kun hvis positiv inntekt)
    if skattepliktig_inntekt_brutto > 0 and konfig.underskudd_til_fremfoering > 0:
        fradrag_underskudd = min(konfig.underskudd_til_fremfoering, skattepliktig_inntekt_brutto)
    else:
        fradrag_underskudd = 0

    skattepliktig_inntekt_netto = skattepliktig_inntekt_brutto - fradrag_underskudd

    # Underskudd til fremføring neste år
    if skattepliktig_inntekt_brutto < 0:
        nytt_underskudd = konfig.underskudd_til_fremfoering + abs(skattepliktig_inntekt_brutto)
    else:
        nytt_underskudd = konfig.underskudd_til_fremfoering - fradrag_underskudd

    # Beregnet skatt
    if skattepliktig_inntekt_netto > 0:
        beregnet_skatt = math.ceil(skattepliktig_inntekt_netto * SKATTESATS)
    else:
        beregnet_skatt = 0

    return Skatteberegning(
        utbytte=utbytte,
        fritatt_utbytte=fritatt_utbytte,
        skattepliktig_utbytte=skattepliktig_utbytte,
        skattepliktig_inntekt_brutto=skattepliktig_inntekt_brutto,
        fradrag_underskudd=fradrag_underskudd,
        skattepliktig_inntekt_netto=skattepliktig_inntekt_netto,
        nytt_underskudd=nytt_underskudd,
        beregnet_skatt=beregnet_skatt,
        fritatt_gevinst_aksjer=fritatt_gevinst,
        ikke_fradragsberettiget_tap_aksjer=ikke_fradragsberettiget_tap,
        andre_permanente_tillegg=andre_tillegg,
        andre_permanente_fradrag=andre_fradrag,
        endring_midlertidige_forskjeller=endring_midlertidige,
    )
