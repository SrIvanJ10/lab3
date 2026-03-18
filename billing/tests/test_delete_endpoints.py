from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from billing.models import Barrel, Invoice, Provider


User = get_user_model()


class DeleteEndpointsTests(APITestCase):
    def test_delete_barrel_fails_when_barrel_has_invoice_lines(self):
        provider = Provider.objects.create(
            name="Provider A",
            address="Address A",
            tax_id="A-123",
        )
        user = User.objects.create_user(
            username="provider-user",
            password="strongpass123",
            provider=provider,
        )
        invoice = Invoice.objects.create(
            provider=provider,
            invoice_no="INV-A-DELETE-001",
            issued_on=date(2026, 3, 18),
        )
        barrel = Barrel.objects.create(
            provider=provider,
            number="A-DEL-001",
            oil_type="Olive",
            liters=80,
            billed=False,
        )
        invoice.add_line_for_barrel(
            barrel=barrel,
            liters=barrel.liters,
            unit_price_per_liter=Decimal("2.00"),
            description="Protected line",
        )

        self.client.force_authenticate(user=user)
        response = self.client.delete(
            reverse("barrel-detail", kwargs={"pk": barrel.id})
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertTrue(Barrel.objects.filter(id=barrel.id).exists())
