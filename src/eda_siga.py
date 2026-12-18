"""
Análise Exploratória de Dados (EDA) — SIGA / ANEEL
Projeto Aplicado — Etapas 2 e 3, com as análises da revisão final

Dataset: data/siga-empreendimentos-geracao.csv
Fonte: https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel

Este script:
1. Carrega e trata o dataset (conversão de tipos, datas, decimais)
2. Produz estatísticas descritivas (shape, tipos, medidas de posição/dispersão)
3. Analisa distribuição e frequência por fonte de energia e UF
4. Calcula correlações entre variáveis numéricas
5. Identifica valores nulos/ausentes
6. Identifica outliers (potência instalada)
7. Gera gráficos (salvos em src/graficos/)
8. Análises complementares da revisão final: datas-placeholder, perfil das
   usinas solares por porte, Pergunta 2 (eólica e solar x convencionais),
   Pergunta 3 (fontes por estado) e outliers por tipo e porte de usina
"""

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# Caminhos resolvidos a partir da localização deste arquivo (src/), para que o
# script funcione tanto com `python src/eda_siga.py` (raiz do repositório)
# quanto com `python eda_siga.py` (dentro de src/).
BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR.parent / "data" / "siga-empreendimentos-geracao.csv"
OUTPUT_DIR = BASE_DIR / "graficos"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# 1. CARGA E TRATAMENTO DOS DADOS

df = pd.read_csv(CSV_PATH, sep=";", encoding="utf-8")

