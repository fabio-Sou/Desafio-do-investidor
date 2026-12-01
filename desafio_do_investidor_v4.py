
# DESAFIO DO INVESTIDOR: jogo de terminal em Python que ensina conceitos básicos de investimento.
# Trabalho de: Fabio Souza Amorim - 261029969 e Cauê Tomas Batista - 261028620

import os  # Usado para limpar somente a tela do terminal.
import random# random: traz as funções de sorteio (usamos random.choice para escolher um item de uma lista)
from datetime import date# date: usada para pegar a data de hoje e gravar no ranking

# BLOCO 1 · CONSTANTES
# Valores fixos do jogo. Mudou aqui, mudou o jogo todo.
SELIC_ANUAL = 0.1375             # taxa básica de juros: 0.1375 = 13,75% ao ano (confira o valor atual antes de apresentar)
INFLACAO_ANUAL = 0.05            # inflação ilustrativa: 5% ao ano
CAPITAL_INICIAL = 300.0          # dinheiro fictício com que o jogador começa (float = número com vírgula)
MESES_MAXIMOS = 60               # teto de segurança: a partida acaba em 60 meses (5 anos), mesmo que o jogador queira continuar
PRECO_MINIMO = 0.01              # o preço nunca fica abaixo de R$ 0,01 (evita preço zero ou negativo)
MESES_ENTRE_CRISES = 36           # todo mês há 1 chance em 36 de começar uma crise (em média, uma a cada 3 anos)
DURACOES_CRISE = [2, 3, 4]       # uma crise dura 2, 3 ou 4 meses (sorteado com random.choice)
DESCONTO_VENDA = 0.10            # desconto de 10% aceito para vender quando ninguém quer comprar
ARQUIVO_RANKING = "ranking.csv"  # nome do arquivo onde o ranking é salvo

# =============================================================================
# BLOCO 2 · DADOS: ATIVOS E LIÇÕES
# taxa_mensal: converte uma taxa ANUAL em MENSAL com juros compostos: 12 meses de juros um em cima do
def taxa_mensal(taxa_anual):
    return (1 + taxa_anual) ** (1 / 12) - 1  # ** é potência; (1 / 12) é a raiz 12ª; o -1 deixa só a taxa

# ATIVOS: dicionário de dicionários. A chave é o nome do ativo; o valor guarda 5 informações dele.
ATIVOS = {
    "Tesouro Selic": {  # renda fixa: sem surpresas
        "descricao": "Renda fixa. Rende perto da Selic, quase sem surpresas.",
        "variacoes": [taxa_mensal(SELIC_ANUAL)],  # lista com 1 valor só (~0.0108): o Tesouro rende sempre 1,08% ao mês
        "chance_venda": 10,  # 10 de 10: sempre acha comprador
        "variacoes_crise": [taxa_mensal(SELIC_ANUAL)],
        "chance_venda_crise": 10,  # no Tesouro a crise não muda nada
    },
    "Ação grande": {  # oscila, mas costuma ter comprador
        "descricao": "Empresa grande e muito negociada. Oscila, mas costuma ter comprador.",
        "variacoes": [-0.10, -0.04, -0.01, 0.03, 0.05, 0.08, 0.12],  # 7 opções, de -10% a +12%; sorteia 1 por mês
        "chance_venda": 9,  # acha comprador em 9 de 10 tentativas
        "variacoes_crise": [-0.18, -0.12, -0.08, -0.03, 0.02, 0.05],  # na crise as variações pioram: de -18% a +5%
        "chance_venda_crise": 6,  # na crise, só 6 de 10 acham comprador
    },
    "Ação pequena": {  # pode disparar ou despencar, e às vezes ninguém compra
        "descricao": "Empresa pequena e pouco negociada. Pode disparar ou despencar, e às vezes ninguém compra.",
        "variacoes": [-0.30, -0.10, -0.10, 0.05, 0.10, 0.10, 0.40],  # de -30% a +40%; -10% e +10% aparecem 2 vezes (têm mais chance de sair)
        "chance_venda": 4,  # só 4 de 10 tentativas acham comprador
        "variacoes_crise": [-0.40, -0.25, -0.15, -0.05, 0.05, 0.15],  # na crise: de -40% a +15%
        "chance_venda_crise": 1,  # na crise, só 1 de 10 acha comprador
    },
}

