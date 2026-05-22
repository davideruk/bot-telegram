import requests
import time
import schedule
import random

TOKEN_TELEGRAM = "8993774989:AAEKgxBlXg69AfidFxSicm8_qs9aCwl6gKs"
CANAL_ID = "-1003943768489"

# Links manuais como backup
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

ofertas_automaticas = []

def buscar_ofertas_promobit():
    global ofertas_automaticas
    try:
        url = "https://api.promobit.com.br/v1/offers?limit=50&sort=hot"
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            dados = r.json()
            ofertas = dados.get("data", [])
            novos = []
            for o in ofertas:
                link = o.get("url", "")
                if "mercadolivre" in link or "meli" in link:
                    novos.append({
                        "nome": o.get("title", "Oferta imperdível"),
                        "preco": o.get("price", 0),
                        "link": link
                    })
            if novos:
                ofertas_automaticas = novos
                print(f"✅ {len(novos)} ofertas novas do Promobit!")
                return True
    except Exception as e:
        print(f"Promobit erro: {e}")

    # Tenta Pelando
    try:
        url = "https://www.pelando.com.br/api/graphql"
        payload = {
            "query": """
            {
              hotDeals(limit: 20) {
                title
                price
                url
              }
            }
            """
        }
        r = requests.post(url, json=payload, timeout=10)
        if r.status_code == 200:
            dados = r.json()
            deals = dados.get("data", {}).get("hotDeals", [])
            novos = []
            for d in deals:
                link = d.get("url", "")
                if link:
                    novos.append({
                        "nome": d.get("title", "Oferta imperdível"),
                        "preco": d.get("price", 0),
                        "link": link
                    })
            if novos:
                ofertas_automaticas = novos
                print(f"✅ {len(novos)} ofertas novas do Pelando!")
                return True
    except Exception as e:
        print(f"Pelando erro: {e}")

    print("⚠️ Usando ofertas manuais!")
    return False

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
    global indice_atual, ofertas_automaticas

    if ofertas_automaticas:
        lista = ofertas_automaticas
        oferta = lista[indice_atual % len(lista)]
        nome = oferta["nome"]
        preco = oferta["preco"]
        link = oferta["link"]
        preco_txt = f"R$ {preco:.2f}" if preco else "Preço especial!"
        mensagem = f"{random.choice(FRASES)}\n\n🛒 *{nome}*\n\n💰 {preco_txt}\n\n👉 [COMPRAR AGORA]({link})\n\n#oferta #mercadolivre #promoção"
    else:
        lista = OFERTAS_MANUAIS
        link = lista[indice_atual % len(lista)]
        mensagem = f"{random.choice(FRASES)}\n\n👉 [CLIQUE AQUI PARA COMPRAR]({link})\n\n⚡ Corre que é por tempo limitado!\n\n#oferta #mercadolivre #promoção"

    enviar_mensagem(mensagem)
    print(f"✅ Oferta {indice_atual + 1} enviada!")
    indice_atual += 1

# Busca ofertas novas a cada 6 horas
schedule.every(6).hours.do(buscar_ofertas_promobit)

# Posta 8x por dia
schedule.every().day.at("08:00").do(postar_proxima_oferta)
schedule.every().day.at("10:00").do(postar_proxima_oferta)
schedule.every().day.at("12:00").do(postar_proxima_oferta)
schedule.every().day.at("14:00").do(postar_proxima_oferta)
schedule.every().day.at("16:00").do(postar_proxima_oferta)
schedule.every().day.at("18:00").do(postar_proxima_oferta)
schedule.every().day.at("20:00").do(postar_proxima_oferta)
schedule.every().day.at("21:00").do(postar_proxima_oferta)

print("🤖 Bot iniciado!")
print("🔄 Buscando ofertas automaticamente a cada 6 horas!")
print("📅 Postando 8x por dia!")

# Busca agora e posta primeira oferta
buscar_ofertas_promobit()
postar_proxima_oferta()

while True:
    schedule.run_pending()
    time.sleep(60)