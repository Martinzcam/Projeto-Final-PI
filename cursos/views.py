from urllib.parse import urlparse, parse_qs
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Count, Q
from .forms import CursoForm, ModuloForm, AulaForm
from accounts.decorators import admin_required
from .models import Curso, Modulo, Aula, Inscricao, AulaConcluida


def _video_embed_url(url):
    """Converte links do YouTube e Vimeo para URLs de incorporação."""
    dados = urlparse(url)
    dominio = dados.netloc.lower().replace('www.', '')
    partes = dados.path.strip('/').split('/')

    if dominio == 'youtu.be':
        video_id = partes[0] if partes else ''
        if video_id:
            return f'https://www.youtube-nocookie.com/embed/{video_id}'

    if dominio in ('youtube.com', 'm.youtube.com', 'youtube-nocookie.com'):
        if dados.path == '/watch':
            video_id = parse_qs(dados.query).get('v', [''])[0]
        elif len(partes) >= 2 and partes[0] in ('embed', 'shorts', 'live'):
            video_id = partes[1]
        else:
            video_id = ''
        if video_id:
            return f'https://www.youtube-nocookie.com/embed/{video_id}'

    if dominio in ('vimeo.com', 'player.vimeo.com'):
        video_id = partes[-1] if partes else ''
        if video_id.isdigit():
            return f'https://player.vimeo.com/video/{video_id}'

    return None


def _paginar(queryset, request, por_pagina=10):
    paginator = Paginator(queryset, por_pagina)
    pagina = paginator.get_page(request.GET.get('pagina'))
    paginas = paginator.get_elided_page_range(
        number=pagina.number,
        on_each_side=2,
        on_ends=1
    )
    return pagina, paginas


def home(request):
    return render(request, 'cursos/home.html')


def catalogo(request):
    busca = request.GET.get('busca', '').strip()
    cursos = Curso.objects.filter(publicado=True)

    if busca:
        cursos = cursos.filter(titulo__icontains=busca)

    pagina, paginas = _paginar(cursos.order_by('titulo', 'id'), request, 9)

    return render(
        request,
        'cursos/catalogo.html',
        {'cursos': pagina, 'pagina': pagina, 'paginas': paginas, 'busca': busca}
    )


def _usuario_inscrito_no_curso(usuario, curso):
    return Inscricao.objects.filter(
        usuario=usuario,
        curso=curso
    ).exists()


def detalhes(request, curso_id):
    curso = get_object_or_404(
        Curso,
        id=curso_id,
        publicado=True
    )

    inscrito = False

    if request.user.is_authenticated:
        inscrito = _usuario_inscrito_no_curso(
            request.user,
            curso
        )

    return render(
        request,
        'cursos/detalhes.html',
        {
            'curso': curso,
            'inscrito': inscrito
        }
    )


@login_required
@require_POST
def inscrever(request, curso_id):
    curso = get_object_or_404(
        Curso,
        id=curso_id,
        publicado=True
    )

    inscricao, criada = Inscricao.objects.get_or_create(
        usuario=request.user,
        curso=curso
    )

    if criada:
        messages.success(
            request,
            'Inscrição realizada com sucesso!'
        )
    else:
        messages.error(
            request,
            'Você já está inscrito neste curso.'
        )

    return redirect('detalhes', curso_id=curso.id)


@login_required
def meus_cursos(request):
    busca = request.GET.get('busca', '').strip()
    inscricoes = Inscricao.objects.filter(
        usuario=request.user
    ).select_related('curso').order_by('-data_inscricao', '-id')

    if busca:
        inscricoes = inscricoes.filter(curso__titulo__icontains=busca)

    pagina, paginas = _paginar(inscricoes, request, 9)

    return render(
        request,
        'cursos/meus_cursos.html',
        {'inscricoes': pagina, 'pagina': pagina, 'paginas': paginas, 'busca': busca}
    )


@login_required
def area_aprendizagem(request, curso_id):
    curso = get_object_or_404(
        Curso,
        id=curso_id,
        publicado=True
    )

    if not _usuario_inscrito_no_curso(request.user, curso):
        messages.error(
            request,
            'Você precisa estar inscrito neste curso para acessar a área de aprendizagem.'
        )

        return redirect('detalhes', curso_id=curso.id)

    busca = request.GET.get('busca', '').strip()
    modulos = Modulo.objects.filter(curso=curso).annotate(
        total_aulas=Count('aula')
    ).order_by('ordem', 'id')

    if busca:
        modulos = modulos.filter(titulo__icontains=busca)

    pagina, paginas = _paginar(modulos, request, 10)

    return render(
        request,
        'cursos/area_aprendizagem.html',
        {'curso': curso, 'modulos': pagina, 'pagina': pagina,
         'paginas': paginas, 'busca': busca}
    )


