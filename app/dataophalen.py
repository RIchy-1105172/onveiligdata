
import requests
from pydantic import BaseModel, Field, ValidationError

URL = "https://datasets.cbs.nl/odata/v1/CBS/85455NED/Observations"

MEETWAARDEN = ["3000800", "M001906"]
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
        print(f"{len(alle_rijen)} waarnemingen opgehaald")

        skip += PAGINA_GROOTTE

    if not alle_rijen:
        raise ValueError("API gaf een leeg antwoord")

    return alle_rijen
