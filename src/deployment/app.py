"""Painel dos resultados da triagem de incidentes (Microsoft GUIDE).

Execute com `uv run invoke app` ou `uv run streamlit run src/deployment/app.py`.
Os dados vêm de `src/deployment/dados`, gerados por `gerar_dados.py`.
"""

import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DADOS = Path(__file__).resolve().parent / "dados"
CLASSES = ["FalsePositive", "BenignPositive", "TruePositive"]
AZUL, LARANJA, CINZA = "#257de0", "#f47230", "#666666"
MIN_INCIDENTES_DIA = 100  # dias menores oscilam demais (mesma regra do notebook 06)

# Números dos gráficos no padrão brasileiro
LOCAL_BR = {"number": {"decimal": ",", "thousands": ".", "grouping": [3], "currency": ["R$ ", ""]}}


def num(valor: float, casas: int = 0) -> str:
    """Número no padrão brasileiro."""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(valor: float, casas: int = 1) -> str:
    """Fração como porcentagem no padrão brasileiro."""
    return "—" if pd.isna(valor) else f"{num(valor * 100, casas)}%"


def mostrar(grafico: alt.TopLevelMixin) -> None:
    """Desenha um gráfico na largura da página, com números no padrão brasileiro."""
    st.altair_chart(grafico.configure(locale=LOCAL_BR), width="stretch")


@st.cache_data
def carregar() -> tuple[pd.DataFrame, pd.DataFrame, dict, dict]:
    """Lê os arquivos do painel."""
    incidentes = pd.read_parquet(DADOS / "incidentes_teste.parquet")
    incidentes["ataque"] = incidentes["classe_real"].eq("TruePositive")
    incidentes["dia"] = pd.to_datetime(incidentes["inicio"]).dt.tz_localize(None).dt.floor("D")
    importancia = pd.read_csv(DADOS / "importancia.csv")
    metricas, politica = (
        json.loads((DADOS / nome).read_text(encoding="utf-8"))
        for nome in ("metricas_classificacao.json", "politica_alarme.json")
    )
    return incidentes, importancia, metricas, politica


def medir(df: pd.DataFrame, corte: float) -> dict:
    """Efeito de um corte de P(TruePositive) sobre um conjunto de incidentes."""
    alarme = df["p_ataque"] >= corte
    ataques, na_fila = int(df["ataque"].sum()), int(alarme.sum())
    achados = int((alarme & df["ataque"]).sum())
    return {
        "incidentes": len(df),
        "na_fila": na_fila,
        "fora_da_fila": 1 - na_fila / len(df),
        "recall": achados / ataques if ataques else float("nan"),
        "precisao": achados / na_fila if na_fila else float("nan"),
        "escapes": ataques - achados,
    }


@st.cache_data
def curva(_df: pd.DataFrame, categorias: tuple[str, ...]) -> pd.DataFrame:
    """Recall de ataques e fração fora da fila para cada corte. `categorias` é a chave do cache."""
    linhas = []
    for passo in range(0, 101):
        m = medir(_df, passo / 100)
        linhas.append((passo / 100, "Ataques na fila", m["recall"]))
        linhas.append((passo / 100, "Incidentes fora da fila", m["fora_da_fila"]))
    return pd.DataFrame(linhas, columns=["corte", "medida", "valor"])


def barras(df: pd.DataFrame, x: str, y: str, titulo_x: str, formato: str) -> alt.LayerChart:
    """Barras horizontais de uma série, com o valor na ponta."""
    base = alt.Chart(df).encode(
        x=alt.X(f"{x}:Q", title=titulo_x, axis=alt.Axis(format=formato, tickCount=5)),
        y=alt.Y(f"{y}:N", sort=None, title=None, axis=alt.Axis(labelLimit=320)),
        tooltip=[
            alt.Tooltip(f"{y}:N", title="Item"),
            alt.Tooltip(f"{x}:Q", title=titulo_x, format=formato),
        ],
    )
    marcas = base.mark_bar(color=AZUL, height=18, cornerRadiusEnd=4)
    return (
        marcas + base.mark_text(align="left", dx=5).encode(text=alt.Text(f"{x}:Q", format=formato))
    ).properties(height=32 * len(df) + 40)