@login_required
def detalhe_modulo(request, modulo_id):
    modulo = get_object_or_404(
        Modulo.objects.select_related('curso'),
        id=modulo_id,
        curso__publicado=True
    )

    curso = modulo.curso

    if not _usuario_inscrito_no_curso(request.user, curso):
        messages.error(
            request,
            'Você precisa estar inscrito neste curso para acessar este módulo.'
        )

        return redirect('detalhes', curso_id=curso.id)

    busca = request.GET.get('busca', '').strip()
    aulas = Aula.objects.filter(modulo=modulo).order_by('ordem', 'id')
    if busca:
        aulas = aulas.filter(titulo__icontains=busca)
    pagina, paginas = _paginar(aulas, request, 10)

    modulos = Modulo.objects.filter(curso=curso)
    modulo_anterior = modulos.filter(
        Q(ordem__lt=modulo.ordem) | Q(ordem=modulo.ordem, id__lt=modulo.id)
    ).order_by('-ordem', '-id').first()
    proximo_modulo = modulos.filter(
        Q(ordem__gt=modulo.ordem) | Q(ordem=modulo.ordem, id__gt=modulo.id)
    ).order_by('ordem', 'id').first()

    aulas_concluidas = set(AulaConcluida.objects.filter(
        usuario=request.user,
        aula_id__in=pagina.object_list.values_list('id', flat=True)
    ).values_list('aula_id', flat=True))

    return render(
        request,
        'cursos/modulo.html',
        {'curso': curso, 'modulo': modulo, 'aulas': pagina,
         'pagina': pagina, 'paginas': paginas, 'busca': busca,
         'modulo_anterior': modulo_anterior, 'proximo_modulo': proximo_modulo,
         'aulas_concluidas': aulas_concluidas}
    )


@login_required
def detalhe_aula(request, aula_id):
    aula = get_object_or_404(
        Aula.objects.select_related('modulo__curso'),
        id=aula_id,
        modulo__curso__publicado=True
    )

    curso = aula.modulo.curso

    if not _usuario_inscrito_no_curso(request.user, curso):
        messages.error(
            request,
            'Você precisa estar inscrito neste curso para acessar esta aula.'
        )

        return redirect('detalhes', curso_id=curso.id)

    aulas_curso = Aula.objects.filter(modulo__curso=curso)
    ordem_modulo = aula.modulo.ordem
    ordem_aula = aula.ordem
    modulo_id = aula.modulo_id

    anterior = (
        Q(modulo__ordem__lt=ordem_modulo) |
        Q(modulo__ordem=ordem_modulo, modulo_id__lt=modulo_id) |
        Q(modulo__ordem=ordem_modulo, modulo_id=modulo_id, ordem__lt=ordem_aula) |
        Q(modulo__ordem=ordem_modulo, modulo_id=modulo_id, ordem=ordem_aula, id__lt=aula.id)
    )
    seguinte = (
        Q(modulo__ordem__gt=ordem_modulo) |
        Q(modulo__ordem=ordem_modulo, modulo_id__gt=modulo_id) |
        Q(modulo__ordem=ordem_modulo, modulo_id=modulo_id, ordem__gt=ordem_aula) |
        Q(modulo__ordem=ordem_modulo, modulo_id=modulo_id, ordem=ordem_aula, id__gt=aula.id)
    )

    aula_anterior = aulas_curso.filter(anterior).select_related('modulo').order_by(
        '-modulo__ordem', '-modulo_id', '-ordem', '-id'
    ).first()
    proxima_aula = aulas_curso.filter(seguinte).select_related('modulo').order_by(
        'modulo__ordem', 'modulo_id', 'ordem', 'id'
    ).first()

    aula_concluida = AulaConcluida.objects.filter(
        usuario=request.user, aula=aula
    ).exists()

    return render(
        request,
        'cursos/aula.html',
        {
            'aula_concluida': aula_concluida,
            'aula': aula,
            'curso': curso,
            'modulo': aula.modulo,
            'aula_anterior': aula_anterior,
            'proxima_aula': proxima_aula,
            'video_embed_url': _video_embed_url(aula.video_url) if aula.video_url else None
        }
    )


@login_required
@require_POST
def alternar_aula_concluida(request, aula_id):
    aula = get_object_or_404(
        Aula.objects.select_related('modulo__curso'),
        id=aula_id,
        modulo__curso__publicado=True
    )
    curso = aula.modulo.curso

    if not _usuario_inscrito_no_curso(request.user, curso):
        messages.error(request, 'Você precisa estar inscrito neste curso para concluir aulas.')
        return redirect('detalhes', curso_id=curso.id)

    registro, criada = AulaConcluida.objects.get_or_create(
        usuario=request.user, aula=aula
    )
    if not criada:
        registro.delete()

    return redirect('detalhe_aula', aula_id=aula.id)


@admin_required
def gerenciar_cursos(request):
    busca = request.GET.get('busca', '').strip()
    cursos = Curso.objects.all()
    if busca:
        cursos = cursos.filter(titulo__icontains=busca)
    pagina, paginas = _paginar(cursos.order_by('titulo', 'id'), request, 10)
    return render(request, 'cursos/gerenciar_cursos.html',
                  {'cursos': pagina, 'pagina': pagina, 'paginas': paginas, 'busca': busca})

@admin_required
def criar_curso(request):

    if request.method == 'POST':

        form = CursoForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('gerenciar_cursos')

    else:
        form = CursoForm()

    return render(
        request,
        'cursos/form_curso.html',
        {'form': form, 'titulo': 'Cadastrar curso'}
    )
    
