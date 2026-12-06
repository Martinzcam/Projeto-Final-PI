from django.db import models
from django.conf import settings


# FUNÇÃO: Representa os cursos cadastrados no banco de dados.
# NO SITE: Cada curso aparece como um card no catálogo,
# contendo título, descrição e imagem de capa.
# COMO FUNCIONA: Cada atributo representa um campo da tabela.
class Curso(models.Model):

    titulo = models.CharField(max_length=100)
    descricao = models.TextField()

    # Registra automaticamente a data de criação.
    data_criacao = models.DateTimeField(auto_now_add=True)

    # Define se o curso pode aparecer no catálogo público.
    publicado = models.BooleanField(default=False)

    # Permite armazenar uma imagem de capa opcional.
    capa = models.ImageField(upload_to='capas/', blank=True)

    # Representa o objeto pelo título do curso.
    def __str__(self):
        return self.titulo


# FUNÇÃO: Representa os módulos pertencentes a um curso.
# NO SITE: São as divisões de conteúdo exibidas na área
# de aprendizagem do curso.
# COMO FUNCIONA: ForeignKey estabelece uma relação de 1:N,
# permitindo que um curso tenha vários módulos.
class Modulo(models.Model):

    # CASCADE exclui os módulos quando o curso é excluído.
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE)

    titulo = models.CharField(max_length=100)
    descricao = models.TextField()

    # Define a posição do módulo dentro do curso.
    ordem = models.IntegerField()

    def __str__(self):
        return self.titulo


# FUNÇÃO: Representa as aulas pertencentes a um módulo.
# NO SITE: Página que apresenta o título, conteúdo textual
# e acesso ao vídeo cadastrado para a aula.
# COMO FUNCIONA: ForeignKey permite que um módulo
# possua várias aulas.
class Aula(models.Model):

    modulo = models.ForeignKey(Modulo, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=100)
    conteudo = models.TextField()

    # Define a posição da aula dentro do módulo.
    ordem = models.IntegerField()

    # Armazena opcionalmente o endereço do vídeo.
    video_url = models.URLField(blank=True)

    def __str__(self):
        return self.titulo


# FUNÇÃO: Registra a inscrição de um usuário em um curso.
# NO SITE: Permite realizar inscrições e visualizar
# os cursos na página Meus cursos.
# COMO FUNCIONA: Relaciona usuários e cursos, permitindo
# que um usuário participe de vários cursos e vice-versa.
class Inscricao(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE
    )

    # Registra automaticamente a data da inscrição.
    data_inscricao = models.DateTimeField(auto_now_add=True)

    # Impede inscrições duplicadas no mesmo curso.
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'curso'],
                name='inscricao_unica_por_usuario_curso'
            )
        ]

    def __str__(self):
        return f'{self.usuario.username} - {self.curso.titulo}'

class AulaConcluida(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE)
    data_conclusao = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'aula'],
                name='aula_concluida_unica_por_usuario'
            )
        ]

    def __str__(self):
        return f'{self.usuario.username} - {self.aula.titulo}'
