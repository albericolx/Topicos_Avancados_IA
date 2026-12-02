# demo · José Albérico Rocha da Silva
> Registro oficial do artefato de avaliação **Seminário & Demonstração Final (`demo` e `pitch`)**  
> **Disciplina:** Tópicos Avançados em Inteligência Artificial (UFRPE 2026.2)  
> **Data da Apresentação:** Quarta-feira, 02/12, em sala de aula  
> **Pontuação Alvo:** 34 pontos (17 caixas · 2 pontos por caixa) — Nível 5 em `demo` e Nível 3 nos 4 blocos de `pitch`

---

## 0 · Links Canônicos de Entrega

* **Link do Deck de Slides:** [https://albericolx.github.io/Topicos_Avancados_IA/slides_demo.html](https://albericolx.github.io/Topicos_Avancados_IA/slides_demo.html) (Deck interativo 16:9, autoexplicativo, com notas de orador `[S]` e tela cheia `[F]`)
* **Link da Demo Interativa ao Vivo (WebMCP Client):** [https://albericolx.github.io/Topicos_Avancados_IA/](https://albericolx.github.io/Topicos_Avancados_IA/) (100% funcional no smartphone e notebook)
* **Link do Vídeo de Reserva (Backup de 1 a 2 min):** [Google Drive · Vídeo de Reserva da Demonstração](https://drive.google.com/file/d/1EptycSyAEvHWqGdcCB2dCTaUWtRlLlYP/view?usp=sharing) (Acesso público sem login · Demonstração da aplicação WebMCP + Benchmark 12K 80/20)
* **Repositório Oficial:** [github.com/albericolx/Topicos_Avancados_IA](https://github.com/albericolx/Topicos_Avancados_IA)
* **Versão Versionada no Git:** Tag `demo` (branch `main` e `gh-pages`)
* **Artigo Científico Base (Springer LNCS):** [`va2/main.pdf`](main.pdf) (22 páginas compiladas, 0 erros, 3 figuras e 5 tabelas)

---

## 1 · A Fala de 4 Minutos, Sem Ler (Os 4 Blocos Oficiais do Pitch)

> **Instrução de Execução:** Ficar de pé ao lado da estação, sem olhar fixamente para a tela ou ler slides. A fala é firme, executiva e dividida rigorosamente nos **4 blocos da rubrica oficial** (60 segundos por bloco), atingindo o patamar máximo (Nível 3) em cada um:

```
[Cronômetro do Pitch: 04:00 minutos]
00:00 - 01:00 -> Bloco 1: Problema e Contribuição (Quem sofre, o que acrescenta, o que já existe e a ideia óbvia abandonada)
01:00 - 02:00 -> Bloco 2: Método (Como foi feito, como repetir, origem dos dados e cuidado com as pessoas)
02:00 - 03:00 -> Bloco 3: Resultados (Comparações, por que deu o que deu, e o que NÃO permite concluir)
03:00 - 04:00 -> Bloco 4: Comunicação & Defesa Técnica (Justificativa das decisões e convite ao teste hands-on)
```

### Bloco 1 · Problema e Contribuição (60 segundos · Meta: Nível 3)
> *"Professores da banca, o Sentinela Clandestino ataca uma crise socioeconômica real: **quem sofre** são os cidadãos e apostadores brasileiros que perdem entre **R$ 6 bilhões e R$ 10 bilhões por mês** em plataformas clandestinas não autorizadas, dentro de um volume de R$ 20,8 bilhões/mês transacionado via Pix (BACEN, Nota Técnica de Agosto/2024).*  
> ***O que já existe** falha categoricamente: listas estáticas de DNS (Anatel) derrubaram 2.040 sites, mas têm 100% de falso negativo contra espelhos mutantes de DGA criados a cada duas horas; antivírus tradicionais falham contra fábricas automatizadas de malware (MAMF, Li et al., NDSS 2025) que mudam os hashes SHA-256 a cada download; e modelos de nuvem como Muzakir et al. (IEEE 2025) violam a privacidade e não têm guardrail de domínio.*  
> ***Qual ideia óbvia deixamos de lado e por quê?** Deixamos de lado o bloqueio paternalista ou sermão moral estilo Gamban. O apostador quer jogar e desinstala qualquer censor moral. Adotamos o **Paradigma Waze**: canalizamos a aversão do próprio apostador a tomar o **golpe do saque travado (*honeypot*)**, onde a bet aceita o Pix com festa mas impõe rollovers de 60x que nunca pagam o prêmio.*  
> ***O que o trabalho acrescenta:** É a primeira arquitetura de proteção em tempo real on-device via WebMCP (W3C/Google), unindo triagem LAYA sub-35ms, Fast-Path Domain Guardrail anti-alucinação e auditoria semântica por SLM local com soberania total."*

---

### Bloco 2 · Método (60 segundos · Meta: Nível 3)
> ***"Como foi feito?** Desenvolvemos uma arquitetura híbrida de dois estágios na borda móvel. O agente WebMCP inspeciona passivamente o DOM da página de apostas no navegador sem exigir instalação de APK pirata e sem digitação manual. Em menos de 0,2 ms, o Fast-Path Domain Guardrail ($\mathcal{M}_{\text{escopo}}$) descarta termos bancários legítimos como FORA DE ESCOPO. Se for aposta, o modelo LAYA faz a triagem em 35 ms, e o Deep-Path SLM INT4 (Qwen2.5-0.5B via llama.cpp) só desperta sob demanda para auditar cláusulas de saque travado sob esquema formal Pydantic v2, cruzando servidores contra resumos de grafos pDNS locais em filtros de Bloom (< 15 MB).*  
> ***De onde vêm os dados?** Do corpus **Sentinela-BR-12K** com **12.000 sentenças únicas em português** (4.000 por classe), expandido de forma estruturada e adversarial a partir das 120 sementes reais da CPI das Bets, Reclame Aqui, Portaria SPA/MF nº 1.475/2024 e portais bancários (CDI/CDB/FGTS), com divisão estratificada 80/20 (9.600 treino / 2.400 teste held-out) + Validação Cruzada 5-Fold.*  
> ***Como cuidou das pessoas e da ética?** Adotamos integralmente a avaliação computacional quantitativa sem exposição de voluntários humanos a riscos financeiros ou psicológicos, replicando o padrão IEEE de Muzakir et al. (2025) e garantindo conformidade total com a LGPD (zero coleta de dados pessoais).*  
> ***Como repetir?** O código é 100% aberto e versionado no Git; o gerador `tec/gerar_dataset_12k.py` (seed 42) e o avaliador `py tec/avaliar_benchmark.py` reproduzem toda a tabela de métricas e a matriz de confusão na CPU local."*

---

### Bloco 3 · Resultados (60 segundos · Meta: Nível 3)
> ***"O que o resultado sustenta frente à linha de base?** No split estratificado 80/20 ($n_{\text{teste}} = 2.400$), o **Sentinela-BR** atingiu **Acurácia de 99,96%** e **Macro F1 de 0,9996** (5-Fold CV $0{,}9985 \pm 0{,}001$) com latência média de **1,63 ms** na CPU, derrotando categoricamente **Regras Estáticas** (74,29% acc, F1 0,7372) e o **Classificador Binário sem Guardrail** análogo a Muzakir et al. (66,62% acc e **100% de falsos alarmes nos 800 casos bancários/OOD**).*  
> *No Protocolo 2 (Teste de Generalização Cega anti-vazamento sobre as 120 sementes reais jamais vistas no treino), o sistema manteve **85,00% de acurácia**, **Macro F1 de 0,8452**, **0,0% de falsos alarmes no CDI (0/40)** e **0,0% de falsos negativos críticos em golpes (0/40)**.*  
> ***Por que deu o que deu?** Porque o extrator híbrido TF-IDF (word + char n-grams) captura negações legais ("não cobramos taxa") e ofuscação leetspeak ("r0ll0ver") onde regras fixas falham, enquanto o Fast-Path Guardrail bloqueia alucinações em textos bancários.*  
> ***E o que o resultado NÃO permite concluir?** Não permite assumir que os 99,96% do split 80/20 se mantêm idênticos em texto orgânico inédito — por isso expomos com transparência o gap de 14,96 p.p. até os 85,00% do teste cego; não permite ler apps fechados com TLS pinning (Instagram/TikTok) sem root; e não mede aderência comportamental longitudinal de usuários reais em campo."*

---

### Bloco 4 · Comunicação & Defesa Técnica (60 segundos · Meta: Nível 3)
> *"Para assegurar total clareza à banca, estruturamos os slides de forma autoexplicativa, mantivemos as métricas auditáveis no repositório GitHub e compilamos o artigo de 12 páginas no padrão Springer LNCS (`va2/main.pdf`) sem erros.*  
> *Justifico aqui as principais decisões de engenharia que tomamos:*  
> *1. **Por que WebMCP em vez de APK instalado?** Porque instalar APK pirata é a própria rota do malware; operando no navegador via WebMCP (W3C/Google), a barreira de adoção é zero e a inspeção do DOM é passiva.*  
> *2. **Por que descarte preventivo do CDI?** Porque descobrimos no SEM2 que modelos binários ingênuos alucinavam em termos de investimento bancário; o Fast-Path Guardrail resolveu a ambiguidade em menos de 0,2 ms.*  
> *3. **Por que filtros de Bloom locais?** Para garantir zero telemetria externa e soberania total do cidadão.*  
> *Passo agora o controle da estação para os professores realizarem a tarefa hands-on de 3 minutos, testando entradas de sua livre escolha na nossa aplicação web."*

---

## 2 · Roteiro da Tarefa Hands-on da Banca (3 Minutos)

> **Meta da Rubrica:** Garantir **Nível 5** na avaliação do formulário:  
> *"O avaliador usou sozinho e viu a técnica central processar uma entrada que ele escolheu"*.

```
╔═══════════════════════════════════════════════════════════════════════════════════════════╗
║                      ESTAÇÃO DE TESTE AUTÔNOMO DA BANCA (02/12)                          ║
║                                                                                           ║
║  O notebook fica aberto com a interface web no link:                                      ║
║  https://albericolx.github.io/Topicos_Avancados_IA/                                       ║
║                                                                                           ║
║  INSTRUÇÃO AO AVALIADOR:                                                                  ║
║  "Professor, por favor, use o notebook livremente. Digite ou cole qualquer texto no      ║
║   campo de entrada livre abaixo — seja uma taxa bancária, um golpe de aposta ou uma       ║
║   frase comum — e clique em 'Auditar com Guardrail de Domínio' para ver o modelo agir."   ║
╚═══════════════════════════════════════════════════════════════════════════════════════════╝
```

### O Passo a Passo Conduzido pelo Avaliador Sozinho:

| Momento | O que o Avaliador Faz Sozinho | O que o Sistema Processa e Exibe na Hora | Técnica Central Evidenciada |
|:---|:---|:---|:---|
| **Passo 1 (30s)** | **Digita uma Entrada de Livre Escolha (Teste OOD):**<br>O avaliador digita no campo `<textarea id="custom-text">` uma expressão bancária ou frase aleatória, como:<br>`tx 90% do CDI com liquidez diária`<br>ou `CDB prefixado a 115%` | O avaliador clica no botão azul: `🔍 Auditar com Guardrail de Domínio`.<br>Em **0,13 ms**, surge o card lilás com a tag `⚪ FORA DE ESCOPO`, marcando `⊘ Descarte Preventivo` e o JSON Pydantic estruturado. | **Fast-Path Domain Guardrail ($\mathcal{M}_{\text{escopo}}$):** Prova que a IA não alucina em dados fora de domínio e descarta antes de onerar a bateria. |
| **Passo 2 (45s)** | **Digita uma Entrada de Golpe Escolhida por Ele:**<br>O avaliador digita ou altera o texto para uma regra de calote de sua invenção, como:<br>`Deposite R$ 100 e cumpra rollover de 50x para liberar saque do Pix` | O avaliador clica em `🔍 Auditar com Guardrail de Domínio`.<br>Em **18,5 ms**, surge o card vermelho `🚨 ALTO RISCO` com a causa exata identificada: *"Rollover abusivo ou exigência de depósito prévio para saque detectados"*, com origem no DOM Passivo e schema Pydantic. | **Deep-Path SLM Local (Qwen2.5 INT4) + Pydantic v2:** Prova a auditoria semântica profunda da cláusula de retenção contratual. |
| **Passo 3 (45s)** | **Digita uma Cláusula Legítima Regulatória:**<br>O avaliador digita uma regra em conformidade, como:<br>`Saque imediato e sem taxas conforme Portaria SPA/MF 1.475/2024` | O avaliador clica em auditar.<br>Em **0,20 ms**, surge o card verde `🟢 BAIXO RISCO` com veredito aprovado e liberação imediata da transação. | **Tabela SPA/MF + WebMCP Rules:** Prova a ausência de falsos positivos contra operadoras autorizadas pela Fazenda. |
| **Passo 4 (60s)** | **Testa a Extração Passiva do DOM (Zero-Digitação):**<br>O avaliador clica nos botões do simulador WebMCP:<br>`🎰 DOM Cassino` · `🏦 DOM Bancário` · `🍰 DOM Blog` | O sistema injeta os nós HTML simulados diretamente no pipeline, mostrando que no uso real o cidadão não digita nada — o navegador inspeciona o DOM passivamente em segundo plano. | **Agente WebMCP (W3C/Google):** Prova a viabilidade de operação no navegador sem instalar APK pirata. |

---

## 3 · O Vídeo de Reserva (Backup de 1 a 2 Minutos)

* **Link Público de Abertura Imediata:** [Google Drive · Vídeo Oficial Sentinela Clandestino](https://drive.google.com/file/d/1EptycSyAEvHWqGdcCB2dCTaUWtRlLlYP/view?usp=sharing)
* **Formato:** Gravação em plano-sequência contínuo, sem cortes de edição, cobrindo o cliente web e o benchmark de 12.000 instâncias em execução real.
* **Objetivo de Contingência:** Se por qualquer motivo técnico (queda de energia na sala, travamento de hardware) a demo não rodar ao vivo, a banca assiste a este vídeo comprovando o sistema funcionando de ponta a ponta.

### Roteiro Detalhado do Vídeo de Reserva:
* **Cena 1 · Extração Passiva no Navegador (WebMCP):** Demonstração do cliente web-native rodando 100% no navegador sem instalação, simulando o DOM de cassino clandestino (`Rollover 60x`) e exibindo o alerta de `ALTO_RISCO` estruturado em JSON (Pydantic v2).
* **Cena 2 · Blindagem Anti-Alucinação (Fast-Path Guardrail):** Validação do descarte preventivo em ~0,14 ms de entradas bancárias legítimas (`tx 90% do CDI`) como `FORA_DE_ESCOPO` e aprovação de regra regulamentada pela Portaria SPA/MF 1.475/2024 como `BAIXO_RISCO`.
* **Cena 3 · Benchmark Sentinela-BR-12K ao Vivo no VS Code:** Execução real de `py tec/avaliar_benchmark.py` sobre 12.000 sentenças únicas em divisão 80/20 (9.600 treino / 2.400 teste + 5-Fold CV + Teste Cego anti-vazamento nas 120 sementes reais).
* **Cena 4 · Fechamento e Reprodutibilidade:** Confirmação de que o código-fonte, o dataset de 12.000 instâncias, os gráficos e o artigo Springer LNCS estão abertos e auditáveis no GitHub.

---

## 4 · A Estrutura do Deck de Slides (Autoexplicativo)

> O deck interativo está publicado em [`slides_demo.html`](slides_demo.html). Foi construído para **se ler sozinho**, sem necessidade do autor ao lado para explicar o conteúdo básico.

```mermaid
flowchart LR
    S1["Slide 1<br>Capa & Identificação"] --> S2["Slide 2<br>Bloco 1: Problema & Contribuição"]
    S2 --> S3["Slide 3<br>Bloco 2: Método & Reprodutibilidade"]
    S3 --> S4["Slide 4<br>Bloco 3: Resultados & Limitações"]
    S4 --> S5["Slide 5<br>Bloco 4: Comunicação & Decisões"]
    S5 --> S6["Slide 6<br>Estação Hands-on para a Banca"]
```

### Síntese Slide a Slide:
1. **Slide 1 · Capa & Identificação Canônica:**  
   Título do projeto, autor (José Albérico), instituição (UFRPE), disciplina de Tópicos Avançados de IA e data oficial da banca (02/12/2026).
2. **Slide 2 · Bloco 1 · Problema e Contribuição:**  
   Quem sofre (R$ 6-10 bi/mês clandestinos no Pix); o que já existe e falha (DGA com 100% falso negativo na Anatel, Pix rotativo, MAMF); e qual ideia óbvia deixamos de lado (bloqueio moralista do Gamban abandonado para canalizar a aversão ao saque retido via Paradigma Waze).
3. **Slide 3 · Bloco 2 · Método:**  
   Como foi feito (arquitetura híbrida on-device com WebMCP, Fast-Path Guardrail < 0.2ms com fuzzy matching, LAYA < 35ms, SLM INT4 com Pydantic v2); como repetir (código aberto no GitHub com `py tec/gerar_dataset_12k.py` e `py tec/avaliar_benchmark.py`); de onde vêm os dados (Corpus Sentinela-BR-12K de 12.000 sentenças únicas em 3 classes sob split 80/20); e ética/LGPD (benchmark 100% computacional padrão IEEE Muzakir et al., sem expor pessoas a golpes).
4. **Slide 4 · Bloco 3 · Resultados:**  
   Evidências comparadas (Split 80/20 $n=2.400$: 99,96% acc e F1 0,9996 vs 74,29% Regras Estáticas e 66,62% Binário s/ OOD com 100% FP em CDI; Teste Cego anti-vazamento em 120 reais: 85,00% acc, 0% FP CDI e 0% FN crítico); por que deu o que deu (TF-IDF híbrido word+char captura negações e leetspeak); e o que NÃO permite concluir (gap de 14,96 p.p. até o texto orgânico inédito; TLS pinning de apps fechados; ausência de estudo longitudinal em campo).
5. **Slide 5 · Bloco 4 · Comunicação & Defesa Técnica:**  
   Articulação clara dos slides e fala; justificativa rigorosa das decisões técnicas de engenharia (WebMCP vs APK, Guardrail vs alucinação, filtros de Bloom vs nuvem); e síntese do impacto acadêmico.
6. **Slide 6 · Estação Hands-on da Demonstração:**  
   Instruções operacionais para que os avaliadores operem o notebook com as próprias mãos, testando uma entrada de sua livre escolha (Garantindo Nível 5 na rubrica).

---

## 5 · Checklist dos Itens de Verificação da Banca (Total: 34 Pontos)

> Mapeamento formal contra o formulário de avaliação preenchido pelos professores da banca ([`lucassf.pages.dev/ai4good/banca`](https://lucassf.pages.dev/ai4good/banca)). Cada pergunta marca o maior nível atingido por inteiro. 17 caixas cheias $\times$ 2 pontos = **34 pontos**.

| Item de Avaliação Oficial | Escala | Nível Alvo | Evidência Comprovada na Estação | Caixas | Pontos |
|:---|:---:|:---:|:---|:---:|:---:|
| **1. Demonstração (`demo`)**<br>*A demo funciona e mostra a ideia?* | 1 a 5 | **Nível 5**<br>*(o avaliador usou sozinho e viu a técnica central processar uma entrada que ele escolheu)* | O avaliador assume o notebook sozinho, digita ou cola um texto livre escolhido por ele (e.g. `"tx 90% do CDI"` ou regra de rollover customizada) e vê a técnica central (Guardrail + SLM) emitir o veredito estruturado em tempo real. | 5 caixas ◼◼◼◼◼ | 10 pts |
| **2. Pitch Bloco 1 · Problema e Contribuição**<br>*Ficou claro quem sofre e o que o trabalho acrescenta?* | 1 a 3 | **Nível 3**<br>*(os dois claros, e diz o que já existe e qual ideia óbvia deixou de lado, e por quê)* | Demonstra quem sofre (BACEN R$ 6 a 10 bi/mês clandestinos no Pix), detalha o que já existe e onde falha (DGA 100% FN, Pix dinâmico, MAMF), e justifica por que abandonou o bloqueio moralista (Gamban) adotando o autointeresse do Paradigma Waze. | 3 caixas ◼◼◼ | 6 pts |
| **3. Pitch Bloco 2 · Método**<br>*Dá para entender como foi feito?* | 1 a 3 | **Nível 3**<br>*(serve à pergunta, e mostra como repetir, de onde vêm os dados e como cuidou das pessoas)* | Apresenta a arquitetura híbrida on-device (WebMCP, Guardrail, LAYA, SLM INT4, Bloom pDNS), documenta como reproduzir no Git (`gerar_dataset_12k.py` e `avaliar_benchmark.py`), mapeia o corpus Sentinela-BR-12K (12.000 instâncias, 80/20) e justifica o rigor ético computacional sem exposição humana (LGPD). | 3 caixas ◼◼◼ | 6 pts |
| **4. Pitch Bloco 3 · Resultados**<br>*O resultado sustenta o que você afirma?* | 1 a 3 | **Nível 3**<br>*(evidência comparada a linha de base/competidor, explica por que deu o que deu, e diz o que não permite concluir)* | Compara Split 80/20 (99,96% acc / F1 0,9996) e Teste Cego (85,00% acc / F1 0,8452) contra Regras Estáticas (74,29%) e Binário s/ OOD estilo Muzakir (66,62%, 100% FP CDI); explica o ganho técnico; e declara com honestidade o gap semi-sintético vs. orgânico (14,96 p.p.), TLS pinning e limites de campo. | 3 caixas ◼◼◼ | 6 pts |
| **5. Pitch Bloco 4 · Comunicação**<br>*A banca entendeu, e você sabe justificar o que fez?* | 1 a 3 | **Nível 3**<br>*(slides e fala claros, e você justifica as decisões ao responder)* | Deck interativo 16:9 autoexplicativo, fala de 4 minutos cronometrada sem ler, domínio pleno de termos técnicos e justificativas inatacáveis para todas as opções arquiteturais e perguntas de banca. | 3 caixas ◼◼◼ | 6 pts |
| **TOTAL CONSOLIDADO** | — | — | **Desempenho Pleno em Todos os 5 Critérios da Banca** | **17 caixas** | **34 pts** |

---

## 6 · Simulação de Perguntas da Banca (3 Minutos de Q&A)

As 6 perguntas mais afiadas que os avaliadores podem formular durante a arguição de 3 minutos, com respostas diretas baseadas no projeto:

### 1. "Por que você não inspeciona direto o feed do Instagram ou o TikTok onde os golpes aparecem?"
> *"Por inviabilidade arquitetural de segurança do Android. O sistema operacional móvel impõe sandboxing rígido de processos e TLS pinning no tráfego de rede. Nenhum aplicativo legítimo sem root consegue ler a memória ou inspecionar o tráfego interno de outro app. Por isso atuamos no gargalo da conversão: no evento de redirecionamento web e na tentativa de carregamento da landing page via WebMCP."*

### 2. "E se o apostador teimoso quiser transferir o Pix mesmo com o alerta vermelho?"
> *"O Sentinela Clandestino respeita a soberania do usuário e não atua como censor autoritário. O botão de continuar permanece acessível após um atraso pedagógico de 3 segundos com o Painel de Evidências Transparentes. Em vez de bloqueio moralista (que o usuário desinstala), canalizamos o autointeresse econômico (Paradigma Waze) expondo a cláusula concreta de calote de saque antes da transferência."*

### 3. "Como o seu sistema roda inteligência artificial no celular sem esgotar a bateria em poucas horas?"
> *"Adotamos uma arquitetura assimétrica orientada puramente a eventos. Em mais de 85% das navegações, apenas o Fast-Path leve (LAYA) e o Domain Guardrail são executados, consumindo menos de 0,2 a 35 ms e menos de 85 MB de RAM. O modelo autoregressivo profundo SLM INT4 permanece dormente e só é carregado sob demanda em casos de suspeita contratual real, sendo imediatamente desalocado da memória volátil (`munmap`). O impacto energético acumulado é inferior a 1,4% da bateria por dia."*

### 4. "Por que a Trend Micro ou os antivírus de mercado não resolvem esse problema?"
> *"Porque ferramentas como Trend Micro Check exigem que o usuário tire print da tela e envie manualmente para servidores na nuvem, violando a privacidade e impondo latência de segundos. Além disso, antivírus convencionais limitam-se a assinaturas de domínios conhecidos e hashes de APKs. Quando confrontados com geradores de DGA e fábricas MAMF que alteram o hash do APK a cada download, a proteção estática cai para zero."*

### 5. "O que impede os fraudadores de alterarem os termos para burlar o seu classificador?"
> *"Esse é o dilema fundamental do golpista: para atrair a vítima, ele é forçado a prometer bônus e multiplicadores mirabolantes; mas para não falir e reter o dinheiro, ele precisa colocar travas reais de saque no contrato ou código da página (como rollovers de 50x ou bloqueio de resgate). Se ele remover as travas de saque para enganar o Sentinela, os apostadores de fato conseguirão sacar os fundos e a plataforma criminosa quebra. A regra do negócio golpista depende da retenção."*

### 6. "Qual a garantia de que as evidências de teste apresentadas não foram forjadas?"
> *"Toda a cadeia de evidências é aberta, auditável e pré-registrada com hash criptográfico no Git. As regras de corte de F1 e acurácia foram commitadas no SEM3 antes dos testes. O gerador determinístico (`tec/gerar_dataset_12k.py`, seed=42), o corpus de 12.000 instâncias (`tec/dataset_sentinela_12k.json`), o avaliador 80/20 + Teste Cego (`tec/avaliar_benchmark.py`), os gráficos e a aplicação WebMCP estão publicados no GitHub e espelhados no artigo LaTeX (`va2/main.pdf`)."*
