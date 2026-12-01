from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from .models import Despesa, Investimento
from .forms import DespesaForm, InvestimentoForm
from django.contrib.auth.decorators import login_required 
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from datetime import datetime
from .models import Despesa, Investimento, Perfil
from .forms import DespesaForm, InvestimentoForm, PerfilForm
import csv
from django.http import HttpResponse
from django.db.models import Sum
import json
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from .forms import RegistroUsuarioForm
from .forms import RegistroUsuarioForm, PerfilForm
from django.core.paginator import Paginator
from .models import Despesa, Investimento, Perfil, Feedback
import os
import urllib.request
import urllib.error
from pathlib import Path
from django.http import JsonResponse




@login_required(login_url='/login/')
def home(request):
    if request.method == 'POST':
        if 'btn_despesa' in request.POST:
            form = DespesaForm(request.POST)
            if form.is_valid():
                nova = form.save(commit=False)
                nova.usuario = request.user
                nova.save()
                return redirect('home')
                
        elif 'btn_investimento' in request.POST:
            form = InvestimentoForm(request.POST)
            if form.is_valid():
                novo = form.save(commit=False)
                novo.usuario = request.user
                novo.save()
                return redirect('home')

    hoje = datetime.now()
    mes_atual = request.GET.get('mes', hoje.month)
    ano_atual = request.GET.get('ano', hoje.year)

   # === NOVA LÓGICA DE PESQUISA ===
    termo_pesquisa = request.GET.get('pesquisa', '')

    if termo_pesquisa:
        # Se houver pesquisa, ignora o mês e procura em todo o histórico do utilizador
        despesas = Despesa.objects.filter(usuario=request.user, descricao__icontains=termo_pesquisa).order_by('-data')
        investimentos = Investimento.objects.filter(usuario=request.user, descricao__icontains=termo_pesquisa).order_by('-data')
    else:
        # Se não houver pesquisa, mantém o seu filtro original de mês e ano
        despesas = Despesa.objects.filter(usuario=request.user, data__month=mes_atual, data__year=ano_atual).order_by('-data')
        investimentos = Investimento.objects.filter(usuario=request.user, data__month=mes_atual, data__year=ano_atual).order_by('-data')
    # ===============================
    # --- AGRUPAMENTO PARA OS GRÁFICOS DE BARRAS ---
    # Agrupa por descrição, soma os valores e ordena do maior para o menor
    despesas_agrupadas = despesas.values('descricao').annotate(total=Sum('valor')).order_by('-total')
    investimentos_agrupados = investimentos.values('descricao').annotate(total=Sum('valor')).order_by('-total')

    # Transforma em listas e converte para JSON para o JavaScript ler
    labels_despesas = json.dumps([d['descricao'] for d in despesas_agrupadas])
    valores_despesas = json.dumps([float(d['total']) for d in despesas_agrupadas])
    
    labels_invest = json.dumps([i['descricao'] for i in investimentos_agrupados])
    valores_invest = json.dumps([float(i['total']) for i in investimentos_agrupados])

    total_despesas = despesas.aggregate(Sum('valor'))['valor__sum'] or 0
    total_investimentos = investimentos.aggregate(Sum('valor'))['valor__sum'] or 0

    # --- LÓGICA DO ORÇAMENTO ---
    # Vai buscar o perfil do utilizador. Se não existir, cria um automaticamente com os 3000 por defeito.
    perfil, created = Perfil.objects.get_or_create(usuario=request.user)
    limite_orcamento = float(perfil.orcamento_mensal)
    percentual_gasto = 0
    alerta_orcamento = False
    
    if total_despesas > 0:
        percentual_gasto = (float(total_despesas) / limite_orcamento) * 100
        if percentual_gasto >= 100:
            percentual_gasto = 100
            alerta_orcamento = True

            # --- NOVO CÓDIGO DE PAGINAÇÃO 
    paginator = Paginator(despesas, 10) 
    numero_pagina = request.GET.get('page')
    page_obj = paginator.get_page(numero_pagina)
    # -------------------------------------------------------------

    # --- NOVO: MOTOR PARA OS INVESTIMENTOS ---
    paginator_inv = Paginator(investimentos, 10) 
    numero_pagina_inv = request.GET.get('page_inv') # Nome diferente para não chocar!
    page_obj_inv = paginator_inv.get_page(numero_pagina_inv)
    # -----------------------------------------

    contexto = {
        'despesas': page_obj,
        'investimentos': page_obj_inv,
        'form_despesa': DespesaForm(),
        'form_investimento': InvestimentoForm(),
        'total_despesas': total_despesas,
        'total_investimentos': total_investimentos,
        'mes_atual': int(mes_atual),
        'ano_atual': int(ano_atual),
        'limite_orcamento': limite_orcamento,
        'percentual_gasto': percentual_gasto,
        'alerta_orcamento': alerta_orcamento,
        'labels_despesas': labels_despesas,
        'valores_despesas': valores_despesas,
        'labels_invest': labels_invest,
        'valores_invest': valores_invest,
    }
    return render(request, 'gastos/home.html', contexto)

