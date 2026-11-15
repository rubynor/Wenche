"""
Skatteetatens kodelister for permanente og midlertidige forskjeller.

GENERERT av scripts/generer_forskjellskoder.py fra kodelistene i
github.com/Skatteetaten/skattemeldingen (Apache-2.0). Ikke rediger for hånd.

Gjelder virksomhetstypen oevrigSelskap, for inntektsårene 2025 og 2026. Kategorien avgjør
fortegnet i beregningen av skattemessig resultat:

    skattemessig resultat = årsresultat + sum tillegg - sum fradrag
                            + sum endring i midlertidige forskjeller
"""

# Kode -> (kategori, visningsnavn). Kategori er "tillegg" eller "fradrag".
PERMANENTE: dict[str, tuple[str, str]] = {
    "andelAvFradragsberettigetUnderskuddINorskeSDF": (
        "fradrag",
        "Andel av fradragsberettiget underskudd i norske selskap med deltakerfastsetting",
    ),
    "andelAvFradragsberettigetUnderskuddIUtenlandskeSDF": (
        "fradrag",
        "Andel av fradragsberettiget underskudd i utenlandske selskap med deltakerfastsetting",
    ),
    "andelAvSkattepliktigOverskuddINorskeSDF": (
        "tillegg",
        "Andel av skattepliktig overskudd i norske selskap med deltakerfastsetting",
    ),
    "andelAvSkattepliktigOverskuddIUtenlandskeSDF": (
        "tillegg",
        "Andel av skattepliktig overskudd i utenlandske selskap med deltakerfastsetting",
    ),
    "annetInntektsfradrag": ("fradrag", "Andre inntektsfradrag"),
    "annetInntektstillegg": ("tillegg", "Andre inntektstillegg"),
    "emisjonsOgStiftelseskostnad": ("fradrag", "Emisjons- og stiftelseskostnader"),
    "fradragsberettigetTapPaaUttakFraNorskBeskatningsomraade": (
        "fradrag",
        "Fradragsberettiget tap på uttak fra norsk beskatningsområde",
    ),
    "fradragsberettigetTapVedRealisasjonAvAndelINorskeSDF": (
        "fradrag",
        "Fradragsberettiget tap ved realisasjon av andel i norske selskap med deltakerfastsetting",
    ),
    "fradragsberettigetTapVedRealisasjonAvAndelIUtenlandskeSDF": (
        "fradrag",
        "Fradragsberettiget tap ved realisasjon av andel i utenlandske selskap med deltakerfastsetting",
    ),
    "fradragsberettigetTapVedRealisasjonAvFinansielleInstrumenter": (
        "fradrag",
        "Fradragsberettiget tap ved realisasjon av aksjer og andre finansielle instrumenter",
    ),
    "ikkeFradragsberettigetKostnad": (
        "tillegg",
        "Ikke fradragsberettigede kostnader (representasjon, kontingenter, gaver, andre)",
    ),
    "ikkeFradragsberettigetKostnadOgTapKnyttetTilUtvinningAvPetroleumIUtlandet": (
        "tillegg",
        "Ikke fradragsberettigede kostnader og tap knyttet til utvinning av petroleum i utlandet",
    ),
    "inntektsfradragForOmregningsdifferanseFraRegnskapsvalutaTilNorskeKroner": (
        "fradrag",
        "Inntektsfradrag for omregningsdifferanse fra regnskapsvaluta til norske kroner",
    ),
    "inntektstilleggForOmregningsdifferanseFraRegnskapsvalutaTilNorskeKroner": (
        "tillegg",
        "Inntektstillegg for omregningsdifferanse fra regnskapsvaluta til norske kroner",
    ),
    "korreksjonForForeslaattUtbytteFraDatterselskapEllerTilknyttetSelskap": (
        "tillegg",
        "Korreksjon for foreslått utbytte fra datterselskap/tilknyttet selskap ved bruk av egenkapitalmetoden",
    ),
    "negativSkattekostnad": ("fradrag", "Negativ skattekostnad"),
    "overskuddsandelFraInvesteringINaerstaaendeSelskap": (
        "fradrag",
        "Overskuddsandel fra investering i datterselskap, tilknyttet selskap og felleskontrollert virksomhet",
    ),
    "positivSkattekostnad": ("tillegg", "Positiv skattekostnad"),
    "regnskapsmessigGevinstVedRealisasjonAvAndelINorskeSDF": (
        "fradrag",
        "Regnskapsmessig gevinst ved realisasjon av andel i norske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigGevinstVedRealisasjonAvAndelIUtenlandskeSDF": (
        "fradrag",
        "Regnskapsmessig gevinst ved realisasjon av andel i utenlandske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigGevinstVedRealisasjonAvFinansielleInstrumenter": (
        "fradrag",
        "Regnskapsmessig gevinst ved realisasjon av aksjer og andre finansielle instrumenter",
    ),
    "regnskapsmessigNedskrivningPaaFinansielleInstrumenter": (
        "tillegg",
        "Regnskapsmessig nedskrivning på aksjer og andre finansielle instrumenter i år",
    ),
    "regnskapsmessigOverskuddPaaAndelINorskeSDF": (
        "fradrag",
        "Regnskapsmessig overskudd på andel i norske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigOverskuddPaaAndelIUtenlandskeSDF": (
        "fradrag",
        "Regnskapsmessig overskudd på andel i utenlandske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigTapVedRealisasjonAvAndelINorskeSDF": (
        "tillegg",
        "Regnskapsmessig tap ved realisasjon av andel i norske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigTapVedRealisasjonAvAndelIUtenlandskeSDF": (
        "tillegg",
        "Regnskapsmessig tap ved realisasjon av andel i utenlandske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigTapVedRealisasjonAvFinansielleInstrumenter": (
        "tillegg",
        "Regnskapsmessig tap ved realisasjon av aksjer og andre finansielle instrumenter",
    ),
    "regnskapsmessigUnderskuddPaaAndelINorskeSDF": (
        "tillegg",
        "Regnskapsmessig underskudd på andel i norske selskap med deltakerfastsetting",
    ),
    "regnskapsmessigUnderskuddPaaAndelIUtenlandskeSDF": (
        "tillegg",
        "Regnskapsmessig underskudd på andel i utenlandske selskap med deltakerfastsetting",
    ),
    "renteinntektPaaTilbakebetaltSkatt": ("fradrag", "Renteinntekt på tilbakebetalt skatt"),
    "rentekostnadPaaFastsattSkatt": ("tillegg", "Rentekostnad på fastsatt skatt"),
    "resultatfoertKonsernbidrag": ("fradrag", "Resultatført konsernbidrag"),
    "reverseringAvRegnskapsmessigNedskrivningPaaFinansielleInstrumenter": (
        "fradrag",
        "Reversering av tidligere års nedskrivning på aksjer og andre finansielle instrumenter inntektsført i år",
    ),
    "skattefriInntektKnyttetTilUtvinningAvPetroleumIUtlandet": (
        "fradrag",
        "Skattefri inntekt knyttet til utvinning av petroleum i utlandet",
    ),
    "skattemessigTilbakefoeringAvFradragFOU": (
        "fradrag",
        "Skattemessig tilbakeføring av FOU-fradrag",
    ),
    "skattepliktigDelAvUtbytteIVerdipapirfond": (
        "tillegg",
        "1 % av skattepliktig del av mottatt utbytte i selskaper som er definert som verdipapirfond",
    ),
    "skattepliktigDelAvUtbytterOgUtdelinger": (
        "tillegg",
        "3 % av netto skattefrie inntekter etter fritaksmetoden og 3 % av utdeling fra selskap med deltakerfastsetting",
    ),
    "skattepliktigGevinstPaaUttakFraNorskBeskatningsomraade": (
        "tillegg",
        "Skattepliktig gevinst på uttak fra norsk beskatningsområde",
    ),
    "skattepliktigGevinstVedRealisasjonAvAndelINorskeSDF": (
        "tillegg",
        "Skattepliktig gevinst ved realisasjon av andel i norske selskap med deltakerfastsetting",
    ),
    "skattepliktigGevinstVedRealisasjonAvAndelIUtenlandskeSDF": (
        "tillegg",
        "Skattepliktig gevinst ved realisasjon av andel i utenlandskeselskap med deltakerfastsetting",
    ),
    "skattepliktigGevinstVedRealisasjonAvFinansielleInstrumenter": (
        "tillegg",
        "Skattepliktig gevinst ved realisasjon av aksjer og andre finansielle instrumenter",
    ),
    "skattepliktigUtbyttePaaAksjerMv": (
        "tillegg",
        "Skattepliktig utbytte på aksjer mv. inklusiv tillegg etter skatteloven § 16-30 femte ledd",
    ),
    "tilbakefoeringAvInntektsfoertUtbytte": ("fradrag", "Tilbakeføring av inntektsført utbytte"),
    "tilbakefoeringAvVerdioekningAvFinansielleInstrumenter": (
        "fradrag",
        "Tilbakeføring av verdiøkning av finansielle instrumenter vurdert til virkelig verdi",
    ),
    "tilbakefoeringAvVerdireduksjonAvFinansielleInstrumenter": (
        "tillegg",
        "Tilbakeføring av verdireduksjon av finansielle instrumenter vurdert til virkelig verdi",
    ),
    "tilbakefoerteGjeldsrenter": (
        "tillegg",
        "Tilbakeførte gjeldsrenter etter sktl §§ 2-39 (2) og 6-91",
    ),
    "tilleggForRentekostnad": ("tillegg", "Tillegg for rentekostnader det ikke kreves fradrag for"),
    "underskuddsandelFraInvesteringINaerstaaendeSelskap": (
        "tillegg",
        "Underskuddsandel fra investering i datterselskap, tilknyttet selskap og felleskontrollert virksomhet",
    ),
}

# Kode -> (kategori, verdigrunnlag, visningsnavn). Verdigrunnlaget sier hvilke verdier
# forskjellen regnes fra: "regnskapsmessigOgSkattemessig", "regnskapsmessig", "skattemessig",
# eller None for koder Skatteetaten behandler som «annen forskjell».
MIDLERTIDIGE: dict[str, tuple[str, str | None, str]] = {
    "annenFordring": (
        "tillegg",
        "regnskapsmessigOgSkattemessig",
        "Andre fordringer (også langsiktige)",
    ),
    "annenNegativMidlertidigForskjell": (
        "fradrag",
        "regnskapsmessigOgSkattemessig",
        "Annen negativ midlertidig forskjell",
    ),
    "annenPositivMidlertidigForskjell": (
        "tillegg",
        "regnskapsmessigOgSkattemessig",
        "Annen positiv midlertidig forskjell",
    ),
    "betingetSkattefriGevinst": ("tillegg", "skattemessig", "Betingete skattefrie gevinster"),
    "biologiskEiendel": ("tillegg", "regnskapsmessigOgSkattemessig", "Biologiske eiendeler"),
    "byggelaansrente": ("tillegg", "regnskapsmessig", "Byggelånsrenter"),
    "driftsmiddelOgGoodwill": (
        "tillegg",
        "regnskapsmessigOgSkattemessig",
        "Driftsmidler (materielle og immaterielle) og goodwill",
    ),
    "fordringEtterFordringsmodellen": (
        "tillegg",
        "regnskapsmessigOgSkattemessig",
        "Fordring etter fordringsmodellen",
    ),
    "fradragForDifferanseMellomBalansefoertOgVirkeligVerdiPaaFusjonsEllerFisjonstidspunktet": (
        "fradrag",
        None,
        "Fradrag for differanse mellom balanseført og virkelig verdi på fusjons-/fisjonstidspunktet ved skattemessig kontinuitet",
    ),
    "fradragForDifferanseMellomSkattemessigVerdiOgBalansefoertVerdiVedOmdannelseTilAS": (
        "fradrag",
        None,
        "Fradrag for differanse mellom skattemessige verdier og balanseført/virkelig verdi ved omdannelse til aksjeselskap med skattemessig kontinuitet",
    ),
    "fradragForSkattefriGevinstVedOverdragelseAvEiendelTilSelskapISammeKonsern": (
        "fradrag",
        None,
        "Fradrag for skattefri gevinst ved overdragelse av eiendel til selskap i samme konsern etter forskrift om skattefrie overføringer",
    ),
    "gjeldEtterFordringsmodellen": (
        "fradrag",
        "regnskapsmessigOgSkattemessig",
        "Gjeld etter fordringsmodellen",
    ),
    "kundefordring": ("tillegg", "regnskapsmessigOgSkattemessig", "Kundefordringer"),
    "langsiktigFordringIUtenlandskValuta": (
        "tillegg",
        "regnskapsmessigOgSkattemessig",
        "Langsiktige fordringer i utenlandsk valuta",
    ),
    "langsiktigGjeldIUtenlandskValuta": (
        "fradrag",
        "regnskapsmessigOgSkattemessig",
        "Langsiktig gjeld i utenlandsk valuta",
    ),
    "negativSaldoPaaGevinstOgTapskonto": (
        "fradrag",
        "skattemessig",
        "Negativ saldo på gevinst- og tapskonto",
    ),
    "negativSaldoToemmerkonto": ("fradrag", "skattemessig", "Negativ saldo på tømmerkonto"),
    "nettoPensjonsforpliktelse": (
        "fradrag",
        "regnskapsmessig",
        "Netto pensjonsforpliktelser som er ført i balansen",
    ),
    "nettoPensjonsmidler": ("tillegg", "regnskapsmessig", "Netto pensjonsmidler"),
    "overtattForpliktelseVedKjoepAvVirksomhet": (
        "tillegg",
        "regnskapsmessig",
        "Overtatte forpliktelser ved kjøp av virksomhet",
    ),
    "positivSaldoPaaGevinstOgTapskonto": (
        "tillegg",
        "skattemessig",
        "Positiv saldo på gevinst- og tapskonto",
    ),
    "positivSaldoToemmerkonto": ("tillegg", "skattemessig", "Positiv saldo på tømmerkonto"),
    "regnskapsmessigAvsetningForForpliktelser": (
        "fradrag",
        "regnskapsmessig",
        "Regnskapsmessige avsetninger for forpliktelser",
    ),
    "regnskapsmessigAvsetningTilTapPaaKontrakter": (
        "fradrag",
        "regnskapsmessig",
        "Regnskapsmessig avsetning til tap på kontrakter",
    ),
    "regnskapsmessigUopptjentInntekt": (
        "fradrag",
        "regnskapsmessig",
        "Regnskapsmessig uopptjent inntekt",
    ),
    "regnskapsmessigVerdiAvLeasinggjeld": (
        "fradrag",
        "regnskapsmessig",
        "Regnskapsmessig verdi av leasinggjeld i balansen",
    ),
    "regnskapsmessigVerdiAvLeasingobjekt": (
        "tillegg",
        "regnskapsmessig",
        "Regnskapsmessig verdi av leasingobjekt i balansen",
    ),
    "skattemessigAvsetningTilPensjonspremie": (
        "tillegg",
        "skattemessig",
        "Skattemessig avsetning til pensjonspremie mv.",
    ),
    "tilleggForDifferanseMellomBalansefoertOgVirkeligVerdiPaaFusjonsEllerFisjonstidspunktet": (
        "tillegg",
        None,
        "Tillegg for differanse mellom balanseført og virkelig verdi på fusjons-/fisjonstidspunktet ved skattemessig kontinuitet",
    ),
    "tilleggForDifferanseMellomSkattemessigInngangsverdiOgVederlagPaaEiendelOverfoertFraSelskapISammeKonsern": (
        "tillegg",
        None,
        "Tillegg for differanse mellom skattemessig inngangsverdi og vederlag på overføringstidspunktet på eiendel overført fra selskap i samme konsern etter forskrift om skattefri overføring",
    ),
    "tilleggForDifferanseMellomSkattemessigVerdiOgBalansefoertVerdiVedOmdannelseTilAS": (
        "tillegg",
        None,
        "Tillegg for differanse mellom skattemessige verdier og balanseført/virkelig verdi ved omdannelse til aksjeselskap med skattemessig kontinuitet",
    ),
    "tilvirkningskontraktIkkeFullfoert": (
        "tillegg",
        "regnskapsmessigOgSkattemessig",
        "Tilvirkningskontrakt som ikke er fullført ved årsslutt",
    ),
    "varebeholdning": ("tillegg", "regnskapsmessigOgSkattemessig", "Varebeholdning"),
}
