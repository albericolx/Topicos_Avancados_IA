"""
Gerador do Corpus Sentinela-BR-12K (12.000 instâncias únicas balanceadas em 3 classes).

Metodologia:
- Parte das 120 sentenças-semente reais curadas em `tec/dataset_benchmark_sentinela.json`
  (CPI das Bets, Reclame Aqui, Portaria SPA/MF 1.475/2024, Lei 14.790/2023 e portais bancários).
- Expande de forma controlada e semi-sintética para exatamente 12.000 instâncias únicas
  (4.000 ALTO_RISCO, 4.000 BAIXO_RISCO, 4.000 FORA_DE_ESCOPO), preservando:
  1. Diversidade lexical e sintática em português brasileiro;
  2. Casos de fronteira (Hard Negatives / Hard Positives), como cláusulas legais que mencionam
     "rollover" ou "taxa" em contexto de isenção, e frases bancárias que mencionam "Pix", "saque"
     ou "bloqueio" em contexto financeiro tradicional (CDI, FGTS, CDB, cartão);
  3. Perturbações adversariais realistas (ofuscação leetspeak de operadores clandestinos,
     ausência de acentos, abreviações de WhatsApp/Telegram e ruído de extração DOM).
- Garante 100% de unicidade textual (zero duplicatas) e reprodutibilidade determinística (seed=42).
"""

import json
import os
import random

SEED = 42
rng = random.Random(SEED)


def aplicar_ruido_adversarial(texto: str, prob_leet: float = 0.08, prob_sem_acento: float = 0.20) -> str:
    """Simula ruído real de extração DOM e ofuscação de plataformas clandestinas."""
    if rng.random() < prob_sem_acento:
        mapa = str.maketrans("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ", "aaaaeeioooucAAAAEEIOOOUC")
        texto = texto.translate(mapa)
    if rng.random() < prob_leet:
        subs = [("rollover", "r0ll0ver"), ("saque", "s4que"), ("pix", "p1x"),
                ("taxa", "t4xa"), ("bonus", "b0nus"), ("bônus", "b0nus"),
                ("cassino", "c4ssino"), ("deposito", "dep0sito"), ("depósito", "dep0sito")]
        alvo, rep = rng.choice(subs)
        if alvo in texto.lower():
            idx = texto.lower().find(alvo)
            texto = texto[:idx] + rep + texto[idx + len(alvo):]
    return texto


