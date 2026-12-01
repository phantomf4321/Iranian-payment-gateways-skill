import pytest
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from payments.models import Payment, PaymentAttempt


@pytest.mark.django_db(transaction=True)
def test_migration_preserves_existing_sandbox_and_production_attempts():
    label = "gateway_payments"
    executor = MigrationExecutor(connection)
    old = [(label, "0001_initial")]
    latest = executor.loader.graph.leaf_nodes()
    executor.migrate(old)
    try:
        apps = executor.loader.project_state(old).apps
        user = apps.get_model("auth", "User").objects.create(username="existing")
        for sandbox in (True, False):
            payment = apps.get_model(label, "Payment").objects.create(
                order_reference=str(sandbox), owner=user, amount=50_000, sandbox=sandbox
            )
            apps.get_model(label, "PaymentAttempt").objects.create(
                payment=payment, gateway_authority=str(sandbox)
            )
    finally:
        MigrationExecutor(connection).migrate(latest)
    assert set(PaymentAttempt.objects.values_list("sandbox", "provider", "gateway_authority")) == {
        (True, "zarinpal", "True"),
        (False, "zarinpal", "False"),
    }


@pytest.mark.django_db
def test_same_receipt_and_authority_can_only_be_reused_in_another_namespace(django_user_model):
    owner = django_user_model.objects.create_user(username="scoped")
    for number, (provider, sandbox) in enumerate([("one", False), ("two", False), ("one", True)]):
        payment = Payment.objects.create(
            order_reference=str(number),
            provider=provider,
            sandbox=sandbox,
            owner=owner,
            amount=50_000,
            reference_id="42",
        )
        PaymentAttempt.objects.create(
            provider=provider,
            sandbox=sandbox,
            payment=payment,
            gateway_authority="123",
            gateway_reference_id="42",
        )
    with pytest.raises(IntegrityError), transaction.atomic():
        Payment.objects.create(
            order_reference="duplicate",
            provider="one",
            sandbox=True,
            owner=owner,
            amount=50_000,
            reference_id="42",
        )
    another = Payment.objects.create(
        order_reference="other", provider="one", sandbox=True, owner=owner, amount=50_000
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        PaymentAttempt.objects.create(
            payment=another, provider="one", sandbox=True, gateway_authority="123"
        )
