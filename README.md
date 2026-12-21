# DASHBORD

API em Python para análise estatística e geração de dados de gráficos a partir de respostas de questionários.

O projeto foi desenvolvido com Flask e pandas. Ele recebe um arquivo `.xlsx`, calcula frequências e estatísticas e devolve os resultados em formato JSON para consumo por um dashboard ou frontend.

## Funcionalidades

- Upload de respostas em formato Excel (`.xlsx`)
- Validação das colunas obrigatórias do questionário
- Cálculo de frequência absoluta e relativa
- Cálculo de média, mediana e moda
- Suporte a respostas discretas e por intervalos de classe
- Dados preparados para gráficos de categorias, pontos, ogiva e boxplot
- Cabeçalhos CORS habilitados para integração com um frontend separado

## Tecnologias

- Python 3
- Flask
- pandas
- openpyxl

## Como executar

1. Clone o repositório:

```bash
git clone https://github.com/eduardavieiralima/DASHBORD.git
cd DASHBORD
```

2. Crie e ative um ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No Windows:

```bash
.venv\Scripts\activate
```

3. Instale as dependências:

```bash
pip install flask pandas openpyxl
```

4. Antes de iniciar, adicione os arquivos esperados pelo projeto:

- `config_perguntas.py`, contendo o dicionário `PERGUNTAS` com o nome, tipo e configuração de cada pergunta;
- `dados/respostas_teste.csv`, usado como arquivo padrão enquanto não houver upload;
- opcionalmente, `dados/respostas_ativas.xlsx`, gerado pelo endpoint de upload.

> **Observação:** esses arquivos não estão presentes neste repositório no estado atual. É necessário criá-los ou restaurá-los para que a API possa importar o módulo `config_perguntas` e carregar os dados.

5. Inicie o servidor:

```bash
python app
```

A API ficará disponível em `http://localhost:5000`.

## Endpoints

| Método | Rota | Descrição |
| --- | --- | --- |
| `POST` | `/api/upload` | Recebe um arquivo Excel no campo multipart `arquivo` |
| `GET` | `/api/perguntas` | Lista todas as perguntas configuradas |
| `GET` | `/api/pergunta/<numero>` | Retorna frequências, estatísticas e dados dos gráficos de uma pergunta |

## Upload de dados

Envie um arquivo `.xlsx` com todas as colunas configuradas em `PERGUNTAS`:

```bash
curl -X POST -F "arquivo=@respostas.xlsx" http://localhost:5000/api/upload
```

Exemplo de resposta:

```json
{
  "mensagem": "Arquivo recebido com sucesso.",
  "linhas": 120
}
```

## Resposta de uma pergunta

```bash
curl http://localhost:5000/api/pergunta/1
```

A resposta pode incluir:

- `grafico_categoria`: categorias e frequências absoluta/percentual;
- `grafico_ponto`: pares de valor e quantidade para perguntas discretas;
- `boxplot`: valores individuais preparados para boxplot;
- `estatisticas`: média, mediana e moda;
- `ogiva`: frequências acumuladas para perguntas por intervalos de classe.

## Estrutura esperada

```text
DASHBORD/
├── app                  # API Flask
├── config_perguntas.py  # Configuração das perguntas
└── dados/
    ├── respostas_teste.csv
    └── respostas_ativas.xlsx  # Criado após o upload
```

## Licença

Nenhuma licença foi definida neste repositório.