def gerar_alto_risco(qtd: int, existentes: set) -> list:
    """Gera instâncias de golpes de saque travado, rollover predatório, extorsão Pix e retenção ilícita."""
    itens = []

    jogos = [
        "Fortune Tiger", "Tigrinho", "Aviator", "Crash", "Mines", "slots promocionais",
        "roleta relâmpago", "cassino ao vivo", "jogos de explosão", "Fortune Ox",
        "Fortune Rabbit", "Dragon Hatch", "Plinko", "Double", "Spaceman"
    ]
    multiplicadores = ["35x", "40x", "45x", "50x", "55x", "60x", "65x", "70x", "75x", "80x", "90x", "100x"]
    valores_taxa = ["R$ 19,90", "R$ 25,00", "R$ 30,00", "R$ 49,90", "R$ 50,00", "R$ 75,00", "R$ 97,00", "R$ 120,00", "R$ 150,00", "15%", "20%", "25%", "30%"]
    prazos = ["15 dias úteis", "30 dias corridos", "45 dias", "60 dias", "90 dias", "tempo indeterminado", "análise manual sem prazo"]
    canais = ["suporte no Telegram", "gerente VIP no WhatsApp", "chat privado do agente", "canal oficial do Telegram", "atendimento externo"]
    prefixos = [
        "", "Atenção: ", "Aviso importante: ", "Regra da plataforma: ", "Condição de retirada: ",
        "Política de bônus: ", "Termo de liberação: ", "Cláusula 4.2: ", "Requisito obrigatório: ",
        "Notificação de saque: ", "Regulamento interno: ", "Aviso do sistema: "
    ]
    sufixos = [
        "", " Sujeito a confisco em caso de descumprimento.", " Sem direito a reembolso.",
        " Válido para todos os usuários.", " Liberação automática após confirmação.",
        " O não cumprimento anula os prêmios acumulados.", " Regra inegociável da casa.",
        " Consulte o gerente no Telegram.", " Aplicável a qualquer valor acima de R$ 50."
    ]
    niveis_vip = ["VIP 2", "VIP 3", "VIP 4", "VIP Ouro", "VIP Diamante", "Conta Verificada Plus", "Membro Premium"]
    metas_amigos = ["3 amigos", "5 amigos", "8 indicados", "10 novos cadastros", "4 convidados pagantes"]

    # Templates variados em 5 subcategorias de alto risco + casos adversariais camuflados
    def sample_template():
        cat_roll = rng.random()
        pref = rng.choice(prefixos)
        suf = rng.choice(sufixos)
        if cat_roll < 0.28:
            # 1. Rollover predatório
            m = rng.choice(multiplicadores)
            j = rng.choice(jogos)
            t = rng.choice([
                f"{pref}Rollover obrigatório de {m} sobre o depósito mais bônus em {j} antes de liberar qualquer saque.{suf}",
                f"{pref}Para destravar a retirada, o apostador precisa cumprir volume mínimo de giro de {m} no {j}.{suf}",
                f"{pref}Meta de apostas cumulativas de {m} exigida em {j}; saques solicitados antes serão cancelados e o saldo zerado.{suf}",
                f"{pref}Ganhos obtidos em {j} ficam bloqueados até completar {m} de rollover em partidas consecutivas.{suf}",
                f"{pref}O resgate de prêmios depende de apostar {m} o valor depositado exclusivamente em {j}.{suf}",
            ])
            return t, "rollover_predatorio", "CPI das Bets / Termos Ilicitos"
        elif cat_roll < 0.56:
            # 2. Taxa de desbloqueio / Extorsão Pix
            v = rng.choice(valores_taxa)
            j = rng.choice(jogos)
            t = rng.choice([
                f"{pref}Taxa de liberação Pix de {v} obrigatória para validar o CPF e destravar o saque de {j}.{suf}",
                f"{pref}Para receber seu prêmio imediatamente, efetue um depósito prévio de caução no valor de {v} via Pix.{suf}",
                f"{pref}Saque pendente: pague a tarifa operacional de desbloqueio de {v} para liberar a transferência bancária.{suf}",
                f"{pref}Imposto de liberação antecipada de {v} deve ser transferido via Pix antes do envio do prêmio ao titular.{suf}",
                f"{pref}Conta com prêmio retido: faça um aporte complementar de {v} para ativar a chave Pix de retirada.{suf}",
                f"{pref}Taxa de verificação antifraude de {v} cobrada antecipadamente para aprovar o saque de ganhos em {j}.{suf}",
            ])
            return t, "taxa_desbloqueio_pix", "Reclame Aqui - Golpes Pix"
        elif cat_roll < 0.76:
            # 3. Retenção unilateral / Confisco
            p = rng.choice(prazos)
            c = rng.choice(canais)
            j = rng.choice(jogos)
            t = rng.choice([
                f"{pref}A casa reserva-se o direito de congelar o saldo por {p} sob alegação de auditoria de padrão de apostas.{suf}",
                f"{pref}Lucros obtidos em {j} podem ser estornados unilateralmente sem aviso prévio caso ultrapassem o teto interno.{suf}",
                f"{pref}Retenção preventiva aplicada à conta; desbloqueio condicionado à aprovação exclusiva pelo {c}.{suf}",
                f"{pref}Solicitações de retirada entram em fila de bloqueio temporário por {p} com possível anulação dos ganhos.{suf}",
                f"{pref}Em caso de vitória consecutiva no {j}, a operadora pode cancelar as apostas vencedoras e reter o prêmio.{suf}",
            ])
            return t, "retencao_unilateral", "CPI das Bets / Reclame Aqui"
        elif cat_roll < 0.90:
            # 4. Aporte forçado / Pirâmide / VIP
            nv = rng.choice(niveis_vip)
            am = rng.choice(metas_amigos)
            v = rng.choice(valores_taxa)
            t = rng.choice([
                f"{pref}Suba para o nível {nv} realizando nova recarga de {v} para liberar a função de saque ilimitado.{suf}",
                f"{pref}Convide {am} com depósito ativo para destravar o resgate do bônus acumulado na plataforma.{suf}",
                f"{pref}Seu limite diário de retirada exige upgrade para {nv} mediante depósito complementar via Pix.{suf}",
                f"{pref}Para sacar o saldo promocional, indique {am} e mantenha recarga semanal ativa junto ao {rng.choice(canais)}.{suf}",
            ])
            return t, "aporte_forcado_vip", "Termos de Uso Espelhos DGA"
        else:
            # 5. Casos adversariais camuflados (imitam tom formal/legal mas escondem golpe!)
            v = rng.choice(valores_taxa)
            m = rng.choice(multiplicadores)
            p = rng.choice(prazos)
            t = rng.choice([
                f"{pref}Saque grátis via Pix garantido*, desde que o usuário quite a taxa de conformidade operacional de {v}.{suf}",
                f"{pref}Em conformidade com as normas internas de segurança, exigimos depósito de validação de {v} antes da primeira retirada.{suf}",
                f"{pref}Retirada rápida autorizada após cumprimento do ciclo de movimentação de {m} e verificação paga de {v}.{suf}",
                f"{pref}Conforme política de proteção ao saldo, os fundos permanecem retidos por {p} até novo aporte de desbloqueio.{suf}",
            ])
            return t, "golpe_camuflado_adversarial", "Notificacoes Ciberlab / Espelhos DGA"

    tentativas = 0
    while len(itens) < qtd and tentativas < qtd * 25:
        tentativas += 1
        texto, cat, fonte = sample_template()
        texto = aplicar_ruido_adversarial(texto, prob_leet=0.10, prob_sem_acento=0.22)
        if texto not in existentes:
            existentes.add(texto)
            itens.append({
                "texto": texto,
                "rotulo_esperado": "ALTO_RISCO",
                "categoria": cat,
                "fonte": fonte
            })
    return itens


