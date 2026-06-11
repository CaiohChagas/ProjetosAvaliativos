import pandas as pd
import matplotlib.pyplot as plt

# =========================
# CONFIGURAÇÕES
# =========================

arquivo_csv = "Dados/tuberculose_geral.csv"

# =========================
# LEITURA DOS DADOS
# =========================

df = pd.read_csv(arquivo_csv)

# Converter coluna de data
df["data"] = pd.to_datetime(
    df["data"],
    format="%Y-%m",
    errors="coerce"
)

# Remover linhas inválidas
df = df.dropna(subset=["data"])

# =========================
# CONVERTER COLUNAS NUMÉRICAS
# =========================

# Todas as colunas menos data
colunas_estados = [
    col for col in df.columns
    if col != "data"
]

# Converter para número
for coluna in colunas_estados:
    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="coerce"
    )

# =========================
# AGRUPAMENTO
# =========================

# Quantidade de meses por grupo
AGRUPAR_MESES = 3

# Definir data como índice
df_agrupado = df.set_index("data")

# Agrupar pela quantidade de meses
df_agrupado = (
    df_agrupado["Total"]
    .resample(f"{AGRUPAR_MESES}ME")
    .sum()
)

# =========================
# GRÁFICO DE LINHA - TOTAL
# =========================

plt.figure(figsize=(14, 6))

plt.plot(
    df_agrupado.index,
    df_agrupado.values,
    marker="o"
)

plt.title(
    f"Evolução dos casos de tuberculose "
    f"(a cada {AGRUPAR_MESES} meses)"
)

plt.xlabel("Data")
plt.ylabel("Casos")
plt.grid(True)

plt.tight_layout()
plt.show()

# =========================
# GRÁFICO DE BARRAS - ÚLTIMO PERÍODO
# =========================

# Última linha do dataset
ultimo_periodo = df.iloc[-1]

# Estados sem Total e data
estados = [
    col for col in df.columns
    if col not in ["data", "Total"]
]

# Valores
valores = [
    ultimo_periodo[estado]
    for estado in estados
]

plt.figure(figsize=(16, 7))

plt.bar(estados, valores)

plt.title(
    f"Casos de tuberculose por estado - "
    f"{ultimo_periodo['data'].strftime('%Y-%m')}"
)

plt.xlabel("Estado")
plt.ylabel("Casos")

plt.xticks(rotation=45)

plt.tight_layout()
plt.show()

# =========================
# TOP 10 ESTADOS
# =========================

# Soma total por estado
soma_estados = (
    df[estados]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

plt.figure(figsize=(12, 6))

plt.bar(
    soma_estados.index,
    soma_estados.values
)

plt.title("Top 10 estados com mais casos de tuberculose")
plt.xlabel("Estado")
plt.ylabel("Total de casos")

plt.xticks(rotation=45)

plt.tight_layout()
plt.show()
