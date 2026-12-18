# Projeto Aplicado — Análise de Dados da ANEEL

Repositório oficial do Projeto Aplicado desenvolvido para a disciplina, utilizando dados abertos da **Agência Nacional de Energia Elétrica (ANEEL)**.

> ✅ **Status atual: projeto concluído.** As Etapas 1, 2 e 3 estão reunidas em um documento único final, com a análise revisada e as conclusões: [relatorio_final_mackenzie.pdf](docs/relatorio_final_mackenzie.pdf).

🎥 **Vídeo de apresentação (YouTube):** https://www.youtube.com/watch?v=fv7V26m_ld0

---

## 📌 Sobre o projeto

Este projeto tem como objetivo analisar dados públicos do setor elétrico brasileiro, disponibilizados pela ANEEL, com foco na evolução da matriz de geração de energia e na participação de fontes renováveis.

- **Empresa/Organização:** Agência Nacional de Energia Elétrica (ANEEL)
- **Dataset:** [SIGA — Sistema de Informações de Geração da ANEEL](https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel)
- **ODS relacionada:** ODS 7 – Energia limpa e acessível *(principal)* e ODS 13 – Ação contra a mudança global do clima *(secundária)*

### Perguntas norteadoras

1. Como está distribuída a matriz de geração de energia elétrica do Brasil por tipo de fonte?
2. Qual é a tendência de crescimento das fontes renováveis (eólica e solar) em relação às fontes convencionais ao longo do tempo?
3. Como a participação de cada fonte varia entre os estados, e existe concentração geográfica de fontes específicas?

---

## 🗂️ Sobre o dataset

O **SIGA (Sistema de Informações de Geração da ANEEL)** reúne o cadastro dos empreendimentos de geração de energia elétrica do Brasil (hidrelétricas, eólicas, solares, termelétricas etc.), com informações como fonte de energia, potência instalada, localização, fase do empreendimento e data de entrada em operação.

- **Versão utilizada:** baixada em outubro de 2026 (mantida "congelada" em `data/` para reprodutibilidade)
- **Tamanho:** 25.045 registros × 23 colunas
- **Sensibilidade:** dados públicos, sem dados pessoais sensíveis. O campo de nome do empreendimento traz nomes de pessoas físicas nos sistemas solares de pequeno porte do Pará; a análise é agregada e não exibe nomes (ver seção 6.2 do relatório final)

📎 Fonte oficial: [dadosabertos.aneel.gov.br](https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel)

---

## 🧭 Etapas do projeto

