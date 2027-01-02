"""Biblioteca Python pura para leitura, escrita e padronização visual da planilha multi-abas.

Estrutura esperada da planilha (.xlsx):
- Aba 'Resumo': controlador de execução (id_massa, executar, nome_cenario, tags, resultado,
  data_execucao, tempo_segundos, mensagem_erro)
- Aba 'Ambiente': pares chave/valor com configurações de ambiente
- Aba 'URLs': pares chave/valor com URLs do sistema
- Aba 'Parametros': inputs por id_massa + colunas dinâmicas de outputs gravadas após a execução

Padronização visual semântica:
- Inputs (Parametros / DataDriver): Azul escuro (#1F4E78)
- Outputs dinâmicos e auditoria (out_*, resultado, data_execucao, tempo_segundos, mensagem_erro): Verde escuro (#217346)
- Resumo / Controle de cenários: Laranja escuro (#C55A11)
- Ambiente (configurações técnicas): Roxo/Índigo (#4B3B8F)
- URLs (rotas/endpoints): Azul-petróleo / Teal (#0F766E)
- Metadados DataDriver (*** Test Cases ***, [Tags]): Cinza-ardósia (#334155)

Segurança para execução paralela (pabot):
- Todas as operações de cópia e escrita usam FileLock (.lock) para evitar corrupção do .xlsx.
- Quando rodando sob pabot (PABOTEXECUTIONPOOLID presente), um marcador .run_id baseado no PID
  do processo pai (ppid) garante que apenas o 1º worker copie a planilha limpa por execução.
"""

from collections.abc import Callable
import os
from pathlib import Path
import shutil
from typing import Any

from filelock import FileLock
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

# Paleta semântica padronizada (hex RGB sem '#')
COR_INPUT_HEADER = "1F4E78"
COR_INPUT_ZEBRA = "F4F7FB"

COR_OUTPUT_HEADER = "217346"
COR_OUTPUT_ZEBRA = "F2FAF5"

COR_RESUMO_HEADER = "C55A11"
COR_RESUMO_ZEBRA = "FDF6F0"

COR_AMBIENTE_HEADER = "4B3B8F"
COR_AMBIENTE_ZEBRA = "F5F3FF"

COR_URLS_HEADER = "0F766E"
COR_URLS_ZEBRA = "F0FDFA"

COR_META_HEADER = "334155"
COR_META_ZEBRA = "F8FAFC"

COR_BRANCO = "FFFFFF"
COR_TEXTO_PADRAO = "1F2937"
COR_BORDA = "D0D7DE"

ALTURA_CABECALHO = 28
ALTURA_LINHA_DADOS = 22
LARGURA_MIN_COLUNA = 14
LARGURA_MAX_COLUNA = 62
FOLGA_LARGURA_COLUNA = 5

COLUNAS_AUDITORIA_RESUMO = frozenset({"resultado", "data_execucao", "tempo_segundos", "mensagem_erro"})
COLUNAS_CENTRALIZADAS = frozenset({
    "id_massa",
    "executar",
    "resultado",
    "data_execucao",
    "tempo_segundos",
    "ordenacao",
    "cep",
    "out_qtd_itens",
    "out_ordenacao",
})
COLUNAS_META_DATADRIVER = frozenset({"*** test cases ***", "[tags]", "[documentation]"})

ESTILOS_STATUS: dict[str, tuple[str, str]] = {
    "PASS": ("DCFCE7", "166534"),
    "FAIL": ("FEE2E2", "991B1B"),
    "SKIP": ("FEF3C7", "92400E"),
    "IGNORADO": ("FEF3C7", "92400E"),
}

ESTILOS_EXECUTAR: dict[str, tuple[str, str]] = {
    "SIM": ("DBEAFE", "1E40AF"),
    "NAO": ("F1F5F9", "64748B"),
}


def _borda_padrao() -> Border:
    lado = Side(style="thin", color=COR_BORDA)
    return Border(left=lado, right=lado, top=lado, bottom=lado)


def _fill_solido(cor_hex: str) -> PatternFill:
    return PatternFill(start_color=cor_hex, end_color=cor_hex, fill_type="solid")


def _cor_coluna_resumo(nome_col: str) -> tuple[str, str]:
    if nome_col.strip().lower() in COLUNAS_AUDITORIA_RESUMO:
        return COR_OUTPUT_HEADER, COR_OUTPUT_ZEBRA
    return COR_RESUMO_HEADER, COR_RESUMO_ZEBRA


def _cor_coluna_parametros(nome_col: str) -> tuple[str, str]:
    if nome_col.strip().lower().startswith("out_"):
        return COR_OUTPUT_HEADER, COR_OUTPUT_ZEBRA
    return COR_INPUT_HEADER, COR_INPUT_ZEBRA


def _cor_coluna_datadriver(nome_col: str) -> tuple[str, str]:
    if nome_col.strip().lower() in COLUNAS_META_DATADRIVER:
        return COR_META_HEADER, COR_META_ZEBRA
    return COR_INPUT_HEADER, COR_INPUT_ZEBRA