def aba_resumo(df: pd.DataFrame, metricas: dict, politica: dict) -> None:
    """Números principais e matriz de confusão."""
    corte = politica["corte_p_truepositive"]
    m = medir(df, corte)
    st.subheader("O que o projeto entrega")
    st.write(
        f"O modelo ordena os incidentes pela chance de serem ataques reais. Com o corte do "
        f"projeto ({num(corte, 3)}), o analista deixa de revisar **{pct(m['fora_da_fila'])}** dos "
        f"incidentes e ainda recebe **{pct(m['recall'])}** dos ataques."
    )
    c = st.columns(4)
    c[0].metric(
        "Ataques na fila", pct(m["recall"]), help="Recall de TruePositive com a política de alarme"
    )
    c[1].metric("Incidentes fora da fila", pct(m["fora_da_fila"]))
    c[2].metric(
        "F1 macro no teste",
        num(metricas["teste"]["F1 macro"], 3),
        help="Média do F1 das três classes",
    )
    c[3].metric(
        "F1 macro da referência",
        num(metricas["referencia_teste"]["F1 macro"], 3),
        help="Responder sempre a classe mais comum",
    )

    st.subheader("Onde o modelo acerta e erra")
    matriz = (
        pd.crosstab(df["classe_real"], df["classe_prevista"])
        .stack()
        .rename("incidentes")
        .reset_index()
    )
    matriz["fracao"] = matriz["incidentes"] / matriz.groupby("classe_real", observed=True)[
        "incidentes"
    ].transform("sum")
    matriz["rotulo"] = [
        f"{num(n)} ({pct(f)})" for n, f in zip(matriz["incidentes"], matriz["fracao"])
    ]
    base = alt.Chart(matriz).encode(
        x=alt.X(
            "classe_prevista:N",
            sort=CLASSES,
            title="Classe prevista",
            axis=alt.Axis(labelAngle=0, orient="top"),
        ),
        y=alt.Y("classe_real:N", sort=CLASSES, title="Classe real"),
        tooltip=[
            alt.Tooltip("classe_real:N", title="Real"),
            alt.Tooltip("classe_prevista:N", title="Prevista"),
            alt.Tooltip("rotulo:N", title="Incidentes"),
        ],
    )
    cor = alt.Color(
        "fracao:Q",
        legend=None,
        scale=alt.Scale(domain=[0, 1], range=["#cce3fd", "#338ced", "#0e3d7e"]),
    )
    texto = alt.condition("datum.fracao > 0.45", alt.value("#ffffff"), alt.value("#191919"))
    mostrar(
        (
            base.mark_rect(stroke="#ffffff", strokeWidth=2).encode(color=cor)
            + base.mark_text(fontSize=14).encode(text="rotulo:N", color=texto)
        ).properties(height=300)
    )
    st.caption("Cada linha soma 100% da classe real. Usa a classe mais provável, sem o corte.")

    st.subheader("Metas do projeto")
    metas = pd.DataFrame(politica["criterios"].values())
    metas["atendido"] = metas["atendido"].map({True: "✓ sim", False: "✗ não"})
    metas.columns = ["Critério", "Meta", "Resultado", "Atendido"]
    st.table(metas.set_index("Critério"))
    st.caption("As metas são uma proposta da equipe.")


