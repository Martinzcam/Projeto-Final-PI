from django import forms
from .models import Curso, Modulo, Aula


# FUNÇÃO: Define o formulário de cadastro e edição de cursos.
# NO SITE: Formulário disponível na área administrativa,
# contendo título, descrição, publicação e imagem de capa.
# COMO FUNCIONA: ModelForm utiliza os campos do modelo Curso
# para gerar e validar o formulário.
class CursoForm(forms.ModelForm):

    class Meta:
        model = Curso
        fields = ['titulo', 'descricao', 'publicado', 'capa']


# FUNÇÃO: Define o formulário de cadastro e edição de módulos.
# NO SITE: Permite ao administrador selecionar um curso,
# informar o título, descrição e ordem do módulo.
# COMO FUNCIONA: Utiliza os campos do modelo Modulo.
class ModuloForm(forms.ModelForm):

    class Meta:
        model = Modulo
        fields = ['curso', 'titulo', 'descricao', 'ordem']


# FUNÇÃO: Define o formulário de cadastro e edição de aulas.
# NO SITE: Permite selecionar o módulo, cadastrar o conteúdo,
# definir a ordem e informar o endereço do vídeo.
# COMO FUNCIONA: Utiliza os campos do modelo Aula
# para gerar e validar o formulário.
class AulaForm(forms.ModelForm):

    class Meta:
        model = Aula
        fields = [
            'modulo',
            'titulo',
            'conteudo',
            'ordem',
            'video_url'
        ]