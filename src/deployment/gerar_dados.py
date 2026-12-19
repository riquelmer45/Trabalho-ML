"""Gera os dados do painel a partir das saídas dos notebooks 03 a 05.

Só é preciso rodar de novo quando o modelo ou a política mudarem. Na raiz do repositório:

    python src/deployment/gerar_dados.py
"""

import json
import shutil
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score

RAIZ = Path(__file__).resolve().parents[2]
ENTRADA = RAIZ / "data" / "processed"
SAIDA = Path(__file__).resolve().parent / "dados"
ALVO = "IncidentGrade"
CHAVE = ["OrgId", "IncidentId"]
RANDOM_STATE = 42


def main() -> None:
    """Refaz as previsões do teste, confere com os notebooks e grava os arquivos do painel."""
    SAIDA.mkdir(exist_ok=True)
    artefato = joblib.load(ENTRADA / "modelos" / "classificacao_incidentes.joblib")
    modelo, classes, atributos = artefato["modelo"], artefato["classes"], artefato["atributos"]
    metricas = json.loads(
        (ENTRADA / "modelos" / "metricas_classificacao.json").read_text(encoding="utf-8")
    )
    politica = json.loads(
        (ENTRADA / "modelos" / "politica_alarme.json").read_text(encoding="utf-8")
    )

    so_teste = [("conjunto", "==", "teste")]
    base = pd.read_parquet(ENTRADA / "incidentes_preparado.parquet", filters=so_teste)
    x_teste = base[atributos]
    y_teste = base[ALVO].map(classes.index).to_numpy()
    proba = modelo.predict_proba(x_teste)
    previsto = proba.argmax(axis=1)

    painel = base[CHAVE].assign(
        classe_real=pd.Categorical.from_codes(y_teste, classes),
        classe_prevista=pd.Categorical.from_codes(previsto, classes),
        p_ataque=proba[:, classes.index("TruePositive")].astype("float32"),
    )
    detalhes = pd.read_parquet(
        ENTRADA / "incidentes.parquet",
        columns=[*CHAVE, "inicio", "categoria_primeiro_alerta", "n_alertas", "n_evidencias"],
        filters=so_teste,
    )
    painel = painel.merge(detalhes, on=CHAVE, how="left", validate="one_to_one")
    painel = painel.rename(columns={"categoria_primeiro_alerta": "categoria"})
    painel["categoria"] = painel["categoria"].astype(str).astype("category")
    assert painel.notna().all().all()

    # Os números do painel precisam ser os mesmos dos notebooks 04-1 e 05
    f1 = f1_score(y_teste, previsto, average="macro")
    assert abs(f1 - metricas["teste"]["F1 macro"]) < 1e-9, "F1 diferente do notebook 04-1"
    alarme = painel["p_ataque"].to_numpy() >= politica["corte_p_truepositive"]
    ataque = y_teste == classes.index("TruePositive")
    recall = (alarme & ataque).sum() / ataque.sum()
    assert abs(recall - politica["teste"]["recall (ataque)"]) < 1e-9, "recall diferente do 05"
    assert abs(alarme.mean() - politica["teste"]["fila do analista"]) < 1e-9, "fila diferente do 05"

    painel.sort_values("p_ataque", ascending=False).to_parquet(
        SAIDA / "incidentes_teste.parquet", index=False, compression="zstd"
    )

    # Mesmo cálculo do notebook 04-1: 30 mil incidentes do teste, 3 repetições
    amostra = np.random.default_rng(RANDOM_STATE).choice(len(x_teste), size=30_000, replace=False)
    importancia = permutation_importance(
        modelo,
        x_teste.iloc[amostra],
        y_teste[amostra],
        scoring="f1_macro",
        n_repeats=3,
        random_state=RANDOM_STATE,
        n_jobs=1,
    )
    (
        pd.DataFrame({"atributo": atributos, "queda_f1": importancia.importances_mean})
        .sort_values("queda_f1", ascending=False)
        .head(15)
        .to_csv(SAIDA / "importancia.csv", index=False)
    )
    for nome in ("metricas_classificacao.json", "politica_alarme.json"):
        shutil.copyfile(ENTRADA / "modelos" / nome, SAIDA / nome)
    print(f"{len(painel)} incidentes, F1 macro {f1:.4f}, recall na fila {recall:.4f}")


if __name__ == "__main__":
    main()