# LICOES: lista de dicionários, um por lição. Cada lição tem:
#   titulo; explicacao (texto mostrado antes da pergunta); mostrar_juros (True mostra a tabela de juros compostos);
#   pergunta; opcoes (as respostas, numeradas a partir de 1); correta (número da opção certa: 2 = a segunda);
#   porque (explicação mostrada depois da resposta).
LICOES = [
    {
        "titulo": "Inflação e juros compostos",
        "explicacao": (  # parênteses + textos colados: o texto continua nas linhas seguintes; \n é quebra de linha
            "Inflação é a alta geral dos preços: com o tempo, a mesma quantia compra menos.\n"
            "Dinheiro parado perde poder de compra. Já os juros compostos são juros\n"
            "sobre juros: cada mês você ganha em cima do que já ganhou."
        ),
        "mostrar_juros": True,  # só esta lição mostra a tabela de juros
        "pergunta": "Você aplica R$ 100 a 10% ao mês, com juros compostos. Quanto terá após 2 meses?",
        "opcoes": ["R$ 120,00", "R$ 121,00", "R$ 110,00"],
        "correta": 2,  # a opção 2 (R$ 121,00) é a certa
        "porque": "Mês 1: 100 -> 110. Mês 2: 110 -> 121 (os 10% incidem sobre 110). "
                  "Com juros simples seriam 120.",
    },
    {
        "titulo": "Risco e retorno",
        "explicacao": (
            "Em geral, quanto maior o retorno que um investimento pode dar, maior\n"
            "o risco de perder dinheiro. Não existe retorno alto sem risco."
        ),
        "mostrar_juros": False,
        "pergunta": "Alguém promete retorno muito acima da renda fixa, sem risco nenhum. O que isso sugere?",
        "opcoes": [
            "É uma ótima oportunidade, vale a pena entrar rápido",
            "Desconfie: retorno alto costuma vir com risco alto, ou pode ser golpe",
            "Só funciona para quem tem muito dinheiro",
        ],
        "correta": 2,
        "porque": "Promessa de ganho alto e sem risco é sinal de alerta clássico.",
    },
    {
        "titulo": "Liquidez",
        "explicacao": (
            "Liquidez é a facilidade de transformar o investimento em dinheiro, rápido\n"
            "e sem perder valor. Para vender uma ação, alguém precisa querer comprar.\n"
            "Ativos muito negociados têm liquidez alta; os pouco negociados, baixa."
        ),
        "mostrar_juros": False,
        "pergunta": "Você precisa do dinheiro amanhã. Qual investimento é mais problemático?",
        "opcoes": [
            "Um ativo que quase ninguém negocia",
            "Um ativo com muitos compradores e vendedores",
            "Dinheiro na conta corrente",
        ],
        "correta": 1,
        "porque": "Sem comprador, você só vende baixando o preço ou esperando.",
    },
    {
        "titulo": "Diversificação e reserva",
        "explicacao": (
            "Diversificar é não colocar todo o dinheiro no mesmo lugar: se um\n"
            "investimento cai, os outros amortecem. E antes de arriscar, convém ter uma\n"
            "reserva de emergência em algo seguro e líquido."
        ),
        "mostrar_juros": False,
        "pergunta": "Para que serve diversificar?",
        "opcoes": [
            "Garantir lucro",
            "Reduzir o estrago se um investimento cair",
            "Pagar menos imposto",
        ],
        "correta": 2,
        "porque": "Diversificar não garante lucro, só reduz o impacto de uma queda isolada.",
    },
]

# =============================================================================
# BLOCO 3 · ENTRADA SEGURA
# Funções que leem o que o jogador digita e só aceitam respostas válidas (o programa não quebra se digitar errado).
# ler_opcao: faz a pergunta e repete até o jogador digitar uma opção válida (ex: ["v", "m"]). Devolve a opção em minúsculo.
def pausar():
    input("\nPressione Enter para continuar...")

def limpar_terminal():
    comando = "cls" if os.name == "nt" else "clear"
    if os.system(comando) != 0:
        print("Aviso: não foi possível limpar a tela do terminal.")

def pausar_e_limpar():
    pausar()
    limpar_terminal()

def ler_opcao(pergunta, validas):
    while True:
        resposta = input(pergunta).strip().lower()  # input lê o que foi digitado; strip() tira espaços; lower() deixa minúsculo (assim "V" vale como "v")
        if resposta in validas:  # a resposta está na lista de opções válidas?
            return resposta  # sim: sai da função devolvendo a resposta
        print("Opção inválida. Digite uma destas:", ", ".join(validas))  # não: avisa, e o while True pergunta de novo