@admin_required
def editar_curso(request, curso_id):

    curso = get_object_or_404(Curso, id=curso_id)

    if request.method == 'POST':

        form = CursoForm(
            request.POST,
            request.FILES,
            instance=curso
        )

        if form.is_valid():
            form.save()
            return redirect('gerenciar_cursos')

    else:
        form = CursoForm(instance=curso)

    return render(
        request,
        'cursos/form_curso.html',
        {'form': form, 'titulo': 'Editar curso'}
    )

@admin_required
def excluir_curso(request, curso_id):

    curso = get_object_or_404(Curso, id=curso_id)

    if request.method == 'POST':
        curso.delete()
        return redirect('gerenciar_cursos')

    return render(
        request,
        'cursos/excluir_curso.html',
        {'curso': curso}
    )

#Funções para as funcionalidades dos Módulos#

@admin_required
def gerenciar_modulos(request):
    busca = request.GET.get('busca', '').strip()
    modulos = Modulo.objects.select_related('curso')
    if busca:
        modulos = modulos.filter(
            Q(titulo__icontains=busca) | Q(curso__titulo__icontains=busca)
        )
    pagina, paginas = _paginar(
        modulos.order_by('curso__titulo', 'curso_id', 'ordem', 'id'), request, 10
    )
    return render(request, 'cursos/gerenciar_modulos.html',
                  {'modulos': pagina, 'pagina': pagina, 'paginas': paginas, 'busca': busca})

@admin_required
def criar_modulo(request):

    if request.method == 'POST':

        form = ModuloForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('gerenciar_modulos')

    else:
        form = ModuloForm()

    return render(
        request,
        'cursos/form_administrativo.html',
        {
            'form': form,
            'titulo': 'Cadastrar módulo',
            'voltar': 'gerenciar_modulos'
        }
    )

@admin_required
def editar_modulo(request, modulo_id):

    modulo = get_object_or_404(Modulo, id=modulo_id)

    if request.method == 'POST':

        form = ModuloForm(request.POST, instance=modulo)

        if form.is_valid():
            form.save()
            return redirect('gerenciar_modulos')

    else:
        form = ModuloForm(instance=modulo)

    return render(
        request,
        'cursos/form_administrativo.html',
        {
            'form': form,
            'titulo': 'Editar módulo',
            'voltar': 'gerenciar_modulos'
        }
    )

@admin_required
def excluir_modulo(request, modulo_id):

    modulo = get_object_or_404(Modulo, id=modulo_id)

    if request.method == 'POST':
        modulo.delete()
        return redirect('gerenciar_modulos')

    return render(
        request,
        'cursos/excluir_administrativo.html',
        {
            'objeto': modulo,
            'titulo': 'Excluir módulo',
            'aviso': 'As aulas deste módulo também serão excluídas.',
            'voltar': 'gerenciar_modulos'
        }
    )


#Funções para as funcionalidades das Aulas#

@admin_required
def gerenciar_aulas(request):
    busca = request.GET.get('busca', '').strip()
    aulas = Aula.objects.select_related('modulo__curso')
    if busca:
        aulas = aulas.filter(
            Q(titulo__icontains=busca) |
            Q(modulo__titulo__icontains=busca) |
            Q(modulo__curso__titulo__icontains=busca)
        )
    pagina, paginas = _paginar(
        aulas.order_by('modulo__curso__titulo', 'modulo__curso_id', 'modulo__ordem', 'modulo_id', 'ordem', 'id'),
        request, 10
    )
    return render(request, 'cursos/gerenciar_aulas.html',
                  {'aulas': pagina, 'pagina': pagina, 'paginas': paginas, 'busca': busca})

@admin_required
def criar_aula(request):

    if request.method == 'POST':

        form = AulaForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('gerenciar_aulas')

    else:
        form = AulaForm()

    return render(
        request,
        'cursos/form_administrativo.html',
        {
            'form': form,
            'titulo': 'Cadastrar aula',
            'voltar': 'gerenciar_aulas'
        }
    )

@admin_required
def editar_aula(request, aula_id):

    aula = get_object_or_404(Aula, id=aula_id)

    if request.method == 'POST':

        form = AulaForm(request.POST, instance=aula)

        if form.is_valid():
            form.save()
            return redirect('gerenciar_aulas')

    else:
        form = AulaForm(instance=aula)

    return render(
        request,
        'cursos/form_administrativo.html',
        {
            'form': form,
            'titulo': 'Editar aula',
            'voltar': 'gerenciar_aulas'
        }
    )

@admin_required
def excluir_aula(request, aula_id):

    aula = get_object_or_404(Aula, id=aula_id)

    if request.method == 'POST':
        aula.delete()
        return redirect('gerenciar_aulas')

    return render(
        request,
        'cursos/excluir_administrativo.html',
        {
            'objeto': aula,
            'titulo': 'Excluir aula',
            'aviso': 'Esta ação não poderá ser desfeita.',
            'voltar': 'gerenciar_aulas'
        }
    )