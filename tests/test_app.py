"""Testes do painel: abre sem erro e mostra os mesmos números dos notebooks."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "src" / "deployment" / "app.py"


@pytest.fixture
def painel():
    return AppTest.from_file(str(APP), default_timeout=60).run()


def valores(painel, rotulo):
    return [m.value for m in painel.metric if m.label == rotulo]


def test_numeros_iguais_aos_dos_notebooks(painel):
    assert not painel.exception
    assert valores(painel, "Ataques na fila") == ["91,9%", "91,9%"]
    assert valores(painel, "Incidentes fora da fila") == ["47,8%", "47,8%"]
    assert valores(painel, "F1 macro no teste") == ["0,692"]
    assert valores(painel, "Média diária de ataques na fila") == ["89,5%"]


def test_corte_muda_a_politica_mas_nao_o_resumo(painel):
    painel.slider(key="corte").set_value(0.5).run()
    assert not painel.exception
    resumo, politica = valores(painel, "Ataques na fila")
    assert resumo == "91,9%"
    assert politica != "91,9%"
    painel.button[0].click().run()
    assert valores(painel, "Ataques na fila") == ["91,9%", "91,9%"]


@pytest.mark.parametrize("corte", [0.0, 1.0])
def test_cortes_extremos_e_categoria_rara(painel, corte):
    painel.slider(key="corte").set_value(corte)
    painel.multiselect[0].set_value([painel.multiselect[0].options[-1]]).run()
    assert not painel.exception
