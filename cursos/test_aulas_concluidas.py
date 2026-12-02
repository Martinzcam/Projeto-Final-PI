from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Aula, AulaConcluida, Curso, Inscricao, Modulo


class AulaConcluidaTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.aluno = User.objects.create_user(username='aluno', password='senha123')
        self.curso = Curso.objects.create(titulo='Curso', descricao='Descrição', publicado=True)
        self.modulo = Modulo.objects.create(curso=self.curso, titulo='Módulo', descricao='Descrição', ordem=1)
        self.aula = Aula.objects.create(modulo=self.modulo, titulo='Aula', conteudo='Conteúdo', ordem=1)
        Inscricao.objects.create(usuario=self.aluno, curso=self.curso)
        self.client.force_login(self.aluno)

    def test_aluno_marca_e_desmarca_aula(self):
        url = reverse('alternar_aula_concluida', kwargs={'aula_id': self.aula.id})
        self.client.post(url)
        self.assertTrue(AulaConcluida.objects.filter(usuario=self.aluno, aula=self.aula).exists())
        self.client.post(url)
        self.assertFalse(AulaConcluida.objects.filter(usuario=self.aluno, aula=self.aula).exists())
