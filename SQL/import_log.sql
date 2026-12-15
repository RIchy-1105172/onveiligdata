CREATE TABLE IF NOT EXISTS import_log (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    gestart_op TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    afgerond_op TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL,
    ruwe_rijen INTEGER DEFAULT 0,
    gecombineerde_rijen INTEGER DEFAULT 0,
    geldige_rijen INTEGER DEFAULT 0,
    ongeldige_rijen INTEGER DEFAULT 0,
    duur_seconden NUMERIC(10, 2) DEFAULT 0,
    foutmelding TEXT
);

ALTER TABLE import_log
ADD COLUMN IF NOT EXISTS duur_seconden NUMERIC(10, 2) DEFAULT 0;