| Etapa | Entrega | Documento |
|---|---|---|
| Etapa 1 | Proposta: empresa, contexto do estudo, objetivos, ODS e metadados | [relatorio_etapa1_proposta.pdf](docs/relatorio_etapa1_proposta.pdf) |
| Etapa 2 | Relatório consolidado (Etapas 1 + 2): glossário, dicionário de dados, análise exploratória (EDA) e cronograma | [relatorio_etapa1_etapa2_mackenzie.pdf](docs/relatorio_etapa1_etapa2_mackenzie.pdf) |
| Etapa 3 | Storytelling com dados: cinco indicadores visuais e propostas de ação para a ANEEL | [relatorio_etapa3_mackenzie.pdf](docs/relatorio_etapa3_mackenzie.pdf) |
| Relatório final | Documento único com as Etapas 1, 2 e 3 revisadas, respostas às três perguntas, propostas para a ANEEL e conclusões | [relatorio_final_mackenzie.pdf](docs/relatorio_final_mackenzie.pdf) |
| Vídeo | Apresentação do projeto em vídeo e roteiro da narração | [Vídeo no YouTube](https://www.youtube.com/watch?v=fv7V26m_ld0) · [roteiro_video.pdf](docs/roteiro_video.pdf) |

---

## 📊 Principais resultados

- **Matriz majoritariamente renovável:** 90,6% das usinas e 84,7% da potência fiscalizada vêm de fontes renováveis. O indicador de quantidade depende de 15.987 sistemas solares de até 5 kW; sem eles, as renováveis são 65,6% das usinas em operação.
- **Quantidade ≠ potência:** a fonte solar soma 75,7% das usinas cadastradas (18.962), mas o potencial hidráulico concentra cerca de 110.000 MW, quase metade da potência fiscalizada do país.
- **Concentração geográfica:** 93,3% da potência eólica está no Nordeste. O Pará reúne 13.204 registros (52,7% do total), quase todos sistemas solares de até 3 kW em nome da distribuidora, compatíveis com sistemas individuais isolados; em potência, o estado é 95% hídrico.
- **Eólica e solar em expansão:** juntas, foram de 0,8% para 26,6% da potência acumulada entre 2010 e 2026. O pico de 2016 é hídrico (Belo Monte), e a hídrica quase parou de crescer depois dele.
- **Outliers estruturais:** pela regra do IQR aplicada à base inteira, 22,4% das usinas aparecem como outliers. Com uma regra por tipo de usina o número cai para 9,9%, e para 2,2% em escala logarítmica com a solar separada por porte.

---

## 📁 Estrutura do repositório

```
PROJETO_APLICADO_GRUPO_7_MACKENZIE/
├── data/
│   └── siga-empreendimentos-geracao.csv     # dataset SIGA (versão de out/2026)
├── docs/
│   ├── relatorio_final_mackenzie.pdf        # relatório final (Etapas 1, 2 e 3)
│   ├── relatorio_etapa1_proposta.pdf        # Etapa 1
│   ├── relatorio_etapa1_etapa2_mackenzie.pdf # Etapas 1 + 2
│   ├── relatorio_etapa3_mackenzie.pdf       # Etapa 3
│   └── roteiro_video.pdf                    # roteiro do vídeo de apresentação
├── src/
│   ├── eda_siga.py                          # script de análise exploratória
│   └── graficos/                            # gráficos gerados (PNG)
├── Projeto Aplicado.mp4                     # vídeo de apresentação (também no YouTube)
└── README.md
```

---

## ▶️ Como reproduzir a análise

**Pré-requisitos:** Python 3.10+ e as bibliotecas `pandas`, `numpy`, `matplotlib` e `seaborn`.

```bash
# 1. Clonar o repositório
git clone https://github.com/Fiaschiii/PROJETO_APLICADO_GRUPO_7_MACKENZIE.git
cd PROJETO_APLICADO_GRUPO_7_MACKENZIE

# 2. Instalar as dependências
pip install pandas numpy matplotlib seaborn

# 3. Executar o script a partir da raiz do repositório
python src/eda_siga.py
```

O script localiza sozinho o arquivo em `data/`, então também funciona se for executado de dentro de `src/`. Ele imprime as estatísticas no terminal e salva onze gráficos em `src/graficos/`:

| Gráficos | Conteúdo |
|---|---|
| `01` a `06` | Análise exploratória: usinas e potência por fonte, estados, evolução temporal, boxplot e correlação |
| `07` e `08` | Pergunta 2: eólica e solar em comparação com hídrica e térmica, por ano e no acumulado |
| `09` | Pergunta 3: participação de cada fonte por estado, em quantidade de usinas e em potência |
| `10` e `11` | Outliers: distribuição da potência por tipo de usina e efeito de segmentar a regra do IQR |

---

## 🛠️ Tecnologias

- **Python** (pandas, numpy) para tratamento e análise dos dados
- **matplotlib** e **seaborn** para visualização
- **Git/GitHub** para versionamento do código, dos dados e dos relatórios

---

## 👥 Equipe

| Nome | RA | Email |
|---|---|---|
| Lavínia Lara Pereira Sousa   | 10780727 | 10780727@mackenzista.com.br |
| Miguel Fiaschi Silva         | 10776936 | 10776936@mackenzista.com.br |
| Matheus Faganelli            | 10782660 | 10782660@mackenzista.com.br |
| Cláudio Basta Neto           | 10764325 | 10764325@mackenzista.com.br |

---

## 🎓 Disciplina

Projeto desenvolvido como parte da disciplina de **Projeto Aplicado I** — Banco de Dados - UPM.