# ler_valor: lê um número entre minimo e maximo e repete até o jogador digitar um valor válido.
# Ex: ler_valor("Quanto investir? ", 0, 300)
def ler_valor(pergunta, minimo, maximo):
    while True:
        try:  # try/except: tenta converter para número; se der erro (ex: o jogador digitou "abc"), cai no except
            valor = float(input(pergunta))  # float() transforma o texto em número com vírgula
        except ValueError:  # ValueError = o texto não é um número
            print("Digite um número usando ponto, por exemplo 1500.50")
            continue  # volta ao começo do while True e pergunta de novo
        if minimo <= valor <= maximo:  # minimo <= valor <= maximo é verdadeiro se o valor estiver dentro do intervalo
            return valor
        print(f"O valor deve estar entre {minimo:.2f} e {maximo:.2f}")  # fora do intervalo: avisa, e o while True pergunta de novo

# dinheiro: formata um número como moeda; :.2f = 2 casas decimais. Ex: dinheiro(224) devolve "R$ 224.00"
def dinheiro(valor):
    return f"R$ {valor:.2f}"

# =============================================================================
# BLOCO 4 · SIMULAÇÃO DO MERCADO
# proximo_preco: sorteia uma variação da lista do ativo e aplica ao preço. Ex: preço 100 e variação 0.08 -> 108.
def proximo_preco(preco, variacoes):
    novo = preco * (1 + random.choice(variacoes))  # preco * (1 + variação): +8% vira 1.08 e -10% vira 0.90
    return max(novo, PRECO_MINIMO)  # max() escolhe o maior dos dois: o preço nunca fica abaixo do mínimo

# atualizar_mercado: roda uma vez por mês e decide se a crise começa, continua ou termina.
def atualizar_mercado(mercado):# 'mercado' é um dicionário: crise (True/False), meses_restantes e crises (quantas já houve).
    if mercado["meses_restantes"] > 0:  # já existe uma crise em andamento?
        mercado["meses_restantes"] = mercado["meses_restantes"] - 1  # passou um mês: falta um a menos
        if mercado["meses_restantes"] == 0:  # acabou o último mês da crise?
            mercado["crise"] = False  # a crise termina
            return "O mercado se acalmou: a crise terminou."
        return ""  # a crise continua: sem aviso

    # sem crise: sorteia 1 chance em MESES_ENTRE_CRISES. A lista tem 1 True e 35 False; random.choice pega um item
    # (se for True, a crise começa).
    if random.choice([True] + [False] * (MESES_ENTRE_CRISES - 1)):
        mercado["crise"] = True
        mercado["meses_restantes"] = random.choice(DURACOES_CRISE)  # sorteia por quantos meses a crise vai durar (2, 3 ou 4)
        mercado["crises"] = mercado["crises"] + 1  # conta mais uma crise (aparece no relatório)
        return "ALERTA: o mercado entrou em crise! Os preços tendem a cair juntos."
    return ""  # nada aconteceu neste mês

# avancar_precos: passa um mês para TODOS os ativos: sorteia o novo preço de cada um e guarda no histórico.
# 'precos' é um dicionário: nome do ativo -> lista com o preço de cada mês (o último é o atual).
def avancar_precos(precos, mercado):
    for nome, historico in precos.items():  # percorre cada ativo: o nome e o histórico de preços
        if mercado["crise"]:  # em crise usa as variações de crise; senão, as normais
            variacoes = ATIVOS[nome]["variacoes_crise"]
        else:
            variacoes = ATIVOS[nome]["variacoes"]
        historico.append(proximo_preco(historico[-1], variacoes))  # historico[-1] é o último preço; append coloca o novo preço no fim da lista

# apareceu_comprador: sorteia se apareceu comprador. Com chance=9, monta uma lista com 9 True e 1 False,
# e random.choice pega um item (90% de chance de True).
def apareceu_comprador(chance):
    sorteio = [True] * chance + [False] * (10 - chance)  # [True] * 9 repete o True 9 vezes; completa com False até 10 itens
    return random.choice(sorteio)