# Conversão de colunas numéricas (formato brasileiro: vírgula decimal)
for col in ["MdaPotenciaOutorgadaKw", "MdaPotenciaFiscalizadaKw", "MdaGarantiaFisicaKw",
            "NumCoordNEmpreendimento", "NumCoordEEmpreendimento"]:
    df[col] = (
        df[col].astype(str)
        .str.replace(".", "", regex=False)   # remove separador de milhar, se houver
        .str.replace(",", ".", regex=False)  # vírgula decimal -> ponto
    )
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Conversão de datas
for col in ["DatEntradaOperacao", "DatGeracaoConjuntoDados", "DatInicioVigencia", "DatFimVigencia"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

# O cadastro usa uma data fictícia do ano de 1900 (quase sempre 03/01/1900) quando
# a usina não tem data de entrada em operação — é o caso de todas as usinas com
# construção não iniciada. Essas datas são tratadas como ausentes, para não
# entrarem nas análises temporais como se fossem usinas de 1900.
datas_placeholder = df["DatEntradaOperacao"].dt.year == 1900
fase_das_datas_placeholder = df.loc[datas_placeholder, "DscFaseUsina"].value_counts()
df.loc[datas_placeholder, "DatEntradaOperacao"] = pd.NaT

# Ano de entrada em operação (para análises temporais)
df["AnoEntradaOperacao"] = df["DatEntradaOperacao"].dt.year

# Classificação renovável x não renovável (abstração sugerida no problema de estudo)
# Categorias conforme valores reais da coluna DscFonteCombustivel no SIGA
FONTES_RENOVAVEIS = [
    "Radiação solar", "Cinética do vento", "Potencial hidráulico",
    "Agroindustriais", "Floresta", "Resíduos sólidos urbanos",
    "Resíduos animais", "Biocombustíveis líquidos",
]
df["ClasseFonte"] = np.where(
    df["DscFonteCombustivel"].isin(FONTES_RENOVAVEIS), "Renovável", "Não renovável"
)

print("=" * 70)
print("1. SHAPE E TIPOS DE DADOS")
print("=" * 70)
print(f"Linhas: {df.shape[0]} | Colunas: {df.shape[1]}")
print()
print(df.dtypes)


# 2. VALORES NULOS / AUSENTES

print("\n" + "=" * 70)
print("2. VALORES NULOS POR COLUNA")
print("=" * 70)
nulos = df.isnull().sum()
nulos_pct = (nulos / len(df) * 100).round(1)
print(pd.DataFrame({"nulos": nulos, "pct": nulos_pct}).query("nulos > 0"))

# 3. MEDIDAS DE POSIÇÃO E DISPERSÃO

print("\n" + "=" * 70)
print("3. ESTATÍSTICA DESCRITIVA — POTÊNCIA FISCALIZADA (kW)")
print("=" * 70)
print(df["MdaPotenciaFiscalizadaKw"].describe())
print(f"\nModa: {df['MdaPotenciaFiscalizadaKw'].mode().iloc[0]}")
print(f"Variância: {df['MdaPotenciaFiscalizadaKw'].var():.2f}")
print(f"Coeficiente de variação: {df['MdaPotenciaFiscalizadaKw'].std() / df['MdaPotenciaFiscalizadaKw'].mean():.2f}")


# 4. DISTRIBUIÇÃO E FREQUÊNCIA

print("\n" + "=" * 70)
print("4. DISTRIBUIÇÃO POR FONTE DE ENERGIA")
print("=" * 70)
freq_fonte = df["DscFonteCombustivel"].value_counts()
print(freq_fonte)

print("\n" + "=" * 70)
print("5. DISTRIBUIÇÃO POR UF (TOP 10)")
print("=" * 70)
print(df["SigUFPrincipal"].value_counts().head(10))

print("\n" + "=" * 70)
print("5b. DISTRIBUIÇÃO POR TIPO DE GERAÇÃO (SigTipoGeracao)")
print("=" * 70)
print(df["SigTipoGeracao"].value_counts())

print("\n" + "=" * 70)
print("6. DISTRIBUIÇÃO POR FASE DO EMPREENDIMENTO")
print("=" * 70)
print(df["DscFaseUsina"].value_counts())

print("\n" + "=" * 70)
print("7. RENOVÁVEL x NÃO RENOVÁVEL (quantidade e potência total)")
print("=" * 70)
print(df.groupby("ClasseFonte").agg(
    qtd_usinas=("CodCEG", "count"),
    potencia_total_mw=("MdaPotenciaFiscalizadaKw", lambda x: x.sum() / 1000)
).round(1))


# 5. CORRELAÇÕES

print("\n" + "=" * 70)
print("8. CORRELAÇÃO ENTRE VARIÁVEIS NUMÉRICAS")
print("=" * 70)
num_cols = ["MdaPotenciaOutorgadaKw", "MdaPotenciaFiscalizadaKw", "MdaGarantiaFisicaKw"]
print(df[num_cols].corr().round(3))


# 6. OUTLIERS (regra do IQR sobre potência fiscalizada)

print("\n" + "=" * 70)
print("9. OUTLIERS — POTÊNCIA FISCALIZADA (regra IQR)")
print("=" * 70)
q1 = df["MdaPotenciaFiscalizadaKw"].quantile(0.25)
q3 = df["MdaPotenciaFiscalizadaKw"].quantile(0.75)
iqr = q3 - q1
limite_superior = q3 + 1.5 * iqr
outliers = df[df["MdaPotenciaFiscalizadaKw"] > limite_superior]
print(f"Q1={q1:.0f} kW | Q3={q3:.0f} kW | IQR={iqr:.0f} kW | Limite superior={limite_superior:.0f} kW")
print(f"Quantidade de outliers: {len(outliers)} ({len(outliers)/len(df)*100:.1f}% do dataset)")
print("\nTop 5 maiores usinas (outliers extremos):")
print(outliers.nlargest(5, "MdaPotenciaFiscalizadaKw")[
    ["NomEmpreendimento", "SigUFPrincipal", "DscFonteCombustivel", "MdaPotenciaFiscalizadaKw"]
])


# GRÁFICOS


# Gráfico 1 — Quantidade de usinas por fonte de energia
plt.figure(figsize=(9, 5))
freq_fonte.plot(kind="barh", color="#1a3c5e")
plt.title("Quantidade de Usinas por Fonte de Energia — SIGA/ANEEL")
plt.xlabel("Número de usinas")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_usinas_por_fonte.png", dpi=150)
plt.close()

# Gráfico 2 — Potência total instalada por fonte (MW)
pot_fonte = df.groupby("DscFonteCombustivel")["MdaPotenciaFiscalizadaKw"].sum().sort_values() / 1000
plt.figure(figsize=(9, 5))
pot_fonte.plot(kind="barh", color="#8c1d3c")
plt.title("Potência Fiscalizada Total por Fonte de Energia (MW)")
plt.xlabel("Potência total (MW)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_potencia_por_fonte.png", dpi=150)
plt.close()

# Gráfico 3 — Top 10 UFs por número de usinas
plt.figure(figsize=(9, 5))
df["SigUFPrincipal"].value_counts().head(10).sort_values().plot(kind="barh", color="#2e7d32")
plt.title("Top 10 Estados (UF) por Número de Usinas")
plt.xlabel("Número de usinas")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_top10_uf.png", dpi=150)
plt.close()

# Gráfico 4 — Evolução temporal (entrada em operação) por classe de fonte
evolucao = (
    df[(df["AnoEntradaOperacao"] >= 1990) & (df["AnoEntradaOperacao"] <= 2026)]
    .groupby(["AnoEntradaOperacao", "ClasseFonte"])["MdaPotenciaFiscalizadaKw"]
    .sum().unstack(fill_value=0) / 1000
)
plt.figure(figsize=(11, 5))
evolucao.plot(kind="area", stacked=True, ax=plt.gca(), color=["#c62828", "#2e7d32"])
plt.title("Evolução da Potência Instalada por Ano de Entrada em Operação (1990–2026)")
plt.xlabel("Ano de entrada em operação")
plt.ylabel("Potência (MW)")
plt.legend(title="Classe da fonte")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_evolucao_temporal.png", dpi=150)
plt.close()

# Gráfico 5 — Boxplot de potência por classe de fonte (visualização de outliers)
# O eixo é logarítmico, mas os rótulos mostram a potência em kW/MW/GW: a base do
# eixo corresponde a 1 kW (log10 = 0), e não a "potência zero". Usinas com
# potência fiscalizada igual a zero não entram neste gráfico.
ROTULOS_POTENCIA_LOG = {0: "1 kW", 1: "10 kW", 2: "100 kW", 3: "1 MW",
                        4: "10 MW", 5: "100 MW", 6: "1 GW", 7: "10 GW"}


def eixo_potencia_log(ax):
    """Rotula um eixo y em log10(kW) com unidades legíveis."""
    ax.set_yticks(list(ROTULOS_POTENCIA_LOG))
    ax.set_yticklabels(list(ROTULOS_POTENCIA_LOG.values()))
    ax.set_ylim(-0.35, 7.4)


def boxplot_log(ax, series, cores):
    """Boxplot de séries de potência (kW) em escala log10, uma caixa por série."""
    caixas = ax.boxplot(
        [np.log10(serie) for serie in series], patch_artist=True, widths=0.6,
        medianprops={"color": "#191919", "linewidth": 1.6},
        flierprops={"marker": "o", "markersize": 3, "markerfacecolor": "none",
                    "markeredgecolor": "#666666", "alpha": 0.5},
    )
    for caixa, cor in zip(caixas["boxes"], cores):
        caixa.set_facecolor(cor)
        caixa.set_edgecolor("#191919")
    eixo_potencia_log(ax)
    ax.grid(axis="x", visible=False)


df_plot = df[df["MdaPotenciaFiscalizadaKw"] > 0]
classes = ["Renovável", "Não renovável"]
series_classe = [df_plot.loc[df_plot["ClasseFonte"] == c, "MdaPotenciaFiscalizadaKw"] for c in classes]
renovaveis = series_classe[0]
pct_1kw = (renovaveis == 1).mean() * 100

fig, ax = plt.subplots(figsize=(9, 5.5))
boxplot_log(ax, series_classe, ["#2e7d32", "#c62828"])
ax.set_xticks([1, 2])
ax.set_xticklabels([f"{c}\n(n = {len(serie):,})".replace(",", ".") for c, serie in zip(classes, series_classe)])
ax.annotate(
    f"Mediana = {renovaveis.median():.0f} kW\n{pct_1kw:.0f}% das renováveis\ntêm exatamente 1 kW,\npor isso a caixa\nvira uma linha",
    xy=(1.3, 0), xytext=(1.37, 0.45), fontsize=9, color="#191919", va="bottom",
    arrowprops={"arrowstyle": "-", "color": "#666666", "linewidth": 0.8},
)
ax.set_title("Distribuição da Potência Fiscalizada por Classe de Fonte (escala logarítmica)")
ax.set_ylabel("Potência fiscalizada (escala logarítmica)")
ax.set_xlabel("")
fig.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/05_boxplot_outliers.png", dpi=150)
plt.close(fig)

# Gráfico 6 — Mapa de correlação
plt.figure(figsize=(6, 5))
sns.heatmap(df[num_cols].corr(), annot=True, cmap="RdBu_r", center=0, fmt=".2f")
plt.title("Correlação entre Variáveis de Potência")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/06_correlacao.png", dpi=150)
plt.close()

# ======================================================================
# ANÁLISES COMPLEMENTARES — REVISÃO FINAL DO PROJETO
# ======================================================================

POT = "MdaPotenciaFiscalizadaKw"
COR_TEXTO = "#191919"
COR_TEXTO_SECUNDARIO = "#666666"
DATA_BASE = df["DatGeracaoConjuntoDados"].max().strftime("%d/%m/%Y")
FONTE_DADOS = f"Fonte: SIGA/ANEEL, versão de {DATA_BASE}."


def fmt_br(valor, casas=1):
    """Formata um número no padrão brasileiro (ponto no milhar, vírgula decimal)."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


# Base das análises complementares: usinas em operação
df_op = df[df["DscFaseUsina"] == "Operação"].copy()
df_op_pos = df_op[df_op[POT] > 0].copy()  # exigido pela escala logarítmica


# 10. DATAS-PLACEHOLDER

print("\n" + "=" * 70)
print("10. DATAS DE ENTRADA EM OPERAÇÃO SEM INFORMAÇÃO (placeholder de 1900)")
print("=" * 70)
print(f"Registros com data fictícia de 1900: {int(datas_placeholder.sum())} "
      f"({datas_placeholder.mean() * 100:.1f}% do dataset), tratados como data ausente.")
print("Por fase do empreendimento:")
print(fase_das_datas_placeholder)


# 11. USINAS SOLARES POR PORTE

print("\n" + "=" * 70)
print("11. USINAS SOLARES (UFV) EM OPERAÇÃO, POR PORTE")
print("=" * 70)
solar_op = df_op_pos[df_op_pos["SigTipoGeracao"] == "UFV"]
solar_pequena = solar_op[solar_op[POT] <= 5]
solar_maior = solar_op[solar_op[POT] > 5]
print(f"Solares cadastradas: {(df['SigTipoGeracao'] == 'UFV').sum()} | em operação com potência > 0: {len(solar_op)}")
print(f"Até 5 kW:      {len(solar_pequena):>6} usinas | {solar_pequena[POT].sum() / 1000:>10.1f} MW | "
      f"mediana {solar_pequena[POT].median():.0f} kW")
print(f"Acima de 5 kW: {len(solar_maior):>6} usinas | {solar_maior[POT].sum() / 1000:>10.1f} MW | "
      f"média {solar_maior[POT].mean() / 1000:.1f} MW | mediana {solar_maior[POT].median() / 1000:.2f} MW")
print(f"Participação das usinas acima de 5 kW na potência solar: "
      f"{solar_maior[POT].sum() / solar_op[POT].sum() * 100:.1f}%")

# Quem são os sistemas de até 5 kW (somente contagens agregadas; os nomes dos
# empreendimentos não são exibidos, pois muitos são nomes de pessoas físicas)
proprietario = solar_pequena["DscPropriRegimePariticipacao"].str.extract(r"para (.+?) - \d")[0]
print("\nSistemas de até 5 kW — tipo de outorga:")
print(solar_pequena["DscTipoOutorga"].value_counts())
print("\nSistemas de até 5 kW — principais proprietários:")
print(proprietario.value_counts().head(3))
print("\nSistemas de até 5 kW — UF:")
print(solar_pequena["SigUFPrincipal"].value_counts().head(5))
print("\nSistemas de até 5 kW no Pará — municípios:")
print(solar_pequena.loc[solar_pequena["SigUFPrincipal"] == "PA", "DscMuninicpios"].value_counts().head(6))
print("\nSistemas de até 5 kW no Pará — ano de entrada em operação:")
print(solar_pequena.loc[solar_pequena["SigUFPrincipal"] == "PA", "AnoEntradaOperacao"]
      .value_counts().sort_index().tail(7))


# 12. PERGUNTA 2 — EÓLICA E SOLAR x FONTES CONVENCIONAIS AO LONGO DO TEMPO

# A hídrica é separada das "novas renováveis" (eólica e solar): no gráfico 4
# ela fica somada às renováveis e esconde a comparação pedida pela pergunta.
GRUPO_POR_TIPO = {
    "EOL": "Eólica", "UFV": "Solar",
    "UHE": "Hídrica", "PCH": "Hídrica", "CGH": "Hídrica",
    "UTE": "Térmica e nuclear", "UTN": "Térmica e nuclear",
}
ORDEM_GRUPOS = ["Eólica", "Solar", "Hídrica", "Térmica e nuclear"]
CORES_GRUPO = {"Eólica": "#00b894", "Solar": "#f2a600", "Hídrica": "#257de0", "Térmica e nuclear": "#ec4647"}
ANO_INICIAL, ANO_FINAL = 2000, int(df_op["AnoEntradaOperacao"].max())

df_op["GrupoFonte"] = df_op["SigTipoGeracao"].map(GRUPO_POR_TIPO)
com_data = df_op.dropna(subset=["AnoEntradaOperacao"])
entrada_anual = (
    com_data.groupby([com_data["AnoEntradaOperacao"].astype(int), "GrupoFonte"])[POT]
    .sum().unstack(fill_value=0).reindex(columns=ORDEM_GRUPOS, fill_value=0) / 1e6   # GW
)
acumulada = entrada_anual.sort_index().cumsum()
entrada_rec = entrada_anual.loc[ANO_INICIAL:ANO_FINAL]
acumulada_rec = acumulada.loc[ANO_INICIAL:ANO_FINAL]
participacao = acumulada_rec.div(acumulada_rec.sum(axis=1), axis=0) * 100
sem_data_gw = df_op.loc[df_op["AnoEntradaOperacao"].isna(), POT].sum() / 1e6
maior_usina = df_op.loc[df_op[POT].idxmax()]

print("\n" + "=" * 70)
print("12. PERGUNTA 2 — POTÊNCIA QUE ENTROU EM OPERAÇÃO POR ANO E GRUPO (GW)")
print("=" * 70)
print(entrada_rec.round(2))
print("\nPotência acumulada das usinas em operação (GW) e participação (%):")
anos_marco = [a for a in (2000, 2005, 2010, 2015, 2020, ANO_FINAL) if a in acumulada_rec.index]
print(acumulada_rec.loc[anos_marco].round(1))
print(participacao.loc[anos_marco].round(1))
novas = participacao["Eólica"] + participacao["Solar"]
print(f"\nEólica + solar na potência acumulada: {novas.loc[2010]:.1f}% em 2010 -> {novas.loc[ANO_FINAL]:.1f}% em {ANO_FINAL}")
print(f"Maior usina: {maior_usina['NomEmpreendimento']} ({maior_usina[POT] / 1e6:.1f} GW), "
      f"contabilizada inteira em {int(maior_usina['AnoEntradaOperacao'])} (ano da 1ª unidade geradora).")
print(f"Usinas em operação sem data de entrada (fora das séries temporais): "
      f"{int(df_op['AnoEntradaOperacao'].isna().sum())} usinas, {sem_data_gw:.2f} GW.")

NOTA_TEMPORAL = (
    f"{FONTE_DADOS} Somente usinas em operação. A potência total de cada usina é atribuída ao ano de entrada\n"
    f"em operação da sua 1ª unidade geradora. {ANO_FINAL} é parcial (dados até {DATA_BASE})."
)

# Gráfico 7 — Potência que entrou em operação por ano, por grupo de fonte
fig, ax = plt.subplots(figsize=(12, 6.75))
base = np.zeros(len(entrada_rec))
for grupo in ORDEM_GRUPOS:
    ax.bar(entrada_rec.index, entrada_rec[grupo], bottom=base, width=0.8,
           color=CORES_GRUPO[grupo], edgecolor="white", linewidth=1, label=grupo)
    base += entrada_rec[grupo].values
ano_maior = int(maior_usina["AnoEntradaOperacao"])
if ANO_INICIAL <= ano_maior <= ANO_FINAL:
    topo = entrada_rec.loc[ano_maior].sum()
    ax.annotate(
        f"{ano_maior}: o pico é hídrico.\n{maior_usina['NomEmpreendimento']} ({fmt_br(maior_usina[POT] / 1e6)} GW) entra\ninteira no ano da sua 1ª unidade.",
        xy=(ano_maior - 0.45, topo * 0.9), xytext=(ano_maior - 1.3, topo * 0.9),
        fontsize=10, color=COR_TEXTO, va="center", ha="right",
        arrowprops={"arrowstyle": "-", "color": COR_TEXTO_SECUNDARIO, "linewidth": 0.8},
    )
ax.set_title(f"Pergunta 2 — Potência que entrou em operação por ano, por grupo de fonte ({ANO_INICIAL}–{ANO_FINAL})",
             loc="left", fontsize=13)
ax.set_ylabel("Potência que entrou em operação (GW)")
ax.set_xlabel("Ano de entrada em operação")
ax.set_xticks(range(ANO_INICIAL, ANO_FINAL + 1, 2))
ax.set_xlim(ANO_INICIAL - 0.7, ANO_FINAL + 0.7)
ax.grid(axis="x", visible=False)
ax.legend(title="Grupo de fonte", loc="upper left", frameon=False)
fig.text(0.01, 0.012, NOTA_TEMPORAL, fontsize=8.5, color=COR_TEXTO_SECUNDARIO, ha="left", va="bottom")
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(f"{OUTPUT_DIR}/07_p2_entrada_anual_por_grupo.png", dpi=150)
plt.close(fig)

# Gráfico 8 — Potência acumulada por grupo de fonte
fig, ax = plt.subplots(figsize=(12, 6.75))
ax.stackplot(acumulada_rec.index, [acumulada_rec[g] for g in ORDEM_GRUPOS],
             colors=[CORES_GRUPO[g] for g in ORDEM_GRUPOS], edgecolor="white", linewidth=1)
base = 0.0
for grupo in ORDEM_GRUPOS:   # rótulos diretos no fim de cada faixa
    valor = acumulada_rec[grupo].iloc[-1]
    ax.text(ANO_FINAL + 0.35, base + valor / 2,
            f"{grupo}\n{fmt_br(valor)} GW ({fmt_br(participacao[grupo].iloc[-1])}%)",
            fontsize=10, color=COR_TEXTO, va="center", ha="left", clip_on=False)
    ax.plot([ANO_FINAL + 0.12] * 2, [base + valor * 0.08, base + valor * 0.92],
            color=CORES_GRUPO[grupo], linewidth=4, solid_capstyle="butt", clip_on=False)
    base += valor
ax.set_title(f"Pergunta 2 — Potência acumulada das usinas em operação, por grupo de fonte ({ANO_INICIAL}–{ANO_FINAL})",
             loc="left", fontsize=13)
ax.set_ylabel("Potência acumulada (GW)")
ax.set_xlabel("Ano")
ax.set_xticks(range(ANO_INICIAL, ANO_FINAL + 1, 2))
ax.set_xlim(ANO_INICIAL, ANO_FINAL)
ax.grid(axis="x", visible=False)
ax.spines["right"].set_visible(False)
ax.text(0.015, 0.95,
        f"Eólica + solar: de {fmt_br(novas.loc[2010])}% da potência acumulada em 2010\npara {fmt_br(novas.loc[ANO_FINAL])}% em {ANO_FINAL}",
        transform=ax.transAxes, fontsize=11, color=COR_TEXTO, va="top", ha="left")
fig.text(0.01, 0.012, NOTA_TEMPORAL + " Usinas já desativadas não constam do cadastro.",
         fontsize=8.5, color=COR_TEXTO_SECUNDARIO, ha="left", va="bottom")
fig.tight_layout(rect=[0, 0.07, 0.83, 1])
fig.savefig(f"{OUTPUT_DIR}/08_p2_potencia_acumulada_por_grupo.png", dpi=150)
plt.close(fig)


# 13. PERGUNTA 3 — PARTICIPAÇÃO DE CADA FONTE POR ESTADO

REGIOES = {
    "Norte": ["AC", "AM", "AP", "PA", "RO", "RR", "TO"],
    "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Centro-Oeste": ["DF", "GO", "MS", "MT"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"],
}
ORDEM_ORIGEM = ["Hídrica", "Eólica", "Solar", "Biomassa", "Nuclear", "Fóssil"]
CORES_ORIGEM = {"Hídrica": "#257de0", "Eólica": "#00b894", "Solar": "#f2a600",
                "Biomassa": "#008a17", "Nuclear": "#6a4ce2", "Fóssil": "#ec4647"}

qtd_uf = (pd.crosstab(df_op["SigUFPrincipal"], df_op["DscOrigemCombustivel"])
          .reindex(columns=ORDEM_ORIGEM, fill_value=0))
pot_uf = (df_op.pivot_table(index="SigUFPrincipal", columns="DscOrigemCombustivel",
                            values=POT, aggfunc="sum", fill_value=0)
          .reindex(columns=ORDEM_ORIGEM, fill_value=0) / 1e6)   # GW
pct_pot_uf = pot_uf.div(pot_uf.sum(axis=1), axis=0) * 100
pct_qtd_uf = qtd_uf.div(qtd_uf.sum(axis=1), axis=0) * 100

print("\n" + "=" * 70)
print("13. PERGUNTA 3 — PARTICIPAÇÃO DE CADA FONTE POR UF (usinas em operação)")
print("=" * 70)
print("Por potência fiscalizada (% da potência da UF) e potência total (GW):")
print(pct_pot_uf.round(0).astype(int).assign(TotalGW=pot_uf.sum(axis=1).round(1)))
print("\nPor quantidade de usinas (% das usinas da UF) e total de usinas:")
print(pct_qtd_uf.round(0).astype(int).assign(Usinas=qtd_uf.sum(axis=1)))
print("\nConcentração geográfica — as 3 UFs com mais potência em cada fonte (% do total nacional da fonte):")
for origem in ORDEM_ORIGEM:
    top = (pot_uf[origem] / pot_uf[origem].sum() * 100).sort_values(ascending=False).head(3)
    top = top[top > 0]
    print(f"  {origem:<9}" + " | ".join(f"{uf} {v:.1f}%" for uf, v in top.items()))
print("\nParticipação de cada região no total nacional de cada fonte (% da potência):")
regiao_da_uf = {uf: regiao for regiao, lista in REGIOES.items() for uf in lista}
pot_regiao = pot_uf.groupby(pot_uf.index.map(regiao_da_uf)).sum()
print((pot_regiao / pot_regiao.sum() * 100).round(1).reindex(list(REGIOES)))

# Gráfico 9 — Fontes por estado: quantidade de usinas x potência
ufs, posicoes, cabecalhos, y = [], [], [], 0.0
for regiao, lista in REGIOES.items():
    cabecalhos.append((y, regiao))
    y += 1
    for uf in sorted((u for u in lista if u in pot_uf.index), key=lambda u: -pot_uf.loc[u].sum()):
        ufs.append(uf)
        posicoes.append(y)
        y += 1
    y += 0.5

fig, eixos = plt.subplots(1, 2, figsize=(13, 10), sharey=True)
paineis = [
    (eixos[0], qtd_uf, "Por quantidade de usinas", lambda t: f"{fmt_br(t, 0)} usinas"),
    (eixos[1], pot_uf, "Por potência fiscalizada", lambda t: f"{fmt_br(t)} GW"),
]
for ax, tabela, titulo, rotulo_total in paineis:
    tabela = tabela.reindex(ufs)
    pct = tabela.div(tabela.sum(axis=1), axis=0) * 100
    esquerda = np.zeros(len(ufs))
    for origem in ORDEM_ORIGEM:
        ax.barh(posicoes, pct[origem].values, left=esquerda, height=0.8,
                color=CORES_ORIGEM[origem], edgecolor="white", linewidth=0.8, label=origem)
        esquerda += pct[origem].values
    for pos, total in zip(posicoes, tabela.sum(axis=1).values):
        ax.text(101.5, pos, rotulo_total(total), fontsize=8.5, color=COR_TEXTO_SECUNDARIO,
                va="center", ha="left", clip_on=False)
    ax.set_title(titulo, loc="left", fontsize=11.5)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_yticks(posicoes)
    ax.set_yticklabels(ufs)
    ax.tick_params(axis="y", labelleft=True, length=0)
    ax.grid(visible=False)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
for pos, regiao in cabecalhos:
    eixos[0].text(0, pos + 0.1, regiao, fontsize=10.5, fontweight="bold", color=COR_TEXTO, va="center", ha="left")
eixos[0].set_ylim(y - 0.5, -0.8)
alcas, rotulos = eixos[0].get_legend_handles_labels()
fig.legend(alcas, rotulos, loc="upper center", bbox_to_anchor=(0.5, 0.955), ncol=len(ORDEM_ORIGEM),
           frameon=False, fontsize=10.5)
fig.suptitle("Pergunta 3 — Participação de cada fonte por estado: quantidade de usinas × potência",
             x=0.012, ha="left", fontsize=13)
fig.text(0.012, 0.012,
         f"{FONTE_DADOS} Somente usinas em operação. Estados agrupados por região e ordenados pela potência total. "
         "À direita de cada barra, o total do estado.",
         fontsize=8.5, color=COR_TEXTO_SECUNDARIO, ha="left", va="bottom")
fig.tight_layout(rect=[0, 0.03, 0.95, 0.94], w_pad=7)
fig.savefig(f"{OUTPUT_DIR}/09_p3_fontes_por_uf.png", dpi=150)
plt.close(fig)


# 14. OUTLIERS POR TIPO E PORTE DE USINA

def outliers_iqr(serie):
    """Quantidade de valores acima de Q3 + 1,5 x IQR (mesma regra da seção 9) e o limite."""
    q1, q3 = serie.quantile(0.25), serie.quantile(0.75)
    limite = q3 + 1.5 * (q3 - q1)
    return int((serie > limite).sum()), limite


def outliers_iqr_log(serie):
    """Mesma regra aplicada a log10(potência), dos dois lados da distribuição."""
    log = np.log10(serie)
    q1, q3 = log.quantile(0.25), log.quantile(0.75)
    iqr = q3 - q1
    return int(((log > q3 + 1.5 * iqr) | (log < q1 - 1.5 * iqr)).sum())


def faixa_de_porte(kw):
    # Cortes definidos pelo grupo: 5 kW separa os sistemas individuais; 5 MW e
    # 30 MW acompanham, de forma aproximada, a divisão entre CGH, PCH e UHE.
    if kw <= 5:
        return "até 5 kW"
    if kw <= 5_000:
        return "5 kW a 5 MW"
    if kw <= 30_000:
        return "5 a 30 MW"
    return "acima de 30 MW"


def segmento(linha_tipo, linha_kw):
    """Tipo de usina, com a solar separada em sistemas de até 5 kW e demais."""
    if linha_tipo != "UFV":
        return linha_tipo
    return "UFV até 5 kW" if linha_kw <= 5 else "UFV acima de 5 kW"


for base_seg in (df_op, df_op_pos):
    base_seg["Porte"] = base_seg[POT].map(faixa_de_porte)
    base_seg["Segmento"] = [segmento(t, kw) for t, kw in zip(base_seg["SigTipoGeracao"], base_seg[POT])]

abordagens = [
    ("Regra única, base completa", len(outliers), len(df)),
    ("Regra única, só usinas em operação", outliers_iqr(df_op[POT])[0], len(df_op)),
    ("Uma regra por tipo de usina",
     sum(outliers_iqr(g[POT])[0] for _, g in df_op.groupby("SigTipoGeracao")), len(df_op)),
    ("Por tipo, com a solar separada em até 5 kW e acima",
     sum(outliers_iqr(g[POT])[0] for _, g in df_op.groupby("Segmento")), len(df_op)),
    ("Por tipo e faixa de porte",
     sum(outliers_iqr(g[POT])[0] for _, g in df_op.groupby(["SigTipoGeracao", "Porte"])), len(df_op)),
    ("Por tipo (solar separada), em escala logarítmica",
     sum(outliers_iqr_log(g[POT]) for _, g in df_op_pos.groupby("Segmento")), len(df_op_pos)),
]
resumo_outliers = pd.DataFrame(abordagens, columns=["abordagem", "outliers", "base"])
resumo_outliers["pct"] = (resumo_outliers["outliers"] / resumo_outliers["base"] * 100).round(1)

linhas = []
for nome, grupo in df_op_pos.groupby("Segmento"):
    qtd, limite = outliers_iqr(grupo[POT])
    qtd_log = outliers_iqr_log(grupo[POT])
    linhas.append({
        "segmento": nome, "usinas": len(grupo), "mediana_kw": grupo[POT].median(),
        "limite_kw": round(limite, 1), "outliers": qtd, "pct": round(qtd / len(grupo) * 100, 1),
        "outliers_log": qtd_log, "pct_log": round(qtd_log / len(grupo) * 100, 1),
    })
outliers_por_segmento = pd.DataFrame(linhas).sort_values("mediana_kw").reset_index(drop=True)

print("\n" + "=" * 70)
print("14. OUTLIERS — DA REGRA ÚNICA À SEGMENTAÇÃO POR TIPO E PORTE")
print("=" * 70)
print(resumo_outliers.to_string(index=False))
print("\nPor segmento (usinas em operação com potência > 0):")
print(outliers_por_segmento.to_string(index=False))
print("\nObservações:")
print("- Na solar sem separação por porte o IQR é zero (Q1 = Q3 = 1 kW): toda usina acima de 1 kW vira outlier.")
print("- Separar por faixa de porte reduz os outliers em parte por construção, pois o porte é a própria potência.")
print("- A escala logarítmica mede o desvio em ordens de grandeza, mais adequada a uma variável tão assimétrica.")
print(f"- {len(df_op) - len(df_op_pos)} usinas em operação têm potência fiscalizada zero e ficam fora da escala logarítmica.")

# Gráfico 10 — Boxplot da potência por tipo de usina (em operação)
MIN_USINAS_BOXPLOT = 30
COR_SEGMENTO = {"UFV": CORES_ORIGEM["Solar"], "EOL": CORES_ORIGEM["Eólica"], "UTE": CORES_ORIGEM["Fóssil"],
                "UTN": CORES_ORIGEM["Nuclear"], "CGH": CORES_ORIGEM["Hídrica"], "PCH": CORES_ORIGEM["Hídrica"],
                "UHE": CORES_ORIGEM["Hídrica"]}
segs = outliers_por_segmento[outliers_por_segmento["usinas"] >= MIN_USINAS_BOXPLOT]
omitidos = outliers_por_segmento[outliers_por_segmento["usinas"] < MIN_USINAS_BOXPLOT]
fig, ax = plt.subplots(figsize=(12, 6.75))
boxplot_log(
    ax,
    [df_op_pos.loc[df_op_pos["Segmento"] == s, POT] for s in segs["segmento"]],
    [COR_SEGMENTO[s[:3]] for s in segs["segmento"]],
)
ax.set_xticks(range(1, len(segs) + 1))
ax.set_xticklabels([f"{s}\n(n = {fmt_br(n, 0)})" for s, n in zip(segs["segmento"], segs["usinas"])])
ax.set_title("Distribuição da potência fiscalizada por tipo de usina — usinas em operação (escala logarítmica)",
             loc="left", fontsize=13)
ax.set_ylabel("Potência fiscalizada (escala logarítmica)")
nota_omitidos = "".join(f" {s} ({n} usinas) omitida." for s, n in zip(omitidos["segmento"], omitidos["usinas"]))
fig.text(0.01, 0.012,
         f"{FONTE_DADOS} UFV = solar; CGH, PCH e UHE = hídricas; UTE = termelétrica; EOL = eólica; UTN = termonuclear."
         f"{nota_omitidos}\nCaixa = do 1º ao 3º quartil; traço = mediana; pontos = valores além de 1,5 × IQR, calculados na escala logarítmica.",
         fontsize=8.5, color=COR_TEXTO_SECUNDARIO, ha="left", va="bottom")
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(f"{OUTPUT_DIR}/10_boxplot_por_tipo_de_usina.png", dpi=150)
plt.close(fig)

# Gráfico 11 — Percentual de outliers em cada abordagem
fig, ax = plt.subplots(figsize=(12, 5.6))
ordem = resumo_outliers.iloc[::-1]
barras = ax.barh(ordem["abordagem"], ordem["pct"], height=0.62, color="#257de0")
for barra, (_, linha) in zip(barras, ordem.iterrows()):
    ax.text(barra.get_width() + 0.3, barra.get_y() + barra.get_height() / 2,
            f"{fmt_br(linha['pct'])}%  ({fmt_br(linha['outliers'], 0)} de {fmt_br(linha['base'], 0)})",
            fontsize=10, color=COR_TEXTO, va="center", ha="left")
ax.set_title("Usinas marcadas como outlier pela regra do IQR, conforme a segmentação adotada",
             loc="left", fontsize=13)
ax.set_xlabel("Usinas marcadas como outlier (% da base analisada)")
ax.set_xlim(0, resumo_outliers["pct"].max() * 1.38)
ax.grid(visible=False)
fig.text(0.01, 0.012,
         f"{FONTE_DADOS} Variável: potência fiscalizada. Regra: valores acima de Q3 + 1,5 × IQR; "
         "na escala logarítmica, também abaixo de Q1 − 1,5 × IQR.",
         fontsize=8.5, color=COR_TEXTO_SECUNDARIO, ha="left", va="bottom")
fig.tight_layout(rect=[0, 0.05, 1, 1])
fig.savefig(f"{OUTPUT_DIR}/11_outliers_por_abordagem.png", dpi=150)
plt.close(fig)


print("\nGráficos salvos em:", OUTPUT_DIR)
print("Análise concluída.")