def aba_modelos(importancia: pd.DataFrame, metricas: dict) -> None:
    """Comparação dos algoritmos e atributos mais importantes."""
    st.subheader("Três modelos empatam; o LightGBM treina mais rápido")
    validacao = pd.DataFrame(metricas["validacao_temporal"]).T.rename_axis("modelo").reset_index()
    validacao = validacao.astype({"f1_macro_media": float, "f1_macro_desvio": float})
    validacao["minimo"] = validacao["f1_macro_media"] - validacao["f1_macro_desvio"]
    validacao["maximo"] = validacao["f1_macro_media"] + validacao["f1_macro_desvio"]
    base = alt.Chart(validacao).encode(
        y=alt.Y("modelo:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
        tooltip=[
            alt.Tooltip("modelo:N", title="Modelo"),
            alt.Tooltip("f1_macro_media:Q", title="F1 macro médio", format=".3f"),
            alt.Tooltip("f1_macro_desvio:Q", title="Desvio", format=".3f"),
        ],
    )
    eixo = alt.X(
        "minimo:Q",
        title="F1 macro na validação pelo tempo (média ± desvio)",
        scale=alt.Scale(domain=[0.5, 0.75]),
        axis=alt.Axis(format=".2f"),
    )
    media = alt.X("f1_macro_media:Q")
    mostrar(
        (
            base.mark_rule(color=AZUL, strokeWidth=2).encode(x=eixo, x2="maximo:Q")
            + base.mark_point(color=AZUL, filled=True, size=120, opacity=1).encode(x=media)
            + base.mark_text(dy=-14).encode(
                x=media, text=alt.Text("f1_macro_media:Q", format=".3f")
            )
        ).properties(height=280)
    )
    st.subheader("O que mais pesa na decisão")
    mostrar(
        barras(
            importancia.head(10),
            "queda_f1",
            "atributo",
            "Queda no F1 macro ao embaralhar o atributo",
            ".3f",
        )
    )
    st.caption(
        "Importância por permutação em 30 mil incidentes do teste. As evidências de sessão de "
        "login na nuvem dominam: se essa fonte mudar, o modelo perde a principal pista."
    )


def aba_politica(
    df: pd.DataFrame, categorias: tuple[str, ...], corte: float, politica: dict
) -> None:
    """Efeito do corte escolhido na barra lateral."""
    m = medir(df, corte)
    referencia = medir(df, politica["corte_p_truepositive"])
    mudou = corte != politica["corte_p_truepositive"]

    def delta(chave: str) -> str | None:
        return f"{num((m[chave] - referencia[chave]) * 100, 1)} p.p." if mudou else None

    st.subheader("Quanto trabalho o corte poupa e quantos ataques ele perde")
    c = st.columns(4)
    c[0].metric("Ataques na fila", pct(m["recall"]), delta("recall"))
    c[1].metric("Incidentes fora da fila", pct(m["fora_da_fila"]), delta("fora_da_fila"))
    c[2].metric(
        "Precisão da fila",
        pct(m["precisao"]),
        delta("precisao"),
        help="Dos incidentes que o analista revisa, quantos são ataques",
    )
    c[3].metric(
        "Ataques que escapam",
        num(m["escapes"]),
        f"{num(m['escapes'] - referencia['escapes'])}" if mudou else None,
        delta_color="inverse",
    )
    if mudou:
        st.caption("As variações comparam com o corte do projeto.")

    dados = curva(df, categorias)
    cores = alt.Color(
        "medida:N",
        title=None,
        legend=alt.Legend(orient="top"),
        scale=alt.Scale(
            domain=["Ataques na fila", "Incidentes fora da fila"], range=[LARANJA, AZUL]
        ),
    )
    proximo = alt.selection_point(nearest=True, on="pointerover", fields=["corte"], empty=False)
    linha = (
        alt.Chart(dados)
        .mark_line(strokeWidth=2)
        .encode(
            x=alt.X(
                "corte:Q",
                title="Corte de P(TruePositive)",
                axis=alt.Axis(format=".1f", values=[v / 10 for v in range(11)]),
            ),
            y=alt.Y(
                "valor:Q",
                title="Fração",
                axis=alt.Axis(format=".0%"),
                scale=alt.Scale(domain=[0, 1]),
            ),
            color=cores,
        )
    )
    pontos = (
        linha.mark_point(filled=True, size=70)
        .encode(
            opacity=alt.condition(proximo, alt.value(1), alt.value(0)),
            tooltip=[
                alt.Tooltip("medida:N", title="Medida"),
                alt.Tooltip("corte:Q", title="Corte", format=".2f"),
                alt.Tooltip("valor:Q", title="Valor", format=".1%"),
            ],
        )
        .add_params(proximo)
    )
    marca = alt.Chart(pd.DataFrame({"corte": [corte], "texto": [f"corte {num(corte, 3)}"]}))
    regra = marca.mark_rule(color=CINZA, strokeWidth=1.5).encode(x="corte:Q")
    nome = marca.mark_text(align="left", dx=6, color=CINZA).encode(
        x="corte:Q", y=alt.value(12), text="texto:N"
    )
    mostrar((linha + pontos + regra + nome).properties(height=360))

    st.subheader("Em que tipo de alerta os ataques escapam")
    ataques = df[df["ataque"]].assign(escapou=lambda d: d["p_ataque"] < corte)
    escapes = (
        ataques.groupby("categoria", observed=True)["escapou"]
        .agg(ataques="size", escapes="sum")
        .reset_index()
    )
    escapes["fracao"] = escapes["escapes"] / escapes["ataques"]
    escapes = escapes[escapes["ataques"] >= 50].sort_values("fracao", ascending=False).head(10)
    if escapes.empty:
        st.info("As categorias escolhidas têm menos de 50 ataques cada.")
    else:
        escapes["rotulo"] = [
            f"{c} ({num(n)} ataques)" for c, n in zip(escapes["categoria"], escapes["ataques"])
        ]
        mostrar(barras(escapes, "fracao", "rotulo", "Fração dos ataques que escapa", ".0%"))
        st.caption("Categoria do primeiro alerta; só as que têm 50 ataques ou mais.")


def aba_fila(df: pd.DataFrame, corte: float) -> None:
    """Tabela dos incidentes, do mais ao menos suspeito."""
    st.subheader("A fila que o analista recebe")
    c = st.columns([2, 1])
    qual = c[0].segmented_control(
        "Mostrar",
        ["Fila do analista", "Baixa prioridade", "Ataques que escapam"],
        default="Fila do analista",
    )
    quantos = c[1].selectbox("Linhas", [50, 200, 1000])
    alarme = df["p_ataque"] >= corte
    filtros = {"Baixa prioridade": ~alarme, "Ataques que escapam": ~alarme & df["ataque"]}
    fila = df[filtros.get(qual, alarme)]
    st.write(
        f"**{num(len(fila))}** incidentes; mostrando os "
        f"{num(min(quantos, len(fila)))} mais suspeitos."
    )
    colunas = [
        "OrgId",
        "IncidentId",
        "inicio",
        "categoria",
        "n_alertas",
        "n_evidencias",
        "p_ataque",
        "classe_prevista",
        "classe_real",
    ]
    st.dataframe(
        fila.head(quantos)[colunas],
        hide_index=True,
        width="stretch",
        height=480,
        column_config={
            "OrgId": st.column_config.NumberColumn("Organização", format="%d"),
            "IncidentId": st.column_config.NumberColumn("Incidente", format="%d"),
            "inicio": st.column_config.DatetimeColumn(
                "Início (UTC)", format="DD/MM/YYYY HH:mm", timezone="UTC"
            ),
            "categoria": "Primeiro alerta",
            "n_alertas": "Alertas",
            "n_evidencias": "Evidências",
            "p_ataque": st.column_config.ProgressColumn(
                "Chance de ataque", format="percent", min_value=0, max_value=1
            ),
            "classe_prevista": "Classe prevista",
            "classe_real": "Classe real (conferência)",
        },
    )
    st.caption(
        "Organizações e incidentes são códigos anônimos da base. A classe real só serve para "
        "conferir: o modelo não a vê."
    )


def aba_dias(df: pd.DataFrame, corte: float, meta: float) -> None:
    """Recall de ataques e volume por dia."""
    st.subheader("O resultado varia de um dia para o outro")
    por_dia = pd.DataFrame(
        [
            {"dia": dia, **medir(grupo, corte)}
            for dia, grupo in df.groupby("dia")
            if len(grupo) >= MIN_INCIDENTES_DIA
        ]
    )
    if por_dia.empty or por_dia["recall"].notna().sum() == 0:
        st.info(
            "Não há dias com pelo menos 100 incidentes e algum ataque nas categorias escolhidas."
        )
        return
    abaixo = int((por_dia["recall"] < meta).sum())
    c = st.columns(3)
    c[0].metric("Média diária de ataques na fila", pct(por_dia["recall"].mean()))
    c[1].metric("Pior dia", pct(por_dia["recall"].min()))
    c[2].metric(
        "Dias abaixo da meta",
        f"{abaixo} de {len(por_dia)}",
        help=f"Meta: {pct(meta, 0)} dos ataques na fila",
    )

    x = alt.X("dia:T", title=None, axis=alt.Axis(format="%d/%m", labelOverlap=True))
    dicas = [
        alt.Tooltip("dia:T", title="Dia", format="%d/%m/%Y"),
        alt.Tooltip("recall:Q", title="Ataques na fila", format=".1%"),
        alt.Tooltip("fora_da_fila:Q", title="Fora da fila", format=".1%"),
        alt.Tooltip("incidentes:Q", title="Incidentes", format=",d"),
    ]
    linha = (
        alt.Chart(por_dia)
        .mark_line(
            color=LARANJA,
            strokeWidth=2,
            point=alt.OverlayMarkDef(color=LARANJA, size=70, filled=True),
        )
        .encode(
            x=x,
            y=alt.Y(
                "recall:Q",
                title="Ataques na fila",
                axis=alt.Axis(format=".0%"),
                scale=alt.Scale(zero=False),
            ),
            tooltip=dicas,
        )
    )
    alvo = alt.Chart(pd.DataFrame({"meta": [meta], "texto": [f"meta {pct(meta, 0)}"]}))
    regra = alvo.mark_rule(color=CINZA, strokeWidth=1.5).encode(y="meta:Q")
    nome = alvo.mark_text(align="left", dx=4, dy=-8, color=CINZA).encode(
        x=alt.value(0), y="meta:Q", text="texto:N"
    )
    mostrar((linha + regra + nome).properties(height=300))

    st.subheader("Incidentes por dia")
    volume = (
        alt.Chart(por_dia)
        .mark_bar(color=AZUL, width=14, cornerRadiusEnd=4)
        .encode(
            x=x,
            y=alt.Y("incidentes:Q", title="Incidentes", axis=alt.Axis(format=",d")),
            tooltip=dicas,
        )
    )
    mostrar(volume.properties(height=220))
    st.caption("Só entram os dias com 100 incidentes ou mais nas categorias escolhidas.")


def main() -> None:
    """Ponto de entrada da aplicação."""
    st.set_page_config(page_title="Triagem de incidentes no SOC", page_icon="🛡️", layout="wide")
    df, importancia, metricas, politica = carregar()
    padrao = politica["corte_p_truepositive"]

    st.title("Triagem de incidentes no SOC")
    st.caption(
        f"Microsoft GUIDE · {metricas['modelo']} · {num(len(df))} incidentes do teste oficial"
    )

    with st.sidebar:
        st.header("Simular")
        st.session_state.setdefault("corte", padrao)
        corte = st.slider(
            "Corte de alarme",
            0.0,
            1.0,
            step=0.001,
            format="%.3f",
            key="corte",
            help="Incidentes com P(TruePositive) a partir do corte vão para o analista",
        )
        st.button(
            "Voltar ao corte do projeto",
            on_click=lambda: st.session_state.update(corte=padrao),
            disabled=corte == padrao,
            width="stretch",
        )
        escolhidas = st.multiselect(
            "Categoria do primeiro alerta", sorted(df["categoria"].unique()), placeholder="Todas"
        )
        st.caption(
            "Valem para as abas Política de alarme, Fila do analista e Dia a dia. O corte do "
            "projeto foi escolhido no treino; mudar aqui é só uma simulação sobre o teste."
        )
    filtrado = df[df["categoria"].isin(escolhidas)] if escolhidas else df

    resumo, modelos, alarme, fila, dias = st.tabs(
        ["Resumo", "Modelos", "Política de alarme", "Fila do analista", "Dia a dia"]
    )
    with resumo:
        aba_resumo(df, metricas, politica)
    with modelos:
        aba_modelos(importancia, metricas)
    with alarme:
        aba_politica(filtrado, tuple(sorted(escolhidas)), corte, politica)
    with fila:
        aba_fila(filtrado, corte)
    with dias:
        aba_dias(filtrado, corte, politica["meta_recall_ataque"])


if __name__ == "__main__":
    main()