# =============================================================================
# BLOCO 5 · LIÇÕES
# mostrar_juros_compostos: mostra como R$ 1000 crescem em 12 meses na Selic, para ver juros sobre juros.
def mostrar_juros_compostos():
    taxa = taxa_mensal(SELIC_ANUAL)  # taxa mensal da Selic (~0.0108)
    saldo = 1000.0  # valor inicial do exemplo
    print(f"\nExemplo: R$ 1000 rendendo {taxa * 100:.2f}% ao mês (Selic de {SELIC_ANUAL * 100:.2f}% ao ano)")  # taxa * 100 transforma 0.0108 em 1.08 (%); :.2f = 2 casas decimais
    for mes in range(1, 13):  # range(1, 13) vai de 1 até 12
        saldo = saldo * (1 + taxa)  # cada mês o saldo cresce 1,08% sobre o saldo que já tem: juros compostos
        print(f"  Mês {mes}: {dinheiro(saldo)}")
    print("Repare que o ganho de cada mês é um pouco maior que o do mês anterior.")

# fazer_licao: mostra uma lição, faz a pergunta e dá até 2 tentativas.
# Devolve os pontos: 10 se acertar de primeira, 5 se acertar na segunda, 0 se errar as duas.
def fazer_licao(licao):
    print(f"\n--- {licao['titulo']} ---")  # \n pula uma linha
    print(licao["explicacao"])
    if licao.get("mostrar_juros"):  # get() não dá erro se a chave não existir: devolve None (que conta como falso)
        mostrar_juros_compostos()

    print("\n" + licao["pergunta"])
    # mostra as opções numeradas a partir de 1 (enumerate entrega o número e o texto de cada opção)
    for numero, texto in enumerate(licao["opcoes"], start=1):
        print(f"  {numero}) {texto}")

    # monta a lista de respostas válidas: ["1", "2", "3"] (como texto, porque o input devolve texto)
    validas = []
    for numero in range(1, len(licao["opcoes"]) + 1):  # range(1, N + 1) vai de 1 até o número de opções
        validas.append(str(numero))

    pontos = 0
    # range(2): duas tentativas (a variável tentativa vale 0 e depois 1)
    for tentativa in range(2):
        resposta = int(ler_opcao("Sua resposta: ", validas))  # int() converte a resposta de texto para número, para comparar com "correta"
        if resposta == licao["correta"]:  # acertou?
            print("Certo!")
            if tentativa == 0:  # acertou na primeira: 10 pontos
                pontos = 10
            else:  # acertou na segunda: 5 pontos
                pontos = 5
            break  # break sai do for: não precisa de segunda tentativa
        # errou: na primeira tentativa dá outra chance; na segunda, mostra qual era a certa
        if tentativa == 0:
            print("Quase! Tente mais uma vez.")
        else:
            print(f"Não foi dessa vez. A resposta certa era a {licao['correta']}.")

    print("Por quê:", licao["porque"])  # mostra a explicação, acertando ou errando
    pausar_e_limpar()  # Aguarda depois do feedback final; não pausa entre a primeira e a segunda tentativa.
    return pontos  # devolve os pontos para o main somar

# =============================================================================
# BLOCO 6 · MONTAR A CARTEIRA
# montar_carteira: o jogador divide o dinheiro entre os ativos. Devolve o caixa que sobrou e a carteira.
# carteira é um dicionário: nome do ativo -> {unidades, investido}.
def montar_carteira(caixa, precos):
    carteira = {}  # a carteira começa vazia
    print("\n=== Monte sua carteira ===")
    print(f"Você tem {dinheiro(caixa)}. O que não for investido fica parado em caixa.")

    for nome, dados in ATIVOS.items():  # items() dá o nome e os dados de cada ativo
        print(f"\n{nome}: {dados['descricao']}")
        if caixa <= 0:  # se o dinheiro acabou, não adianta perguntar dos outros ativos
            print("Seu dinheiro acabou.")
            break  # break sai do for
        valor = ler_valor(f"Quanto investir em {nome}? (0 a {caixa:.2f}): ", 0, caixa)  # lê quanto investir: de 0 até o caixa que ainda sobra
        if valor > 0:  # só registra o ativo se o jogador investiu algo
            carteira[nome] = {
                "unidades": valor / precos[nome][0],  # unidades = valor ÷ preço inicial (R$ 100). Ex: R$ 200 compram 2.0 unidades
                "investido": valor,  # guarda quanto foi investido, para calcular o lucro depois
            }
            caixa = caixa - valor  # desconta do caixa o que foi investido

    print(f"\nCarteira montada. Dinheiro parado em caixa: {dinheiro(caixa)}")
    pausar_e_limpar()  # Pausa uma única vez, depois de terminar de montar a carteira.
    return caixa, carteira  # devolve duas coisas de uma vez (uma tupla)

