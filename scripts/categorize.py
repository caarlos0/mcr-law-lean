"""Deterministic topic categorization for Brazilian municipal legislation."""

from __future__ import annotations

import re
import unicodedata

# Ordered by specificity so more specific topics win over broad administrative phrasing.
TOPIC_RULES: list[tuple[str, str, re.Pattern[str]]] = [
    (
        "orcamento",
        "Orçamento e créditos",
        re.compile(
            r"\b("
            r"credito|creditos|orcament\w*|plano plurianual|ppa|ldo|loa|"
            r"diretrizes orcamentarias|suplementar|transposicao|remanejamento|"
            r"transferencia de recursos|abertura de credito|estima a receita|"
            r"fixa a despesa|operacao de credito|emprestimo|financiamento|"
            r"adiantamento|cartao corporativo|balanco|contas publicas"
            r")\b"
        ),
    ),
    (
        "patrimonio",
        "Patrimônio e imóveis",
        re.compile(
            r"\b("
            r"imovel|imoveis|doacao|doar|alienacao|alienar|permuta|desapropriacao|"
            r"aquisicao de (area|lote|imovel|terreno|veiculo|equipamento|bem)|"
            r"cessao de uso|comodato|direito real de uso|desafetacao|afetacao|"
            r"patrimonio publico|bens municipais|lote urbano|terreno|escritura|"
            r"venda de (lote|imovel|terreno|bens)|leilao|inserviveis"
            r")\b"
        ),
    ),
    (
        "convenios",
        "Convênios e subvenções",
        re.compile(
            r"\b("
            r"convenio|subvencao|auxilio financeiro|contribuicao financeira|"
            r"termo de fomento|termo de colaboracao|parceria|repassar|"
            r"repasse financeiro|consorcio|associacao|entidade|sindicato|"
            r"cooperativa|fundo municipal|terceiro setor|contribuicao mensal|"
            r"filiacao|anuidade"
            r")\b"
        ),
    ),
    (
        "servidores",
        "Servidores e gestão",
        re.compile(
            r"\b("
            r"vencimentos|remuneracao|salario|reajuste|revisao geral|"
            r"cargo|cargos|servidor|servidores|funcionar\w*|estatuto dos|"
            r"estrutura administrativa|organizacao administrativa|"
            r"secretaria municipal|subsidio|diaria|concurso|contratacao temporaria|"
            r"previdencia|aposentadoria|gratificacao|estagio|conselho municipal|"
            r"comissao|regime juridico|plano de carreira|quadro de pessoal|"
            r"licitacao|pregao|autarquia|fundacao municipal"
            r")\b"
        ),
    ),
    (
        "tributos",
        "Tributos e taxas",
        re.compile(
            r"\b("
            r"tribut\w*|imposto|iptu|iss|issqn|itbi|taxa|taxas|isencao|anistia|"
            r"refis|parcelamento de debitos|divida ativa|contribuicao de melhoria|"
            r"planta generica|planta de valores|aliquota|cobranca|tarifa|"
            r"nota fiscal|codigo tributario|arrecadacao|contribuinte|multa"
            r")\b"
        ),
    ),
    (
        "urbanismo",
        "Urbanismo e obras",
        re.compile(
            r"\b("
            r"plano diretor|zoneamento|loteamento|perimetro urbano|uso e ocupacao|"
            r"codigo de obras|codigo de posturas|pavimentacao|asfalt\w*|mobilidade|"
            r"transito|estacionamento|calcada|construcao|edificacao|"
            r"parcelamento do solo|sistema viario|transporte coletivo|sinalizacao|"
            r"iluminacao publica|regularizacao fundiaria|rotas acessiveis|"
            r"acessibilidade|via publica|logradouro|rua|avenida|praca|obra|obras|"
            r"telefonia|energia eletrica|agua potavel"
            r")\b"
        ),
    ),
    (
        "homenagens",
        "Denominação e honrarias",
        re.compile(
            r"\b("
            r"denomina\w*|utilidade publica|cidadao honorario|cidada honoraria|"
            r"titulo de|selo |dia municipal|semana municipal|calendario oficial|"
            r"feriado|homenagem|honra ao merito|simbolo|bandeira|brasao|hino|"
            r"eventos oficiais|comemorativ\w*"
            r")\b"
        ),
    ),
    (
        "saude_social",
        "Saúde e assistência",
        re.compile(
            r"\b("
            r"saude|hospital|sanitari\w*|vigilancia|medicament\w*|assistencia social|"
            r"idoso|crianca|adolescente|conselho tutelar|habitacao|habitacional|"
            r"moradia|deficiencia|pcd|autista|autismo|tdah|mulher|familia|"
            r"combate a dengue|vacin\w*|atendimento medico|farmacia|psicolog\w*|"
            r"vulnerabilidade|cesta basica|seguranca publica|guarda municipal"
            r")\b"
        ),
    ),
    (
        "educacao_cultura",
        "Educação, cultura e esporte",
        re.compile(
            r"\b("
            r"educacao|ensino|escola|escolas|creche|cmei|magisterio|professor\w*|"
            r"alfabetizacao|cultura|cultural|esporte|esportiv\w*|lazer|biblioteca|"
            r"turismo|patrimonio historico|bolsa de estudo|transporte escolar|"
            r"merenda|universidade|faculdade|teatro|museu|musica|banda"
            r")\b"
        ),
    ),
    (
        "ambiente_rural",
        "Meio ambiente e rural",
        re.compile(
            r"\b("
            r"meio ambiente|ambiental|arborizacao|residuo\w*|lixo|reciclagem|"
            r"saneamento|esgoto|drenagem|rural|rurais|agricultura|agropecuar\w*|"
            r"produtor rural|bacia|mata|fauna|flora|animal|animais|cemiterio|"
            r"estrada vicinal|estradas vicinais|agroindustria|horta"
            r")\b"
        ),
    ),
    (
        "economia",
        "Desenvolvimento econômico",
        re.compile(
            r"\b("
            r"industrial|industria|comercio|comercial|empresa|empresas|"
            r"empreendedor|incentivo fiscal|incentivos economicos|"
            r"parque industrial|distrito industrial|feira|feirante|microempresa|"
            r"desenvolvimento economico|emprego|renda|inovacao|tecnologia|"
            r"abatedouro|frigorifico|servico de inspecao"
            r")\b"
        ),
    ),
]

TOPIC_LABELS: dict[str, str] = {key: label for key, label, _ in TOPIC_RULES}
TOPIC_LABELS["outros"] = "Outros"


def _normalize(text: str) -> str:
    return (
        unicodedata.normalize("NFKD", (text or "").lower())
        .encode("ascii", "ignore")
        .decode("ascii")
    )


def categorize_law(ementa: str, text: str = "") -> str:
    """Return a single primary topic key for a municipal law.

    Matches against the ementa first; if the ementa is generic (e.g.
    "Altera dispositivos da Lei X"), falls back to the first 1,500 chars of text.
    """
    norm_ementa = _normalize(ementa)
    for key, _, rx in TOPIC_RULES:
        if rx.search(norm_ementa):
            return key

    if text:
        norm_head = _normalize(text[:1500])
        best_key = "outros"
        best_hits = 0
        for key, _, rx in TOPIC_RULES:
            hits = len(rx.findall(norm_head))
            if hits > best_hits:
                best_hits = hits
                best_key = key
        if best_hits >= 2:
            return best_key

    return "outros"
