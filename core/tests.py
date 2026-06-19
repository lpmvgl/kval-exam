from django.test import TestCase
from django.urls import reverse


class SmokeTests(TestCase):
    def test_ping(self):
        self.assertEqual(self.client.get("/ping/").status_code, 200)

    def test_list(self):
        self.assertEqual(self.client.get(reverse("entry-list")).status_code, 200)

    def test_create_form(self):
        self.assertEqual(self.client.get(reverse("entry-create")).status_code, 200)

    def test_unknown_update(self):
        self.assertEqual(self.client.get(reverse("entry-update", args=[999999])).status_code, 404)
