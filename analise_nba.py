"""
NBA - ANALISE DE DESEMPENHO (temporada 2024-25)
================================================

Abra no Spyder e aperte F5. Usa so pandas e matplotlib (ja vem no Anaconda).

ATENCAO SOBRE OS DADOS
Pontos, rebotes, assistencias e jogos foram conferidos no StatMuse.
Arremesso e defesa (FG%, 3P%, TS%, roubos, tocos, minutos) do Tatum foram
conferidos por completo; dos outros vieram de conhecimento previo e PODEM
conter erro de transcricao. Confira contra o Basketball Reference antes de
usar pra qualquer coisa seria.

DIFERENCA PRA VERSAO DO FUTEBOL
No Gremio a gente normalizou por 90 minutos (duracao de uma partida). Aqui
normalizamos por 36, que e a referencia da NBA pra um titular. A logica e
identica: comparar jogadores com tempos de quadra diferentes numa base justa.
"""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# =====================================================================
# 1. OS DADOS
# =====================================================================
# Le do CSV ao lado. Se nao achar, avisa (sem dados embutidos aqui porque
# sao 11 jogadores com muitas colunas; o CSV e a fonte unica).

CSV = Path(__file__).parent.parent / "dados" / "nba_2024_25.csv"

if not CSV.exists():
    raise SystemExit(f"CSV nao encontrado em {CSV}. Ele deveria estar na pasta dados/.")

df = pd.read_csv(CSV)
print(f"Dados lidos de {CSV.name}: {len(df)} jogadores\n")


# =====================================================================
# 2. NORMALIZACAO POR 36 MINUTOS
# =====================================================================
# Total por jogo ja embute quanto tempo o cara ficou em quadra. Um jogador
# de 29 minutos (Ja Morant) e um de 36 (Jokic) nao dao pra comparar direto:
# o segundo tem mais tempo pra acumular.
#
# A conta e uma regra de tres. Se ele faz X por jogo em M minutos, quanto
# faria em 36? Resposta: X / M * 36.
#
# Repare no efeito: jogadores de menos minutos "sobem" quando normalizados,
# porque a gente projeta a produção deles pra um tempo padrao.

for col in ["pontos", "rebotes", "assistencias", "roubos", "tocos"]:
    df[f"{col}_36"] = df[col] / df["minutos_pg"] * 36

df = df.sort_values("pontos_36", ascending=False).reset_index(drop=True)

print("=" * 78)
print("PONTOS POR 36 MINUTOS (ordena diferente de pontos por jogo)")
print("=" * 78)
print(
    df[["jogador", "minutos_pg", "pontos", "pontos_36"]]
    .round(1)
    .to_string(index=False)
)
print("\nRepare: quem joga menos minutos tende a subir no ranking por 36.")
print("Ex.: Ja Morant joga ~30 min, entao seus numeros por 36 sao 'inflados'.")


# =====================================================================
# 3. TRUE SHOOTING % - A EFICIENCIA HONESTA
# =====================================================================
# FG% comum trata um arremesso de 2, um de 3 e um lance livre como iguais.
# Nao sao. TS% junta tudo num numero so, com a formula:
#
#     TS% = PTS / (2 * (FGA + 0.44 * FTA))
#
# onde FGA sao tentativas de quadra e FTA de lance livre. O 0.44 e um ajuste
# empirico (nem todo lance livre gasta uma "posse" inteira). Nao precisamos
# recalcular aqui porque a coluna ts_pct ja traz o valor pronto, mas fica a
# formula pra voce entender o que ela mede: pontos por posse gasta arremessando.
#
# Um TS% acima de 60% e considerado elite. Abaixo de 54% costuma ser ineficiente
# pra um volume alto de arremessos.

print("\n" + "=" * 78)
print("EFICIENCIA (TS%) CONTRA VOLUME (pontos por jogo)")
print("=" * 78)
eficiencia = df.sort_values("ts_pct", ascending=False)
print(
    eficiencia[["jogador", "pontos", "ts_pct", "fg_pct", "fg3_pct"]]
    .to_string(index=False)
)


# =====================================================================
# 4. GRAFICO 1: pontos por 36 minutos
# =====================================================================

fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(df["jogador"], df["pontos_36"], color="#c9082a")
ax.invert_yaxis()
ax.set_xlabel("Pontos por 36 minutos")
ax.set_title("Producao de pontos normalizada (temporada 2024-25)")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.show()


# =====================================================================
# 5. GRAFICO 2: volume contra eficiencia
# =====================================================================
# Esse e o grafico que mais diz sobre um scorer. Eixo x = quantos pontos faz.
# Eixo y = quao eficiente e. O canto superior direito e onde moram os craques:
# muito volume E muita eficiencia. SGA e Jokic devem aparecer la.

fig, ax = plt.subplots(figsize=(10, 7))

cores_pos = {"G": "#1d428a", "F": "#c9082a", "C": "#f0a500"}
for pos, grupo in df.groupby("posicao"):
    ax.scatter(
        grupo["pontos"],
        grupo["ts_pct"],
        s=140,
        alpha=0.85,
        color=cores_pos.get(pos, "#888888"),
        label=pos,
    )

for _, r in df.iterrows():
    ax.annotate(
        r["jogador"].split()[-1],   # sobrenome, pra nao poluir
        (r["pontos"], r["ts_pct"]),
        textcoords="offset points",
        xytext=(6, 4),
        fontsize=9,
    )

# Linha de referencia: TS% 60% e o patamar de elite.
ax.axhline(60, color="gray", linestyle="--", alpha=0.5)
ax.text(df["pontos"].min(), 60.2, "TS% 60% (elite)", fontsize=8, color="gray")

ax.set_xlabel("Pontos por jogo (volume)")
ax.set_ylabel("True Shooting % (eficiencia)")
ax.set_title("Volume x Eficiencia - quem faz muito E bem")
ax.legend(title="Posicao")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# =====================================================================
# 6. RESUMO POR POSICAO
# =====================================================================

resumo = (
    df.groupby("posicao")
    .agg(
        jogadores=("jogador", "count"),
        pts_media=("pontos", "mean"),
        reb_media=("rebotes", "mean"),
        ast_media=("assistencias", "mean"),
        ts_media=("ts_pct", "mean"),
    )
    .round(1)
    .sort_values("pts_media", ascending=False)
)

print("\n" + "=" * 78)
print("MEDIAS POR POSICAO")
print("=" * 78)
print(resumo.to_string())
print("\nG = armador/ala-armador, F = ala/ala-pivo, C = pivo")
