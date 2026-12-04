# Knoow — Plataforma de Ensino Online

O Knoow é uma plataforma de ensino online desenvolvida como trabalho final da disciplina de Programação para Internet (PI), do curso de Informática.

O sistema permite que estudantes encontrem cursos, realizem inscrições e acessem conteúdos organizados em módulos e aulas. A plataforma também possui uma área administrativa própria para o gerenciamento dos usuários e dos conteúdos disponibilizados.

---

## 1. Objetivo do projeto

O objetivo do Knoow é facilitar o acesso à educação por meio de uma plataforma digital simples, organizada e intuitiva.

O sistema busca oferecer um ambiente de aprendizagem que permita aos estudantes acessar conteúdos educacionais e aos administradores gerenciar as informações da plataforma.

---

## 2. Funcionalidades

### Autenticação

- Cadastro de novos usuários.
- Login utilizando nome de usuário e senha.
- Logout da conta.
- Validação dos dados dos formulários.
- Verificação de nomes de usuário e e-mails duplicados.
- Exibição de mensagens de sucesso e erro.

### Catálogo de cursos

- Listagem dos cursos publicados.
- Pesquisa de cursos pelo título.
- Exibição de imagens de capa.
- Visualização das informações de cada curso.

### Inscrições

- Inscrição de usuários em cursos.
- Registro automático da data de inscrição.
- Impedimento de inscrições duplicadas.
- Página Meus cursos, com os cursos em que o usuário está inscrito.

### Área de aprendizagem

- Visualização dos módulos de cada curso.
- Listagem das aulas de cada módulo.
- Exibição dos conteúdos textuais das aulas.
- Cadastro de endereços de vídeos.
- Organização dos módulos e aulas pela ordem cadastrada.
- Navegação entre módulos e aulas.

### Painel administrativo

- Painel administrativo integrado à plataforma.
- Visualização da quantidade de usuários, cursos, módulos e aulas.
- Listagem e edição de usuários comuns.
- Ativação e desativação de contas.
- Cadastro, edição e exclusão de cursos.
- Cadastro, edição e exclusão de módulos.
- Cadastro, edição e exclusão de aulas.
- Gerenciamento das imagens de capa dos cursos.
- Controle de publicação dos cursos.
- Acesso ao painel administrativo nativo do Django.

### Segurança e controle de acesso

- Autenticação de usuários pelo Django.
- Restrição da área administrativa aos usuários autorizados.
- Restrição dos conteúdos de aprendizagem aos alunos inscritos.
- Proteção contra acessos indevidos por URLs.
- Proteção CSRF nos formulários.
- Armazenamento seguro de senhas por meio dos mecanismos do Django.
- Separação das inscrições de cada usuário.

### Interface

- Identidade visual própria do Knoow.
- Favicon personalizado.
- Layout responsivo.
- Padronização das páginas por meio de um template base.
- Formulários, botões e mensagens estilizados.
- Interface desenvolvida com HTML e CSS.
- Funcionalidades principais sem dependência de JavaScript próprio.

### Funcionalidades em validação

- Reprodução de vídeos diretamente na plataforma.
- Paginação do catálogo de cursos.
- Controle individual de aulas assistidas.

---

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem de programação principal |
| Django | Framework de desenvolvimento web |
| SQLite | Banco de dados |
| HTML5 | Estrutura das páginas |
| CSS3 | Estilização e responsividade |
| Pillow | Processamento e validação de imagens |
| Django ORM | Consultas e manipulação do banco de dados |
| Git | Controle de versão |
| GitHub | Hospedagem do código e colaboração |
| GitHub Projects | Organização e acompanhamento das atividades |

As dependências e suas respectivas versões estão registradas no arquivo `requirements.txt`.

---

## 4. Requisitos para execução

Para executar o projeto localmente, é necessário possuir:

- Python 3.10 ou superior, compatível com a versão do Django utilizada.
- Git.
- Pip.
- Navegador web.
- Conexão com a internet para baixar o repositório e instalar as dependências.

Não é necessário instalar um servidor de banco de dados separado, pois o projeto utiliza SQLite.

---

## 5. Instalação do projeto

### 5.1. Clonar o repositório

```bash
git clone https://github.com/Martinzcam/Projeto-Final-PI.git
```

### 5.2. Acessar a pasta do projeto

```bash
cd Projeto-Final-PI
```

### 5.3. Criar o ambiente virtual

```bash
python -m venv venv
```

### 5.4. Ativar o ambiente virtual

No Windows, utilizando PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
source venv/bin/activate
```

### 5.5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5.6. Aplicar as migrações

```bash
python manage.py migrate
```

Esse comando cria as tabelas necessárias para o funcionamento do sistema.

---

## 6. Criar um administrador

Para criar uma conta administrativa, execute:

```bash
python manage.py createsuperuser
```

Informe os dados solicitados pelo terminal.

Após realizar o login na plataforma com essa conta, o botão Administração será disponibilizado no menu de navegação.

Também será possível acessar o painel administrativo nativo do Django pelo endereço:

```text
http://127.0.0.1:8000/admin/
```

---

## 7. Executar o projeto

Com o ambiente virtual ativado, execute:

```bash
python manage.py runserver
```

Acesse a plataforma pelo navegador:

```text
http://127.0.0.1:8000/
```

Para encerrar o servidor, pressione `Ctrl + C` no terminal.

---

## 8. Estrutura do projeto

```text
Projeto-Final-PI/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   ├── admin.py
│   ├── decorators.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── cursos/
│   ├── migrations/
│   ├── templates/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── img/
│       └── favicon.svg
│
├── templates/
│   └── base.html
│
├── docs/
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

