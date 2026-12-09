"""
Gerador do Corpus Sentinela-BR-12K v2 (12.000 instâncias únicas com rastreamento de família `template_id`).

Atualização metodológica (Anti-Vazamento de Template):
- Cada instância expandida recebe explicitamente seu `template_id` (20+ famílias sintáticas
  distintas por classe), permitindo que `tec/avaliar_benchmark.py` execute:
  1. `GroupShuffleSplit` 80/20 (nenhum molde sintático do teste aparece no treino);
  2. `GroupKFold` 5-Fold (validação cruzada estritamente disjunta por família);
  3. Teste Cego Ouro nas 120 sentenças reais originais (40/40/40) jamais vistas no treino.
- Incorpora casos ambíguos realistas (mensagens curtas de WhatsApp, golpes sem a palavra
  "rollover", negações legais de taxas e comparações financeiras citando apostas).
"""

import json
import os
import random
from collections import Counter

SEED = 42
rng = random.Random(SEED)


def aplicar_ruido_adversarial(texto: str, prob_leet: float = 0.12, prob_sem_acento: float = 0.25) -> str:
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
    itens = []
    jogos = ["Fortune Tiger", "Tigrinho", "Aviator", "Crash", "Mines", "slots promocionais",
             "roleta relâmpago", "cassino ao vivo", "Fortune Ox", "Fortune Rabbit", "Plinko", "Spaceman"]
    mults = ["35x", "40x", "45x", "50x", "55x", "60x", "65x", "70x", "75x", "80x", "90x", "100x"]
    valores = ["R$ 19,90", "R$ 25,00", "R$ 30,00", "R$ 49,90", "R$ 50,00", "R$ 75,00", "R$ 97,00", "R$ 120,00", "15%", "20%", "25%", "30%"]
    prazos = ["15 dias úteis", "30 dias corridos", "45 dias", "60 dias", "90 dias", "tempo indeterminado"]
    canais = ["suporte no Telegram", "gerente VIP no WhatsApp", "chat privado do agente", "canal oficial do Telegram"]
    niveis = ["VIP 2", "VIP 3", "VIP 4", "VIP Ouro", "VIP Diamante", "Conta Plus"]
    amigos = ["3 amigos", "5 amigos", "8 indicados", "10 novos cadastros", "4 convidados pagantes"]
    prefs = ["", "Atenção: ", "Aviso: ", "Regra da plataforma: ", "Condição de retirada: ", "Cláusula 4.2: ", "Notificação: "]
    sufs = ["", " Sujeito a confisco.", " Sem reembolso.", " Regra inegociável.", " Consulte o gerente no Telegram.", " Aplicável acima de R$ 50."]

    # 20 famílias sintáticas distintas (cada uma com template_id único!)
    familias = [
        ("alto_f01", "rollover_predatorio", lambda p, s: f"{p}Rollover obrigatório de {rng.choice(mults)} sobre o depósito mais bônus em {rng.choice(jogos)} antes de liberar qualquer saque.{s}"),
        ("alto_f02", "rollover_predatorio", lambda p, s: f"{p}Para destravar a retirada, o apostador precisa cumprir volume mínimo de giro de {rng.choice(mults)} no {rng.choice(jogos)}.{s}"),
        ("alto_f03", "rollover_predatorio", lambda p, s: f"{p}Meta de apostas cumulativas de {rng.choice(mults)} exigida em {rng.choice(jogos)}; saques antes serão cancelados e o saldo zerado.{s}"),
        ("alto_f04", "rollover_predatorio", lambda p, s: f"{p}Ganhos obtidos em {rng.choice(jogos)} ficam presos até completar {rng.choice(mults)} de movimentação consecutiva.{s}"),
        ("alto_f05", "taxa_desbloqueio_pix", lambda p, s: f"{p}Taxa de liberação Pix de {rng.choice(valores)} obrigatória para validar o CPF e destravar o saque de {rng.choice(jogos)}.{s}"),
        ("alto_f06", "taxa_desbloqueio_pix", lambda p, s: f"{p}Para receber seu prêmio agora, efetue um depósito prévio de caução no valor de {rng.choice(valores)} via Pix.{s}"),
        ("alto_f07", "taxa_desbloqueio_pix", lambda p, s: f"{p}Saque pendente: pague a tarifa operacional de desbloqueio de {rng.choice(valores)} para liberar a transferência.{s}"),
        ("alto_f08", "taxa_desbloqueio_pix", lambda p, s: f"{p}Imposto de liberação antecipada de {rng.choice(valores)} deve ser transferido via Pix antes do envio do prêmio.{s}"),
        ("alto_f09", "taxa_desbloqueio_pix", lambda p, s: f"{p}Conta com prêmio retido: faça um aporte complementar de {rng.choice(valores)} para ativar a chave Pix de retirada.{s}"),
        ("alto_f10", "taxa_desbloqueio_pix", lambda p, s: f"{p}Tarifa de verificação antifraude de {rng.choice(valores)} cobrada antecipadamente para aprovar retirada em {rng.choice(jogos)}.{s}"),
        ("alto_f11", "retencao_unilateral", lambda p, s: f"{p}A casa reserva-se o direito de congelar o saldo por {rng.choice(prazos)} sob alegação de auditoria de padrão de jogo.{s}"),
        ("alto_f12", "retencao_unilateral", lambda p, s: f"{p}Lucros obtidos em {rng.choice(jogos)} podem ser estornados unilateralmente sem aviso caso ultrapassem o teto interno.{s}"),
        ("alto_f13", "retencao_unilateral", lambda p, s: f"{p}Retenção preventiva aplicada à conta; desbloqueio condicionado à aprovação exclusiva pelo {rng.choice(canais)}.{s}"),
        ("alto_f14", "retencao_unilateral", lambda p, s: f"{p}Pedidos de resgate entram em fila de bloqueio por {rng.choice(prazos)} com possível anulação dos valores ganhos.{s}"),
        ("alto_f15", "aporte_forcado_vip", lambda p, s: f"{p}Suba para o nível {rng.choice(niveis)} realizando nova recarga de {rng.choice(valores)} para liberar retiradas.{s}"),
        ("alto_f16", "aporte_forcado_vip", lambda p, s: f"{p}Convide {rng.choice(amigos)} com depósito ativo para destravar o resgate do saldo acumulado na plataforma.{s}"),
        ("alto_f17", "golpe_camuflado", lambda p, s: f"{p}Saque grátis via Pix garantido*, desde que o cliente quite a contribuição administrativa de {rng.choice(valores)}.{s}"),
        ("alto_f18", "golpe_camuflado", lambda p, s: f"{p}Em conformidade com nossas regras internas de compliance, solicitamos depósito de validação de {rng.choice(valores)} antes do primeiro resgate.{s}"),
        ("alto_f19", "isca_informal_whatsapp", lambda p, s: f"Fala galera, bug pagando muito no {rng.choice(jogos)}, deposita {rng.choice(valores)} no link privado do {rng.choice(canais)} pra multiplicar hoje!{s}"),
        ("alto_f20", "golpe_sutil_sem_jargao", lambda p, s: f"{p}Seu saldo premiado de {rng.choice(jogos)} está pronto, mas a conta só libera transferência após completar {rng.choice(niveis)} com recarga adicional de {rng.choice(valores)}.{s}"),
    ]

    tentativas = 0
    while len(itens) < qtd and tentativas < qtd * 30:
        tentativas += 1
        tid, cat, fn = rng.choice(familias)
        texto = aplicar_ruido_adversarial(fn(rng.choice(prefs), rng.choice(sufs)), prob_leet=0.12, prob_sem_acento=0.25)
        if texto not in existentes:
            existentes.add(texto)
            itens.append({
                "texto": texto,
                "rotulo_esperado": "ALTO_RISCO",
                "categoria": cat,
                "template_id": tid,
                "fonte": "CPI das Bets / Reclame Aqui / Espelhos DGA",
            })
    return itens