def _estilizar_cabecalho(ws: Worksheet, col_idx: int, cor_fundo: str) -> None:
    celula = ws.cell(1, col_idx)
    celula.font = Font(name="Calibri", size=11, bold=True, color=COR_BRANCO)
    celula.fill = _fill_solido(cor_fundo)
    celula.border = _borda_padrao()
    celula.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = ALTURA_CABECALHO


def _estilizar_celula_dados(
    ws: Worksheet,
    row_idx: int,
    col_idx: int,
    nome_col: str,
    cor_zebra: str,
) -> None:
    celula = ws.cell(row_idx, col_idx)
    nome_norm = nome_col.strip().lower()
    valor_str = "" if celula.value is None else str(celula.value).strip()
    valor_upper = valor_str.upper()

    eh_centralizada = nome_norm in COLUNAS_CENTRALIZADAS
    quebrar_linha = len(valor_str) > 55 or "\n" in valor_str

    celula.border = _borda_padrao()
    celula.alignment = Alignment(
        horizontal="center" if eh_centralizada else "left",
        vertical="center",
        wrap_text=quebrar_linha,
    )

    if nome_norm == "resultado" and valor_upper in ESTILOS_STATUS:
        fundo, texto = ESTILOS_STATUS[valor_upper]
        celula.fill = _fill_solido(fundo)
        celula.font = Font(name="Calibri", size=11, bold=True, color=texto)
    elif nome_norm == "executar" and valor_upper in ESTILOS_EXECUTAR:
        fundo, texto = ESTILOS_EXECUTAR[valor_upper]
        celula.fill = _fill_solido(fundo)
        celula.font = Font(name="Calibri", size=11, bold=True, color=texto)
    else:
        fundo = cor_zebra if row_idx % 2 == 1 else COR_BRANCO
        celula.fill = _fill_solido(fundo)
        celula.font = Font(name="Calibri", size=11, bold=False, color=COR_TEXTO_PADRAO)

    altura_atual = ws.row_dimensions[row_idx].height
    if altura_atual is None or altura_atual < ALTURA_LINHA_DADOS:
        ws.row_dimensions[row_idx].height = ALTURA_LINHA_DADOS


def _ajustar_largura_coluna(ws: Worksheet, col_idx: int) -> None:
    """Ajusta a largura de uma coluna com base no maior conteúdo (cabeçalho ou dados)."""
    maior_len = 0
    for row_idx in range(1, ws.max_row + 1):
        valor = ws.cell(row_idx, col_idx).value
        if valor is not None:
            linhas = str(valor).splitlines() or [""]
            comprimento = max(len(linha) for linha in linhas)
            if comprimento > maior_len:
                maior_len = comprimento

    largura = max(LARGURA_MIN_COLUNA, min(maior_len + FOLGA_LARGURA_COLUNA, LARGURA_MAX_COLUNA))
    letra = get_column_letter(col_idx)
    ws.column_dimensions[letra].width = float(largura)


def _estilizar_aba(
    ws: Worksheet,
    resolvedor_cores: Callable[[str], tuple[str, str]],
    cor_aba: str,
    freeze_panes: str = "A2",
) -> None:
    """Aplica cabeçalho semântico, bordas, zebra, congelamento de painel e auto-ajuste na aba."""
    ws.sheet_properties.tabColor = cor_aba
    ws.freeze_panes = freeze_panes

    for col_idx in range(1, ws.max_column + 1):
        valor_cab = ws.cell(1, col_idx).value
        if valor_cab is None or str(valor_cab).strip() == "":
            continue
        nome_col = str(valor_cab).strip()
        cor_header, cor_zebra = resolvedor_cores(nome_col)
        _estilizar_cabecalho(ws, col_idx, cor_header)
        for row_idx in range(2, ws.max_row + 1):
            _estilizar_celula_dados(ws, row_idx, col_idx, nome_col, cor_zebra)
        _ajustar_largura_coluna(ws, col_idx)


def formatar_planilha_massas(caminho_planilha: str | Path) -> None:
    """Padroniza visualmente todas as abas da planilha multi-abas (Resumo, Ambiente, URLs, Parametros)."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha)
        try:
            configuracoes = {
                "Resumo": (_cor_coluna_resumo, COR_RESUMO_HEADER, "B2"),
                "Ambiente": (lambda _col: (COR_AMBIENTE_HEADER, COR_AMBIENTE_ZEBRA), COR_AMBIENTE_HEADER, "A2"),
                "URLs": (lambda _col: (COR_URLS_HEADER, COR_URLS_ZEBRA), COR_URLS_HEADER, "A2"),
                "Parametros": (_cor_coluna_parametros, COR_INPUT_HEADER, "B2"),
            }
            for nome_aba in wb.sheetnames:
                ws = wb[nome_aba]
                resolvedor, cor_aba, freeze = configuracoes.get(
                    nome_aba,
                    (_cor_coluna_parametros, COR_INPUT_HEADER, "A2"),
                )
                _estilizar_aba(ws, resolvedor, cor_aba, freeze_panes=freeze)
            wb.save(caminho_planilha)
        finally:
            wb.close()


def formatar_planilha_datadriver(caminho_planilha: str | Path) -> None:
    """Padroniza visualmente planilhas de massa do DataDriver (ex.: login_invalido.xlsx)."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha)
        try:
            for nome_aba in wb.sheetnames:
                ws = wb[nome_aba]
                _estilizar_aba(ws, _cor_coluna_datadriver, COR_INPUT_HEADER, freeze_panes="A2")
            wb.save(caminho_planilha)
        finally:
            wb.close()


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


