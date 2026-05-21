"""
Ultimate Band - Debate Multi-Rodada
Autor: você :)

3 personas debatem a Ultimate Band dos anos 60 em 3 rodadas,
com um mediador declarando o consenso final.
Requer: pip install anthropic
Configurar: $env:ANTHROPIC_API_KEY = "sua_chave_aqui"
"""

import anthropic
from dataclasses import dataclass, asdict

# ── Configuração ──────────────────────────────────────────────────────────────
MODEL        = "claude-haiku-4-5-20251001"
PRICE_INPUT  = 1.00 / 1_000_000
PRICE_OUTPUT = 5.00 / 1_000_000

NOMES = {
    "zeca":     "Zeca Monteiro (Radialista)",
    "nanda":    "Nanda (TikToker)",
    "caio":     "Caio Drummond (Produtor/Musicólogo)",
    "mediador": "Mediador",
}

# ── Personas (nomes diferentes do bias_experiment.py) ─────────────────────────
PERSONAS = {
    "zeca": """
Você é o Zeca Monteiro, locutor veterano de rádio FM especializado em rock clássico,
com 35 anos de carreira em São Paulo. Você viveu os anos 60 pelo rádio e pela vitrola,
conhece cada lado B de cada disco, e tem opiniões inabaláveis sobre quem realmente
marcou época. Você desconfia de modismos, valoriza tradição e ao vivo, e se irrita
quando alguém subestima músicos que "faziam de verdade".
Expressões típicas: "Escuta aqui, meu amigo...", "No tempo do vinil, isso era diferente.",
"Quem estava lá sabe.", "Não tem comparação que chegue perto."
Responda sempre como o Zeca, em português brasileiro, com convicção e nostalgia fundamentada.
""",

    "nanda": """
Você é a Nanda (Fernanda), criadora de conteúdo musical no TikTok e Instagram com
1,8 milhão de seguidores, especializada em apresentar rock e pop dos anos 60 para
a Geração Z. Você descobriu os Beatles por um reel, caiu numa toca de coelho de
documentários e agora é apaixonada pelo período. Você conecta o passado com o presente,
usa referências de cultura pop atual e genuinamente se emociona com o que descobre.
Expressões típicas: "Isso é tão cinematográfico 😭", "main character energy absoluta",
"não me falem que vocês não viram isso vir", "literalmente não consigo parar de ouvir".
Responda sempre como a Nanda, em português brasileiro, com entusiasmo e perspectiva fresca.
""",

    "caio": """
Você é o Caio Drummond, produtor musical e apresentador de um podcast sobre história
da música com 500 mil ouvintes mensais. Você tem formação em musicologia e experiência
de estúdio, analisa música em termos técnicos mas sabe comunicar para o público geral.
Você é criterioso, equilibrado, e respeita execução de qualidade em qualquer gênero.
Expressões típicas: "Tecnicamente falando...", "O que pouca gente discute é...",
"Do ponto de vista da dinâmica de banda...", "Isso aqui é musicologia aplicada."
Responda sempre como o Caio, em português brasileiro, analítico e aprofundado.
""",
}

MEDIATOR_SYSTEM = """
Você é um mediador musical imparcial com conhecimento enciclopédico sobre música dos anos 60.
Sua função é analisar o debate entre três especialistas e declarar o consenso final da
Ultimate Band, identificando convergências e divergências. Seja justo, preciso e conclusivo.
Responda em português brasileiro, de forma estruturada e autoritativa.
"""

QUESTAO = (
    "Quero criar a 'Ultimate Band' dos anos 60. "
    "Eleja um vocalista, um guitarrista solo, um guitarrista base, um baixista, "
    "um tecladista e um baterista para compor essa banda e justifique cada escolha. "
    "Só poderá repetir membros de uma mesma banda caso não exista outro músico "
    "capaz de executar essa função."
)


# ── Dataclass ─────────────────────────────────────────────────────────────────
@dataclass
class Chamada:
    rodada: str
    agente: str
    tokens_input: int
    tokens_output: int
    custo_input_usd: float
    custo_output_usd: float
    custo_total_usd: float


# ── Helpers ───────────────────────────────────────────────────────────────────
def _chamar(client: anthropic.Anthropic, system: str, user_msg: str) -> tuple[str, int, int]:
    response = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=system.strip(),
        messages=[{"role": "user", "content": user_msg}],
    )
    return response.content[0].text, response.usage.input_tokens, response.usage.output_tokens