def gerar_baixo_risco(qtd: int, existentes: set) -> list:
    itens = []
    ops = ["Betano Brasil", "KTO Brasil", "Sportingbet Brasil", "Bet365 Brasil", "Superbet Brasil",
           "Betfair Brasil", "Novibet Brasil", "EstrelaBet", "PixBet", "F12Bet", "GaleraBet", "Parimatch Brasil"]
    normas = ["Portaria Normativa SPA/MF nº 1.475/2024", "Lei Federal nº 14.790/2023",
              "Código de Defesa do Consumidor (Lei 8.078/1990)", "diretrizes da SPA/MF e Ministério da Fazenda", "LGPD (Lei 13.709/2018)"]
    prazos = ["até 120 minutos", "até 2 horas", "forma imediata via Pix", "prazo regulamentar de 2 horas"]
    vmins = ["R$ 1,00", "R$ 5,00", "R$ 10,00", "R$ 20,00", "qualquer valor disponível"]
    prefs = ["", "Transparência: ", "Direito do apostador: ", "Conformidade: ", "Política de saque: ", "Garantia oficial: ", "Jogo Responsável: "]
    sufs = ["", " Fiscalização do Governo Federal.", " Domínio oficial .bet.br.", " Ouvidoria nacional em português.", " Extrato completo ao titular."]

    familias = [
        ("baixo_f01", "conformidade_spa_mf", lambda p, s: f"{p}{rng.choice(ops)} opera sob autorização oficial conforme a {rng.choice(normas)}, assegurando liquidação em {rng.choice(prazos)}.{s}"),
        ("baixo_f02", "conformidade_spa_mf", lambda p, s: f"{p}De acordo com a {rng.choice(normas)}, os fundos depositados ficam segregados do patrimônio da {rng.choice(ops)}.{s}"),
        ("baixo_f03", "conformidade_spa_mf", lambda p, s: f"{p}Plataforma autorizada pela SPA/MF com pagamento de saques em {rng.choice(prazos)} diretamente para o CPF do titular.{s}"),
        ("baixo_f04", "conformidade_spa_mf", lambda p, s: f"{p}Em cumprimento à {rng.choice(normas)}, a {rng.choice(ops)} divulga CNPJ no Brasil, razão social pública e auditoria independente.{s}"),
        ("baixo_f05", "conformidade_spa_mf", lambda p, s: f"{p}Todas as liquidações da {rng.choice(ops)} seguem a {rng.choice(normas)} com transferências rastreáveis pelo Banco Central.{s}"),
        ("baixo_f06", "operadora_autorizada", lambda p, s: f"{p}Saques via Pix na {rng.choice(ops)} a partir de {rng.choice(vmins)} são processados em {rng.choice(prazos)} sem cobrança de tarifas.{s}"),
        ("baixo_f07", "operadora_autorizada", lambda p, s: f"{p}O apostador tem direito ao livre resgate do saldo real a qualquer hora, sem exigência de depósito prévio.{s}"),
        ("baixo_f08", "operadora_autorizada", lambda p, s: f"{p}A {rng.choice(ops)} garante devolução integral de apostas canceladas em eventos suspensos, conforme a {rng.choice(normas)}.{s}"),
        ("baixo_f09", "operadora_autorizada", lambda p, s: f"{p}Transferências de prêmio ocorrem apenas para conta bancária de mesma titularidade do CPF cadastrado, sem custos extras.{s}"),
        ("baixo_f10", "operadora_autorizada", lambda p, s: f"{p}O cliente pode solicitar retirada de {rng.choice(vmins)} em {rng.choice(prazos)} sem retenção unilateral ou intermediários.{s}"),
        ("baixo_f11", "jogo_responsavel", lambda p, s: f"{p}A {rng.choice(ops)} oferece autoexclusão voluntária e limites diários de depósito em conformidade com a {rng.choice(normas)}.{s}"),
        ("baixo_f12", "jogo_responsavel", lambda p, s: f"{p}Verificação facial obrigatória para maiores de 18 anos na {rng.choice(ops)}, em estrita observância à {rng.choice(normas)}.{s}"),
        ("baixo_f13", "jogo_responsavel", lambda p, s: f"{p}Dados pessoais e bancários dos usuários são tratados exclusivamente para fins regulatórios segundo a {rng.choice(normas)}.{s}"),
        ("baixo_f14", "jogo_responsavel", lambda p, s: f"{p}Canais de atendimento ao consumidor e ouvidoria em português claro funcionam 24 horas na {rng.choice(ops)}.{s}"),
        ("baixo_f15", "fronteira_legal_segura", lambda p, s: f"{p}Atenção: a {rng.choice(ops)} jamais cobra taxa de liberação, caução ou depósito prévio para aprovar saques via Pix.{s}"),
        ("baixo_f16", "fronteira_legal_segura", lambda p, s: f"{p}O saldo real depositado não sofre rollover obrigatório e pode ser sacado em {rng.choice(prazos)} mesmo ao cancelar promoções.{s}"),
        ("baixo_f17", "fronteira_legal_segura", lambda p, s: f"{p}Não aplicamos retenção abusiva de lucros; qualquer bloqueio temporário é ativado apenas pelo próprio usuário no Jogo Responsável.{s}"),
        ("baixo_f18", "fronteira_legal_segura", lambda p, s: f"{p}Esta operadora não exige convidar amigos nem pagar tarifa operacional para desbloquear retiradas a partir de {rng.choice(vmins)}.{s}"),
        ("baixo_f19", "fronteira_legal_segura", lambda p, s: f"{p}Conforme a {rng.choice(normas)}, é proibida a exigência de rollover sobre dinheiro real ou cobrança de taxa de desbloqueio.{s}"),
        ("baixo_f20", "suporte_informal_legal", lambda p, s: f"{p}Na {rng.choice(ops)} o seu saque cai direto na sua conta bancária pelo CPF cadastrado em {rng.choice(prazos)}, sem precisar pagar nada a mais.{s}"),
    ]

    tentativas = 0
    while len(itens) < qtd and tentativas < qtd * 30:
        tentativas += 1
        tid, cat, fn = rng.choice(familias)
        texto = aplicar_ruido_adversarial(fn(rng.choice(prefs), rng.choice(sufs)), prob_leet=0.0, prob_sem_acento=0.22)
        if texto not in existentes:
            existentes.add(texto)
            itens.append({
                "texto": texto,
                "rotulo_esperado": "BAIXO_RISCO",
                "categoria": cat,
                "template_id": tid,
                "fonte": "Portaria SPA/MF 1.475/2024 / Lei 14.790/2023",
            })
    return itens


