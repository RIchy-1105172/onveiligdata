import requests
from pydantic import BaseModel, Field, ValidationError
from app.db import opslaan
from app.loggingconfig import logger


URL = "https://datasets.cbs.nl/odata/v1/CBS/85455NED/Observations"
PAGINA_GROOTTE = 50000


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

        logger.info(
            "CBS-import succesvol afgerond: %s rijen opgeslagen",
            len(geldig)
        )

    except requests.Timeout:
        logger.exception("Time-out bij ophalen CBS-data")
        print("Time-out: de CBS-API reageerde niet op tijd")

    except requests.HTTPError as e:
        logger.exception("HTTP-fout bij ophalen CBS-data")
        print(f"HTTP-fout: {e}")

    except requests.RequestException:
        logger.exception("Verbindingsfout bij CBS-API")
        print("Verbindingsfout bij ophalen CBS-data")

    except ValueError as e:
        logger.exception("Fout bij verwerken CBS-data")
        print(e)

    except Exception:
        logger.exception("Onverwachte fout tijdens import")
        print("Fout bij verwerken of opslaan. Bekijk logs/app.log")