# =============================================================================
# BLOCO 7 · VENDER OU MANTER
# jogar_mes: roda um mês inteiro: mostra o valor de cada investimento e deixa o jogador vender ou manter.
# Devolve o caixa atualizado.
def jogar_mes(mes, caixa, carteira, precos, vendas, mercado):
    print(f"\n===== Mês {mes} =====")
    if mercado["crise"]:  # se está em crise, avisa
        print("Mercado: EM CRISE (preços caindo e poucos compradores)")

    for nome, posicao in carteira.items():  # percorre cada investimento da carteira
        if posicao["unidades"] == 0:  # unidades == 0 quer dizer que já foi vendido
            continue  # continue pula para o próximo ativo do for

        valor = posicao["unidades"] * precos[nome][-1]  # valor de hoje = unidades x último preço (precos[nome][-1])
        valor_mes_anterior = posicao["unidades"] * precos[nome][-2]  # compara com o preço antes da atualização deste mês
        variacao_mes = valor - valor_mes_anterior
        percentual_mes = (variacao_mes / valor_mes_anterior) * 100
        resultado_acumulado = valor - posicao["investido"]
        percentual_acumulado = (resultado_acumulado / posicao["investido"]) * 100
        print(f"\n{nome}: vale {dinheiro(valor)}")
        print(f"  Variação neste mês: {dinheiro(variacao_mes)} ({percentual_mes:+.1f}%)")
        print(f"  Resultado acumulado desde a compra: {dinheiro(resultado_acumulado)} ({percentual_acumulado:+.1f}%)")

        resposta = ler_opcao("(v)ender ou (m)anter? ", ["v", "m"])  # pergunta se vende (v) ou mantém (m)
        if resposta == "v":
            # escolhe a chance de achar comprador: a de crise ou a normal
            if mercado["crise"]:
                chance = ATIVOS[nome]["chance_venda_crise"]
            else:
                chance = ATIVOS[nome]["chance_venda"]
            recebido = tentar_vender(valor, chance)  # tenta vender; recebido é o dinheiro ou None
            if recebido is not None:  # "is not None": só entra aqui se vendeu
                caixa = caixa + recebido  # soma o dinheiro recebido ao caixa
                vendas.append((nome, mes, recebido, posicao["unidades"]))  # guarda os dados da venda para o relatório ("e se tivesse mantido?")
                posicao["unidades"] = 0  # zera as unidades: o ativo foi vendido

    return caixa  # devolve o caixa para o main

# tentar_vender: tenta vender um investimento. valor = quanto vale hoje; chance = chance (de 10) de achar comprador.
# Devolve quanto o jogador recebeu, ou None se não vendeu.
def tentar_vender(valor, chance):
    if apareceu_comprador(chance):  # sorteia se apareceu comprador
        print(f"Vendido! Apareceu comprador. Você recebeu {dinheiro(valor)}.")
        return valor  # vendeu pelo valor de mercado (o return já sai da função)

    # sem comprador: oferece vender com desconto
    print("Ninguém quis comprar pelo preço de mercado neste mês.")
    percentual = int(DESCONTO_VENDA * 100)  # 0.10 * 100 = 10 (só para mostrar "10%"); int() tira o ".0"
    resposta = ler_opcao(f"Aceitar vender com {percentual}% de desconto? (s/n): ", ["s", "n"])
    if resposta == "s":
        valor_com_desconto = valor * (1 - DESCONTO_VENDA)  # valor * (1 - 0.10) = 90% do valor
        print(f"Vendido com desconto. Você recebeu {dinheiro(valor_com_desconto)}.")
        return valor_com_desconto

    # recusou o desconto: mantém o investimento e pode tentar de novo no próximo mês
    print("Você manteve a posição. Pode tentar de novo no próximo mês.")
    return None  # None = "nada": avisa quem chamou que não vendeu

# tem_posicao: True se o jogador ainda tem algum investimento (unidades > 0); False se vendeu tudo.
def tem_posicao(carteira):
    for posicao in carteira.values():  # values() percorre só os dados de cada ativo
        if posicao["unidades"] > 0:  # achou um investimento ainda ativo: já pode responder True
            return True
    return False  # chegou ao fim sem achar nenhum