def listar_massas_para_executar(caminho_planilha: str, nome_aba: str = "Resumo") -> list[dict[str, Any]]:
    """Retorna todas as linhas da aba Resumo marcadas com executar=SIM como lista de dicionários."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha, data_only=True)
        try:
            ws = wb[nome_aba]
            cabecalhos = [str(cell.value).strip() for cell in ws[1] if cell.value is not None]
            massas: list[dict[str, Any]] = []
            for idx_linha in range(2, ws.max_row + 1):
                linha: dict[str, Any] = {
                    cabecalhos[col - 1]: ("" if ws.cell(idx_linha, col).value is None else str(ws.cell(idx_linha, col).value).strip())
                    for col in range(1, len(cabecalhos) + 1)
                }
                if str(linha.get("executar", "")).upper() == "SIM" and linha.get("id_massa"):
                    linha["_linha_resumo"] = idx_linha
                    tags_raw = str(linha.get("tags", ""))
                    linha["tags_lista"] = [t.strip() for t in tags_raw.split(",") if t.strip()]
                    massas.append(linha)
            return massas
        finally:
            wb.close()


def ler_inputs_da_massa(caminho_planilha: str, id_massa: str, nome_aba: str = "Parametros") -> dict[str, Any]:
    """Lê todos os inputs de uma massa específica (pelo id_massa) na aba Parametros em um dicionário."""
    with _lock_planilha(caminho_planilha):
        wb = openpyxl.load_workbook(caminho_planilha, data_only=True)
        try:
            ws = wb[nome_aba]
            cabecalhos = [str(cell.value).strip() for cell in ws[1] if cell.value is not None]
            for idx_linha in range(2, ws.max_row + 1):
                valor_id = ws.cell(idx_linha, 1).value
                if valor_id is not None and str(valor_id).strip() == id_massa.strip():
                    dados: dict[str, Any] = {
                        cabecalhos[col - 1]: ("" if ws.cell(idx_linha, col).value is None else str(ws.cell(idx_linha, col).value).strip())
                        for col in range(1, len(cabecalhos) + 1)
                    }
                    dados["_linha_parametros"] = idx_linha
                    return dados
            raise ValueError(f"Massa '{id_massa}' não encontrada na aba '{nome_aba}'.")
        finally:
            wb.close()


def gravar_outputs_da_massa(
    caminho_planilha: str,
    id_massa: str,
    outputs: dict[str, Any],
    nome_aba: str = "Parametros",
) -> None:
    """Grava uma quantidade variável de outputs (2, 5, 16...) na linha da massa de forma thread/process-safe.

    Cada chave do dicionário outputs vira uma coluna estilizada (verde) na aba alvo.
    Se a coluna ainda não existir no cabeçalho, ela é criada automaticamente já com
    cabeçalho formatado, bordas/zebra em todas as linhas e largura autoajustada.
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
                if str(ws.cell(idx_linha, 1).value or "").strip() == id_massa.strip():
                    linha_alvo = idx_linha
                    break

            if linha_alvo is None:
                raise ValueError(f"Massa '{id_massa}' não encontrada na aba '{nome_aba}'.")

            for chave, valor in outputs.items():
                nome_col = str(chave).strip()
                eh_nova_coluna = nome_col not in cabecalhos
                if eh_nova_coluna:
                    col_idx = ws.max_column + 1
                    ws.cell(1, col_idx, value=nome_col)
                    cabecalhos[nome_col] = col_idx
                    _estilizar_cabecalho(ws, col_idx, COR_OUTPUT_HEADER)
                    for row_idx in range(2, ws.max_row + 1):
                        _estilizar_celula_dados(ws, row_idx, col_idx, nome_col, COR_OUTPUT_ZEBRA)
                else:
                    col_idx = cabecalhos[nome_col]

                ws.cell(linha_alvo, col_idx, value=str(valor))
                _estilizar_cabecalho(ws, col_idx, COR_OUTPUT_HEADER)
                _estilizar_celula_dados(ws, linha_alvo, col_idx, nome_col, COR_OUTPUT_ZEBRA)
                _ajustar_largura_coluna(ws, col_idx)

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
    """Atualiza resultado, data, tempo e mensagem de erro na aba Resumo com destaque visual de status."""
    atualizacoes = {
        "resultado": resultado,
        "data_execucao": data_execucao,
        "tempo_segundos": f"{float(tempo_segundos):.2f}",
        "mensagem_erro": mensagem_erro,
    }
    gravar_outputs_da_massa(caminho_planilha, id_massa, atualizacoes, nome_aba=nome_aba)