# --- NOVAS FUNÇÕES DE EDIÇÃO ---
@login_required(login_url='/login/')
def editar_despesa(request, id):
    despesa = get_object_or_404(Despesa, id=id, usuario=request.user)
    if request.method == 'POST':
        form = DespesaForm(request.POST, instance=despesa)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = DespesaForm(instance=despesa)
    return render(request, 'gastos/editar.html', {'form': form, 'titulo': 'Editar Despesa'})

@login_required(login_url='/login/')
def editar_investimento(request, id):
    invest = get_object_or_404(Investimento, id=id, usuario=request.user)
    if request.method == 'POST':
        form = InvestimentoForm(request.POST, instance=invest)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = InvestimentoForm(instance=invest)
    return render(request, 'gastos/editar.html', {'form': form, 'titulo': 'Editar Investimento'})

@login_required(login_url='/login/')
def deletar_despesa(request, id):
    despesa = get_object_or_404(Despesa, id=id, usuario=request.user)
    despesa.delete()
    return redirect('home')

@login_required(login_url='/login/')
def deletar_investimento(request, id):
    invest = get_object_or_404(Investimento, id=id, usuario=request.user)
    invest.delete()
    return redirect('home')

def registrar(request):
    # Se o utilizador já tiver sessão iniciada, não precisa de se registar
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Faz o login automático logo após criar a conta
            return redirect('home')
    else:
        form = RegistroUsuarioForm()
        
    return render(request, 'gastos/registrar.html', {'form': form})

@login_required(login_url='/login/')
def definir_orcamento(request):
    perfil, created = Perfil.objects.get_or_create(usuario=request.user)
    if request.method == 'POST':
        form = PerfilForm(request.POST, instance=perfil)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = PerfilForm(instance=perfil)
    return render(request, 'gastos/editar.html', {'form': form, 'titulo': 'Definir Orçamento'})    

@login_required(login_url='/login/')
def exportar_csv(request):
    mes = request.GET.get('mes', datetime.now().month)
    ano = request.GET.get('ano', datetime.now().year)

    # Configura o ficheiro para ser descarregado automaticamente
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="relatorio_financeiro_{mes}_{ano}.csv"'

    # Usamos ponto e vírgula para o Excel reconhecer as colunas corretamente no formato PT/BR
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Tipo', 'Descricao', 'Valor (R$)', 'Data'])

    # Vai buscar os dados apenas do mês e utilizador selecionados
    despesas = Despesa.objects.filter(usuario=request.user, data__month=mes, data__year=ano)
    investimentos = Investimento.objects.filter(usuario=request.user, data__month=mes, data__year=ano)

    # Escreve as despesas no ficheiro
    for d in despesas:
        writer.writerow(['Despesa', d.descricao, str(d.valor).replace('.', ','), d.data.strftime('%d/%m/%Y')])

    # Escreve os investimentos no ficheiro
    for i in investimentos:
        writer.writerow(['Investimento', i.descricao, str(i.valor).replace('.', ','), i.data.strftime('%d/%m/%Y')])

    return response    

    from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

