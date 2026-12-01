from django.conf import settings
from django.db import migrations, models


def copy_existing_environments(apps, schema_editor):
    attempts = apps.get_model("gateway_payments", "PaymentAttempt")
    attempts.objects.using(schema_editor.connection.alias).filter(payment__sandbox=True).update(
        sandbox=True
    )


class Migration(migrations.Migration):
    dependencies = [
        ("gateway_payments", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="payment",
            name="payment_provider",
        ),
        migrations.AddField(
            model_name="paymentattempt",
            name="provider",
            field=models.CharField(default="zarinpal", editable=False, max_length=16),
        ),
        migrations.AddField(
            model_name="paymentattempt",
            name="redirect_url",
            field=models.URLField(blank=True, max_length=2048),
        ),
        migrations.AddField(
            model_name="paymentattempt",
            name="sandbox",
            field=models.BooleanField(default=False),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name="payment",
            name="reference_id",
            field=models.CharField(blank=True, max_length=64, null=True),
        ),
        migrations.AlterField(
            model_name="paymentattempt",
            name="gateway_authority",
            field=models.CharField(blank=True, max_length=128, null=True),
        ),
        migrations.AlterField(
            model_name="paymentattempt",
            name="gateway_reference_id",
            field=models.CharField(blank=True, max_length=64, null=True),
        ),
        migrations.AddConstraint(
            model_name="payment",
            constraint=models.UniqueConstraint(
                fields=("provider", "sandbox", "reference_id"), name="payment_receipt_scope"
            ),
        ),
        migrations.AddConstraint(
            model_name="payment",
            constraint=models.CheckConstraint(
                condition=models.Q(("provider", ""), _negated=True), name="payment_provider_present"
            ),
        ),
        migrations.AddConstraint(
            model_name="paymentattempt",
            constraint=models.UniqueConstraint(
                fields=("provider", "sandbox", "gateway_authority"), name="attempt_authority_scope"
            ),
        ),
        migrations.AddConstraint(
            model_name="paymentattempt",
            constraint=models.UniqueConstraint(
                fields=("provider", "sandbox", "gateway_reference_id"), name="attempt_receipt_scope"
            ),
        ),
        migrations.RunPython(copy_existing_environments, migrations.RunPython.noop),
    ]
