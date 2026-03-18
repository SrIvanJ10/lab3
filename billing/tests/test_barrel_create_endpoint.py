from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from billing.models import Barrel, Provider


User = get_user_model()


class BarrelCreateEndpointTests(APITestCase):
    def test_create_barrel_uses_authenticated_user_provider(self):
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
        self.client.force_authenticate(user=user_a)

        payload = {
            "provider": provider_b.id,
            "number": "A-001",
            "oil_type": "Olive",
            "liters": 150,
        }

        response = self.client.post(reverse("barrel-list"), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["provider"], provider_a.id)

        created_barrel = Barrel.objects.get(id=response.data["id"])
        self.assertEqual(created_barrel.provider_id, provider_a.id)
