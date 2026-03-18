from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from billing.models import Barrel, Provider


User = get_user_model()


class ProviderEndpointTests(APITestCase):
    def test_provider_list_returns_all_providers_for_superuser(self):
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
        Barrel.objects.create(
            provider=provider_a,
            number="A-001",
            oil_type="Olive",
            liters=100,
            billed=True,
        )
        Barrel.objects.create(
            provider=provider_a,
            number="A-002",
            oil_type="Sunflower",
            liters=30,
            billed=False,
        )
        Barrel.objects.create(
            provider=provider_b,
            number="B-001",
            oil_type="Canola",
            liters=20,
            billed=False,
        )

        admin_user = User.objects.create_superuser(
            username="admin",
            password="strongpass123",
            email="admin@example.com",
        )
        self.client.force_authenticate(user=admin_user)

        response = self.client.get(reverse("provider-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        provider_ids = {item["id"] for item in response.data}
        self.assertIn(provider_a.id, provider_ids)
        self.assertIn(provider_b.id, provider_ids)

        by_id = {item["id"]: item for item in response.data}
        self.assertEqual(by_id[provider_a.id]["liters_billed"], 100)
        self.assertEqual(by_id[provider_a.id]["liters_to_bill"], 30)
        self.assertEqual(by_id[provider_b.id]["liters_billed"], 0)
        self.assertEqual(by_id[provider_b.id]["liters_to_bill"], 20)

    def test_provider_list_returns_only_own_provider_for_non_superuser(self):
        provider_a = Provider.objects.create(
            name="Provider A",
            address="Address A",
            tax_id="A-123",
        )
        Provider.objects.create(
            name="Provider B",
            address="Address B",
            tax_id="B-456",
        )
        user_a = User.objects.create_user(
            username="provider_user",
            password="strongpass123",
            provider=provider_a,
        )
        self.client.force_authenticate(user=user_a)

        response = self.client.get(reverse("provider-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], provider_a.id)

    def test_provider_detail_returns_data_for_superuser(self):
        provider = Provider.objects.create(
            name="Acme Oils",
            address="Main St 1",
            tax_id="TAX-12345",
        )
        Barrel.objects.create(
            provider=provider,
            number="ACME-001",
            oil_type="Olive",
            liters=75,
            billed=True,
        )
        Barrel.objects.create(
            provider=provider,
            number="ACME-002",
            oil_type="Olive",
            liters=25,
            billed=False,
        )
        admin_user = User.objects.create_superuser(
            username="admin",
            password="strongpass123",
            email="admin@example.com",
        )
        self.client.force_authenticate(user=admin_user)

        response = self.client.get(reverse("provider-detail", kwargs={"pk": provider.id}))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], provider.id)
        self.assertEqual(response.data["name"], provider.name)
        self.assertEqual(response.data["tax_id"], provider.tax_id)
        self.assertEqual(response.data["liters_billed"], 75)
        self.assertEqual(response.data["liters_to_bill"], 25)

    def test_provider_detail_returns_error_for_other_provider_non_superuser(self):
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
            username="provider_user",
            password="strongpass123",
            provider=provider_a,
        )
        self.client.force_authenticate(user=user_a)

        response = self.client.get(reverse("provider-detail", kwargs={"pk": provider_b.id}))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