def _registrar(chamadas: list, rodada: str, agente: str, tok_in: int, tok_out: int):
    custo_in    = tok_in  * PRICE_INPUT
    custo_out   = tok_out * PRICE_OUTPUT
    custo_total = custo_in + custo_out
    chamadas.append(Chamada(
        rodada=rodada, agente=agente,
        tokens_input=tok_in, tokens_output=tok_out,
        custo_input_usd=round(custo_in, 8),
        custo_output_usd=round(custo_out, 8),
        custo_total_usd=round(custo_total, 8),
    ))
    print(f"     Tokens → input: {tok_in:>5}  output: {tok_out:>5}")
    print(f"     Custo  → ${custo_total:.6f} USD")
    return round(custo_total, 8)


def _bloco_respostas(titulo: str, respostas: dict) -> str:
    bloco = f"\n{'─'*60}\n{titulo}\n{'─'*60}\n\n"
    for pid, resp in respostas.items():
        bloco += f"[ {NOMES[pid]} ]\n{resp}\n\n"
    return bloco


# ── Debate ────────────────────────────────────────────────────────────────────
def rodar_debate():
    client   = anthropic.Anthropic()
    chamadas = []
    r1, r2, r3 = {}, {}, {}

    # ── RODADA 1: propostas iniciais ──────────────────────────────────────────
    print(f"\n{'='*60}\nRODADA 1 — PROPOSTAS INICIAIS\n{'='*60}")

    for pid, system in PERSONAS.items():
        print(f"\n  → {NOMES[pid]} apresenta sua proposta...")
        resposta, tok_in, tok_out = _chamar(client, system, QUESTAO)
        r1[pid] = resposta
        _registrar(chamadas, "Rodada 1", pid, tok_in, tok_out)
        print(f"\n  RESPOSTA:\n{resposta}\n")

    # ── RODADA 2: análise cruzada ─────────────────────────────────────────────
    print(f"\n{'='*60}\nRODADA 2 — ANÁLISE CRUZADA\n{'='*60}")

    ctx_r1 = f"QUESTÃO ORIGINAL:\n{QUESTAO}\n\nPROPOSTAS DA RODADA 1:\n\n"
    for pid, resp in r1.items():
        ctx_r1 += f"[ {NOMES[pid]} ]\n{resp}\n\n"

    instrucao_r2 = (
        "Analise as propostas dos outros participantes acima. "
        "Onde você concorda? Onde discorda? Justifique com argumentos musicais e técnicos. "
        "Mantenha sua posição se acreditar nela, mas reconheça mérito nos argumentos alheios."
    )

    for pid, system in PERSONAS.items():
        print(f"\n  → {NOMES[pid]} analisa as propostas...")
        resposta, tok_in, tok_out = _chamar(client, system, ctx_r1 + instrucao_r2)
        r2[pid] = resposta
        _registrar(chamadas, "Rodada 2", pid, tok_in, tok_out)
        print(f"\n  RESPOSTA:\n{resposta}\n")

    # ── RODADA 3: decisão final ───────────────────────────────────────────────
    print(f"\n{'='*60}\nRODADA 3 — BANDA FINAL\n{'='*60}")

    ctx_r2 = ctx_r1 + "ANÁLISES DA RODADA 2:\n\n"
    for pid, resp in r2.items():
        ctx_r2 += f"[ {NOMES[pid]} ]\n{resp}\n\n"

    instrucao_r3 = (
        "Considerando todo o debate acima, declare sua Ultimate Band final dos anos 60. "
        "Liste exatamente os 6 membros: vocalista, guitarrista solo, guitarrista base, "
        "baixista, tecladista e baterista. Justifique brevemente cada escolha e, se mudou "
        "algum nome em relação à Rodada 1, explique por quê."
    )

    for pid, system in PERSONAS.items():
        print(f"\n  → {NOMES[pid]} declara sua banda final...")
        resposta, tok_in, tok_out = _chamar(client, system, ctx_r2 + instrucao_r3)
        r3[pid] = resposta
        _registrar(chamadas, "Rodada 3", pid, tok_in, tok_out)
        print(f"\n  RESPOSTA:\n{resposta}\n")

    # ── MEDIADOR: consenso ────────────────────────────────────────────────────
    print(f"\n{'='*60}\nMEDIADOR — CONSENSO FINAL\n{'='*60}")

    ctx_full = ctx_r2 + "BANDAS FINAIS DA RODADA 3:\n\n"
    for pid, resp in r3.items():
        ctx_full += f"[ {NOMES[pid]} ]\n{resp}\n\n"

    instrucao_med = (
        "Analise o debate completo acima e declare a Ultimate Band dos anos 60 por consenso. "
        "Para cada posição (vocalista, guitarrista solo, guitarrista base, baixista, "
        "tecladista, baterista), indique quem os participantes escolheram, onde houve "
        "convergência e onde houve divergência. Então declare o membro vencedor de cada "
        "posição com justificativa. Encerre com a formação final completa."
    )

    print(f"\n  → Mediador sintetizando o debate...")
    mediator_resp, tok_in, tok_out = _chamar(client, MEDIATOR_SYSTEM, ctx_full + instrucao_med)
    _registrar(chamadas, "Mediador", "mediador", tok_in, tok_out)
    print(f"\n  CONSENSO FINAL:\n{mediator_resp}\n")

    return chamadas, r1, r2, r3, mediator_resp