@login_required
def perfil(request):
    if request.method == 'POST':
        # 1. Mantém a sua lógica original para atualizar e guardar o e-mail
        request.user.email = request.POST.get('email', '')
        request.user.save()

        # 2. Guarda o Nome de Exibição diretamente no Perfil
        novo_nome = request.POST.get('nome_exibicao', '')
        request.user.perfil.nome_exibicao = novo_nome
        request.user.perfil.save()
        
        return redirect('perfil')

    return render(request, 'gastos/perfil.html')
@login_required
def alterar_senha(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Esta linha é magia: atualiza a sessão para que o utilizador 
            # não seja "expulso" e deslogado após mudar a senha
            update_session_auth_hash(request, user)  
            return redirect('perfil')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'gastos/alterar_senha.html', {'form': form})

@login_required(login_url='/login/')
def enviar_feedback(request):
    if request.method == 'POST':
        mensagem = request.POST.get('mensagem', '').strip()
        if mensagem:
            Feedback.objects.create(usuario=request.user, mensagem=mensagem)
    return redirect('home')
    
def _obter_chave_gemini():
    chave = os.environ.get('GEMINI_API_KEY')
    if chave:
        return chave.strip()
    env_path = Path(__file__).resolve().parent.parent / '.env'
    if env_path.exists():
        for linha in env_path.read_text(encoding='utf-8').splitlines():
            linha = linha.strip()
            if linha and not linha.startswith('#') and '=' in linha:
                k, v = linha.split('=', 1)
                if k.strip() == 'GEMINI_API_KEY':
                    return v.strip().strip('"').strip("'")
    return None

