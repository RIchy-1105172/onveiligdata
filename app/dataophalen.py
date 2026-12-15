import requests
import time

from pydantic import BaseModel, Field, ValidationError
from app.db import opslaan, registreer_import, controleer_data
from app.loggingconfig import logger


URL = "https://datasets.cbs.nl/odata/v1/CBS/85455NED/Observations"
PAGINA_GROOTTE = 50000
MAX_POGINGEN = 3
WACHTTIJD = 2


class Rij(BaseModel):
    periode: str = Field(alias="Perioden")
    geslacht: str = Field(alias="Geslacht")
    leeftijd: str = Field(alias="Leeftijd")
    geboorteland_ouders: str = Field(alias="GeboortelandOuders")
    herkomstland: str = Field(alias="Herkomstland")
    startkwalificatie: str = Field(alias="Startkwalificatie")
    werkloze_beroepsbevolking: int | None = None
    werkloosheidspercentage: float | None = None


def ophalendata():
    logger.info("Start ophalen CBS-data")

    alle_rijen = []
    skip = 0

    filter_meetwaarden = (
        "Measure eq '3000800' or Measure eq 'M001906'"
    )

    while True:
        for poging in range(1, MAX_POGINGEN + 1):
            try:
                antwoord = requests.get(
                    URL,
                    params={
                        "$filter": filter_meetwaarden,
                        "$top": PAGINA_GROOTTE,
                        "$skip": skip,
                    },
                    timeout=60,
                )

                antwoord.raise_for_status()
                break

            except (requests.Timeout, requests.ConnectionError, requests.HTTPError):
                if poging == MAX_POGINGEN:
                    raise

                wachttijd = WACHTTIJD * (2 ** (poging - 1))

                logger.warning(
                    "Ophalen mislukt (poging %s/%s). Nieuwe poging over %s seconden.",
                    poging,
                    MAX_POGINGEN,
                    wachttijd,
                )

                time.sleep(wachttijd)

        rijen = antwoord.json().get("value", [])

        if not rijen:
            break

        alle_rijen.extend(rijen)

        logger.info(
            "%s waarnemingen opgehaald",
            len(alle_rijen)
        )

        print(f"{len(alle_rijen)} waarnemingen opgehaald")

        skip += len(rijen)

    if not alle_rijen:
        raise ValueError("API gaf een leeg antwoord")

    logger.info(
        "Ophalen CBS-data afgerond: %s waarnemingen",
        len(alle_rijen)
    )

    return alle_rijen


def combineer(rijen):
    gecombineerd = {}

    dimensies = [
        "Perioden",
        "Geslacht",
        "Leeftijd",
        "GeboortelandOuders",
        "Herkomstland",
        "Startkwalificatie",
    ]

    for rij in rijen:
        sleutel = tuple(rij[kolom] for kolom in dimensies)

        if sleutel not in gecombineerd:
            gecombineerd[sleutel] = {
                kolom: rij[kolom] for kolom in dimensies
            }

            gecombineerd[sleutel]["werkloze_beroepsbevolking"] = None
            gecombineerd[sleutel]["werkloosheidspercentage"] = None

        waarde = rij["Value"]

        if waarde is not None and rij["ValueAttribute"] != "Impossible":
            if rij["Measure"] == "3000800":
                gecombineerd[sleutel]["werkloze_beroepsbevolking"] = waarde

            elif rij["Measure"] == "M001906":
                gecombineerd[sleutel]["werkloosheidspercentage"] = waarde

    logger.info(
        "%s waarnemingen gecombineerd tot %s rijen",
        len(rijen),
        len(gecombineerd)
    )

    return list(gecombineerd.values())


def valideer(rijen):
    geldig = []
    fouten = 0

    for rij in rijen:
        try:
            geldig.append(Rij.model_validate(rij))

        except ValidationError:
            fouten += 1

    logger.info(
        "%s rijen gevalideerd, %s fouten",
        len(geldig),
        fouten
    )

    return geldig, fouten



if __name__ == "__main__":
    logger.info("CBS-import gestart")

    starttijd = time.perf_counter()

    ruw = []
    gecombineerd = []
    geldig = []
    fouten = 0

    try:
        ruw = ophalendata()
        gecombineerd = combineer(ruw)
        geldig, fouten = valideer(gecombineerd)

        print("\nResultaten:")
        print(f"Ruwe waarnemingen: {len(ruw)}")
        print(f"Gecombineerde rijen: {len(gecombineerd)}")
        print(f"Geldige rijen: {len(geldig)}")
        print(f"Ongeldige rijen: {fouten}")

        opslaan(geldig)
        controleer_data()

        duur = round(time.perf_counter() - starttijd, 2)

        registreer_import(
            status="succesvol",
            ruwe_rijen=len(ruw),
            gecombineerde_rijen=len(gecombineerd),
            geldige_rijen=len(geldig),
            ongeldige_rijen=fouten,
            duur_seconden=duur,
        )

        logger.info(
            "CBS-import succesvol afgerond in %s seconden",
            duur,
        )

    except Exception as e:
        duur = round(time.perf_counter() - starttijd, 2)

        logger.exception("CBS-import mislukt")

        try:
            registreer_import(
                status="mislukt",
                ruwe_rijen=len(ruw),
                gecombineerde_rijen=len(gecombineerd),
                geldige_rijen=len(geldig),
                ongeldige_rijen=fouten,
                duur_seconden=duur,
                foutmelding=str(e)[:2000],
            )
        except Exception:
            logger.exception("Importgeschiedenis kon niet worden opgeslagen")

        raise SystemExit(1)
