from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("scanner", "0013_assistantrequest_regression_state")]

    operations = [
        migrations.AddField(
            model_name="repositoryintegration",
            name="oauth_state_created_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
