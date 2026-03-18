from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from billing.models import Barrel, Invoice, InvoiceLine, Provider


User = get_user_model()


class InvoiceAddLineEndpointTests(APITestCase):
    def test_add_line_rejects_barrel_from_different_provider(self):
        provider_a = Provider.objects.create(
            name="Provider A",
            address="Address A",
            tax_id="A-123",
        )
        provider_b = Provider.objects.create(
            name="Provider B",
            address="Address B",
            tax_id="B-456",
        )

        user_a = User.objects.create_user(
            username="user-a",
            password="strongpass123",
            provider=provider_a,
        )
        invoice_a = Invoice.objects.create(
            provider=provider_a,
            invoice_no="INV-A-001",
            issued_on=date(2026, 3, 18),
        )
        barrel_b = Barrel.objects.create(
            provider=provider_b,
            number="B-001",
            oil_type="Olive",
            liters=120,
            billed=False,
        )

        self.client.force_authenticate(user=user_a)
        payload = {
            "barrel": barrel_b.id,
            "liters": barrel_b.liters,
            "unit_price": str(Decimal("2.50")),
            "description": "Should fail due to provider mismatch",
        }

        response = self.client.post(
            reverse("invoice-add-line", kwargs={"pk": invoice_a.id}),
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertIn(
            "barrel provider must match invoice provider",
            str(response.data["detail"]),
        )

        self.assertEqual(InvoiceLine.objects.count(), 0)
        barrel_b.refresh_from_db()
        self.assertFalse(barrel_b.billed)
