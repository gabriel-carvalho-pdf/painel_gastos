[readme_do_painel_financeiro.md](https://github.com/user-attachments/files/36675730/readme_do_painel_financeiro.md)
# 💳 Painel Financeiro Inteligente

Aplicação web full stack desenvolvida em **Python** e **Django** para gestão financeira pessoal, combinando controle de despesas, investimentos e metas de orçamento com um **Assistente de Inteligência Artificial** integrado e **4 temas visuais dinâmicos**.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.x-092E20?style=for-the-badge&logo=django&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-Gráficos-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Google_Gemini-IA_Integrada-4285F4?style=for-the-badge&logo=google&logoColor=white)

> 🔗 **Acesse o projeto em produção:** `gabrielcarvalho.pythonanywhere.com`

---

## ✨ Principais Funcionalidades

### 🤖 Assistente Financeiro com I.A. (API Gemini)
- Analisa os dados financeiros do período selecionado (mês/ano) e responde dúvidas sobre orçamento e hábitos de consumo.
- Entende comandos em **linguagem natural** (ex.: *"gastei 65 reais no mercado hoje"* ou *"atualize o valor da academia para 120"*) para **registrar e atualizar** despesas e investimentos diretamente no banco de dados via estrutura JSON.
- Solicita esclarecimentos quando o comando é vago, evitando registros incorretos.

### 🎨 Sistema Global de Temas Visuais
O usuário pode alternar instantaneamente entre **4 estilos completos**, com preferência salva no `localStorage` e aplicada em todas as páginas do sistema (Dashboard, Login, Cadastro, Perfil, Edição e Alteração de Senha):
- **⚡ Cyber Neon (Padrão):** visual futurista escuro com vidro fosco e destaques neon.
- **🤍 Minimalista Clean:** interface clara, limpa e sóbria, inspirada em fintechs modernas.
- **🌿 Editorial Orgânico:** paleta terrosa em tons de papel creme com tipografia serifada.
- **🕹️ Retrô:** estética vintage com bordas marcadas, sombras sólidas e fonte monoespaçada.

### 📊 Gráficos Dinâmicos e Controle Financeiro
- **Gráficos em tempo real (`Chart.js`):** balanço financeiro (rosca) e detalhamento horizontal de despesas e investimentos que adaptam cores, fontes, eixos e grades automaticamente ao tema escolhido.
- **Barra de Orçamento:** acompanhamento percentual do limite mensal com alerta visual quando o teto é atingido.
- **Filtros e Navegação:** pesquisa por descrição, filtro por mês/ano, paginação independente para despesas e investimentos e modais de confirmação de exclusão.

### 🛠️ Ferramentas Integradas no Menu Lateral
- **👁️ Modo Privacidade:** oculta/borra todos os valores monetários na tela com um clique.
- **🧮 Calculadora Rápida:** calculadora embutida com opção de copiar o resultado.
- **📈 Simulador de Juros Compostos:** projeção de rendimentos com valor inicial, aporte mensal, taxa anual e prazo.
- **📝 Bloco de Notas Financeiras:** anotações salvas automaticamente no navegador.
- **⬇️ Exportação Excel (CSV) e 🖨️ Relatório em PDF:** exportação de dados do período e layout limpo otimizado para impressão.

---

## 🖼️ Capturas de Tela

> *Substitua os espaços abaixo pelos prints do seu painel (dica: use uma pasta `docs/` ou `screenshots/` no repositório).*

| Cyber Neon (Padrão) | Minimalista Clean |
| :---: | :---: |
| `![Tema Cyber Neon](docs/print-neon.png)` | `![Tema Minimalista](docs/print-minimal.png)` |

| Editorial Orgânico | Assistente de I.A. |
| :---: | :---: |
| `![Tema Editorial](docs/print-editorial.png)` | `![Assistente IA](docs/print-ia.png)` |

---

## 🧰 Tecnologias Utilizadas

- **Back-end:** Python, Django, SQLite
- **Front-end:** HTML5, CSS3 (variáveis e `data-theme`), JavaScript Vanilla, Bootstrap 5
- **Visualização de Dados:** Chart.js
- **Inteligência Artificial:** Google Gemini API
- **Deploy e Versionamento:** Git, GitHub e PythonAnywhere

---

## 🚀 Como Executar Localmente

### 1. Clone o repositório
```bash
git clone https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
cd SEU-REPOSITORIO
```

### 2. Crie e ative o ambiente virtual
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente
Crie um arquivo `.env` na raiz do projeto com as suas chaves:
```env
SECRET_KEY=sua_chave_secreta_django
DEBUG=True
GEMINI_API_KEY=sua_chave_da_api_gemini
```

### 5. Execute as migrações e inicie o servidor
```bash
python manage.py migrate
python manage.py runserver
```

Acesse no navegador: `http://127.0.0.1:8000/`

---

## 📂 Estrutura Resumida do Projeto

```text
painel_gastos/
├── gastos/
│   ├── migrations/
│   ├── templates/
│   │   └── gastos/
│   │       ├── home.html            # Dashboard principal, gráficos, ferramentas e chat IA
│   │       ├── temas_globais.html   # Motor centralizado de temas para páginas secundárias
│   │       ├── login.html
│   │       ├── registrar.html
│   │       ├── perfil.html
│   │       ├── editar.html
│   │       └── alterar_senha.html
│   ├── models.py                    # Despesas, Investimentos, Orçamento, Perfil e Feedback
│   ├── forms.py
│   ├── urls.py
│   └── views.py                     # Lógica do painel, exportação CSV e integração Gemini IA
├── manage.py
└── requirements.txt
```

---

## 👤 Autor

Desenvolvido por **Gabriel de Carvalho santana**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)(www.linkedin.com/in/gabriel-de-carvalho-santana-6510b4417)
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)(https://github.com/gabriel-carvalho-pdf/painel_gastos)
