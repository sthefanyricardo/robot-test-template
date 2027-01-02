"""Testes unitários para resources/libs/planilha_massas.py."""

from pathlib import Path
import sys

import openpyxl
import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "resources" / "libs"))

import planilha_massas as pm


@pytest.fixture
def planilha_temporaria(tmp_path: Path) -> Path:
    """Cria uma planilha multi-abas temporária isolada para testes unitários."""
    caminho = tmp_path / "massa_teste.xlsx"
    wb = openpyxl.Workbook()

    ws_resumo = wb.active
    ws_resumo.title = "Resumo"
    ws_resumo.append(["id_massa", "executar", "nome_cenario", "tags", "resultado", "data_execucao", "tempo_segundos", "mensagem_erro"])
    ws_resumo.append(["T01", "SIM", "Cenario ativo 1", "smoke, positivo", "", "", "", ""])
    ws_resumo.append(["T02", "NAO", "Cenario desabilitado", "ignorado", "", "", "", ""])
    ws_resumo.append(["T03", "SIM", "Cenario ativo 2", "regressao", "", "", "", ""])

    ws_env = wb.create_sheet("Ambiente")
    ws_env.append(["chave", "valor"])
    ws_env.append(["browser", "chromium"])
    ws_env.append(["headless", "True"])

    ws_params = wb.create_sheet("Parametros")
    ws_params.append(["id_massa", "username", "produto_1"])
    ws_params.append(["T01", "standard_user", "Backpack"])
    ws_params.append(["T02", "locked_out_user", "Onesie"])
    ws_params.append(["T03", "standard_user", "Bike Light"])

    wb.save(caminho)
    return caminho


def test_preparar_copia_planilha_preserva_original(planilha_temporaria: Path, tmp_path: Path):
    destino = tmp_path / "subpasta" / "copia.xlsx"
    resultado = pm.preparar_copia_planilha(str(planilha_temporaria), str(destino))

    assert Path(resultado).exists()
    assert Path(resultado) == destino.resolve()


def test_carregar_aba_chave_valor(planilha_temporaria: Path):
    ambiente = pm.carregar_aba_chave_valor(str(planilha_temporaria), "Ambiente")
    assert ambiente == {"browser": "chromium", "headless": "True"}


def test_listar_massas_para_executar_filtra_sim_e_parseia_tags(planilha_temporaria: Path):
    massas = pm.listar_massas_para_executar(str(planilha_temporaria))

    assert [m["id_massa"] for m in massas] == ["T01", "T03"]
    assert massas[0]["tags_lista"] == ["smoke", "positivo"]
    assert massas[1]["tags_lista"] == ["regressao"]


def test_ler_inputs_da_massa_e_erro_id_inexistente(planilha_temporaria: Path):
    inputs = pm.ler_inputs_da_massa(str(planilha_temporaria), "T01")
    assert inputs["username"] == "standard_user"
    assert inputs["produto_1"] == "Backpack"

    with pytest.raises(ValueError, match="não encontrada"):
        pm.ler_inputs_da_massa(str(planilha_temporaria), "T99")


def test_gravar_outputs_variaveis_cria_colunas_dinamicamente(planilha_temporaria: Path):
    pm.gravar_outputs_da_massa(str(planilha_temporaria), "T01", {"out_total": "$32.39", "out_status": "OK"})
    pm.gravar_outputs_da_massa(
        str(planilha_temporaria),
        "T03",
        {"out_total": "$10.79", "out_extra_1": "A", "out_extra_2": "B"},
    )

    t01 = pm.ler_inputs_da_massa(str(planilha_temporaria), "T01")
    t03 = pm.ler_inputs_da_massa(str(planilha_temporaria), "T03")

    assert t01["out_total"] == "$32.39"
    assert t01["out_status"] == "OK"
    assert t01["out_extra_1"] == ""
    assert t03["out_total"] == "$10.79"
    assert t03["out_extra_1"] == "A"
    assert t03["out_extra_2"] == "B"


def test_gravar_resumo_execucao_formata_tempo_e_registra_erro(planilha_temporaria: Path):
    pm.gravar_resumo_execucao(
        str(planilha_temporaria),
        "T01",
        "FAIL",
        "2027-01-02 00:00:00",
        "1.4567",
        "Timeout esperado",
    )

    resumo = pm.ler_inputs_da_massa(str(planilha_temporaria), "T01", nome_aba="Resumo")
    assert resumo["resultado"] == "FAIL"
    assert resumo["data_execucao"] == "2027-01-02 00:00:00"
    assert resumo["tempo_segundos"] == "1.46"
    assert resumo["mensagem_erro"] == "Timeout esperado"