@login_required(login_url='/login/')
def assistente_ia(request):
    if request.method != 'POST':
        return JsonResponse({'erro': 'Método não permitido.'}, status=405)

    chave_api = _obter_chave_gemini()
    if not chave_api:
        return JsonResponse({'erro': 'Chave GEMINI_API_KEY não encontrada no arquivo .env.'}, status=500)

    try:
        dados = json.loads(request.body)
        pergunta = dados.get('mensagem', '').strip()
        mes = int(dados.get('mes', datetime.now().month))
        ano = int(dados.get('ano', datetime.now().year))
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'erro': 'Dados inválidos.'}, status=400)

    if not pergunta:
        return JsonResponse({'erro': 'Digite uma pergunta.'}, status=400)

    despesas = Despesa.objects.filter(usuario=request.user, data__month=mes, data__year=ano)
    investimentos = Investimento.objects.filter(usuario=request.user, data__month=mes, data__year=ano)

    total_despesas = float(despesas.aggregate(Sum('valor'))['valor__sum'] or 0)
    total_investimentos = float(investimentos.aggregate(Sum('valor'))['valor__sum'] or 0)

    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)
    limite_orcamento = float(perfil_usuario.orcamento_mensal)

    top_despesas = list(
        despesas.values('descricao').annotate(total=Sum('valor')).order_by('-total')[:5]
    )
    top_invest = list(
        investimentos.values('descricao').annotate(total=Sum('valor')).order_by('-total')[:5]
    )

    resumo_despesas = ', '.join([f"{d['descricao']} (R$ {float(d['total']):.2f})" for d in top_despesas]) or 'Nenhuma'
    resumo_invest = ', '.join([f"{i['descricao']} (R$ {float(i['total']):.2f})" for i in top_invest]) or 'Nenhum'

    prompt_sistema = (
        "Você é um assistente financeiro inteligente integrado a um painel de controle pessoal. "
        "Responda sempre em português do Brasil, de forma clara, direta, amigável e prática. "
        "Use parágrafos curtos ou tópicos simples. "
        "Foque em finanças pessoais, orçamento, economia e educação sobre investimentos "
        "(sem recomendar compra ou venda de ativos específicos). "
        "Se o usuário perguntar algo fora de finanças, redirecione educadamente para o tema.\n\n"
        f"Resumo do usuário no período {mes:02d}/{ano}:\n"
        f"- Total de despesas: R$ {total_despesas:.2f}\n"
        f"- Limite de orçamento mensal: R$ {limite_orcamento:.2f}\n"
        f"- Principais despesas: {resumo_despesas}\n"
        f"- Total investido no mês: R$ {total_investimentos:.2f}\n"
        f"- Principais investimentos: {resumo_invest}\n\n"
        f"Pergunta do usuário: {pergunta}"
    )

    def descobrir_modelos():
        try:
            req_modelos = urllib.request.Request(
                "https://generativelanguage.googleapis.com/v1beta/models",
                headers={"x-goog-api-key": chave_api},
                method="GET"
            )
            with urllib.request.urlopen(req_modelos, timeout=10) as resp:
                lista = json.loads(resp.read().decode('utf-8'))

            candidatos = []
            for m in lista.get('models', []):
                nome = m.get('name', '').replace('models/', '')
                low = nome.lower()
                if (
                    'generateContent' in m.get('supportedGenerationMethods', [])
                    and 'gemini' in low
                    and 'flash' in low
                    and 'image' not in low
                    and 'audio' not in low
                    and 'tts' not in low
                ):
                    candidatos.append(nome)
            # Prioriza modelos 'lite' (mais rápidos e menos congestionados)
            candidatos.sort(key=lambda x: ('lite' not in x.lower(), x))
            return candidatos
        except Exception:
            return []

    def chamar_gemini(nome_modelo):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{nome_modelo}:generateContent"
        payload = json.dumps({
            "contents": [{"parts": [{"text": prompt_sistema}]}]
        }).encode('utf-8')
        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": chave_api
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode('utf-8'))

    modelos_para_testar = ["gemini-flash-lite-latest", "gemini-flash-latest"]
    ultimo_codigo = None

    try:
        # Primeiro tenta os atalhos padrão; se falharem, busca a lista da conta
        for etapa in range(2):
            for modelo in modelos_para_testar:
                try:
                    resultado = chamar_gemini(modelo)
                    texto = resultado['candidates'][0]['content']['parts'][0]['text']
                    return JsonResponse({'resposta': texto})
                except urllib.error.HTTPError as e:
                    ultimo_codigo = e.code
                    detalhe = e.read().decode('utf-8', errors='ignore')
                    print(f"AVISO GEMINI [{modelo}] ({e.code}): {detalhe}")
                    if e.code in (404, 503, 429):
                        continue
                    return JsonResponse({'erro': f'Erro na API da I.A. (código {e.code}).'}, status=502)

            if etapa == 0:
                extras = [m for m in descobrir_modelos() if m not in modelos_para_testar]
                if not extras:
                    break
                modelos_para_testar = extras[:4]

        if ultimo_codigo == 503:
            return JsonResponse({'erro': 'Os servidores da I.A. estão com alta demanda agora. Tente novamente em alguns segundos.'}, status=503)
        if ultimo_codigo == 429:
            return JsonResponse({'erro': 'Limite temporário da I.A. atingido. Tente novamente em instantes.'}, status=429)
        return JsonResponse({'erro': 'Não foi possível obter resposta da I.A. agora. Tente novamente.'}, status=502)

    except Exception as e:
        print(f"ERRO INTERNO GEMINI: {e}")
        return JsonResponse({'erro': 'Não foi possível conectar à I.A. agora. Tente novamente.'}, status=500)