from django.db import migrations, models
from django.db.models import Q


def remove_duplicate_deliveries(apps, schema_editor):
    RepositoryEvent = apps.get_model("scanner", "RepositoryEvent")
    seen = set()
    for event in RepositoryEvent.objects.exclude(delivery_id="").order_by("id").iterator():
        key = (event.integration_id, event.delivery_id)
        if key in seen:
            event.delete()
        else:
            seen.add(key)


class Migration(migrations.Migration):
    dependencies = [("scanner", "0014_repositoryintegration_oauth_state_created_at")]

    operations = [
        migrations.RunPython(remove_duplicate_deliveries, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="repositoryevent",
            constraint=models.UniqueConstraint(
                condition=Q(delivery_id__gt=""),
                fields=("integration", "delivery_id"),
                name="unique_integration_delivery",
            ),
        ),
    ]
