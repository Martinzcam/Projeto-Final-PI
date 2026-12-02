from urllib.parse import urlparse, parse_qs
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Prefetch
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


def home(request):
    return render(request, 'cursos/home.html')


def catalogo(request):

    busca = request.GET.get('busca', '').strip()

    cursos = Curso.objects.filter(publicado=True)

    if busca:
        cursos = cursos.filter(titulo__icontains=busca)

    paginator = Paginator(cursos, 6)
    pagina = paginator.get_page(request.GET.get('pagina'))

    return render(
        request,
        'cursos/catalogo.html',
        {
            'cursos': pagina,
            'pagina': pagina,
            'busca': busca
        }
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
    inscricoes = Inscricao.objects.filter(
        usuario=request.user
    ).select_related('curso').order_by('-data_inscricao')

    return render(
        request,
        'cursos/meus_cursos.html',
        {'inscricoes': inscricoes}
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

    modulos = Modulo.objects.filter(
        curso=curso
    ).order_by('ordem', 'id').prefetch_related(
        Prefetch(
            'aula_set',
            queryset=Aula.objects.order_by('ordem', 'id')
        )
    )

    aulas_concluidas = set(AulaConcluida.objects.filter(
        usuario=request.user,
        aula__modulo__curso=curso
    ).values_list('aula_id', flat=True))

    return render(
        request,
        'cursos/area_aprendizagem.html',
        {
            'curso': curso,
            'modulos': modulos,
            'aulas_concluidas': aulas_concluidas
        }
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

    aulas = Aula.objects.filter(
        modulo=modulo
    ).order_by('ordem', 'id')

    modulos = list(
        Modulo.objects.filter(
            curso=curso
        ).order_by('ordem', 'id')
    )

    indice = next(
        i for i, item in enumerate(modulos)
        if item.id == modulo.id
    )

    modulo_anterior = (
        modulos[indice - 1] if indice > 0 else None
    )

    proximo_modulo = (
        modulos[indice + 1]
        if indice < len(modulos) - 1
        else None
    )

    aulas_concluidas = set(AulaConcluida.objects.filter(
        usuario=request.user,
        aula__modulo=modulo
    ).values_list('aula_id', flat=True))

    return render(
        request,
        'cursos/modulo.html',
        {
            'curso': curso,
            'modulo': modulo,
            'aulas': aulas,
            'modulo_anterior': modulo_anterior,
            'proximo_modulo': proximo_modulo,
            'aulas_concluidas': aulas_concluidas
        }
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

    # Busca todas as aulas do curso na ordem dos módulos e das aulas.
    aulas_curso = list(
        Aula.objects.filter(
            modulo__curso=curso
        ).select_related(
            'modulo'
        ).order_by(
            'modulo__ordem',
            'modulo__id',
            'ordem',
            'id'
        )
    )

    # Descobre a posição da aula atual.
    indice = next(
        i for i, item in enumerate(aulas_curso)
        if item.id == aula.id
    )

    # Identifica a aula anterior e a próxima.
    aula_anterior = (
        aulas_curso[indice - 1] if indice > 0 else None
    )

    proxima_aula = (
        aulas_curso[indice + 1]
        if indice < len(aulas_curso) - 1
        else None
    )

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

    cursos = Curso.objects.all()

    return render(
        request,
        'cursos/gerenciar_cursos.html',
        {'cursos': cursos}
    )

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

    modulos = Modulo.objects.all()

    return render(
        request,
        'cursos/gerenciar_modulos.html',
        {'modulos': modulos}
    )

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

    aulas = Aula.objects.all()

    return render(
        request,
        'cursos/gerenciar_aulas.html',
        {'aulas': aulas}
    )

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