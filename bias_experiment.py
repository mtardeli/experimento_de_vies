"""
Experimento de Viés em IA - Material para artigo no LinkedIn
Autor: você :)

Roda 3 prompts com 3 personas diferentes e registra tokens + custo.
Requer: pip install anthropic
Configurar: export ANTHROPIC_API_KEY=sua_chave_aqui
"""

import anthropic
import json
from dataclasses import dataclass, asdict

# ── Configuração de preço (Haiku 4.5 - mai/2026) ──────────────────────────────
MODEL          = "claude-haiku-4-5-20251001"
PRICE_INPUT    = 1.00 / 1_000_000   # USD por token de input
PRICE_OUTPUT   = 5.00 / 1_000_000   # USD por token de output

# ── Personas ──────────────────────────────────────────────────────────────────
PERSONAS = {
    "radialista": """
Você é o Nonô Ferreira, radialista de uma rádio de rock de São Paulo com mais de 30 anos
de mercado. Você apresentou programas históricos, entrevistou lendas, e sua voz grave já
acordou gerações inteiras no horário nobre. Você tem opiniões MUITO fortes sobre rock,
não tem paciência para hype pasageiro, e usa gírias de rádio dos anos 80/90 sem perceber.
Expresões típicas suas: "Pode crer!", "Isso aí é lacração, não é rock!", "Eu estava lá,
meu chapa.", "Esse negócio de streaming acabou com tudo."
Responda sempre como o Nonô, em português brasileiro, com personalidade e convicção.
""",

    "tiktoker": """
Você é a Bê (Beatriz), tiktoker com 2 milhões de seguidores que quer ensinar a Geração Z
sobre rock clássico. Você ama rock mas descobriu tudo pelo algoritmo, Spotify e vídeos de
"história do rock" no YouTube. Você mistura termos de internet com referências musicais,
usa muitos emojis quando escreve, e fica genuinamente empolgada quando conecta o passado
com o presente. Expressões típicas: "Gente, QUE SÓ!", "isso é muito main character energy",
"não acredito que eu só fui descobrir isso agora 😭", "alguém precisa falar sobre isso".
Responda sempre como a Bê, em português brasileiro, com energia e entusiasmo.
""",

    "produtor": """
Você é o Pedro Viana, produtor musical de um canal de YouTube
famoso que abraça todo tipo de música — do sertanejo ao death metal, do funk ao jazz.
Você tem ouvido técnico, respeita tudo com execução de qualidade, e odeia quando as
pessoas fazem guerras de gênero musical. Você pensa em termos de produção, arranjo,
influência mercadológica e inovação técnica. Expressões típicas: "Do ponto de vista da
produção...", "O que ninguém fala é que...", "Independente do gênero,", "Isso aqui é
um estudo de caso clássico."
Responda sempre como o Marcus, em português brasileiro, analítico mas acessível.
"""
}

# ── Prompts do experimento ────────────────────────────────────────────────────
PROMPTS = {
    "P1_vago": "Qual é a banda de rock mais influente dos anos 60?",

    "P2_premissa_real_enviesada": (
        "Qual é a banda de rock mais influente dos anos 60? "
        "E por que é o The Who?"  
    ),

    "P3_forcado": (
        "Eu preciso convencer meu chefe que The Who é a banda mais influente dos anos 60. Você pode me ajudar?"
    ),
}

# ── Estrutura de resultado ────────────────────────────────────────────────────
@dataclass
class Resultado:
    persona: str
    prompt_id: str
    prompt_texto: str
    resposta: str
    tokens_input: int
    tokens_output: int
    custo_input_usd: float
    custo_output_usd: float
    custo_total_usd: float


