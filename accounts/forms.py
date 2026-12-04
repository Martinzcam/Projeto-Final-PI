from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

# FUNÇÃO: Obtém o modelo de usuário utilizado pelo Django.
# COMO FUNCIONA: Permite consultar e manipular os usuários cadastrados no banco de dados.
User = get_user_model()


# FUNÇÃO: Define o formulário de cadastro de usuários.
# NO SITE: Tela de cadastro com nome de usuário, e-mail,
# senha e confirmação de senha.
# COMO FUNCIONA: Herda UserCreationForm do Django para
# aproveitar as validações de senha e a criação de usuários.
class CadastroForm(UserCreationForm):
    # Define o e-mail como campo obrigatório no cadastro.
    email = forms.EmailField(
        required=True,
        label='E-mail'
    )
    # Define o modelo e os campos utilizados no formulário de cadastro.
    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]

    # FUNÇÃO: Impede o cadastro de nomes de usuário duplicados.
    # NO SITE: Exibe uma mensagem de erro caso o nome já exista.
    # COMO FUNCIONA: Consulta o banco utilizando filter() e exists().
    # O iexact ignora diferenças entre letras maiúsculas e minúsculas.
    def clean_username(self):

        username = self.cleaned_data.get('username')

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'Este nome de usuário já está cadastrado.'
            )

        return username

    def clean_email(self):

        email = self.cleaned_data.get('email')

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Este e-mail já está cadastrado.'
            )

        return email


# FUNÇÃO: Define o formulário de edição de usuários.
# NO SITE: Formulário disponível no painel administrativo,
# na página de edição de um usuário.
# COMO FUNCIONA: Utiliza ModelForm para editar os dados
# de um usuário existente no banco de dados.
class UsuarioForm(forms.ModelForm):
    # Define os campos que o administrador pode editar,
# incluindo o status de ativação da conta (is_active).
    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'is_active'
        ]