import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.dataophalen import combineer, valideer


def test_combineer():
    rijen = [
        {
            "Perioden": "2026KW01",
            "Geslacht": "T001",
            "Leeftijd": "52052",
            "GeboortelandOuders": "T001",
            "Herkomstland": "T001",
            "Startkwalificatie": "T001",
            "Measure": "3000800",
            "Value": 500,
            "ValueAttribute": None,
        },
        {
            "Perioden": "2026KW01",
            "Geslacht": "T001",
            "Leeftijd": "52052",
            "GeboortelandOuders": "T001",
            "Herkomstland": "T001",
            "Startkwalificatie": "T001",
            "Measure": "M001906",
            "Value": 4.5,
            "ValueAttribute": None,
        },
    ]

    resultaat = combineer(rijen)

    assert len(resultaat) == 1
    assert resultaat[0]["werkloze_beroepsbevolking"] == 500
    assert resultaat[0]["werkloosheidspercentage"] == 4.5


def test_valideer_geldige_data():
    rijen = [
        {
            "Perioden": "2026KW01",
            "Geslacht": "T001",
            "Leeftijd": "52052",
            "GeboortelandOuders": "T001",
            "Herkomstland": "T001",
            "Startkwalificatie": "T001",
            "werkloze_beroepsbevolking": 500,
            "werkloosheidspercentage": 4.5,
        }
    ]

    geldig, fouten = valideer(rijen)

    assert len(geldig) == 1
    assert fouten == 0


def test_valideer_ongeldige_data():
    rijen = [
        {
            "Perioden": "2026KW01",
            "Geslacht": "T001",
        }
    ]

    geldig, fouten = valideer(rijen)

    assert len(geldig) == 0
    assert fouten == 1

def test_combineer_onmogelijke_waarde():
    rijen = [
        {
            "Perioden": "2026KW01",
            "Geslacht": "T001",
            "Leeftijd": "52052",
            "GeboortelandOuders": "T001",
            "Herkomstland": "T001",
            "Startkwalificatie": "T001",
            "Measure": "3000800",
            "Value": None,
            "ValueAttribute": "Impossible",
        }
    ]

    resultaat = combineer(rijen)

    assert len(resultaat) == 1
    assert resultaat[0]["werkloze_beroepsbevolking"] is None

def test_combineer_ontbrekende_percentage():
    rijen = [
        {
            "Perioden": "2026KW01",
            "Geslacht": "T001",
            "Leeftijd": "52052",
            "GeboortelandOuders": "T001",
            "Herkomstland": "T001",
            "Startkwalificatie": "T001",
            "Measure": "3000800",
            "Value": 500,
            "ValueAttribute": None,
        }
    ]

    resultaat = combineer(rijen)

    assert resultaat[0]["werkloze_beroepsbevolking"] == 500
    assert resultaat[0]["werkloosheidspercentage"] is None