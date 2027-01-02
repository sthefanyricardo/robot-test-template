"""Biblioteca Python pura para leitura e escrita da planilha multi-abas de massas.

Estrutura esperada da planilha (.xlsx):
- Aba 'Resumo': controlador de execução (id_massa, executar, nome_cenario, tags, resultado, data_execucao, tempo_segundos, mensagem_erro)
- Aba 'Ambiente': pares chave/valor com configurações de ambiente
- Aba 'URLs': pares chave/valor com URLs do sistema
- Aba 'Parametros': inputs por id_massa + colunas dinâmicas de outputs gravadas após a execução

Segurança para execução paralela (pabot):
- Todas as operações de cópia e escrita usam FileLock (.lock) para evitar corrupção do .xlsx.
- Quando rodando sob pabot (PABOTEXECUTIONPOOLID presente), um marcador .run_id baseado no PID
  do processo pai (ppid) garante que apenas o 1º worker copie a planilha limpa por execução.
"""

import os
from pathlib import Path
import shutil

from filelock import FileLock
import openpyxl


def _lock_planilha(caminho_planilha: str | Path, timeout: float = 30.0) -> FileLock:
    """Retorna um FileLock associado ao arquivo .xlsx para serializar acessos concorrentes."""
    destino = Path(caminho_planilha).resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)
    return FileLock(f"{destino}.lock", timeout=timeout)


def preparar_copia_planilha(caminho_origem: str, caminho_destino: str) -> str:
    """Copia a planilha original para um arquivo de resultado, preservando a entrada intacta.

    Em execução sequencial (robot), sempre gera uma cópia limpa.
    Em execução paralela (pabot), usa FileLock + marcador de PID pai para copiar apenas 1 vez por rodada.
    """
    origem = Path(caminho_origem).resolve()
    destino = Path(caminho_destino).resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)

    em_pabot = bool(os.environ.get("PABOTEXECUTIONPOOLID"))
    marcador_run = Path(f"{destino}.run_id")
    run_id_atual = str(os.getppid())

    with _lock_planilha(destino):
        if em_pabot and destino.exists() and marcador_run.exists():
            if marcador_run.read_text(encoding="utf-8").strip() == run_id_atual:
                return str(destino)

        shutil.copy2(origem, destino)
        if em_pabot:
            marcador_run.write_text(run_id_atual, encoding="utf-8")
        elif marcador_run.exists():
            marcador_run.unlink(missing_ok=True)

    return str(destino)


def carregar_aba_chave_valor(caminho_planilha: str, nome_aba: str) -> dict:
    """Lê uma aba com colunas [chave, valor] (ex.: Ambiente, URLs) e devolve um dicionário."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha, data_only=True)
        try:
            ws = wb[nome_aba]
            dados = {}
            for row in ws.iter_rows(min_row=2, values_only=True):
                chave = row[0]
                valor = row[1] if len(row) > 1 else ""
                if chave is not None and str(chave).strip() != "":
                    dados[str(chave).strip()] = "" if valor is None else str(valor).strip()
            return dados
        finally:
            wb.close()


def listar_massas_para_executar(caminho_planilha: str, nome_aba: str = "Resumo") -> list:
    """Retorna todas as linhas da aba Resumo marcadas com executar=SIM como lista de dicionários."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha, data_only=True)
        try:
            ws = wb[nome_aba]
            cabecalhos = [str(cell.value).strip() for cell in ws[1] if cell.value is not None]
            massas = []
            for idx_linha in range(2, ws.max_row + 1):
                linha = {
                    cabecalhos[col - 1]: ("" if ws.cell(idx_linha, col).value is None else str(ws.cell(idx_linha, col).value).strip())
                    for col in range(1, len(cabecalhos) + 1)
                }
                if linha.get("executar", "").upper() == "SIM" and linha.get("id_massa"):
                    linha["_linha_resumo"] = idx_linha
                    tags_raw = linha.get("tags", "")
                    linha["tags_lista"] = [t.strip() for t in tags_raw.split(",") if t.strip()]
                    massas.append(linha)
            return massas
        finally:
            wb.close()


def ler_inputs_da_massa(caminho_planilha: str, id_massa: str, nome_aba: str = "Parametros") -> dict:
    """Lê todos os inputs de uma massa específica (pelo id_massa) na aba Parametros em um dicionário."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha, data_only=True)
        try:
            ws = wb[nome_aba]
            cabecalhos = [str(cell.value).strip() for cell in ws[1] if cell.value is not None]
            for idx_linha in range(2, ws.max_row + 1):
                valor_id = ws.cell(idx_linha, 1).value
                if valor_id is not None and str(valor_id).strip() == str(id_massa).strip():
                    dados = {
                        cabecalhos[col - 1]: ("" if ws.cell(idx_linha, col).value is None else str(ws.cell(idx_linha, col).value).strip())
                        for col in range(1, len(cabecalhos) + 1)
                    }
                    dados["_linha_parametros"] = idx_linha
                    return dados
            raise ValueError(f"Massa '{id_massa}' não encontrada na aba '{nome_aba}'.")
        finally:
            wb.close()


def gravar_outputs_da_massa(caminho_planilha: str, id_massa: str, outputs: dict, nome_aba: str = "Parametros") -> None:
    """Grava uma quantidade variável de outputs (2, 5, 16...) na linha da massa de forma thread/process-safe.

    Cada chave do dicionário outputs vira uma coluna na aba Parametros.
    Se a coluna ainda não existir no cabeçalho, ela é criada automaticamente.
    """
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha)
        try:
            ws = wb[nome_aba]
            cabecalhos = {
                str(ws.cell(1, col).value).strip(): col
                for col in range(1, ws.max_column + 1)
                if ws.cell(1, col).value is not None
            }

            linha_alvo = None
            for idx_linha in range(2, ws.max_row + 1):
                if str(ws.cell(idx_linha, 1).value or "").strip() == str(id_massa).strip():
                    linha_alvo = idx_linha
                    break

            if linha_alvo is None:
                raise ValueError(f"Massa '{id_massa}' não encontrada na aba '{nome_aba}'.")

            for chave, valor in outputs.items():
                nome_col = str(chave).strip()
                if nome_col not in cabecalhos:
                    nova_col = ws.max_column + 1
                    ws.cell(1, nova_col, value=nome_col)
                    cabecalhos[nome_col] = nova_col
                ws.cell(linha_alvo, cabecalhos[nome_col], value=str(valor))

            wb.save(caminho_planilha)
        finally:
            wb.close()


def gravar_resumo_execucao(
    caminho_planilha: str,
    id_massa: str,
    resultado: str,
    data_execucao: str,
    tempo_segundos: str,
    mensagem_erro: str = "",
    nome_aba: str = "Resumo",
) -> None:
    """Atualiza resultado, data, tempo e mensagem de erro na aba Resumo para a massa executada."""
    atualizacoes = {
        "resultado": resultado,
        "data_execucao": data_execucao,
        "tempo_segundos": f"{float(tempo_segundos):.2f}",
        "mensagem_erro": mensagem_erro,
    }
    gravar_outputs_da_massa(caminho_planilha, id_massa, atualizacoes, nome_aba=nome_aba)
