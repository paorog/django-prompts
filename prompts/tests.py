from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from unittest.mock import patch
import time


class PromptsApiTests(APITestCase):
    def setUp(self):
        self.register_url = reverse('register')
        self.token_url = reverse('token_obtain_pair')
        self.create_prompt_url = reverse('create_prompt')
        self.similar_url = reverse('similar_prompts')

    def authenticate(self):
        User.objects.create_user(username='u1', password='password123')
        res = self.client.post(self.token_url, {'username': 'u1', 'password': 'password123'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        token = res.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_register(self):
        res = self.client.post(self.register_url, {'username': 'newu', 'password': 'password123'}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['username'], 'newu')

    def test_create_prompt_and_throttling(self):
        self.authenticate()
        payload = {'prompt_text': 'Hello world'}

        # Make LLM fast so throttling window timing is accurate
        with patch('prompts.views.simple_llm_response', return_value='ok'):
            res1 = self.client.post(self.create_prompt_url, payload, format='json')
            self.assertEqual(res1.status_code, status.HTTP_201_CREATED)

            res2 = self.client.post(self.create_prompt_url, payload, format='json')
            self.assertEqual(res2.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

            time.sleep(1.1)
            res3 = self.client.post(self.create_prompt_url, payload, format='json')
            self.assertEqual(res3.status_code, status.HTTP_201_CREATED)

    def test_similarity(self):
        self.authenticate()
        for p in [
            'How to bake a cake?',
            'What is Django REST Framework?',
            'Tell me about cookies',
        ]:
            self.client.post(self.create_prompt_url, {'prompt_text': p}, format='json')
            time.sleep(1.05)

        res = self.client.get(self.similar_url + '?prompt=Django REST&k=2')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('results', res.data)
