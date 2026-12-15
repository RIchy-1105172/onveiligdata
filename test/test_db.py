
from unittest.mock import MagicMock, patch

from app.db import opslaan


def test_opslaan_voert_insert_uit():
    rijen = [
        MagicMock(
            periode="2026KW01",
            geslacht="T001",
            leeftijd="52052",
            geboorteland_ouders="T001",
            herkomstland="T001",
            startkwalificatie="T001",
            werkloze_beroepsbevolking=500,
            werkloosheidspercentage=4.5,
        )
    ]

    with patch("app.db.verbinden") as mock_verbinden:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        mock_verbinden.return_value.__enter__.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        opslaan(rijen)

        mock_cursor.executemany.assert_called_once()

        query, gegevens = mock_cursor.executemany.call_args.args

        assert "INSERT INTO werkloosheid" in query
        assert len(gegevens) == 1
        assert gegevens[0][0] == "2026KW01"
        assert gegevens[0][6] == 500
        assert gegevens[0][7] == 4.5


def test_opslaan_met_lege_lijst():
    with patch("app.db.verbinden") as mock_verbinden:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        mock_verbinden.return_value.__enter__.return_value = mock_conn
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        opslaan([])

        mock_cursor.executemany.assert_called_once()
        assert mock_cursor.executemany.call_args.args[1] == []