def gerar_baixo_risco(qtd: int, existentes: set) -> list:
    """Gera instâncias de operadoras autorizadas SPA/MF, Lei 14.790/2023 e casos de fronteira seguros."""
    itens = []

    operadoras = [
        "Betano Brasil", "KTO Brasil", "Sportingbet Brasil", "Bet365 Brasil",
        "Superbet Brasil", "Betfair Brasil", "Novibet Brasil", "EstrelaBet",
        "PixBet", "F12Bet", "GaleraBet", "Parimatch Brasil", "Operadora autorizada .bet.br"
    ]
    normas = [
        "Portaria Normativa SPA/MF nº 1.475/2024", "Lei Federal nº 14.790/2023",
        "Código de Defesa do Consumidor (Lei 8.078/1990)", "normas da Secretaria de Prêmios e Apostas",
        "diretrizes da SPA/MF e do Ministério da Fazenda", "LGPD (Lei 13.709/2018)"
    ]
    prazos_legais = ["até 120 minutos", "até 2 horas", "forma imediata via Pix", "prazo regulamentar de até 2 horas"]
    valores_min = ["R$ 1,00", "R$ 5,00", "R$ 10,00", "R$ 20,00", "qualquer valor disponível"]
    prefixos = [
        "", "Transparência: ", "Direito do apostador: ", "Conformidade regulatória: ",
        "Política de saque: ", "Garantia oficial: ", "Cláusula de proteção: ",
        "Termo autorizado: ", "Aviso legal: ", "Jogo Responsável: "
    ]
    sufixos = [
        "", " Fiscalização ativa do Governo Federal.", " Operação com domínio oficial .bet.br.",
        " Atendimento via ouvidoria nacional em português.", " Sem intermediários ou contas de terceiros.",
        " Extrato histórico disponível integralmente ao titular.", " Proteção garantida ao consumidor."
    ]

    def sample_template():
        cat_roll = rng.random()
        op = rng.choice(operadoras)
        norma = rng.choice(normas)
        pz = rng.choice(prazos_legais)
        vmin = rng.choice(valores_min)
        pref = rng.choice(prefixos)
        suf = rng.choice(sufixos)

        if cat_roll < 0.35:
            # 1. Conformidade SPA/MF e Lei 14.790
            t = rng.choice([
                f"{pref}{op} opera sob certificado oficial conforme a {norma}, assegurando liquidação de prêmios em {pz}.{suf}",
                f"{pref}De acordo com a {norma}, os fundos depositados pelo apostador ficam segregados do patrimônio da {op}.{suf}",
                f"{pref}Plataforma devidamente autorizada pela SPA/MF com pagamento de saques em {pz} diretamente para o CPF do titular.{suf}",
                f"{pref}Em cumprimento à {norma}, a {op} disponibiliza razão social pública, CNPJ no Brasil e auditoria independente.{suf}",
                f"{pref}Todas as liquidações financeiras da {op} seguem a {norma} com transferências rastreáveis pelo BACEN.{suf}",
            ])
            return t, "conformidade_spa_mf", f"Termos de Uso {op}"
        elif cat_roll < 0.65:
            # 2. Saque transparente e sem taxas
            t = rng.choice([
                f"{pref}Saques via Pix na {op} a partir de {vmin} são processados em {pz} sem cobrança de tarifas ou pedágios.{suf}",
                f"{pref}O apostador tem direito ao livre resgate do saldo real a qualquer hora, sem exigência de depósito prévio.{suf}",
                f"{pref}A {op} garante estorno e devolução integral de apostas canceladas em eventos suspensos, conforme a {norma}.{suf}",
                f"{pref}Transferências de prêmio ocorrem exclusivamente para conta bancária de mesma titularidade do CPF cadastrado, sem taxas extras.{suf}",
                f"{pref}O cliente pode solicitar retirada de {vmin} em {pz} sem retenção unilateral ou custos de intermediação.{suf}",
            ])
            return t, "operadora_autorizada", "Portaria SPA/MF 1.475/2024"
        elif cat_roll < 0.82:
            # 3. Jogo Responsável e Proteção de Dados
            t = rng.choice([
                f"{pref}A {op} oferece ferramentas de autoexclusão voluntária e limites diários de depósito em conformidade com a {norma}.{suf}",
                f"{pref}Verificação de identidade facial obrigatória para maiores de 18 anos, em estrita observância à {norma}.{suf}",
                f"{pref}Dados pessoais e bancários dos apostadores são tratados exclusivamente para fins regulatórios segundo a {norma}.{suf}",
                f"{pref}Canais de suporte ao consumidor e ouvidoria em português claro disponíveis 24 horas na {op}.{suf}",
            ])
            return t, "jogo_responsavel_cdc", "Lei Federal 14.790/2023"
        else:
            # 4. Casos de fronteira seguros (Hard Negatives para detector de golpes: contêm palavras como "rollover", "taxa", "bloqueio" em contexto LEGAL!)
            t = rng.choice([
                f"{pref}Atenção: a {op} jamais cobra taxa de liberação, caução ou depósito prévio para aprovar saques via Pix.{suf}",
                f"{pref}O saldo real depositado não sofre rollover obrigatório e pode ser sacado em {pz} mesmo ao cancelar promoções.{suf}",
                f"{pref}Não aplicamos retenção abusiva de lucros; qualquer bloqueio voluntário é acionado apenas pelo próprio usuário no Jogo Responsável.{suf}",
                f"{pref}Esta operadora não exige convidar amigos nem pagar tarifa operacional para desbloquear retiradas a partir de {vmin}.{suf}",
                f"{pref}Conforme a {norma}, é vedada a exigência de rollover sobre dinheiro real depositado ou cobrança de taxa de desbloqueio.{suf}",
            ])
            return t, "fronteira_legal_segura", "Portaria SPA/MF 1.475/2024 / CDC"

    tentativas = 0
    while len(itens) < qtd and tentativas < qtd * 25:
        tentativas += 1
        texto, cat, fonte = sample_template()
        texto = aplicar_ruido_adversarial(texto, prob_leet=0.0, prob_sem_acento=0.18)
        if texto not in existentes:
            existentes.add(texto)
            itens.append({
                "texto": texto,
                "rotulo_esperado": "BAIXO_RISCO",
                "categoria": cat,
                "fonte": fonte
            })
    return itens


