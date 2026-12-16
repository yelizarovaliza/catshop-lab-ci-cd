
#!/bin/sh
set -eu

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --set=app_password="$POSTGRES_APP_PASSWORD" <<'SQL'

CREATE ROLE catshop_app
  LOGIN
  PASSWORD :'app_password';

GRANT CONNECT ON DATABASE catshop TO catshop_app;
GRANT USAGE ON SCHEMA public TO catshop_app;

ALTER TABLE visits OWNER TO catshop_app;
ALTER SEQUENCE visits_id_seq OWNER TO catshop_app;

GRANT SELECT, INSERT ON TABLE visits TO catshop_app;
GRANT USAGE, SELECT ON SEQUENCE visits_id_seq TO catshop_app;

SQL
