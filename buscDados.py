import pandas as pd
import requests

# Configuração dos indicadores
indicadores = {
    "INPC": {
        "tabela": "1736",
        "metrica": "2289"
    },
    "IPCA-15": {
        "tabela": "3065",
        "metrica": "1117"
    },
    "IPP": {
        "tabela": "6903",
        "metrica": "1396",
        "classe": "46608"  
    },
    "Custo_m2": {
        "tabela": "2296",
        "metrica": "48"
    },
    "PIB_per_capita": {
        "tabela": "5938",
        "metrica": "37"
    }
}

dados_finais = []


def converter_data(periodo):
    """
    Converte formatos do SIDRA para yyyy-mm-dd.
    """

    periodo = str(periodo).strip()

    # Anual
    if len(periodo) == 4 and periodo.isdigit():
        return f"{periodo}-01-01"

    # Mensal
    if len(periodo) == 6 and periodo.isdigit():
        ano = periodo[:4]
        mes = periodo[4:6]

        if 1 <= int(mes) <= 12:
            return f"{ano}-{mes}-01"

    # Trimestral: 199601 = 1º trimestre de 1996
    if len(periodo) == 6 and periodo.isdigit():
        ano = periodo[:4]
        trimestre = periodo[-2:]

        mapa = {
            "01": "01",
            "02": "04",
            "03": "07",
            "04": "10"
        }

        if trimestre in mapa:
            return f"{ano}-{mapa[trimestre]}-01"

    return None


for nome_indicador, config in indicadores.items():

    tabela = config["tabela"]
    metrica = config["metrica"]

    url = (
        f"https://apisidra.ibge.gov.br/values/"
        f"t/{tabela}/n1/all/v/all/p/all"
    )

    try:

        response = requests.get(url, timeout=30)
        response.raise_for_status()

        dados = response.json()

        if len(dados) <= 1:
            print(f"{nome_indicador}: sem dados.")
            continue

        df = pd.DataFrame(dados)

        # Remove cabeçalho retornado pela API
        df = df.iloc[1:].copy()

        # Filtra métrica desejada
        if "D2C" in df.columns:
            df = df[df["D2C"] == metrica]

        # Filtra classificação agregada quando existir
        if "classe" in config and "D4C" in df.columns:
            df = df[df["D4C"] == config["classe"]]

        # Remove valores inválidos
        df = df[
            ~df["V"].isin([
                "...",
                "..",
                "-",
                "X",
                ""
            ])
        ]

        # Converte para numérico
        df["V"] = (
            df["V"]
            .astype(str)
            .str.replace(",", ".", regex=False)
        )

        df["V"] = pd.to_numeric(
            df["V"],
            errors="coerce"
        )

        df = df[df["V"].notna()]

        # Converte datas
        if "D3C" not in df.columns:
            print(f"{nome_indicador}: sem coluna de período.")
            continue

        df["data"] = df["D3C"].apply(converter_data)

        df = df[df["data"].notna()]

        # Mantém apenas uma linha por data
        df = (
            df.sort_values("data")
              .drop_duplicates(
                  subset=["data"],
                  keep="first"
              )
        )

        # Estrutura final
        df_padrao = pd.DataFrame({
            "data": df["data"],
            "nome-indicador": nome_indicador,
            "valor": df["V"]
        })

        dados_finais.append(df_padrao)

        print(
            f"{nome_indicador} carregado com sucesso. "
            f"({len(df_padrao)} registros)"
        )

    except Exception as e:
        print(f"Erro em {nome_indicador}: {e}")

if not dados_finais:
    print("Nenhum dado encontrado.")
    exit()

# Junta tudo
df_final = pd.concat(
    dados_finais,
    ignore_index=True
)

# Ordena
df_final = df_final.sort_values(
    by=["nome-indicador", "data"]
)

# Exporta
df_final.to_csv(
    "indicadores_ibge.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)

print("\nResumo:")
print(df_final.groupby("nome-indicador").size())

print("\nPrimeiras linhas:")
print(df_final.head())