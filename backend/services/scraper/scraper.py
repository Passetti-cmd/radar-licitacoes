"""
Scraper legado - mantido para compatibilidade
Use MultiPortalScraper para novas implementações
"""
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
import asyncio
from .pncp_scraper import PNCPScraper

async def buscar_licitacoes(keyword: str) -> list:
    """
    Função legada mantida para compatibilidade
    Agora usa o novo sistema multi-portal internamente
    """
    scraper = PNCPScraper()
    resultados = await scraper.search(keyword)
    
    # Converte para formato antigo para compatibilidade
    formato_antigo = []
    for r in resultados:
        formato_antigo.append({
            "titulo": r.get("titulo", ""),
            "idPNCP": r.get("id_externo", ""),
            "modalidade": r.get("modalidade", ""),
            "ultimaAtualizacao": str(r.get("date_posted", "")) if r.get("date_posted") else "",
            "orgao": r.get("orgao", ""),
            "local": f"{r.get('cidade', '')}/{r.get('estado', '')}",
            "objeto": r.get("objeto", "")
        })
    
    return formato_antigo

# Código antigo mantido abaixo para referência
async def _buscar_licitacoes_old(keyword: str) -> list:
    data = []
    browser = None  # Inicializamos a variável para garantir que possamos fechá-la no finally.
    
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)  # Lança o navegador sem interface
            page = await browser.new_page()
            
            # Acessa a página de editais e espera até que não haja mais requisições
            await page.goto("https://pncp.gov.br/app/editais", wait_until="networkidle")
            
            # Aguarda o campo de busca aparecer (timeout de 10s, ajustável se necessário)
            await page.wait_for_selector("#keyword", timeout=10000)
            
            # Preenche o campo de busca com a keyword desejada e envia a busca
            await page.fill("#keyword", keyword)
            await page.keyboard.press("Enter")
            
            # Aguarda alguns segundos para que os resultados sejam carregados
            await page.wait_for_timeout(5000)
            
            # Seleciona os cards de resultados (ajuste o seletor conforme a estrutura da página)
            cards = await page.query_selector_all("pncp-items-list > div > div")
            
            for card in cards:
                try:
                    link = await card.query_selector("a")
                    if not link:
                        continue

                    # Extração do título
                    titulo_el = await link.query_selector("div.col-md > div:nth-child(1) strong")
                    titulo = await titulo_el.inner_text() if titulo_el else ""

                    # Extração do ID PNCP
                    id_el = await link.query_selector("div.col-md > div:nth-child(2) span")
                    if id_el:
                        raw_id = await id_el.inner_text()
                        idPNCP = raw_id.replace("Id contratação PNCP:", "").strip()
                    else:
                        idPNCP = ""

                    # Extração de Modalidade e Última Atualização
                    mod_el = await link.query_selector("div.col-md > div:nth-child(3)")
                    modalidade = ""
                    ultimaAtualizacao = ""
                    if mod_el:
                        texto_mod = await mod_el.inner_text()
                        if "Modalidade da Contratação:" in texto_mod:
                            partes = texto_mod.split("Última Atualização:")
                            modalidade = partes[0].replace("Modalidade da Contratação:", "").strip()
                            if len(partes) > 1:
                                ultimaAtualizacao = partes[1].strip()

                    # Extração de Órgão e Local
                    org_local_el = await link.query_selector("div.col-md > div:nth-child(4)")
                    orgao = ""
                    local = ""
                    if org_local_el:
                        sub_divs = await org_local_el.query_selector_all("div")
                        if len(sub_divs) >= 2:
                            raw_orgao = await sub_divs[0].inner_text()
                            orgao = raw_orgao.replace("Órgão:", "").strip()
                            raw_local = await sub_divs[1].inner_text()
                            local = raw_local.replace("Local:", "").strip()

                    # Extração do Objeto
                    objeto_el = await link.query_selector("div.col-md > span")
                    if objeto_el:
                        raw_objeto = await objeto_el.inner_text()
                        objeto = raw_objeto.replace("Objeto:", "").strip()
                    else:
                        objeto = ""

                    # Armazena os dados extraídos
                    data.append({
                        "titulo": titulo,
                        "idPNCP": idPNCP,
                        "modalidade": modalidade,
                        "ultimaAtualizacao": ultimaAtualizacao,
                        "orgao": orgao,
                        "local": local,
                        "objeto": objeto
                    })

                except Exception as card_err:
                    print("Erro ao processar card:", card_err)

    except Exception as err:
        print("Erro geral no Playwright:", err)
    finally:
        if browser:
            await browser.close()
            
    return data

# Se desejar testar esse script de forma isolada, você pode usar o código abaixo:
if __name__ == "__main__":
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else "teste"
    results = asyncio.run(buscar_licitacoes(keyword))
    print("Resultados:", results)

#scrapper.py