# =============================================================================
# BLOCO 8 · RELATÓRIO FINAL
# patrimonio_final: soma o caixa com o valor de hoje de cada investimento que ainda existe.
def patrimonio_final(caixa, carteira, precos):
    total = caixa  # começa com o dinheiro em caixa
    for nome, posicao in carteira.items():
        total = total + posicao["unidades"] * precos[nome][-1]  # acrescenta unidades x último preço de cada ativo
    return total

# mostrar_relatorio: mostra o resultado final e compara com duas referências: dinheiro parado (que a inflação corrói)
# e ficar só no Tesouro Selic. Devolve o patrimônio final.
def mostrar_relatorio(caixa, carteira, precos, vendas, pontos, meses, crises):
    final = patrimonio_final(caixa, carteira, precos)
    inflacao = (1 + taxa_mensal(INFLACAO_ANUAL)) ** meses  # inflação acumulada nos meses jogados: (1 + taxa mensal) elevado ao número de meses
    selic = (1 + taxa_mensal(SELIC_ANUAL)) ** meses  # Selic acumulada nos meses jogados

    parado_real = CAPITAL_INICIAL / inflacao  # poder de compra dos R$ 300 parados: dividir pela inflação acumulada
    so_tesouro = CAPITAL_INICIAL * selic  # quanto o jogador teria se deixasse tudo no Tesouro Selic
    final_real = final / inflacao  # o resultado final em poder de compra de hoje

    print("\n" + "=" * 40)  # "=" * 40 repete o sinal 40 vezes (linha decorativa)
    print("RESULTADO FINAL")
    print("=" * 40)
    print(f"A partida durou:             {meses} mês(es)")  # {meses} é trocado pelo valor da variável (f-string); os espaços alinham a coluna
    print(f"Crises no mercado:           {crises}")
    print(f"Você começou com:            {dinheiro(CAPITAL_INICIAL)}")
    print(f"Você terminou com:           {dinheiro(final)}")
    print(f"Isso em poder de compra de hoje: {dinheiro(final_real)}")
    print("\nComparações:")
    print(f"  Dinheiro parado (sem render): {dinheiro(CAPITAL_INICIAL)}, "  # os parênteses permitem quebrar o texto em duas linhas: é um texto só
          f"mas só compra o equivalente a {dinheiro(parado_real)} de hoje")
    print(f"  Só Tesouro Selic:             {dinheiro(so_tesouro)}")

    # compara o resultado do jogador com ficar só no Tesouro
    if final > so_tesouro:
        print("Você superou o Tesouro Selic. Mas lembre: você correu mais risco para isso.")
    else:
        print("O Tesouro Selic teria rendido mais, com bem menos risco.")

    # se houve alguma crise, explica
    if crises > 0:
        print("Houve crise: os preços caem juntos e fica mais difícil achar comprador. "
              "Vender na hora certa é bem mais difícil do que parece.")

    # "E se você tivesse mantido?": para cada venda, compara o que recebeu com o que valeria mantendo até o fim
    if len(vendas) > 0:
        print("\nE se você tivesse mantido?")
        for nome, mes, recebido, unidades in vendas:  # desempacota cada venda: nome, mês, valor recebido e unidades
            mantido = unidades * precos[nome][-1]  # quanto valeria hoje se não tivesse vendido
            diferenca = mantido - recebido  # positivo = vendeu cedo demais; zero ou negativo = boa venda
            if diferenca > 0:
                print(f"  {nome}, vendido no mês {mes} por {dinheiro(recebido)}: "
                      f"mantendo teria {dinheiro(mantido)} (+{dinheiro(diferenca)}). Vendeu cedo demais.")
            else:
                print(f"  {nome}, vendido no mês {mes} por {dinheiro(recebido)}: "
                      f"mantendo teria {dinheiro(mantido)} ({dinheiro(diferenca)}). Boa venda!")
        print("Ninguém acerta sempre: o objetivo é decidir com informação, não com sorte.")

    maximo = len(LICOES) * 10  # pontuação máxima: 10 pontos por lição
    print(f"\nNota de conhecimento: {pontos} de {maximo} pontos")
    return final  # devolve o patrimônio final para o ranking

