# Classificação manual de cada pergunta.
# "discreta"   -> opções já são números soltos (ex: 1, 2, 3, 4 ou mais)
# "classes"    -> opções já são faixas prontas (ex: "0 a 3 anos")
# "qualitativa"-> opções são palavras/frases, sem valor numérico

# Reaproveitado nas 7 perguntas que são escala Likert de 1 a 5,
# pra não repetir o mesmo dicionário várias vezes.
LIKERT_1_A_5 = {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5}

PERGUNTAS = {
    # ---------- Parte 1: Quantitativas ----------

    "Quantos carros você já possuiu ao longo da vida?": {
        "tipo": "discreta",
        "valores": {"1": 1, "2": 2, "3": 3, "4 ou mais": 4},
    },
    "Qual a probabilidade (1 a 5) de você recomendar sua marca de carro atual?": {
        "tipo": "discreta",
        "valores": LIKERT_1_A_5,
    },
    "Qual a idade do seu carro atual (em anos)?": {
        "tipo": "classes",
        # cada classe: (rótulo EXATO como está no arquivo, limite inferior, limite superior, ponto médio)
        "classes": [
            ("0 a 3 anos", 0, 3, 1.5),
            ("4 anos a 6 anos", 4, 6, 5),
            ("7 anos ou mais", 7, 10, 8.5),  # convenção: tratamos como indo até 10
        ],
    },
    "Em uma escala de 1 a 5, quão satisfeita(o) está com seu carro atual?": {
        "tipo": "discreta",
        "valores": LIKERT_1_A_5,
    },
    "Quantas manutenções você faz em média por ano (troca de óleo).": {
        "tipo": "discreta",
        # "Não realizo" tratado como 0 manutenções — decisão a documentar no relatório
        "valores": {"1": 1, "2": 2, "3": 3, "4 ou mais": 4, "Não realizo": 0},
    },
    "De 1 a 5, quanto um test-drive influencia sua decisão de compra?": {
        "tipo": "discreta",
        "valores": LIKERT_1_A_5,
    },
    "Qual o valor máximo que pagaria por um carro novo? (R$)": {
        "tipo": "classes",
        "classes": [
            ("R$70.000 a R$ 96.890", 70000, 96890, 83445),
            ("R$ 96.891 a R$ 112.980", 96891, 112980, 104935.5),
            ("R$ 112.981 a R$ 120.000", 112981, 120000, 116490.5),
            ("R$ 120.001 a R$ 153.990", 120001, 153990, 136995.5),
            ("R$ 153.991 ou mais", 153991, 180000, 166995.5),  # convenção: assume teto de 180.000
        ],
    },
    "De 1 a 5, qual é a importância do preço de manutenção na escolha do veículo?": {
        "tipo": "discreta",
        "valores": LIKERT_1_A_5,
    },
    "Quanto tempo você costuma pesquisar antes de decidir pela compra de um veículo?": {
        "tipo": "classes",
        # valores em SEMANAS (convenção: 1 mês ≈ 4 semanas, pra manter tudo na mesma unidade)
        "classes": [
            ("Menos de 1 semana", 0, 1, 0.5),
            ("1 a 4 semanas", 1, 4, 2.5),
            ("2 a 3 meses", 8, 12, 10),
            ("4 a 6 meses", 16, 24, 20),
            ("Mais de 7 meses", 28, 40, 34),  # convenção: assume teto de 10 meses
        ],
    },
    "Quantas oficinas/concessionárias você visitou antes de decidir a compra?": {
        "tipo": "discreta",
        "valores": {"1": 1, "2": 2, "3": 3, "4 ou mais": 4},
    },
    "Em uma escala de 1 a 5, quão importante é o design do carro na sua decisão de compra?": {
        "tipo": "discreta",
        "valores": LIKERT_1_A_5,
    },
    "Quantas horas, em média, você passa dentro do carro por dia?": {
        "tipo": "classes",
        # valores em horas
        "classes": [
            ("Menos de 30 min", 0, 0.5, 0.25),
            ("30 min a 1h", 0.5, 1, 0.75),
            ("1h a 2h", 1, 2, 1.5),
            ("2h a 3h", 2, 3, 2.5),
            ("Mais de 3h", 3, 4, 3.5),  # convenção: assume teto de 4h
        ],
    },
    "Em uma escala de 1 a 5, como você avalia o tempo de espera para atendimento no setor de vendas ou serviços?": {
        "tipo": "discreta",
        "valores": LIKERT_1_A_5,
    },

    # ---------- Parte 2: Qualitativas ----------

    "O que mais te atrai na hora de escolher uma marca de carro?": {"tipo": "qualitativa"},
    "Como você se sente ao entrar em uma concessionária para comprar um carro?": {"tipo": "qualitativa"},
    "O que representa segurança para você dentro de um automóvel?": {"tipo": "qualitativa"},
    "Quais recursos de tecnologia você mais valoriza em um carro?": {"tipo": "qualitativa"},
    "Como você descreveria a experiência ideal de atendimento em uma oficina?": {"tipo": "qualitativa"},
    "Onde você mais confia para pesquisar informações sobre um veículo?": {"tipo": "qualitativa"},
    "Quais fatores fariam você preferir um carro híbrido?": {"tipo": "qualitativa"},
    "Como o carro influencia sua rotina diária (trabalho, filhos, lazer)?": {"tipo": "qualitativa"},
    "O que te faz confiar em um vendedor de carros?": {"tipo": "qualitativa"},
    "Qual estilo de carro mais combina com você?": {"tipo": "qualitativa"},
    "O que você considera na hora de escolher entre carro popular e carro de luxo?": {"tipo": "qualitativa"},
    "O que tornaria a experiência de compra de um carro mais confortável para você?": {"tipo": "qualitativa"},
}