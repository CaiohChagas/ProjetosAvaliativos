import pandas as pd
import matplotlib.pyplot as plt

# =========================
# CONFIGURAÇÕES
# =========================

arquivo_csv = "Dados/indicadores_ibge.csv"

COLUNA_DATA = "data"
COLUNA_INDICADOR = "nome-indicador"
COLUNA_VALOR = "valor"

# =========================
# LEITURA DOS DADOS
# =========================

df = pd.read_csv(arquivo_csv, sep=';')

df[COLUNA_DATA] = pd.to_datetime(
    df[COLUNA_DATA],
    format="%Y-%m-%d"
)

df[COLUNA_VALOR] = pd.to_numeric(
    df[COLUNA_VALOR],
    errors="coerce"
)

df = df.dropna(
    subset=[COLUNA_DATA, COLUNA_VALOR]
)

df = df.sort_values(COLUNA_DATA)

# =========================
# UM GRÁFICO POR INDICADOR
# =========================

DESCRICOES = {
    "INPC": "Número-índice do INPC (base dez/1993 = 100)",
    "IPCA-15": "Número-índice do IPCA-15 (base dez/1993 = 100)",
    "IPP": "Variação mensal dos preços industriais (%)",
    "Custo_m2": "Custo médio da construção civil (R$/m²)",
    "PIB_per_capita": "PIB a preços correntes (mil R$)",
    "Industria": "Índice de produção industrial (base 2022 = 100)"
}

for indicador in sorted(df[COLUNA_INDICADOR].unique()):

    dados = (
        df[df[COLUNA_INDICADOR] == indicador]
        .sort_values(COLUNA_DATA)
        .copy()
    )

    if dados.empty:
        continue

    minimo = dados[COLUNA_VALOR].min()
    maximo = dados[COLUNA_VALOR].max()

    if maximo != minimo:
        dados["normalizado"] = (
            (dados[COLUNA_VALOR] - minimo)
            / (maximo - minimo)
        ) * 100
    else:
        dados["normalizado"] = 100

    plt.figure(figsize=(12, 6))

    plt.plot(
        dados[COLUNA_DATA],
        dados["normalizado"],
        linewidth=2
    )

    descricao = DESCRICOES.get(
        indicador,
        "Indicador econômico"
    )

    plt.title(f"{indicador} (normalizado)\n{descricao}")
    plt.xlabel("Data")
    plt.ylabel("Escala relativa (%)")

    plt.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()