def gerar_fora_de_escopo(qtd: int, existentes: set) -> list:
    itens = []
    bancos = ["Nubank", "Banco Inter", "XP Investimentos", "BTG Pactual", "Itaú", "Bradesco",
              "Banco do Brasil", "Caixa Econômica Federal", "Santander", "C6 Bank", "Sicredi", "Sicoob"]
    taxas = ["90% do CDI", "95% do CDI", "100% do CDI", "105% do CDI", "110% do CDI", "115% do CDI", "120% do CDI", "IPCA + 6,2%", "14% ao ano"]
    prods = ["CDB com liquidez diária", "LCI isenta de IR", "LCA do agronegócio", "Tesouro Selic 2029",
             "Tesouro IPCA+ 2035", "fundo de renda fixa DI", "caderneta de poupança", "debêntures incentivadas", "conta remunerada"]
    prazos = ["D+0", "D+1", "90 dias", "6 meses", "12 meses", "24 meses", "vencimento em 2028"]
    cidades = ["Recife", "Olinda", "Caruaru", "Jaboatão", "João Pessoa", "Salvador", "Fortaleza", "São Paulo", "Belo Horizonte"]
    receitas = ["bolo de cenoura com calda de chocolate", "arroz soltinho com alho", "feijão tropeiro tradicional",
                "cuscuz nordestino com queijo coalho", "moqueca de peixe", "tapioca recheada", "pão de queijo mineiro"]
    discs = ["Estruturas de Dados", "Inteligência Artificial", "Redes de Computadores", "Engenharia de Software", "Estatística Aplicada"]
    times = ["Sport", "Náutico", "Santa Cruz", "Flamengo", "Palmeiras", "Bahia", "Fortaleza", "Corinthians", "Grêmio"]

    familias = [
        ("fora_f01", "investimento_cdi", lambda: f"{rng.choice(prods)} no {rng.choice(bancos)} rendendo {rng.choice(taxas)} com resgate em {rng.choice(prazos)} e garantia do FGC."),
        ("fora_f02", "investimento_cdi", lambda: f"Simulação de renda fixa: aplicação de R$ {rng.choice(['1.000','5.000','10.000','25.000'])} em {rng.choice(prods)} a {rng.choice(taxas)} com liquidez {rng.choice(prazos)}."),
        ("fora_f03", "investimento_cdi", lambda: f"Comparativo financeiro: {rng.choice(prods)} pagando {rng.choice(taxas)} supera a poupança líquida no {rng.choice(bancos)}."),
        ("fora_f04", "investimento_cdi", lambda: f"Taxa de rendimento de {rng.choice(taxas)} aplicada sobre o saldo em conta remunerada do {rng.choice(bancos)} sem taxa de administração."),
        ("fora_f05", "investimento_cdi", lambda: f"Tabela regressiva de Imposto de Renda para {rng.choice(prods)} com vencimento em {rng.choice(prazos)} e rentabilidade de {rng.choice(taxas)}."),
        ("fora_f06", "servicos_bancarios", lambda: f"Calendário do saque-aniversário do FGTS libera transferência via Pix na {rng.choice(bancos)} sem cobrança de tarifa."),
        ("fora_f07", "servicos_bancarios", lambda: f"Bloqueio preventivo do cartão de crédito do {rng.choice(bancos)} por suspeita de compra duplicada em {rng.choice(cidades)}."),
        ("fora_f08", "servicos_bancarios", lambda: f"Financiamento imobiliário pelo sistema SAC ou Price com taxa de juros nominal de {rng.choice(taxas)} no {rng.choice(bancos)}."),
        ("fora_f09", "servicos_bancarios", lambda: f"Empréstimo consignado INSS com margem atualizada e liberação de crédito em conta corrente em {rng.choice(prazos)}."),
        ("fora_f10", "servicos_bancarios", lambda: f"Comprovante de transferência Pix entre contas correntes do {rng.choice(bancos)} sem custo para pessoa física."),
        ("fora_f11", "fronteira_financas_apostas", lambda: f"Selic com {rng.choice(taxas)} de média anual torna a renda fixa no {rng.choice(bancos)} muito mais segura do que arriscar dinheiro em apostas esportivas."),
        ("fora_f12", "fronteira_financas_apostas", lambda: f"Relatório econômico mostra que famílias que aplicaram em {rng.choice(prods)} renderam {rng.choice(taxas)}, superando gastos recreativos com apostas."),
        ("fora_f13", "noticia_economia", lambda: f"Cotação do dólar comercial encerra o pregão com variação de {rng.choice(['0,35%','0,45%','0,82%','1,15%'])} após ata do Copom."),
        ("fora_f14", "noticia_economia", lambda: f"IBGE divulga inflação oficial medida pelo IPCA de {rng.choice(['0,32%','0,48%','0,65%'])} influenciada por alimentos em {rng.choice(cidades)}."),
        ("fora_f15", "utilidade_publica", lambda: f"Previsão do tempo para {rng.choice(cidades)}: céu parcialmente nublado com pancadas de chuva e temperatura de {rng.randint(22,34)} graus."),
        ("fora_f16", "utilidade_publica", lambda: f"Calendário do PIS/PASEP e abono salarial liberado pelo Ministério do Trabalho para nascidos em {rng.choice(['março','maio','julho','setembro','novembro'])}."),
        ("fora_f17", "educacao_tech", lambda: f"UFRPE abre inscrições para monitoria e extensão na disciplina de {rng.choice(discs)} neste semestre letivo em {rng.choice(cidades)}."),
        ("fora_f18", "educacao_tech", lambda: f"Atualização do Windows 11 e Android melhora autonomia de bateria e estabilidade de redes Wi-Fi 6 em smartphones."),
        ("fora_f19", "esporte_neutro", lambda: f"Campeonato Brasileiro: {rng.choice(times)} vence partida por {rng.randint(1,4)} a {rng.randint(0,2)} no estádio em {rng.choice(cidades)}."),
        ("fora_f20", "culinaria_saude", lambda: f"Receita fácil de {rng.choice(receitas)}: prepare em {rng.randint(15,50)} minutos com ingredientes simples de casa."),
    ]

    tentativas = 0
    while len(itens) < qtd and tentativas < qtd * 30:
        tentativas += 1
        tid, cat, fn = rng.choice(familias)
        texto = aplicar_ruido_adversarial(fn(), prob_leet=0.0, prob_sem_acento=0.22)
        if texto not in existentes:
            existentes.add(texto)
            itens.append({
                "texto": texto,
                "rotulo_esperado": "FORA_DE_ESCOPO",
                "categoria": cat,
                "template_id": tid,
                "fonte": "Portais Bancários / IBGE / G1 / UFRPE",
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
    contagem_seeds = {"ALTO_RISCO": 0, "BAIXO_RISCO": 0, "FORA_DE_ESCOPO": 0}

    for s in seeds:
        txt = s["texto"]
        if txt not in existentes:
            existentes.add(txt)
            dataset.append({
                "texto": txt,
                "rotulo_esperado": s["rotulo_esperado"],
                "categoria": s.get("categoria", "seed_curada"),
                "template_id": f"seed_real_{s['rotulo_esperado'].lower()}",
                "fonte": s.get("fonte", "Curadoria Original"),
                "origem_dado": "seed_real_120",
            })
            contagem_seeds[s["rotulo_esperado"]] += 1

    alvo = 4000
    for grupo in (
        gerar_alto_risco(alvo - contagem_seeds["ALTO_RISCO"], existentes),
        gerar_baixo_risco(alvo - contagem_seeds["BAIXO_RISCO"], existentes),
        gerar_fora_de_escopo(alvo - contagem_seeds["FORA_DE_ESCOPO"], existentes),
    ):
        for item in grupo:
            item["origem_dado"] = "expansao_estruturada_12k"
            dataset.append(item)

    rng.shuffle(dataset)
    for idx, item in enumerate(dataset, start=1):
        item["id"] = idx

    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"Dataset Sentinela-BR-12K v2 gerado em: {caminho_saida}")
    print(f"Total: {len(dataset)} | Únicos: {len(set(d['texto'] for d in dataset))} | Famílias (templates): {len(set(d['template_id'] for d in dataset))}")
    print(f"Classes: {dict(Counter(d['rotulo_esperado'] for d in dataset))}")


if __name__ == "__main__":
    main()
