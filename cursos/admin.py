from django.contrib import admin
from .models import Curso, Modulo, Aula, Inscricao, AulaConcluida

# FUNÇÃO: Registra os modelos no painel nativo do Django.
# NO SITE: Disponibiliza as tabelas na interface /admin/.
# COMO FUNCIONA: admin.site.register() permite gerenciar
# os registros dos modelos pelo Django Admin.

admin.site.register(Curso)
admin.site.register(Modulo)
admin.site.register(Aula)
admin.site.register(Inscricao)
admin.site.register(AulaConcluida)
