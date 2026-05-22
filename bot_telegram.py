import requests
import time
import schedule
import random
import xml.etree.ElementTree as ET

TOKEN_TELEGRAM = "8993774989:AAEKgxBlXg69AfidFxSicm8_qs9aCwl6gKs"
CANAL_ID = "-1003943768489"

# Links já cadastrados manualmente
OFERTAS_MANUAIS = [
    "https://meli.la/2Yag5LS",
    "https://meli.la/26jbJF5",
    "https://meli.la/1Y1mPmu",
    "https://meli.la/15kBZ2h",
    "https://meli.la/2EbAuuV",
    "https://meli.la/1QQZqMX",
    "https://meli.la/2EP5SLX",
    "https://meli.la/1V3FiU4",
    "https://meli.la/32xjpdU",
    "https://meli.la/2SMwrXd",
    "https://meli.la/1gzLJFL",
    "https://meli.la/292tZPC",
    "https://meli.la/11qd1mZ",
    "https://meli.la/1iAfcoR",
    "https://meli.la/18Cfn4m",
    "https://meli.la/2ZEueAL",
    "https://meli.la/2sGNb5b",
    "https://meli.la/1anrVAW",
    "https://meli.la/2zgSXMS",
    "https://meli.la/2pxeeny",
    "https://meli.la/1R7NECS",
    "https://meli.la/2tPMoao",
    "https://meli.la/2dDU9iG",
    "https://meli.la/2BGTtHE",
    "https://meli.la/1pFT2oE",
    "https://meli.la/2yuf3n3",
    "https://meli.la/1Z6PWQN",
    "https://meli.la/1XJ8u8X",
    "https://meli.la/1K3gfS7",
    "https://meli.la/1FpGN8H",
    "https://meli.la/1zuPxUZ",
    "https://meli.la/1Q38qKc",
    "https://meli.la/1RdgPYD",
    "https://meli.la/1CxFLd3",
    "https://meli.la/2JgrH1G",
    "https://meli.la/1ugp1Mn",
    "https://meli.la/1xddpkD",
    "https://meli.la/2VKFV9f",
    "https://meli.la/1h5Q8gg",
    "https://meli.la/1MjkFFw",
    "https://meli.la/15YfCDf",
    "https://meli.la/2KFWbfY",
    "https://meli.la/2WEpdax",
    "https://meli.la/2Qg5hM1",
    "https://meli.la/1uZNmZi",
    "https://meli.la/2YicuY4",
    "https://meli.la/1yMTuDZ",
    "https://meli.la/2ifiXqF",
    "https://meli.la/2evqJoG",
    "https://meli.la/2xvgjRS",
    "https://meli.la/2C96V6z",
    "https://meli.la/2JYwAiM",
    "https://meli.la/2h6Zqj8",
    "https://meli.la/1MRz8BD",
    "https://meli.la/1YaY8yN",
    "https://meli.la/1aDAEzN",
    "https://meli.la/1D8jvq8",
    "https://meli.la/31ZsvHE",
    "https://meli.la/24JjeAS",
    "https://meli.la/1WgpjgN",
    "https://meli.la/2qobDqU",
    "https://meli.la/1EybigC",
]

# Busca produtos automaticamente via RSS
CATEGORIAS = [
    "smartphone",
    "notebook",
    "fone de ouvido",
    "smartwatch",
    "televisao",
    "geladeira",
    "air fryer",
    "perfume"
]

produtos_automaticos = []

def buscar_produtos_automatico():
    global produtos_automaticos
    novos = []
    for categoria in CATEGORIAS:
        try:
            url = f"https://lista.mercadolivre.com.br/{categoria.replace(' ', '-')}/_NoIndex_True#json"
            headers = {"User-Agent": "Mozilla/5.0"}
            r = requests.get(url, headers=headers, timeout=5)
            if r.status_code == 200:
                dados = r.json()
                resultados = dados.get("results", [])
                for item in resultados[:3]:
                    link = item.get("permalink", "")
                    if link and link not in novos:
                        novos.append(link)
        except:
            pass
    if novos:
        produtos_automaticos = novos
        print(f"🔄 {len(novos)} produtos novos encontrados automaticamente!")
    else:
        print("⚠️ Busca automática não retornou produtos, usando lista manual.")

def enviar_mensagem(texto):
    url = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}/sendMessage"
    dados = {
        "chat_id": CANAL_ID,
        "text": texto,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    resposta = requests.post(url, json=dados)
    return resposta.json()

FRASES = [
    "🔥 *OFERTA IMPERDÍVEL!*",
    "⚡ *PROMOÇÃO RELÂMPAGO!*",
    "🛒 *APROVEITE AGORA!*",
    "💥 *PREÇO INCRÍVEL!*",
    "🎯 *OFERTA DO DIA!*",
]

indice_atual = 0

def postar_proxima_oferta():
    global indice_atual, produtos_automaticos

    # Usa automáticos se disponível, senão usa manuais
    lista = produtos_automaticos if produtos_automaticos else OFERTAS_MANUAIS

    if indice_atual >= len(lista):
        random.shuffle(lista)
        indice_atual = 0
        print("🔄 Lista reiniciada!")

    link = lista[indice_atual]
    frase = random.choice(FRASES)
    mensagem = f"{frase}\n\n👉 [CLIQUE AQUI PARA COMPRAR]({link})\n\n⚡ Corre que é por tempo limitado!\n\n#oferta #mercadolivre #promoção"
    enviar_mensagem(mensagem)
    print(f"✅ Oferta {indice_atual + 1}/{len(lista)} enviada!")
    indice_atual += 1

# Agendamento
schedule.every().day.at("08:00").do(postar_proxima_oferta)
schedule.every().day.at("10:00").do(postar_proxima_oferta)
schedule.every().day.at("12:00").do(postar_proxima_oferta)
schedule.every().day.at("14:00").do(postar_proxima_oferta)
schedule.every().day.at("16:00").do(postar_proxima_oferta)
schedule.every().day.at("18:00").do(postar_proxima_oferta)
schedule.every().day.at("20:00").do(postar_proxima_oferta)
schedule.every().day.at("21:00").do(postar_proxima_oferta)

# Busca novos produtos todo dia às 7h
schedule.every().day.at("07:00").do(buscar_produtos_automatico)

print(f"🤖 Bot iniciado com {len(OFERTAS_MANUAIS)} ofertas manuais!")
print("🔄 Buscando produtos automaticamente todo dia às 07h!")
print("📅 Postando 8x por dia!")
print("⚠️ Deixe esse terminal aberto!")

# Testa agora
postar_proxima_oferta()

while True:
    schedule.run_pending()
    time.sleep(60)