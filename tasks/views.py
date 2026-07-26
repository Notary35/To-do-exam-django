from django import forms
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.password_validation import CommonPasswordValidator, UserAttributeSimilarityValidator, validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from types import SimpleNamespace

from .models import Task


class CustomAuthenticationForm(AuthenticationForm):
    error_messages = {
        'invalid_login': 'Пожалуйста, введите правильное имя пользователя и пароль. Обратите внимание, что оба поля могут быть чувствительны к регистру.',
        'inactive': 'Аккаунт не активен.',
    }
    username = forms.CharField(label='Имя пользователя')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)


class CustomLoginView(LoginView):
    authentication_form = CustomAuthenticationForm


def logout_view(request):
    logout(request)
    return redirect('home')


class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(
        label='Имя пользователя',
        help_text='Обязательное поле. До 150 символов. Только буквы, цифры и @/./+/-/_.',
    )
    password1 = forms.CharField(
        label='Пароль',
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Пароль должен содержать как минимум 8 символов.',
    )
    password2 = forms.CharField(
        label='Подтверждение пароля',
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Введите тот же пароль ещё раз для подтверждения.',
    )

    def _validate_password(self, password):
        errors = []
        username = self.cleaned_data.get('username', '')
        user = SimpleNamespace(username=username, first_name='', last_name='', email='')

        if password is None:
            return

        if len(password) < 8:
            errors.append('Этот пароль слишком короткий. Он должен содержать как минимум 8 символов.')

        try:
            CommonPasswordValidator().validate(password)
        except forms.ValidationError:
            errors.append('Этот пароль слишком распространён.')

        try:
            UserAttributeSimilarityValidator().validate(password, user)
        except forms.ValidationError:
            errors.append('Этот пароль слишком похож на имя пользователя.')

        if password.isdigit():
            errors.append('Этот пароль полностью состоит из цифр.')

        if errors:
            raise forms.ValidationError(errors)

    def clean_password1(self):
        return self.cleaned_data.get('password1')

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password1')
        username = cleaned.get('username', '')
        # Создаём безопасный заглушечный объект пользователя с минимальным API,
        # чтобы валидатор UserAttributeSimilarityValidator не вызывал AttributeError
        class _MetaStub:
            @staticmethod
            def get_field(name):
                class F:
                    verbose_name = name

                return F()

        class DummyUser:
            _meta = _MetaStub()

            def __init__(self, username):
                self.username = username
                self.first_name = ''
                self.last_name = ''
                self.email = ''

        user = DummyUser(username)
        if password:
            try:
                validate_password(password, user=user)
            except DjangoValidationError as e:
                messages = []
                for err in getattr(e, 'error_list', []):
                    code = getattr(err, 'code', '')
                    if code == 'password_too_short':
                        messages.append('Этот пароль слишком короткий. Он должен содержать как минимум 8 символов.')
                    elif code == 'password_too_common':
                        messages.append('Этот пароль слишком распространён.')
                    elif code == 'password_entirely_numeric':
                        messages.append('Этот пароль полностью состоит из цифр.')
                    elif code == 'password_too_similar':
                        messages.append('Этот пароль слишком похож на имя пользователя.')
                    else:
                        messages.append(str(err))
                # Добавляем ошибки только в поле password2, чтобы не дублировать сообщения
                self.add_error('password2', forms.ValidationError(messages))
        return cleaned


def home(request):
    if request.user.is_authenticated:
        tasks = Task.objects.filter(user=request.user).order_by('-created_at')
        return render(request, 'tasks/home.html', {'tasks': tasks})
    return render(request, 'tasks/home.html', {'tasks': []})


@login_required
def task_create(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        completed = request.POST.get('completed') == 'on'
        if title:
            Task.objects.create(user=request.user, title=title, description=description, completed=completed)
        return redirect('home')
    return render(request, 'tasks/task_form.html')


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.title = request.POST.get('title', '').strip()
        task.description = request.POST.get('description', '').strip()
        task.completed = request.POST.get('completed') == 'on'
        if task.title:
            task.save()
        return redirect('home')
    return render(request, 'tasks/task_form.html', {'task': task})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('home')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