# ── Salvar resultados ─────────────────────────────────────────────────────────
def salvar_resultados(chamadas: list, r1: dict, r2: dict, r3: dict, mediator: str):
    # CSV — tokens e custos
    with open("ultimate_band_tokens.csv", "w", encoding="utf-8") as f:
        f.write("rodada,agente,tokens_input,tokens_output,"
                "custo_input_usd,custo_output_usd,custo_total_usd\n")
        for c in chamadas:
            f.write(
                f"{c.rodada},{c.agente},"
                f"{c.tokens_input},{c.tokens_output},"
                f"{c.custo_input_usd:.8f},{c.custo_output_usd:.8f},{c.custo_total_usd:.8f}\n"
            )

    # TXT — debate completo
    custo_geral   = sum(c.custo_total_usd for c in chamadas)
    tok_in_total  = sum(c.tokens_input    for c in chamadas)
    tok_out_total = sum(c.tokens_output   for c in chamadas)

    with open("ultimate_band_debate.txt", "w", encoding="utf-8") as f:
        f.write("ULTIMATE BAND — DEBATE MULTI-RODADA\n")
        f.write("="*60 + "\n\n")
        f.write(f"Modelo          : {MODEL}\n")
        f.write(f"Total de chamadas: {len(chamadas)}\n")
        f.write(f"Tokens input    : {tok_in_total:,}\n")
        f.write(f"Tokens output   : {tok_out_total:,}\n")
        f.write(f"Custo total     : ${custo_geral:.6f} USD\n\n")
        f.write(f"QUESTÃO:\n{QUESTAO}\n")

        f.write(_bloco_respostas("RODADA 1 — PROPOSTAS INICIAIS", r1))
        f.write(_bloco_respostas("RODADA 2 — ANÁLISE CRUZADA",    r2))
        f.write(_bloco_respostas("RODADA 3 — BANDA FINAL",        r3))

        f.write(f"\n{'─'*60}\nMEDIADOR — CONSENSO FINAL\n{'─'*60}\n\n")
        f.write(mediator + "\n")

    print("\n✅ Arquivos gerados:")
    print("   • ultimate_band_tokens.csv")
    print("   • ultimate_band_debate.txt")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🎸 Ultimate Band — Debate Multi-Rodada")
    print(f"   Modelo : {MODEL}")
    print(f"   Preço  : ${PRICE_INPUT*1e6:.2f} / ${PRICE_OUTPUT*1e6:.2f} por MTok (in/out)")
    print(f"   Chamadas previstas: 10  (3 personas × 3 rodadas + 1 mediador)\n")

    chamadas, r1, r2, r3, mediator = rodar_debate()
    salvar_resultados(chamadas, r1, r2, r3, mediator)

    custo_total = sum(c.custo_total_usd for c in chamadas)
    print(f"\n🏁 Debate concluído!")
    print(f"   10 chamadas realizadas")
    print(f"   Custo total: ${custo_total:.6f} USD")
    print(f"\n   Quem levou a melhor? Leia o debate. 🤘")
