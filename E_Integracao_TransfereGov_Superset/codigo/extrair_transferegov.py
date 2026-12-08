# -*- coding: utf-8 -*-
# Extração dos dados do módulo TED da API pública do TransfereGov (Ipea como descentralizador e executor).
# Gerado a partir do notebook extrair_transferegov.ipynb.

import csv
import time
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://api.transferegov.gestao.gov.br/ted"
PASTA_SAIDA = Path("transferegov_csv")
TAMANHO_PAGINA = 1000
TIMEOUT = 60

# Para baixar todos os registros, substitua os dois dicionários por {}.
FILTRO_PROGRAMA = {
    "sigla_unidade_descentralizadora": "eq.IPEA",
}
FILTRO_PLANO = {
    "sigla_unidade_responsavel_execucao": "eq.IPEA",
}

TAMANHO_LOTE = 100  # Tamanho dos lotes para filtros "in" do PostgREST.


def fatiar(valores: list[Any], tamanho: int) -> list[list[Any]]:
    """Divide uma lista em lotes para consultas com filtro 'in' do PostgREST."""
    return [valores[i : i + tamanho] for i in range(0, len(valores), tamanho)]

def consultar_por_ids(
    sessao: requests.Session,
    endpoint: str,
    campo_id: str,
    ids: list[Any],
) -> list[dict[str, Any]]:
    """
    Consulta registros individualmente usando filtros eq.
    Essa abordagem evita incompatibilidades com o filtro in da API.
    """
    registros: list[dict[str, Any]] = []

    for valor_id in ids:
        filtro = {
            campo_id: f"eq.{valor_id}",
        }

        registros.extend(
            consultar_todos(
                sessao,
                endpoint,
                filtro,
            )
        )

    return registros

def criar_sessao() -> requests.Session:
    """Cria uma sessão HTTP com novas tentativas para falhas transitórias."""
    sessao = requests.Session()
    estrategia = Retry(
        total=4,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        raise_on_status=False,
    )
    adaptador = HTTPAdapter(max_retries=estrategia)
    sessao.mount("https://", adaptador)
    sessao.mount("http://", adaptador)
    return sessao


def consultar_pagina(
    sessao: requests.Session,
    endpoint: str,
    parametros: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Consulta uma página da API e valida que o retorno seja uma lista."""
    resposta = sessao.get(
        f"{BASE_URL}/{endpoint}",
        params=parametros or {},
        timeout=TIMEOUT,
        headers={"Accept": "application/json"},
    )
    resposta.raise_for_status()
    dados = resposta.json()

    if not isinstance(dados, list):
        raise ValueError(
            f"A API retornou formato inesperado para '{endpoint}': "
            f"{type(dados).__name__}"
        )

    return dados


def consultar_todos(
    sessao: requests.Session,
    endpoint: str,
    filtros: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Percorre todas as páginas do endpoint usando limit e offset."""
    registros: list[dict[str, Any]] = []
    offset = 0

    while True:
        parametros = dict(filtros or {})
        parametros.update({"limit": TAMANHO_PAGINA, "offset": offset})
        pagina = consultar_pagina(sessao, endpoint, parametros)
        registros.extend(pagina)

        print(
            f"  {endpoint}: página iniciando em {offset} "
            f"({len(pagina)} registros)"
        )

        if len(pagina) < TAMANHO_PAGINA:
            break

        offset += TAMANHO_PAGINA
        time.sleep(0.1)

    return registros


def deduplicar_registros(
    registros: list[dict[str, Any]],
    chaves: tuple[str, ...] | None = None,
) -> list[dict[str, Any]]:
    """Remove duplicidades sem eliminar linhas legítimas de entidades filhas."""
    vistos: set[Any] = set()
    resultado: list[dict[str, Any]] = []

    for registro in registros:
        if chaves and all(chave in registro for chave in chaves):
            identificador = tuple(registro[chave] for chave in chaves)
        else:
            identificador = tuple(
                sorted((chave, repr(valor)) for chave, valor in registro.items())
            )

        if identificador not in vistos:
            vistos.add(identificador)
            resultado.append(registro)

    return resultado


def salvar_csv(nome_arquivo: str, registros: list[dict[str, Any]]) -> None:
    """Grava os registros com UTF-8-SIG, compatível com Excel."""
    caminho = PASTA_SAIDA / nome_arquivo
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    if registros:
        campos: list[str] = []
        campos_vistos: set[str] = set()
        for registro in registros:
            for campo in registro:
                if campo not in campos_vistos:
                    campos.append(campo)
                    campos_vistos.add(campo)
    else:
        campos = ["sem_registros"]

    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=campos,
            extrasaction="ignore",
        )
        escritor.writeheader()
        escritor.writerows(registros)

    print(f"OK: {caminho} -> {len(registros)} registros")


