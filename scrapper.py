import asyncio
import re
import pandas as pd
import datetime
from playwright.async_api import async_playwright

PRODUCTOS_A_BUSCAR = ['Cuarto de Libra']

UBICACIONES = [
    {
        "zona": "Polanco, CDMX",
        "sucursales": {
            "Uber Eats": "https://www.ubereats.com/mx/store/mcdonalds-polanco/GMcH3w_vX4CtLxBPRICeWA",
            "Rappi": "https://www.rappi.com.mx/restaurantes/1923762729-mcdonalds",
            "DiDi Food": "https://www.didi-food.com/es-MX/food/store/5764607741411459137"
        }
    },
    {
        "zona": "Centro, Guadalajara",
        "sucursales": {
            "Uber Eats": "https://www.ubereats.com/mx/store/mcdonalds-plaza-alameda/tOjrhWQjRbKexSOpksYlxg", 
            "Rappi": "https://www.rappi.com.mx/restaurantes/1923209064-mcdonalds",
            "DiDi Food": "https://www.didi-food.com/es-MX/food/store/5764607741411459140"
        }
    }
]

async def extraer_datos(page, plataforma, url, zona_nombre):
    print(f"\n🚀 PROCESANDO: {plataforma} | ZONA: {zona_nombre}")
    
    data = {
        "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), 
        "zona": zona_nombre, "plataforma": plataforma, 
        "item": PRODUCTOS_A_BUSCAR[0], "precio_item": "N/A", "tiempo_entrega": "N/A",
        "disponibilidad": "Abierto", "status": "Failed"
    }

    try:
        # 1. JAMÁS USAR "networkidle". Usamos "domcontentloaded" para que no se cuelgue en Uber
        await page.goto(url, wait_until="domcontentloaded", timeout=40000)
        await asyncio.sleep(4)

        # 2. CERRAR CARTEL DE COOKIES (Como el de tu captura)
        try:
            btn_cookies = page.locator("button:has-text('Aceptar'), button:has-text('Accept')").first
            if await btn_cookies.is_visible(timeout=2000):
                await btn_cookies.click()
                await asyncio.sleep(1)
        except:
            pass

        # 3. FORZAR UBICACIÓN (Para que carguen los menús)
        print("🔄 Verificando bloqueos de ubicación...")
        try:
            await page.keyboard.press("Escape") # Cierra popups molestos
            input_ub = page.locator("input[placeholder*='dirección'], input[placeholder*='address'], input[placeholder*='Ingresa']").first
            if await input_ub.is_visible(timeout=3000):
                await input_ub.fill(zona_nombre)
                await asyncio.sleep(1.5)
                await page.keyboard.press("ArrowDown")
                await page.keyboard.press("Enter")
                await asyncio.sleep(4) # Esperamos que recargue el menú
            else:
                btn_listo = page.locator("button:has-text('Listo'), button:has-text('Confirmar'), button:has-text('Usar mi ubicación')").first
                if await btn_listo.is_visible(timeout=2000):
                    await btn_listo.click()
                    await asyncio.sleep(3)
        except:
            pass

        # 4. SCROLL BRUTO (Obliga a renderizar todo el HTML)
        for _ in range(4):
            await page.keyboard.press("PageDown")
            await asyncio.sleep(1)

        # 5. LECTURA BLINDADA DE PRECIO (El escudo contra "Context was destroyed")
        precio_limpio = "N/A"
        for intento in range(3): # Intenta 3 veces antes de rendirse
            try:
                precio_limpio = await page.evaluate('''() => {
                    let elementos = Array.from(document.querySelectorAll('div, li, span, a, h3'));
                    for(let el of elementos) {
                        let texto = el.innerText || "";
                        if(texto.toLowerCase().includes("cuarto de libra") && texto.includes('$')) {
                            let match = texto.match(/\\$\\s*(\\d+)(?:\\.\\d{2})?/);
                            // Filtro antibasura
                            if(match && parseInt(match[1]) > 80) {
                                return match[0].replace(' ', '');
                            }
                        }
                    }
                    return "N/A";
                }''')
                break # Si logró leer, rompe el loop y avanza
            except Exception as e:
                if "Execution context was destroyed" in str(e) or "Target page" in str(e):
                    print("⏳ La página recargó (SPA framework). Reintentando lectura...")
                    await asyncio.sleep(3)
                else:
                    break

        if precio_limpio != "N/A":
            data["precio_item"] = precio_limpio
            data["status"] = "Success"
            print(f"✅ PRECIO EXTRAÍDO: {precio_limpio}")
        else:
            print("❌ No se detectó precio válido.")

        # 6. LECTURA DE TIEMPO (Regex arreglado para que no agarre "1-min")
        try:
            tiempo_estimado = await page.evaluate('''() => {
                let match = document.body.innerText.match(/\\d{1,2}(?:\\s*(?:-|–|a)\\s*\\d{1,2})?\\s*min/i);
                return match ? match[0].toLowerCase() : "N/A";
            }''')
            if tiempo_estimado != "N/A":
                data["tiempo_entrega"] = tiempo_estimado
                print(f"⏱️ Tiempo detectado: {tiempo_estimado}")
        except:
            pass

    except Exception as e:
        print(f"❌ Error general: {str(e)}")

    return [data]

async def main():
    todas_las_filas = []
    async with async_playwright() as p:
        # Mantengo headless=False para que veas que no se traba más en Uber
        browser = await p.chromium.launch(headless=False, args=['--disable-blink-features=AutomationControlled']) 
        
        for ubicacion in UBICACIONES:
            print(f"\n" + "="*60)
            print(f"📍 UBICACIÓN: {ubicacion['zona']}")
            print("="*60)
            
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                locale="es-MX"
            )

            for plataforma, url in ubicacion["sucursales"].items():
                page = await context.new_page()
                res = await extraer_datos(page, plataforma, url, ubicacion["zona"])
                todas_las_filas.extend(res)
                await page.close()
                await asyncio.sleep(2) 

            await context.close()
        await browser.close()

    if todas_las_filas:
        df = pd.DataFrame(todas_las_filas)
        df.to_csv("datos_competencia.csv", index=False)
        print(f"\n📁 PROCESO FINALIZADO. CSV generado.")

if __name__ == "__main__":
    asyncio.run(main())