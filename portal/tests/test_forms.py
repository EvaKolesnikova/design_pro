from django.test import TestCase
from portal.forms import RequestForm, RequestUpdateForm
from portal.models import Category


class RequestFormTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Test Category')

    def test_form_title_label(self):
        form = RequestForm()
        self.assertTrue(
            form.fields['title'].label == None or
            form.fields['title'].label == 'Заголовок'
        )

    def test_form_title_max_length(self):
        form = RequestForm()
        self.assertEqual(form.fields['title'].max_length, 200)

    def test_form_description_label(self):
        form = RequestForm()
        self.assertTrue(
            form.fields['description'].label == None or
            form.fields['description'].label == 'Описание помещения'
        )

    def test_form_valid_data(self):
        form_data = {
            'category': self.category.id,
            'title': 'Test Request',
            'description': 'Test description',
        }
        form = RequestForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_without_title(self):
        form_data = {
            'category': self.category.id,
            'description': 'Description without title',
        }
        form = RequestForm(data=form_data)
        self.assertFalse(form.is_valid())


class RequestUpdateFormTest(TestCase):
    def test_form_status_label(self):
        form = RequestUpdateForm()
        self.assertTrue(
            form.fields['status'].label == None or
            form.fields['status'].label == 'Статус заявки'
        )

    def test_form_valid_data(self):
        form_data = {
            'status': 'in_progress',
        }
        form = RequestUpdateForm(data=form_data)
        self.assertTrue(form.is_valid())