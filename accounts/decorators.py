from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

# FUNÇÃO: Restringe o acesso às funcionalidades administrativas.
# NO SITE: Impede que usuários comuns acessem o painel
# administrativo, mesmo digitando a URL diretamente.
# COMO FUNCIONA: Verifica a autenticação e a permissão is_staff.
# Evita repetir a mesma verificação em várias views.
def admin_required(view):

    # Exige que o usuário esteja autenticado.
    # wraps preserva as informações da função original.
    @login_required
    @wraps(view)
    def verificar(request, *args, **kwargs):

        if not request.user.is_staff:
            raise PermissionDenied

        # Executa a view original caso o acesso seja permitido.
        return view(request, *args, **kwargs)

    return verificar