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
from decimal import Decimal, InvalidOperation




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
        historico = dados.get('historico', [])
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({'erro': 'Dados inválidos.'}, status=400)

    if not pergunta:
        return JsonResponse({'erro': 'Digite uma pergunta.'}, status=400)

    hoje = datetime.now().date()
    despesas = Despesa.objects.filter(usuario=request.user, data__month=mes, data__year=ano).order_by('-data', '-id')
    investimentos = Investimento.objects.filter(usuario=request.user, data__month=mes, data__year=ano).order_by('-data', '-id')

    total_despesas = float(despesas.aggregate(Sum('valor'))['valor__sum'] or 0)
    total_investimentos = float(investimentos.aggregate(Sum('valor'))['valor__sum'] or 0)

    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)
    limite_orcamento = float(perfil_usuario.orcamento_mensal)

    lista_despesas = '\n'.join([
        f"  - ID {d.id} | {d.descricao} | R$ {float(d.valor):.2f} | {d.data.strftime('%Y-%m-%d')}"
        for d in despesas[:30]
    ]) or '  Nenhuma registrada neste período.'

    lista_investimentos = '\n'.join([
        f"  - ID {i.id} | {i.descricao} | R$ {float(i.valor):.2f} | {i.data.strftime('%Y-%m-%d')}"
        for i in investimentos[:30]
    ]) or '  Nenhum registrado neste período.'

    historico_formatado = ''
    if isinstance(historico, list) and historico:
        linhas_hist = []
        for item in historico[-8:]:
            papel = 'Usuário' if item.get('role') == 'user' else 'Assistente'
            texto_hist = str(item.get('text', '')).strip()
            if texto_hist:
                linhas_hist.append(f"{papel}: {texto_hist}")
        if linhas_hist:
            historico_formatado = "Histórico recente da conversa:\n" + '\n'.join(linhas_hist) + "\n\n"

    prompt_sistema = (
        "Você é um assistente financeiro inteligente integrado a um painel de controle pessoal.\n"
        "Você pode: (1) responder dúvidas e analisar finanças, (2) registrar novas despesas ou investimentos, "
        "e (3) atualizar despesas ou investimentos existentes.\n"
        "Responda SEMPRE em português do Brasil, de forma clara, direta e amigável.\n"
        "Foque em finanças pessoais, orçamento, economia e educação sobre investimentos "
        "(sem recomendar compra ou venda de ativos específicos).\n\n"
        "REGRAS OBRIGATÓRIAS DE SEGURANÇA E CLAREZA:\n"
        "1. Responda EXCLUSIVAMENTE com um objeto JSON válido neste formato exato:\n"
        "{\n"
        '  "acao": "responder" | "criar_despesa" | "criar_investimento" | "atualizar_despesa" | "atualizar_investimento",\n'
        '  "resposta": "Mensagem amigável para exibir ao usuário",\n'
        '  "dados": {\n'
        '    "id": null,\n'
        '    "descricao": null,\n'
        '    "valor": null,\n'
        '    "data": null\n'
        "  }\n"
        "}\n"
        "2. Para CRIAR despesa ou investimento: você PRECISA ter com clareza o tipo (despesa ou investimento), "
        "a 'descricao' e o 'valor' (número maior que zero). Se faltar qualquer um desses dados ou estiver vago "
        "(ex: 'gastei 50 reais' sem dizer com o quê, ou 'gastei no mercado' sem valor, ou 'coloquei 200' sem dizer se é gasto ou investimento), "
        'use "acao": "responder" e pergunte educadamente o que falta.\n'
        f"3. Se o usuário não informar a data ao criar, use a data de hoje: {hoje.strftime('%Y-%m-%d')}. "
        "Datas devem estar sempre no formato YYYY-MM-DD.\n"
        "4. Para ATUALIZAR despesa ou investimento: você PRECISA identificar com certeza o 'id' exato na lista abaixo "
        "e saber o que alterar (descricao, valor e/ou data). Se houver mais de um registro parecido (ex: dois 'Mercado') "
        "ou se não ficar claro qual item alterar, NÃO chute o ID: use \"acao\": \"responder\", liste as opções encontradas "
        "com data e valor, e pergunte qual delas o usuário deseja atualizar.\n"
        "5. Em atualizações, preencha em 'dados' apenas o 'id' e os campos que vão mudar (deixe os demais como null).\n"
        "6. Se o usuário apenas fizer uma pergunta ou pedir análise, use \"acao\": \"responder\".\n\n"
        f"Data de hoje: {hoje.strftime('%Y-%m-%d')}\n"
        f"Período exibido no painel: {mes:02d}/{ano}\n"
        f"- Total de despesas no período: R$ {total_despesas:.2f}\n"
        f"- Limite de orçamento mensal: R$ {limite_orcamento:.2f}\n"
        f"- Total investido no período: R$ {total_investimentos:.2f}\n\n"
        f"Despesas do período (use estes IDs para atualizar):\n{lista_despesas}\n\n"
        f"Investimentos do período (use estes IDs para atualizar):\n{lista_investimentos}\n\n"
        f"{historico_formatado}"
        f"Mensagem atual do usuário: {pergunta}"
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
            candidatos.sort(key=lambda x: ('lite' not in x.lower(), x))
            return candidatos
        except Exception:
            return []

    def chamar_gemini(nome_modelo):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{nome_modelo}:generateContent"
        payload = json.dumps({
            "contents": [{"parts": [{"text": prompt_sistema}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.2
            }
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
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode('utf-8'))

    def converter_valor(val):
        if val is None or val == '':
            return None
        try:
            numero = Decimal(str(val).replace('R$', '').replace(' ', '').replace(',', '.'))
            return numero if numero > 0 else None
        except InvalidOperation:
            return None

    def converter_data(data_str):
        if not data_str:
            return None
        try:
            return datetime.strptime(str(data_str).strip(), '%Y-%m-%d').date()
        except ValueError:
            return None

    modelos_para_testar = ["gemini-flash-lite-latest", "gemini-flash-latest"]
    ultimo_codigo = None
    texto_bruto = None

    try:
        for etapa in range(2):
            for modelo in modelos_para_testar:
                try:
                    resultado = chamar_gemini(modelo)
                    texto_bruto = resultado['candidates'][0]['content']['parts'][0]['text']
                    break
                except urllib.error.HTTPError as e:
                    ultimo_codigo = e.code
                    detalhe = e.read().decode('utf-8', errors='ignore')
                    print(f"AVISO GEMINI [{modelo}] ({e.code}): {detalhe}")
                    if e.code in (404, 503, 429):
                        continue
                    return JsonResponse({'erro': f'Erro na API da I.A. (código {e.code}).'}, status=502)
                except (TimeoutError, urllib.error.URLError) as e:
                    print(f"AVISO TIMEOUT GEMINI [{modelo}]: {e}")
                    continue

            if texto_bruto is not None:
                break

            if etapa == 0:
                extras = [m for m in descobrir_modelos() if m not in modelos_para_testar]
                if not extras:
                    break
                modelos_para_testar = extras[:4]

        if texto_bruto is None:
            if ultimo_codigo == 503:
                return JsonResponse({'erro': 'Os servidores da I.A. estão com alta demanda agora. Tente novamente em alguns segundos.'}, status=503)
            if ultimo_codigo == 429:
                return JsonResponse({'erro': 'Limite temporário da I.A. atingido. Tente novamente em instantes.'}, status=429)
            return JsonResponse({'erro': 'Não foi possível obter resposta da I.A. agora. Tente novamente.'}, status=502)

        # Limpa possíveis marcações ```json ... ``` antes de interpretar
        texto_limpo = texto_bruto.strip()
        if texto_limpo.startswith('```'):
            texto_limpo = texto_limpo.split('\n', 1)[-1]
            if texto_limpo.endswith('```'):
                texto_limpo = texto_limpo[:-3].strip()

        try:
            comando = json.loads(texto_limpo)
        except json.JSONDecodeError:
            return JsonResponse({'resposta': texto_bruto, 'atualizou_dados': False})

        acao = comando.get('acao', 'responder')
        resposta_ia = comando.get('resposta', '').strip()
        campos = comando.get('dados') or {}

        # --- EXECUTA AÇÃO NO BANCO COM VALIDAÇÃO DO DJANGO ---
        if acao in ('criar_despesa', 'criar_investimento'):
            descricao = str(campos.get('descricao') or '').strip()
            valor = converter_valor(campos.get('valor'))
            data_reg = converter_data(campos.get('data')) or hoje

            if not descricao or valor is None:
                return JsonResponse({
                    'resposta': resposta_ia or 'Para registrar, preciso que você informe a descrição e um valor válido.',
                    'atualizou_dados': False
                })

            Modelo = Despesa if acao == 'criar_despesa' else Investimento
            tipo_label = 'Despesa' if acao == 'criar_despesa' else 'Investimento'
            Modelo.objects.create(
                usuario=request.user,
                descricao=descricao,
                valor=valor,
                data=data_reg
            )
            confirmacao = resposta_ia or (
                f"{tipo_label} **{descricao}** no valor de **R$ {valor:.2f}** "
                f"({data_reg.strftime('%d/%m/%Y')}) registrado com sucesso!"
            )
            return JsonResponse({'resposta': confirmacao, 'atualizou_dados': True})

        if acao in ('atualizar_despesa', 'atualizar_investimento'):
            item_id = campos.get('id')
            Modelo = Despesa if acao == 'atualizar_despesa' else Investimento
            tipo_label = 'Despesa' if acao == 'atualizar_despesa' else 'Investimento'

            try:
                item_id = int(item_id)
            except (TypeError, ValueError):
                return JsonResponse({
                    'resposta': resposta_ia or 'Não consegui identificar qual registro alterar. Pode informar o nome e a data dele?',
                    'atualizou_dados': False
                })

            registro = Modelo.objects.filter(id=item_id, usuario=request.user).first()
            if not registro:
                return JsonResponse({
                    'resposta': f'Não encontrei esse registro na sua conta para o período selecionado. Pode confirmar o nome e a data?',
                    'atualizou_dados': False
                })

            alterou = False
            nova_desc = str(campos.get('descricao') or '').strip()
            novo_valor = converter_valor(campos.get('valor'))
            nova_data = converter_data(campos.get('data'))

            if nova_desc:
                registro.descricao = nova_desc
                alterou = True
            if novo_valor is not None:
                registro.valor = novo_valor
                alterou = True
            if nova_data is not None:
                registro.data = nova_data
                alterou = True

            if not alterou:
                return JsonResponse({
                    'resposta': resposta_ia or 'O que exatamente você gostaria de alterar nesse registro (descrição, valor ou data)?',
                    'atualizou_dados': False
                })

            registro.save()
            confirmacao = resposta_ia or (
                f"{tipo_label} atualizado para **{registro.descricao}** — "
                f"**R$ {float(registro.valor):.2f}** ({registro.data.strftime('%d/%m/%Y')})."
            )
            return JsonResponse({'resposta': confirmacao, 'atualizou_dados': True})

        return JsonResponse({'resposta': resposta_ia or 'Como posso ajudar com suas finanças?', 'atualizou_dados': False})

    except Exception as e:
        print(f"ERRO INTERNO GEMINI: {e}")
        return JsonResponse({'erro': 'Não foi possível conectar à I.A. agora. Tente novamente.'}, status=500)