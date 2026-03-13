import re
from django.core.exceptions import ValidationError


def validate_cyrillic_name(value):
    if not re.match(r'^[А-Яа-яЁё\s\-]+$', value):
        raise ValidationError('ФИО должно содержать только кириллические буквы, дефис и пробелы')
    if len(value.strip()) < 2:
        raise ValidationError('ФИО должно содержать не менее 2 символов')


def validate_latin_login(value):
    if not re.match(r'^[A-Za-z\-]+$', value):
        raise ValidationError('Логин должен содержать только латинские буквы и дефис')
    if len(value) < 3:
        raise ValidationError('Логин должен содержать не менее 3 символов')