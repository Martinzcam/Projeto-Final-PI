from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Aula, AulaConcluida, Curso, Inscricao, Modulo


class NovasFuncionalidadesTests(TestCase):

    def setUp(self):
        User = get_user_model()
        self.aluno = User.objects.create_user(
            username='aluno_teste',
            password='senha123'
        )
        self.outro_aluno = User.objects.create_user(
            username='outro_aluno',
            password='senha123'
        )
        self.curso = Curso.objects.create(
            titulo='Curso de Teste',
            descricao='Descrição.',
            publicado=True
        )
        self.modulo = Modulo.objects.create(
            curso=self.curso,
            titulo='Módulo 1',
            descricao='Descrição.',
            ordem=1
        )
        self.aula = Aula.objects.create(
            modulo=self.modulo,
            titulo='Aula 1',
            conteudo='Conteúdo da aula.',
            ordem=1,
            video_url='https://www.youtube.com/watch?v=abc123'
        )
        Inscricao.objects.create(usuario=self.aluno, curso=self.curso)

    def test_catalogo_mostra_seis_cursos_por_pagina(self):
        for numero in range(7):
            Curso.objects.create(
                titulo=f'Curso {numero}',
                descricao='Descrição.',
                publicado=True
            )

        response = self.client.get(reverse('catalogo'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['cursos']), 6)
        self.assertEqual(response.context['pagina'].paginator.num_pages, 2)

    def test_pesquisa_e_preservada_na_paginacao(self):
        for numero in range(7):
            Curso.objects.create(
                titulo=f'Python {numero}',
                descricao='Descrição.',
                publicado=True
            )

        response = self.client.get(reverse('catalogo'), {'busca': 'Python'})

        self.assertContains(response, 'busca=Python')

    def test_video_youtube_gera_link_de_incorporacao(self):
        self.client.force_login(self.aluno)

        response = self.client.get(
            reverse('detalhe_aula', kwargs={'aula_id': self.aula.id})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'https://www.youtube-nocookie.com/embed/abc123'
        )

    def test_aluno_consegue_marcar_aula_como_concluida(self):
        self.client.force_login(self.aluno)

        response = self.client.post(
            reverse(
                'alternar_aula_concluida',
                kwargs={'aula_id': self.aula.id}
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            AulaConcluida.objects.filter(
                usuario=self.aluno,
                aula=self.aula
            ).exists()
        )

    def test_aluno_consegue_desmarcar_aula_concluida(self):
        AulaConcluida.objects.create(
            usuario=self.aluno,
            aula=self.aula
        )
        self.client.force_login(self.aluno)

        self.client.post(
            reverse(
                'alternar_aula_concluida',
                kwargs={'aula_id': self.aula.id}
            )
        )

        self.assertFalse(
            AulaConcluida.objects.filter(
                usuario=self.aluno,
                aula=self.aula
            ).exists()
        )

    def test_usuario_nao_inscrito_nao_consegue_concluir_aula(self):
        self.client.force_login(self.outro_aluno)

        response = self.client.post(
            reverse(
                'alternar_aula_concluida',
                kwargs={'aula_id': self.aula.id}
            ),
            follow=True
        )

        self.assertContains(
            response,
            'Você precisa estar inscrito neste curso'
        )
        self.assertFalse(
            AulaConcluida.objects.filter(
                usuario=self.outro_aluno,
                aula=self.aula
            ).exists()
        )
