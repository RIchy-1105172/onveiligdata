# CBS Werkloosheidsdata

Een Python-project dat gegevens over werkloosheid ophaalt via de API van het CBS en opslaat in een PostgreSQL-database.

## Gebruikte technieken
- Python
- CBS OData API
- PostgreSQL
- Pydantic
- Requests
- Pytest

## Wat doet het project?
- Haalt gegevens op uit de CBS API.
- Combineert verschillende meetwaarden.
- Controleert de gegevens met Pydantic.
- Slaat de gegevens op in PostgreSQL.
- Werkt bestaande gegevens bij.
- Houdt fouten bij in een logbestand.

## Installatie

Clone de repository:

```bash
git clone <repository-url>
```

Installeer de benodigde packages:

```bash
pip install -r requirements.txt
```

Maak een `.env` bestand aan met je databasegegevens:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cbs
DB_USER=je_gebruiker
DB_PASSWORD=je_wachtwoord
```

## Uitvoeren

```bash
python -m app.dataophalen
```

## Tests

Voer de tests uit met:

```bash
pytest -v
```

## Beveiliging

Voor het controleren van de code en packages gebruik ik:

- Bandit
- pip-audit
- Gitleaks