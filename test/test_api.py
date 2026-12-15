import psycopg
import pytest
from fastapi import HTTPException

import app.api as api


def test_status():
    resultaat = api.status()

    assert resultaat["status"] == "online"


def test_statistieken(monkeypatch):
    monkeypatch.setattr(
        api,
        "database_query",
        lambda *args: [(220320, 80784, 148353, 0, 0)],
    )

    resultaat = api.statistieken()

    assert resultaat["totaal"] == 220320
    assert resultaat["ontbrekende_werkloosheid"] == 80784
    assert resultaat["ongeldige_percentages"] == 0


def test_beschikbare_filters(monkeypatch):
    antwoorden = [
        [("3000",)],
        [("52052",)],
        [("1012600",)],
        [("A051742",)],
        [("2020255",)],
    ]

    monkeypatch.setattr(
        api,
        "database_query",
        lambda *args: antwoorden.pop(0),
    )

    resultaat = api.beschikbare_filters()

    assert resultaat["geslacht"][0]["label"] == "Mannen"
    assert resultaat["leeftijd"][0]["label"] == "15 tot 75 jaar"
    assert resultaat["herkomstland"][0]["label"] == "Nederland"
    assert resultaat["periode_type"] == ["week", "jaar"]


def test_werkloosheid_met_filters(monkeypatch):
    rij = (
        "2026KW01", "3000", "52052", "T001638",
        "1012600", "T001068", 500, 4.5,
    )

    antwoorden = [[rij], [(1,)]]
    aanroepen = []

    def mock_query(query, parameters=()):
        aanroepen.append(parameters)
        return antwoorden.pop(0)

    monkeypatch.setattr(api, "database_query", mock_query)

    resultaat = api.werkloosheid(
        geslacht="3000",
        leeftijd="52052",
        herkomstland="1012600",
        periode_type="week",
        limit=10,
        offset=5,
    )

    assert resultaat["totaal"] == 1
    assert resultaat["resultaten"][0]["werkloosheidspercentage"] == 4.5
    assert aanroepen[0][-2:] == [10, 5]


def test_trends_gebruikt_standaardfilters(monkeypatch):
    from decimal import Decimal

    aanroepen = []

    def mock_query(query, parameters=()):
        aanroepen.append(parameters)
        return [("2026KW01", Decimal("3.1"), 1)]

    monkeypatch.setattr(api, "database_query", mock_query)

    resultaat = api.trends(periode_type="week")

    assert resultaat["resultaten"][0]["werkloosheidspercentage"] == 3.1
    assert aanroepen[0] == [
        "T001038",
        "52052",
        "T001040",
        "T001638",
        "T001068",
        r"^[0-9]{4}KW[0-9]{2}$",
    ]


def test_trends_per_jaar(monkeypatch):
    monkeypatch.setattr(
        api,
        "database_query",
        lambda *args: [("2025JJ00", 2.8, 1)],
    )

    resultaat = api.trends(periode_type="jaar")

    assert resultaat["periode_type"] == "jaar"
    assert resultaat["resultaten"][0]["periode"] == "2025JJ00"


def test_databasefout_geeft_503(monkeypatch):
    def databasefout():
        raise psycopg.OperationalError("Database niet beschikbaar")

    monkeypatch.setattr(api, "verbinden", databasefout)

    with pytest.raises(HTTPException) as fout:
        api.database_query("SELECT 1")

    assert fout.value.status_code == 503


def test_filters_gebruiken_sql_parameters():
    invoer = "'; DROP TABLE werkloosheid; --"

    where, parameters = api.bouw_filters(geslacht=invoer)

    assert "DROP TABLE" not in where
    assert parameters == [invoer]
