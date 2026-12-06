from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Curso, Modulo, Aula, Inscricao


class PaginacaoListasTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.aluno = User.objects.create_user(
            username='aluno_paginacao',
            password='senha123'
        )
        self.admin = User.objects.create_user(
            username='admin_paginacao',
            password='senha123',
            is_staff=True
        )
        self.curso = Curso.objects.create(
            titulo='Curso principal',
            descricao='Descrição',
            publicado=True
        )
        Inscricao.objects.create(usuario=self.aluno, curso=self.curso)

    def test_catalogo_pagina_e_preserva_pesquisa(self):
        for numero in range(12):
            Curso.objects.create(
                titulo=f'Curso teste {numero:02d}',
                descricao='Descrição',
                publicado=True
            )

        response = self.client.get(
            reverse('catalogo'),
            {'busca': 'Curso teste', 'pagina': 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].number, 2)
        self.assertEqual(len(response.context['cursos']), 3)
        self.assertContains(response, 'busca=Curso%20teste')

    def test_area_aprendizagem_pagina_modulos(self):
        for numero in range(12):
            Modulo.objects.create(
                curso=self.curso,
                titulo=f'Módulo {numero:02d}',
                descricao='Descrição',
                ordem=numero
            )

        self.client.force_login(self.aluno)
        response = self.client.get(
            reverse('area_aprendizagem', kwargs={'curso_id': self.curso.id}),
            {'pagina': 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].number, 2)
        self.assertEqual(len(response.context['modulos']), 2)

    def test_detalhe_modulo_pagina_aulas_e_pesquisa(self):
        modulo = Modulo.objects.create(
            curso=self.curso,
            titulo='Módulo de teste',
            descricao='Descrição',
            ordem=1
        )
        for numero in range(12):
            Aula.objects.create(
                modulo=modulo,
                titulo=f'Aula teste {numero:02d}',
                conteudo='Conteúdo',
                ordem=numero
            )

        self.client.force_login(self.aluno)
        response = self.client.get(
            reverse('detalhe_modulo', kwargs={'modulo_id': modulo.id}),
            {'busca': 'Aula teste', 'pagina': 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].number, 2)
        self.assertEqual(len(response.context['aulas']), 2)

    def test_pagina_invalida_redireciona_para_ultima_pagina(self):
        for numero in range(11):
            Curso.objects.create(
                titulo=f'Curso extra {numero}',
                descricao='Descrição',
                publicado=True
            )

        response = self.client.get(reverse('catalogo'), {'pagina': '9999'})
        pagina = response.context['pagina']
        self.assertEqual(pagina.number, pagina.paginator.num_pages)

    def test_catalogo_sem_resultados_exibe_lista_vazia(self):
        response = self.client.get(reverse('catalogo'), {'busca': 'nao existe'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].paginator.count, 0)
        self.assertContains(response, 'Nenhum curso encontrado')

    def test_tela_administrativa_de_cursos_pagina_e_pesquisa(self):
        for numero in range(12):
            Curso.objects.create(
                titulo=f'Curso admin {numero:02d}',
                descricao='Descrição',
                publicado=False
            )

        self.client.force_login(self.admin)
        response = self.client.get(
            reverse('gerenciar_cursos'),
            {'busca': 'Curso admin', 'pagina': 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].number, 2)
        self.assertEqual(len(response.context['cursos']), 2)

    def test_tela_administrativa_de_modulos_pagina_e_pesquisa(self):
        for numero in range(12):
            Modulo.objects.create(
                curso=self.curso,
                titulo=f'Módulo admin {numero:02d}',
                descricao='Descrição',
                ordem=numero
            )

        self.client.force_login(self.admin)
        response = self.client.get(
            reverse('gerenciar_modulos'),
            {'busca': 'Módulo admin', 'pagina': 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].number, 2)
        self.assertEqual(len(response.context['modulos']), 2)

    def test_tela_administrativa_de_aulas_pagina(self):
        modulo = Modulo.objects.create(
            curso=self.curso,
            titulo='Módulo administrativo',
            descricao='Descrição',
            ordem=1
        )
        for numero in range(12):
            Aula.objects.create(
                modulo=modulo,
                titulo=f'Aula administrativa {numero:02d}',
                conteudo='Conteúdo',
                ordem=numero
            )

        self.client.force_login(self.admin)
        response = self.client.get(
            reverse('gerenciar_aulas'),
            {'busca': 'Aula administrativa', 'pagina': 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pagina'].number, 2)
        self.assertEqual(len(response.context['aulas']), 2)