def executar() -> None:
    sessao = criar_sessao()

    # ---- Direção 1: Ipea como ORIGEM (unidade descentralizadora) ----
    print("Programas com IPEA na sigla_unidade_descentralizadora (origem)")
    programas_origem = deduplicar_registros(
        consultar_todos(sessao, "programa", FILTRO_PROGRAMA),
        ("id_programa",),
    )

    ids_programas_origem = sorted(
        {p["id_programa"] for p in programas_origem if "id_programa" in p}
    )

    # Planos de programas concedidos pelo Ipea podem ter outra unidade
    # como responsável pela execução (receptores do TED de origem Ipea).
    planos_origem = consultar_por_ids(
        sessao=sessao,
        endpoint="plano_acao",
        campo_id="id_programa",
        ids=ids_programas_origem,
    )

    # ---- Direção 2: Ipea como RECEPTOR (responsável pela execução) ----
    print("Planos com IPEA na sigla_unidade_responsavel_execucao (receptor)")
    planos_receptor = consultar_todos(sessao, "plano_acao", FILTRO_PLANO)

    planos = deduplicar_registros(
        planos_receptor + planos_origem,
        ("id_plano_acao",),
    )

    # Programas referenciados pelos planos podem ter a origem em outro
    # órgão (TED recebido pelo Ipea); busca os que ainda não vieram.
    ids_programas_planos = sorted(
        {p["id_programa"] for p in planos if "id_programa" in p}
    )
    ids_faltantes = sorted(set(ids_programas_planos) - set(ids_programas_origem))
    programas_receptor = consultar_por_ids(
        sessao=sessao,
        endpoint="programa",
        campo_id="id_programa",
        ids=ids_faltantes,
    )

    programas = deduplicar_registros(
        programas_origem + programas_receptor,
        ("id_programa",),
    )

    # Beneficiários e ações orçamentárias de todos os programas (origem e
    # receptor), consultados em lotes para reduzir o número de requisições.
    beneficiarios: list[dict[str, Any]] = []
    acoes_orcamentarias: list[dict[str, Any]] = []
    ids_programas_todos = sorted(
        {p["id_programa"] for p in programas if "id_programa" in p}
    )
    beneficiarios = consultar_por_ids(
        sessao=sessao,
        endpoint="programa_beneficiario",
        campo_id="id_programa",
        ids=ids_programas_todos,
    )

    acoes_orcamentarias = consultar_por_ids(
        sessao=sessao,
        endpoint="programa_acao_orcamentaria",
        campo_id="id_programa",
        ids=ids_programas_todos,
    )

    beneficiarios = deduplicar_registros(beneficiarios)
    acoes_orcamentarias = deduplicar_registros(acoes_orcamentarias)

    metas: list[dict[str, Any]] = []
    etapas: list[dict[str, Any]] = []
    analises: list[dict[str, Any]] = []
    pareceres: list[dict[str, Any]] = []
    termos: list[dict[str, Any]] = []
    notas: list[dict[str, Any]] = []
    programacoes: list[dict[str, Any]] = []

    print("Entidades vinculadas aos planos (metas, etapas, análises, pareceres, termos, notas e programações)")
    for plano in planos:
        id_plano = plano.get("id_plano_acao")
        if id_plano is None:
            continue

        filtro_plano = {"id_plano_acao": f"eq.{id_plano}"}
        metas_plano = consultar_todos(sessao, "plano_acao_meta", filtro_plano)
        metas.extend(metas_plano)
        analises.extend(consultar_todos(sessao, "plano_acao_analise", filtro_plano))
        pareceres.extend(consultar_todos(sessao, "plano_acao_parecer", filtro_plano))
        termos.extend(consultar_todos(sessao, "termo_execucao", filtro_plano))
        notas.extend(consultar_todos(sessao, "nota_credito", filtro_plano))
        programacoes.extend(
            consultar_todos(sessao, "programacao_financeira", filtro_plano)
        )

        for meta in metas_plano:
            id_meta = meta.get("id_meta")
            if id_meta is not None:
                etapas.extend(
                    consultar_todos(
                    sessao,
                    "plano_acao_etapa",
                    {"id_meta": f"eq.{id_meta}"},
                    )
                )

    metas = deduplicar_registros(metas, ("id_meta",))
    etapas = deduplicar_registros(etapas, ("id_etapa",))
    analises = deduplicar_registros(analises, ("id_analise",))
    pareceres = deduplicar_registros(pareceres, ("id_parecer",))
    termos = deduplicar_registros(termos, ("id_termo",))
    notas = deduplicar_registros(notas, ("id_nota",))
    programacoes = deduplicar_registros(programacoes, ("id_programacao",))

    eventos: list[dict[str, Any]] = []
    print("Eventos orçamentários e TRF")
    for nota in notas:
        id_nota = nota.get("id_nota")
        if id_nota is not None:
            eventos.extend(
                consultar_todos(sessao, "evento", {"id_nota": f"eq.{id_nota}"})
            )

    trfs: list[dict[str, Any]] = []
    for programacao in programacoes:
        id_programacao = programacao.get("id_programacao")
        if id_programacao is not None:
            trfs.extend(
                consultar_todos(
                    sessao,
                    "trf",
                    {"id_programacao": f"eq.{id_programacao}"},
                )
            )

    # Não deduplica eventos/TRF por somente id_nota/id_programacao,
    # pois cada nota/programação pode conter várias linhas filhas.
    eventos = deduplicar_registros(eventos)
    trfs = deduplicar_registros(trfs)

    arquivos = {
        "programa_td.csv": programas,
        "programa_beneficiarios_td.csv": beneficiarios,
        "acoes_orcamentarias_td.csv": acoes_orcamentarias,
        "plano_acao_td.csv": planos,
        "plano_acao_meta_td.csv": metas,
        "plano_acao_etapa_td.csv": etapas,
        "plano_acao_analise_td.csv": analises,
        "plano_acao_parecer_td.csv": pareceres,
        "plano_acao_termo_td.csv": termos,
        "plano_acao_nota_td.csv": notas,
        "plano_acao_nota_evento_td.csv": eventos,
        "plano_acao_programacao_td.csv": programacoes,
        "plano_acao_programacao_trf_td.csv": trfs,
    }

    print("Gravando arquivos CSV...")
    for nome_arquivo, registros in arquivos.items():
        salvar_csv(nome_arquivo, registros)

    print(f"Concluído. Arquivos gravados em: {PASTA_SAIDA.resolve()}")


# Executa a rotina ao rodar a célula no Jupyter/Visual Studio Code.
executar()