### Responsabilidade dos diretórios

- **accounts:** responsável pelo cadastro, autenticação, gerenciamento de usuários e controle de permissões administrativas.
- **cursos:** responsável pelo gerenciamento de cursos, módulos, aulas, inscrições e área de aprendizagem.
- **config:** contém as configurações gerais e as rotas principais do projeto.
- **static:** armazena os arquivos estáticos da plataforma, como CSS e favicon.
- **templates:** contém o template base compartilhado pelas páginas.
- **docs:** reúne documentos técnicos do projeto.
- **media:** diretório utilizado para armazenar arquivos enviados pelos usuários, como imagens de capa dos cursos.

---

## 9. Arquitetura do sistema

O projeto utiliza a arquitetura MVT (Model, View e Template) do Django.

### Model

Responsável pela estrutura dos dados e pela comunicação com o banco de dados.

### View

Responsável por receber as requisições, executar as regras de negócio, consultar o banco de dados e retornar as respostas.

### Template

Responsável pela apresentação das informações ao usuário por meio das páginas HTML.

### URL

Responsável por associar os endereços acessados pelo navegador às views correspondentes.

### Form

Responsável pela definição dos formulários e pela validação dos dados enviados pelos usuários.

---

## 10. Banco de dados

O sistema utiliza SQLite e realiza suas operações por meio do ORM do Django.

### Principais modelos

| Modelo | Responsabilidade |
|---|---|
| User | Armazenar os dados dos usuários |
| Curso | Armazenar as informações dos cursos |
| Modulo | Organizar os conteúdos de um curso |
| Aula | Armazenar os conteúdos das aulas |
| Inscricao | Relacionar usuários e cursos |

### Relacionamentos

- Um curso pode possuir vários módulos.
- Um módulo pode possuir várias aulas.
- Um usuário pode realizar inscrições em vários cursos.
- Um curso pode possuir vários usuários inscritos.
- Um usuário não pode possuir duas inscrições no mesmo curso.

O Django ORM permite realizar consultas, inserções, atualizações e exclusões sem a necessidade de escrever comandos SQL diretamente.

---

## 11. Testes automatizados

O projeto possui testes automatizados desenvolvidos com as ferramentas de teste do Django.

Os testes verificam comportamentos relacionados à autenticação, navegação e controle de acesso à área de aprendizagem.

Para executar todos os testes:

```bash
python manage.py test
```

Para executar somente os testes do aplicativo accounts:

```bash
python manage.py test accounts
```

Para executar somente os testes do aplicativo cursos:

```bash
python manage.py test cursos
```

Para verificar as configurações do projeto:

```bash
python manage.py check
```

---

## 12. Organização e metodologia de desenvolvimento

O desenvolvimento do projeto é organizado por meio de issues, branches, pull requests, milestones e um quadro Kanban no GitHub Projects.

O fluxo de desenvolvimento consiste em:

1. Definir as atividades por meio de issues.
2. Criar uma branch para o desenvolvimento da atividade.
3. Implementar a funcionalidade.
4. Realizar testes e verificações.
5. Registrar as alterações por meio de commits.
6. Criar um pull request.
7. Revisar e integrar as alterações à branch principal.
8. Atualizar o andamento da atividade no Kanban.

Esse processo permite acompanhar o desenvolvimento, organizar as responsabilidades e manter o histórico das alterações realizadas.

### Links do projeto

- [Repositório GitHub](https://github.com/Martinzcam/Projeto-Final-PI)
- [Issues do projeto](https://github.com/Martinzcam/Projeto-Final-PI/issues)
- [Quadro Kanban](https://github.com/users/Martinzcam/projects/5)

---

## 13. Documentação

A documentação do projeto contempla:

- Documento de visão geral.
- Requisitos funcionais.
- Requisitos não funcionais.
- Diagrama de casos de uso.
- Diagrama de classes.
- Documentação técnica.
- Instruções de instalação e execução.

---

## 14. Observações importantes

- O banco de dados SQLite é criado localmente durante a aplicação das migrações.
- As dependências devem ser instaladas por meio do arquivo `requirements.txt`.
- As imagens de capa enviadas durante a utilização do sistema são armazenadas no diretório de mídia.
- As migrações devem ser aplicadas antes da execução do projeto.
- A configuração atual é destinada ao ambiente de desenvolvimento local.
- Antes de disponibilizar a plataforma em produção, é necessário revisar as configurações de segurança, incluindo DEBUG, SECRET_KEY e ALLOWED_HOSTS.

---

## 15. Equipe

Projeto desenvolvido em equipe como atividade final da disciplina de Programação para Internet, do curso de Informática.

---

**Knoow — Plataforma de Ensino Online**