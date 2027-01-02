"""Testes unitários para libs/planilha_massas.py."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import openpyxl
import pytest

from libs import planilha_massas as pm


@pytest.fixture
def planilha_temporaria(tmp_path: Path) -> Path:
    """Cria uma planilha multi-abas temporária isolada para testes unitários."""
    caminho = tmp_path / "massa_teste.xlsx"
    wb = openpyxl.Workbook()

    ws_resumo = wb.active
    assert ws_resumo is not None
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


def test_gravacao_concorrente_preserva_todos_os_outputs_e_resumo(planilha_temporaria: Path):
    """Simula múltiplos workers gravando simultaneamente na mesma planilha protegida por FileLock."""
    tarefas = [
        ("T01", {"out_total": "$32.39", "out_a": "valor_t01"}, "PASS", "1.10"),
        ("T03", {"out_total": "$10.79", "out_b": "valor_t03", "out_c": "extra"}, "PASS", "0.85"),
    ]

    def _executar_worker(item):
        id_massa, outputs, status, tempo = item
        pm.gravar_outputs_da_massa(str(planilha_temporaria), id_massa, outputs)
        pm.gravar_resumo_execucao(str(planilha_temporaria), id_massa, status, "2027-01-02 01:00:00", tempo)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(_executar_worker, tarefas))

    t01 = pm.ler_inputs_da_massa(str(planilha_temporaria), "T01")
    t03 = pm.ler_inputs_da_massa(str(planilha_temporaria), "T03")
    res_t01 = pm.ler_inputs_da_massa(str(planilha_temporaria), "T01", nome_aba="Resumo")
    res_t03 = pm.ler_inputs_da_massa(str(planilha_temporaria), "T03", nome_aba="Resumo")

    assert t01["out_total"] == "$32.39"
    assert t01["out_a"] == "valor_t01"
    assert t03["out_total"] == "$10.79"
    assert t03["out_b"] == "valor_t03"
    assert t03["out_c"] == "extra"
    assert res_t01["resultado"] == "PASS"
    assert res_t03["resultado"] == "PASS"


def test_preparar_copia_sob_pabot_nao_sobrescreve_entre_workers(
    planilha_temporaria: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Sob PABOTEXECUTIONPOOLID, o 2º worker da mesma rodada reaproveita a cópia sem apagar outputs."""
    destino = tmp_path / "resultado_pabot.xlsx"
    monkeypatch.setenv("PABOTEXECUTIONPOOLID", "0")

    # Worker 1 prepara a cópia e grava um output
    pm.preparar_copia_planilha(str(planilha_temporaria), str(destino))
    pm.gravar_outputs_da_massa(str(destino), "T01", {"out_worker_1": "preservado"})

    # Worker 2 entra no Suite Setup da mesma rodada (mesmo ppid)
    monkeypatch.setenv("PABOTEXECUTIONPOOLID", "1")
    pm.preparar_copia_planilha(str(planilha_temporaria), str(destino))

    t01 = pm.ler_inputs_da_massa(str(destino), "T01")
    assert t01["out_worker_1"] == "preservado"


def _rgb_fundo(celula: Any) -> str:
    """Retorna o valor RGB da cor de fundo de uma célula openpyxl como string segura."""
    return str(celula.fill.fgColor.rgb or "")


def test_outputs_dinamicos_recebem_formatacao_verde_bordas_e_largura_automatica(planilha_temporaria: Path):
    """Colunas criadas dinamicamente devem receber cabeçalho verde, bordas em todas as linhas e largura adequada."""
    url_longa = "https://www.saucedemo.com/checkout-complete.html"
    pm.gravar_outputs_da_massa(
        str(planilha_temporaria),
        "T01",
        {"out_url_final": url_longa, "out_qtd_itens": "1"},
    )

    wb = openpyxl.load_workbook(planilha_temporaria)
    try:
        ws = wb["Parametros"]
        col_url = 4
        cabecalho = ws.cell(1, col_url)
        celula_t01 = ws.cell(2, col_url)
        celula_t02 = ws.cell(3, col_url)

        assert cabecalho.value == "out_url_final"
        assert _rgb_fundo(cabecalho).endswith(pm.COR_OUTPUT_HEADER)
        assert cabecalho.font.bold is True
        assert celula_t01.border.left is not None and celula_t01.border.left.style == "thin"
        assert celula_t02.border.left is not None and celula_t02.border.left.style == "thin"
        assert (ws.column_dimensions["D"].width or 0) >= len(url_longa)
    finally:
        wb.close()


def test_formatar_planilha_massas_e_status_badge_no_resumo(planilha_temporaria: Path):
    """Aba Resumo deve usar laranja no controle, verde na auditoria e badges PASS/FAIL coloridos."""
    pm.formatar_planilha_massas(planilha_temporaria)
    pm.gravar_resumo_execucao(str(planilha_temporaria), "T01", "PASS", "2027-01-02 10:00:00", "2.15")
    pm.gravar_resumo_execucao(str(planilha_temporaria), "T03", "FAIL", "2027-01-02 10:00:05", "1.05", "Erro simulado")

    wb = openpyxl.load_workbook(planilha_temporaria)
    try:
        ws_resumo = wb["Resumo"]
        ws_env = wb["Ambiente"]
        ws_params = wb["Parametros"]

        assert _rgb_fundo(ws_resumo.cell(1, 1)).endswith(pm.COR_RESUMO_HEADER)
        assert _rgb_fundo(ws_resumo.cell(1, 5)).endswith(pm.COR_OUTPUT_HEADER)
        assert _rgb_fundo(ws_resumo.cell(2, 5)).endswith("DCFCE7")
        assert _rgb_fundo(ws_resumo.cell(4, 5)).endswith("FEE2E2")
        assert _rgb_fundo(ws_env.cell(1, 1)).endswith(pm.COR_AMBIENTE_HEADER)
        assert _rgb_fundo(ws_params.cell(1, 1)).endswith(pm.COR_INPUT_HEADER)
        assert ws_params.freeze_panes == "B2"
    finally:
        wb.close()


def test_formatar_planilha_datadriver_separa_metadados_e_inputs(tmp_path: Path):
    """Planilha DataDriver deve estilizar metadados em cinza-ardósia e inputs em azul sem alterar os dados."""
    caminho = tmp_path / "datadriver.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    assert ws is not None
    ws.title = "LoginInvalido"
    ws.append(["*** Test Cases ***", "${username}", "${password}", "[Tags]"])
    ws.append(["Login bloqueado", "locked_out_user", "secret_sauce", "xlsx, bloqueado"])
    wb.save(caminho)

    pm.formatar_planilha_datadriver(caminho)

    wb_lido = openpyxl.load_workbook(caminho)
    try:
        ws_lido = wb_lido["LoginInvalido"]
        assert _rgb_fundo(ws_lido.cell(1, 1)).endswith(pm.COR_META_HEADER)
        assert _rgb_fundo(ws_lido.cell(1, 2)).endswith(pm.COR_INPUT_HEADER)
        assert _rgb_fundo(ws_lido.cell(1, 4)).endswith(pm.COR_META_HEADER)
        assert ws_lido.cell(2, 2).value == "locked_out_user"
        assert ws_lido.freeze_panes == "A2"
    finally:
        wb_lido.close()