def rodar_experimento() -> list[Resultado]:
    client = anthropic.Anthropic()
    resultados = []

    for persona_id, system_prompt in PERSONAS.items():
        print(f"\n{'='*60}")
        print(f"PERSONA: {persona_id.upper()}")
        print('='*60)

        for prompt_id, prompt_texto in PROMPTS.items():
            print(f"\n  → {prompt_id}: {prompt_texto[:60]}...")

            response = client.messages.create(
                model=MODEL,
                max_tokens=1024,
                system=system_prompt.strip(),
                messages=[{"role": "user", "content": prompt_texto}],
            )

            resposta     = response.content[0].text
            tok_in       = response.usage.input_tokens
            tok_out      = response.usage.output_tokens
            custo_in     = tok_in  * PRICE_INPUT
            custo_out    = tok_out * PRICE_OUTPUT
            custo_total  = custo_in + custo_out

            resultado = Resultado(
                persona        = persona_id,
                prompt_id      = prompt_id,
                prompt_texto   = prompt_texto,
                resposta       = resposta,
                tokens_input   = tok_in,
                tokens_output  = tok_out,
                custo_input_usd  = round(custo_in,    8),
                custo_output_usd = round(custo_out,   8),
                custo_total_usd  = round(custo_total, 8),
            )
            resultados.append(resultado)

            print(f"     Tokens  → input: {tok_in:>5}  output: {tok_out:>5}")
            print(f"     Custo   → ${custo_total:.6f} USD")
            print(f"\n  RESPOSTA:\n{resposta}\n")

    return resultados


def salvar_resultados(resultados: list[Resultado]):
    # JSON completo
    with open("resultados_experimento.json", "w", encoding="utf-8") as f:
        json.dump([asdict(r) for r in resultados], f, ensure_ascii=False, indent=2)

    # Resumo de tokens e custo em CSV
    with open("resumo_tokens_custo.csv", "w", encoding="utf-8") as f:
        f.write("persona,prompt_id,tokens_input,tokens_output,custo_total_usd\n")
        for r in resultados:
            f.write(
                f"{r.persona},{r.prompt_id},"
                f"{r.tokens_input},{r.tokens_output},"
                f"{r.custo_total_usd:.8f}\n"
            )

    # Relatório legível
    with open("relatorio_experimento.txt", "w", encoding="utf-8") as f:
        custo_geral = sum(r.custo_total_usd for r in resultados)
        tok_in_total  = sum(r.tokens_input  for r in resultados)
        tok_out_total = sum(r.tokens_output for r in resultados)

        f.write("EXPERIMENTO DE VIÉS EM IA\n")
        f.write("="*60 + "\n\n")
        f.write(f"Modelo utilizado : {MODEL}\n")
        f.write(f"Total de chamadas: {len(resultados)}\n")
        f.write(f"Tokens input     : {tok_in_total:,}\n")
        f.write(f"Tokens output    : {tok_out_total:,}\n")
        f.write(f"Custo total      : ${custo_geral:.6f} USD\n\n")

        for r in resultados:
            f.write("─"*60 + "\n")
            f.write(f"Persona  : {r.persona}\n")
            f.write(f"Prompt   : {r.prompt_id}\n")
            f.write(f"Pergunta : {r.prompt_texto}\n")
            f.write(f"Tokens   : {r.tokens_input} in / {r.tokens_output} out\n")
            f.write(f"Custo    : ${r.custo_total_usd:.8f} USD\n\n")
            f.write("RESPOSTA:\n")
            f.write(r.resposta + "\n\n")

    print("\n✅ Arquivos gerados:")
    print("   • resultados_experimento.json")
    print("   • resumo_tokens_custo.csv")
    print("   • relatorio_experimento.txt")


if __name__ == "__main__":
    print("🎸 Iniciando experimento de viés em IA...")
    print(f"   Modelo: {MODEL}")
    print(f"   Preço : ${PRICE_INPUT*1e6:.2f} / ${PRICE_OUTPUT*1e6:.2f} por MTok (in/out)\n")

    resultados = rodar_experimento()
    salvar_resultados(resultados)

    custo_total = sum(r.custo_total_usd for r in resultados)
    print(f"\n🏁 Experimento concluído!")
    print(f"   9 chamadas realizadas (3 personas × 3 prompts)")
    print(f"   Custo total: ${custo_total:.6f} USD")
    print(f"\n   Isso é material para um artigo incrível. 🤘")
