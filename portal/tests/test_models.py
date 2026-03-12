from django.test import TestCase
from portal.models import Request, Category
from django.contrib.auth.models import User


class CategoryModelTest(TestCase):
    def test_category_name_label(self):
        category = Category.objects.create(name='Test Category')
        field_label = category._meta.get_field('name').verbose_name
        self.assertEquals(field_label, 'name')

    def test_category_max_length(self):
        category = Category.objects.create(name='Test Category')
        max_length = category._meta.get_field('name').max_length
        self.assertEquals(max_length, 100)

    def test_category_str(self):
        category = Category.objects.create(name='Test Category')
        expected_object_name = 'Test Category'
        self.assertEquals(expected_object_name, str(category))


class RequestModelTest(TestCase):
    def setUp(self):
        self.test_user = User.objects.create_user(
            username='testuser',
            password='12345'
        )
        self.test_category = Category.objects.create(name='Test Category')
        self.test_request = Request.objects.create(
            user=self.test_user,
            category=self.test_category,
            title='Test Request',
            description='Test description'
        )

    def test_request_title_label(self):
        request = Request.objects.get(id=1)
        field_label = request._meta.get_field('title').verbose_name
        self.assertEquals(field_label, 'Заголовок')

    def test_request_description_label(self):
        request = Request.objects.get(id=1)
        field_label = request._meta.get_field('description').verbose_name
        self.assertEquals(field_label, 'Описание')

    def test_request_title_max_length(self):
        request = Request.objects.get(id=1)
        max_length = request._meta.get_field('title').max_length
        self.assertEquals(max_length, 200)

    def test_request_str(self):
        request = Request.objects.get(id=1)
        expected_object_name = 'Test Request (testuser)'
        self.assertEquals(expected_object_name, str(request))