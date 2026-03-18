from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from billing.models import Invoice, Provider


User = get_user_model()


class InvoiceScopingEndpointTests(APITestCase):
    def test_invoice_list_returns_only_authenticated_user_provider_invoices(self):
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

        invoice_a_1 = Invoice.objects.create(
            provider=provider_a,
            invoice_no="INV-A-001",
            issued_on=date(2026, 3, 18),
        )
        invoice_a_2 = Invoice.objects.create(
            provider=provider_a,
            invoice_no="INV-A-002",
            issued_on=date(2026, 3, 18),
        )
        Invoice.objects.create(
            provider=provider_b,
            invoice_no="INV-B-001",
            issued_on=date(2026, 3, 18),
        )

        self.client.force_authenticate(user=user_a)
        response = self.client.get(reverse("invoice-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        returned_ids = {item["id"] for item in response.data}
        self.assertSetEqual(returned_ids, {invoice_a_1.id, invoice_a_2.id})

    def test_invoice_detail_returns_404_for_other_provider_invoice(self):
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

        invoice_b = Invoice.objects.create(
            provider=provider_b,
            invoice_no="INV-B-001",
            issued_on=date(2026, 3, 18),
        )

        self.client.force_authenticate(user=user_a)
        response = self.client.get(
            reverse("invoice-detail", kwargs={"pk": invoice_b.id})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
