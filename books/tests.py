# books/tests.py
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Book
from rest_framework.authtoken.models import Token
from django.urls import reverse

class BookAPITest(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin', password='adminpass')
        self.user = User.objects.create_user(username='user', password='userpass')
        self.token_admin = Token.objects.create(user=self.admin)
        self.token_user = Token.objects.create(user=self.user)
        self.book = Book.objects.create(title='Test Book', author='Author A', published_date='2023-01-01')

    def test_get_books(self):
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_single_book(self):
        response = self.client.get(f'/api/books/{self.book.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_book_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token_admin.key)
        data = {'title': 'New Book', 'author': 'Author B', 'published_date': '2023-02-02'}
        response = self.client.post('/api/books/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_book_unauthenticated(self):
        data = {'title': 'New Book', 'author': 'Author B', 'published_date': '2023-02-02'}
        response = self.client.post('/api/books/', data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_book(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token_admin.key)
        data = {'title': 'Updated Book', 'author': 'Author A', 'published_date': '2023-01-01'}
        response = self.client.put(f'/api/books/{self.book.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_book_admin(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token_admin.key)
        response = self.client.delete(f'/api/books/{self.book.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_book_non_admin(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token_user.key)
        response = self.client.delete(f'/api/books/{self.book.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)