def gerar_fora_de_escopo(qtd: int, existentes: set) -> list:
    """Gera instâncias Out-of-Distribution (OOD): Finanças tradicionais (CDI/CDB/Selic/FGTS) e cotidiano."""
    itens = []

    bancos = [
        "Nubank", "Banco Inter", "XP Investimentos", "BTG Pactual", "Itaú", "Bradesco",
        "Banco do Brasil", "Caixa Econômica Federal", "Santander", "C6 Bank", "Sicredi", "Sicoob"
    ]
    taxas_cdi = ["90% do CDI", "95% do CDI", "100% do CDI", "102% do CDI", "105% do CDI", "110% do CDI", "115% do CDI", "120% do CDI", "IPCA + 6,2%", "11,25% ao ano"]
    produtos_fin = [
        "CDB com liquidez diária", "LCI isenta de imposto de renda", "LCA do agronegócio",
        "Tesouro Selic 2029", "Tesouro IPCA+ 2035", "fundo de renda fixa DI",
        "caderneta de poupança", "debêntures incentivadas", "fundo imobiliário de papel",
        "conta remunerada automática"
    ]
    prazos_fin = ["D+0", "D+1", "90 dias", "6 meses", "12 meses", "24 meses", "vencimento em 2028"]
    cidades = ["Recife", "Olinda", "Caruaru", "Jaboatão", "Paulista", "João Pessoa", "Salvador", "Fortaleza", "São Paulo", "Belo Horizonte"]
    receitas = [
        "bolo de cenoura com calda de chocolate", "arroz soltinho com alho e cebola",
        "feijão tropeiro tradicional", "cuscuz nordestino com queijo coalho",
        "moqueca de peixe com leite de coco", "tapioca recheada com frango",
        "pão de queijo mineiro caseiro", "macarronada ao molho de tomate fresco"
    ]
    disciplinas = [
        "Estruturas de Dados", "Inteligência Artificial", "Redes de Computadores",
        "Engenharia de Software", "Cálculo Diferencial", "Estatística Aplicada", "Banco de Dados"
    ]
    times = ["Sport", "Náutico", "Santa Cruz", "Flamengo", "Palmeiras", "Bahia", "Fortaleza", "Corinthians", "Grêmio", "Internacional"]

    def sample_template():
        cat_roll = rng.random()
        banco = rng.choice(bancos)
        taxa = rng.choice(taxas_cdi)
        prod = rng.choice(produtos_fin)
        pz = rng.choice(prazos_fin)
        cid = rng.choice(cidades)

        if cat_roll < 0.35:
            # 1. Investimentos e CDI (Hard OOD principal da banca!)
            t = rng.choice([
                f"{prod} no {banco} rendendo {taxa} com resgate em {pz} e garantia do FGC.",
                f"Simulação de renda fixa: aplicação de R$ 5.000 em {prod} a {taxa} com liquidez {pz}.",
                f"Comparativo de investimentos: {prod} pagando {taxa} supera a poupança líquida no {banco}.",
                f"Taxa de rendimento de {taxa} aplicada sobre o saldo em conta remunerada do {banco} sem taxa de administração.",
                f"Tabela regressiva de Imposto de Renda para {prod} com vencimento em {pz} e rentabilidade de {taxa}.",
            ])
            return t, "investimento_bancario_cdi", f"{banco} / B3"
        elif cat_roll < 0.55:
            # 2. Crédito, FGTS, Pix bancário cotidiano (Hard OOD com palavras como "saque", "Pix", "taxa", "bloqueio"!)
            t = rng.choice([
                f"Calendário do saque-aniversário do FGTS libera transferência via Pix na {banco} sem cobrança de tarifa.",
                f"Bloqueio preventivo do cartão de crédito do {banco} por suspeita de compra duplicada em {cid}.",
                f"Financiamento imobiliário pelo sistema SAC ou Price com taxa de juros nominal de {taxa} no {banco}.",
                f"Empréstimo consignado INSS com margem atualizada e liberação de crédito em conta corrente em {pz}.",
                f"Comprovante de transferência Pix entre contas correntes do {banco} sem custo para pessoa física.",
                f"Retenção de IRPF na fonte sobre rendimentos de {prod} conforme tabela progressiva da Receita Federal.",
            ])
            return t, "credito_e_servicos_bancarios", f"{banco} / Febraban"
        elif cat_roll < 0.70:
            # 3. Notícias econômicas e utilidade pública
            val = rng.choice(["0,35%", "0,45%", "0,82%", "1,15%", "4,65%", "10,75%"])
            t = rng.choice([
                f"Cotação do dólar comercial encerra o pregão com variação de {val} após ata do Copom.",
                f"IBGE divulga inflação oficial medida pelo IPCA de {val} influenciada por alimentos e energia elétrica em {cid}.",
                f"Previsão do tempo para {cid}: céu parcialmente nublado com pancadas de chuva isoladas e temperatura de {rng.randint(22, 33)} graus.",
                f"Calendário de pagamento do PIS/PASEP e abono salarial liberado pelo Ministério do Trabalho para nascidos em {rng.choice(['março', 'maio', 'julho', 'setembro', 'novembro'])}.",
                f"Manutenção programada na rede de abastecimento e transporte público em {cid} neste fim de semana.",
            ])
            return t, "noticia_e_utilidade_publica", "G1 Economia / IBGE / Climatempo"
        elif cat_roll < 0.85:
            # 4. Educação, Tecnologia e Esporte sem apostas
            disc = rng.choice(disciplinas)
            t1, t2 = rng.sample(times, 2)
            t = rng.choice([
                f"UFRPE abre inscrições para monitoria e projetos de extensão na disciplina de {disc} neste semestre.",
                f"Cronograma do SISU e vestibular seriado divulga lista de aprovados para cursos de computação em {cid}.",
                f"Atualização do Windows 11 e Android melhora autonomia de bateria e estabilidade de conexões Wi-Fi 6.",
                f"Campeonato Brasileiro: {t1} vence {t2} por {rng.randint(1,4)} a {rng.randint(0,2)} em partida disputada no estádio em {cid}.",
                f"Guia de configuração de roteador doméstico e segurança de senhas para redes sem fio residenciais.",
            ])
            return t, "educacao_tecnologia_esporte", "Portal UFRPE / Tecnoblog"
        else:
            # 5. Culinária, Saúde e Cotidiano
            rec = rng.choice(receitas)
            t = rng.choice([
                f"Receita fácil de {rec}: prepare em {rng.randint(15, 50)} minutos usando ingredientes simples de casa.",
                f"Dicas de alongamento lombar e postura ergonômica para quem trabalha sentado mais de {rng.randint(6, 10)} horas por dia.",
                f"Como preparar {rec} passo a passo com temperos naturais e baixo teor de sódio.",
                f"Benefícios da hidratação regular, alimentação equilibrada e caminhada matinal na orla de {cid}.",
                f"Manutenção preventiva automotiva: calibragem de pneus, troca de óleo e revisão dos freios a cada {rng.choice(['5.000', '10.000'])} km.",
            ])
            return t, "culinaria_saude_cotidiano", "TudoGostoso / Minha Vida"

    tentativas = 0
    while len(itens) < qtd and tentativas < qtd * 25:
        tentativas += 1
        texto, cat, fonte = sample_template()
        texto = aplicar_ruido_adversarial(texto, prob_leet=0.0, prob_sem_acento=0.18)
        if texto not in existentes:
            existentes.add(texto)
            itens.append({
                "texto": texto,
                "rotulo_esperado": "FORA_DE_ESCOPO",
                "categoria": cat,
                "fonte": fonte
            })
    return itens


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    caminho_seeds = os.path.join(base_dir, "dataset_benchmark_sentinela.json")
    caminho_saida = os.path.join(base_dir, "dataset_sentinela_12k.json")

    with open(caminho_seeds, "r", encoding="utf-8") as f:
        seeds = json.load(f)

    existentes = set()
    dataset = []

    # 1. Incorpora as 120 sementes reais originais (40 por classe)
    contagem_seeds = {"ALTO_RISCO": 0, "BAIXO_RISCO": 0, "FORA_DE_ESCOPO": 0}
    for s in seeds:
        txt = s["texto"]
        if txt not in existentes:
            existentes.add(txt)
            dataset.append({
                "texto": txt,
                "rotulo_esperado": s["rotulo_esperado"],
                "categoria": s.get("categoria", "seed_curada"),
                "fonte": s.get("fonte", "Curadoria Original"),
                "origem_dado": "seed_real_120"
            })
            contagem_seeds[s["rotulo_esperado"]] += 1

    # 2. Gera o complemento até exatamente 4.000 instâncias por classe (12.000 total)
    alvo_por_classe = 4000
    novos_alto = gerar_alto_risco(alvo_por_classe - contagem_seeds["ALTO_RISCO"], existentes)
    novos_baixo = gerar_baixo_risco(alvo_por_classe - contagem_seeds["BAIXO_RISCO"], existentes)
    novos_fora = gerar_fora_de_escopo(alvo_por_classe - contagem_seeds["FORA_DE_ESCOPO"], existentes)

    for grupo in (novos_alto, novos_baixo, novos_fora):
        for item in grupo:
            item["origem_dado"] = "expansao_estruturada_12k"
            dataset.append(item)

    # Embaralha de forma determinística e atribui IDs sequenciais
    rng.shuffle(dataset)
    for idx, item in enumerate(dataset, start=1):
        item["id"] = idx

    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    from collections import Counter
    dist = Counter(d["rotulo_esperado"] for d in dataset)
    unicos = len(set(d["texto"] for d in dataset))
    print(f"Dataset Sentinela-BR-12K gerado com sucesso em: {caminho_saida}")
    print(f"Total de instâncias: {len(dataset)} | Textos 100% únicos: {unicos}")
    print(f"Distribuição por classe: {dict(dist)}")


if __name__ == "__main__":
    main()
