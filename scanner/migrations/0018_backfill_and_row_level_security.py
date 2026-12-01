"""Fill the new finding columns, then add row level security policies.

The app tells Postgres which workspaces a request may see by setting
`app.org_ids` (see core_project/middleware/workspace.py). When that setting
is empty (background workers, admin, signup) the policies stay out of the way.
When it is set, a buggy query still cannot read or change another workspace's
rows. Postgres superusers always skip RLS, so run the app as a normal role.
"""
from django.db import migrations

TENANT_TABLES = [
    "scanner_project", "scanner_codescan", "scanner_scanjob", "scanner_apikey",
    "scanner_auditlog", "scanner_vulnerabilityreport", "scanner_repositoryintegration",
    "scanner_assistantrequest", "scanner_usagerecord",
]
VISIBLE = (
    "coalesce(current_setting('app.org_ids', true), '') = '' "
    "OR organization_id = ANY (string_to_array(current_setting('app.org_ids', true), ',')::bigint[])"
)

BACKFILL = """
UPDATE scanner_vulnerabilityreport f SET organization_id = s.organization_id,
       language = coalesce(nullif(f.language, ''), ''), engine = coalesce(nullif(f.engine, ''), 'legacy')
FROM scanner_codescan s WHERE f.scan_id = s.id AND f.organization_id IS NULL;
"""


def policy_sql(table):
    return f"""
ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_read ON {table} FOR SELECT USING ({VISIBLE});
CREATE POLICY tenant_update ON {table} FOR UPDATE USING ({VISIBLE});
CREATE POLICY tenant_delete ON {table} FOR DELETE USING ({VISIBLE});
CREATE POLICY tenant_insert ON {table} FOR INSERT WITH CHECK (true);
"""


def undo_sql(table):
    return f"""
DROP POLICY IF EXISTS tenant_read ON {table};
DROP POLICY IF EXISTS tenant_update ON {table};
DROP POLICY IF EXISTS tenant_delete ON {table};
DROP POLICY IF EXISTS tenant_insert ON {table};
ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY;
ALTER TABLE {table} DISABLE ROW LEVEL SECURITY;
"""


class Migration(migrations.Migration):
    dependencies = [("scanner", "0017_findings_engine_soft_delete_2fa_sso_contact")]
    operations = [
        migrations.RunSQL(BACKFILL, migrations.RunSQL.noop),
        *[migrations.RunSQL(policy_sql(t), undo_sql(t)) for t in TENANT_TABLES],
    ]