# =============================================================================
# BLOCO 9 · RANKING EM ARQUIVO
# salvar_e_mostrar_ranking: grava o resultado desta partida em ranking.csv e mostra os 3 melhores de todas as partidas.
def salvar_e_mostrar_ranking(nome, patrimonio):
    ranking = []
    with open(ARQUIVO_RANKING, "a+", encoding="utf-8") as arquivo:  # "a+" abre para acrescentar no fim e também ler; o with fecha o arquivo sozinho no final
        arquivo.write(f"{nome};{patrimonio:.2f};{date.today()}\n")  # grava uma linha: nome;patrimônio;data de hoje
        arquivo.seek(0)  # volta ao começo do arquivo para poder ler tudo
        for linha in arquivo:  # lê o arquivo linha por linha
            partes = linha.strip().split(";")  # strip() tira o enter do fim; split(";") separa a linha em pedaços (uma lista)
            if len(partes) == 3:  # só usa linhas com 3 partes (ignora linhas estragadas)
                ranking.append((float(partes[1]), partes[0]))  # guarda (patrimônio, nome): o patrimônio vai primeiro para ordenar por ele

    ranking.sort(reverse=True)  # ordena do maior para o menor patrimônio
    print("\n=== Melhores investidores ===")
    quantidade = min(3, len(ranking))  # mostra no máximo 3 (ou menos, se houver menos jogadores)
    for i in range(quantidade):
        valor, jogador = ranking[i]  # desempacota o item i do ranking
        print(f"  {i + 1}º {jogador}: {dinheiro(valor)}")

# =============================================================================
# BLOCO 10 · PROGRAMA PRINCIPAL
# main: chama tudo na ordem certa. Fases: 1) lições, 2) preços iniciais, 3) carteira, 4) meses, 5) relatório e ranking.
def main():
    print("=" * 40)
    print("   DESAFIO DO INVESTIDOR")
    print("=" * 40)
    nome = ""  # pede o nome até o jogador digitar algo (strip() ignora espaços)
    while nome == "":
        nome = input("Qual é o seu nome? ").strip()
    print(f"\nOlá, {nome}! Você tem {dinheiro(CAPITAL_INICIAL)} fictícios para investir.")
    print("Você decide quando encerrar a partida.")
    print("(Simulação educativa: não é recomendação de investimento.)")

    # FASE 1: lições. Soma os pontos de cada uma
    pontos = 0
    for licao in LICOES:
        pontos = pontos + fazer_licao(licao)

    # FASE 2: todo ativo começa custando R$ 100.00 (uma lista com o preço inicial)
    precos = {}
    for ativo in ATIVOS:
        precos[ativo] = [100.0]

    # FASE 3: monta a carteira (devolve o caixa que sobrou e a carteira)
    caixa, carteira = montar_carteira(CAPITAL_INICIAL, precos)

    # FASE 4: viver os meses. vendas guarda cada venda; mercado guarda o estado da crise
    vendas = []
    mercado = {"crise": False, "meses_restantes": 0, "crises": 0}
    mes = 0
    while True:  # laço infinito: só termina pelos break abaixo
        mes = mes + 1
        aviso = atualizar_mercado(mercado)  # 1) o mercado entra, continua ou sai de crise?
        if aviso != "":
            print("\n" + aviso)
        avancar_precos(precos, mercado)  # 2) sorteia o novo preço de cada ativo
        caixa = jogar_mes(mes, caixa, carteira, precos, vendas, mercado)  # 3) o jogador decide vender ou manter; atualiza o caixa

        if not tem_posicao(carteira):  # fim 1: não sobrou nenhum investimento
            print("\nVocê não tem mais investimentos para administrar.")
            break
        if mes == MESES_MAXIMOS:  # fim 2: chegou ao limite de meses
            print(f"\nChegamos ao limite de {MESES_MAXIMOS} meses desta simulação.")
            break
        decisao = ler_opcao("\n(c)ontinuar ou (e)ncerrar a partida? ", ["c", "e"])
        pausar_e_limpar()  # Só limpa depois que a pessoa escolhe continuar ou encerrar.
        if decisao == "e":  # fim 3: o jogador escolheu encerrar
            break

    # FASE 5: relatório final e ranking
    final = mostrar_relatorio(caixa, carteira, precos, vendas, pontos, mes, mercado["crises"])
    salvar_e_mostrar_ranking(nome, final)

# só roda main() se o arquivo for executado diretamente (e não importado por outro arquivo)
if __name__ == "__main__":
    main()