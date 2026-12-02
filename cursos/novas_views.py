from urllib.parse import urlparse, parse_qs

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Aula, AulaConcluida, Curso, Inscricao, Modulo


def _usuario_inscrito(usuario, curso):
    return Inscricao.objects.filter(
        usuario=usuario,
        curso=curso
    ).exists()


def _video_embed_url(url):
    """Prepara links do YouTube e Vimeo para reprodução em iframe."""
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


@login_required
def area_aprendizagem(request, curso_id):
    curso = get_object_or_404(
        Curso,
        id=curso_id,
        publicado=True
    )

    if not _usuario_inscrito(request.user, curso):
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

    aulas_concluidas = set(
        AulaConcluida.objects.filter(
            usuario=request.user,
            aula__modulo__curso=curso
        ).values_list('aula_id', flat=True)
    )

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

    if not _usuario_inscrito(request.user, curso):
        messages.error(
            request,
            'Você precisa estar inscrito neste curso para acessar este módulo.'
        )
        return redirect('detalhes', curso_id=curso.id)

    aulas = Aula.objects.filter(
        modulo=modulo
    ).order_by('ordem', 'id')

    modulos = list(
        Modulo.objects.filter(curso=curso).order_by('ordem', 'id')
    )
    indice = next(
        i for i, item in enumerate(modulos)
        if item.id == modulo.id
    )

    modulo_anterior = modulos[indice - 1] if indice > 0 else None
    proximo_modulo = (
        modulos[indice + 1]
        if indice < len(modulos) - 1
        else None
    )

    aulas_concluidas = set(
        AulaConcluida.objects.filter(
            usuario=request.user,
            aula__modulo=modulo
        ).values_list('aula_id', flat=True)
    )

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

    if not _usuario_inscrito(request.user, curso):
        messages.error(
            request,
            'Você precisa estar inscrito neste curso para acessar esta aula.'
        )
        return redirect('detalhes', curso_id=curso.id)

    aulas_curso = list(
        Aula.objects.filter(
            modulo__curso=curso
        ).select_related('modulo').order_by(
            'modulo__ordem',
            'modulo__id',
            'ordem',
            'id'
        )
    )

    indice = next(
        i for i, item in enumerate(aulas_curso)
        if item.id == aula.id
    )
    aula_anterior = aulas_curso[indice - 1] if indice > 0 else None
    proxima_aula = (
        aulas_curso[indice + 1]
        if indice < len(aulas_curso) - 1
        else None
    )

    aula_concluida = AulaConcluida.objects.filter(
        usuario=request.user,
        aula=aula
    ).exists()

    return render(
        request,
        'cursos/aula.html',
        {
            'aula': aula,
            'curso': curso,
            'modulo': aula.modulo,
            'aula_anterior': aula_anterior,
            'proxima_aula': proxima_aula,
            'video_embed_url': _video_embed_url(aula.video_url) if aula.video_url else None,
            'aula_concluida': aula_concluida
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

    if not _usuario_inscrito(request.user, curso):
        messages.error(
            request,
            'Você precisa estar inscrito neste curso para concluir aulas.'
        )
        return redirect('detalhes', curso_id=curso.id)

    registro, criada = AulaConcluida.objects.get_or_create(
        usuario=request.user,
        aula=aula
    )

    if criada:
        messages.success(request, 'Aula marcada como concluída!')
    else:
        registro.delete()
        messages.success(request, 'Aula marcada como não concluída.')

    return redirect('detalhe_aula', aula_id=aula.id)
