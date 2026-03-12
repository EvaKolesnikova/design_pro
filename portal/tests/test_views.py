from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from portal.models import Request, Category


class DashboardViewTest(TestCase):
    def setUp(self):
        self.test_user = User.objects.create_user(
            username='testuser',
            password='12345'
        )

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, '/login/?next=/dashboard/')

    def test_logged_in_uses_correct_template(self):
        self.client.login(username='testuser', password='12345')
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'portal/dashboard.html')


class CreateRequestViewTest(TestCase):
    def setUp(self):
        self.test_user = User.objects.create_user(
            username='testuser',
            password='12345'
        )
        self.category = Category.objects.create(name='Test Category')

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('request_create'))
        self.assertRedirects(resp, '/login/?next=/request/create/')

    def test_logged_in_uses_correct_template(self):
        self.client.login(username='testuser', password='12345')
        resp = self.client.get(reverse('request_create'))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'portal/request_form.html')

    def test_form_valid_data(self):
        self.client.login(username='testuser', password='12345')
        resp = self.client.post(reverse('request_create'), {
            'category': self.category.id,
            'title': 'New Request',
            'description': 'Test description',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertRedirects(resp, reverse('dashboard'))


class DeleteRequestViewTest(TestCase):
    def setUp(self):
        self.test_user = User.objects.create_user(
            username='testuser',
            password='12345'
        )
        self.request = Request.objects.create(
            user=self.test_user,
            title='Test Request',
            description='Test description'
        )

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('request_delete', kwargs={'pk': self.request.pk}))
        self.assertRedirects(resp, f'/login/?next=/request/{self.request.pk}/delete/')

    def test_logged_in_user_can_delete_own_request(self):
        self.client.login(username='testuser', password='12345')
        resp = self.client.post(reverse('request_delete', kwargs={'pk': self.request.pk}))
        self.assertRedirects(resp, reverse('dashboard'))
        self.assertFalse(Request.objects.filter(pk=self.request.pk).exists())


class AdminDashboardViewTest(TestCase):
    def setUp(self):
        self.test_user = User.objects.create_user(
            username='testuser',
            password='12345'
        )
        self.admin_user = User.objects.create_user(
            username='adminuser',
            password='12345',
            is_staff=True
        )

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('admin_dashboard'))
        self.assertRedirects(resp, '/login/?next=/staff/dashboard/')

    def test_redirect_if_logged_in_but_not_staff(self):
        self.client.login(username='testuser', password='12345')
        resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(resp.status_code, 302)

    def test_logged_in_admin_uses_correct_template(self):
        self.client.login(username='adminuser', password='12345')
        resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'portal/admin_dashboard.html')


class UpdateRequestStatusViewTest(TestCase):
    def setUp(self):
        self.test_user = User.objects.create_user(
            username='testuser',
            password='12345'
        )
        self.admin_user = User.objects.create_user(
            username='adminuser',
            password='12345',
            is_staff=True
        )
        self.request = Request.objects.create(
            user=self.test_user,
            title='Test Request',
            description='Test description',
            status='new'
        )

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('request_status', kwargs={'pk': self.request.pk}))
        self.assertRedirects(resp, f'/login/?next=/staff/request/{self.request.pk}/status/')

    def test_logged_in_admin_uses_correct_template(self):
        self.client.login(username='adminuser', password='12345')
        resp = self.client.get(reverse('request_status', kwargs={'pk': self.request.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'portal/request_status_form.html')

    def test_admin_can_update_status(self):
        self.client.login(username='adminuser', password='12345')
        resp = self.client.post(reverse('request_status', kwargs={'pk': self.request.pk}), {
            'status': 'in_progress'
        })
        self.assertRedirects(resp, reverse('admin_dashboard'))
        self.request.refresh_from_db()
        self.assertEqual(self.request.status, 'in_progress')


class CategoryCreateViewTest(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='adminuser',
            password='12345',
            is_staff=True
        )

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('category_create'))
        self.assertRedirects(resp, '/login/?next=/staff/category/create/')

    def test_logged_in_admin_uses_correct_template(self):
        self.client.login(username='adminuser', password='12345')
        resp = self.client.get(reverse('category_create'))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'portal/category_form.html')

    def test_admin_can_create_category(self):
        self.client.login(username='adminuser', password='12345')
        resp = self.client.post(reverse('category_create'), {
            'name': 'New Category',
            'description': 'Test description'
        })
        self.assertRedirects(resp, reverse('admin_dashboard'))
        self.assertTrue(Category.objects.filter(name='New Category').exists())
