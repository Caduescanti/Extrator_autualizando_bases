import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys 
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os 

CAMINHO_DRIVER = r"\\files\VPFinan\Seguranca\Vigilância Eletrônica\Robo\msedgedriver.exe" 
URL_LOGIN = "https://spa.checklistfacil.com.br/login?lang=pt-br"
URL_FILTRADA = "https://app.checklistfacil.com.br/evaluations?filter_id=64629&status%5B%5D=in_review&period=start&start_date=01%2F01%2F2024&end_date=31%2F12%2F2042&checklists%5B%5D=410122"
CAMINHO_SALVAR = r"\\files\VPFinan\Seguranca\Vigilância Eletrônica\dados lit"

USUARIO = "ryannbizerra"
SENHA = "Emp.2025"

def iniciar_automacao():
    if not os.path.exists(CAMINHO_SALVAR):
        os.makedirs(CAMINHO_SALVAR)

    options = Options()
    options.add_argument("--disable-gpu")
    options.add_experimental_option('excludeSwitches', ['enable-logging'])

    service = Service(CAMINHO_DRIVER)
    driver = webdriver.Edge(service=service, options=options)
    wait = WebDriverWait(driver, 30)
    
    lista_dados = []
    ids_processados = set()

    try:
        print(">>> LOGIN: Acessando sistema...")
        driver.get(URL_LOGIN)
        driver.maximize_window()
        
        wait.until(EC.element_to_be_clickable((By.NAME, "user-name"))).send_keys(USUARIO + Keys.ENTER)
        wait.until(EC.visibility_of_element_located((By.NAME, "user-password"))).send_keys(SENHA + Keys.ENTER)
        wait.until(lambda d: "login" not in d.current_url.lower())
        print(">>> LOGIN OK!")

        print(">>> PREPARAÇÃO: Ajustando visualização para 200 itens...")
        driver.get(URL_FILTRADA)
        time.sleep(6) 
        
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            seta = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "span[data-dropdown-target='#pagination-dropdown']")))
            driver.execute_script("arguments[0].click();", seta)
            opcao_200 = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(@class, 'mdc-list-item__text') and text()='200']")))
            driver.execute_script("arguments[0].click();", opcao_200)
            time.sleep(5)
        except:
            pass

        while True:
            linhas = driver.find_elements(By.XPATH, "//tr[@class='data-table__body']")
            if not linhas: break

            linha_alvo = None
            for idx, linha in enumerate(linhas):
                id_val = linha.get_attribute("data-id")
                if id_val and id_val not in ids_processados:
                    linha_alvo = linha
                    id_alvo = id_val # Guardamos o ID
                    ids_processados.add(id_val)
                    break
            
            if not linha_alvo: break

            unid_nome = linha_alvo.find_element(By.XPATH, ".//td[3]//span").text
            print(f">>> Coletando dados: {unid_nome} (ID: {id_alvo})")

            btn_lupa = linha_alvo.find_element(By.XPATH, ".//a[@title='Analisar avaliação']")
            aba_lista = driver.current_window_handle
            driver.execute_script("arguments[0].click();", btn_lupa)
            
            wait.until(lambda d: len(d.window_handles) > 1)
            driver.switch_to.window(driver.window_handles[-1])

            try:
                tipo_in = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input.multiselect-field-input")))
                tipo_s = (tipo_in.get_attribute("data-current-value") or "").upper()

                if any(x in tipo_s for x in ["ARROMBAMENTO", "ASSALTO", "FURTO"]):
                    time.sleep(3)
                    dt = driver.execute_script("return document.querySelector('input.qa-input-date').value")
                    hr = driver.execute_script("return document.querySelector('input[placeholder=\"__:__\"]').value")
                    ds = driver.execute_script("return document.querySelector('textarea.scale-text__textarea').value")
                    
                    lista_dados.append({
                        "ID": id_alvo, # <--- ID Adicionado aqui
                        "Unidade": unid_nome, 
                        "Tipo": tipo_s, 
                        "Data": dt, 
                        "Hora": hr, 
                        "Descricao": ds,
                        "Status": "", 
                        "Resposta": ""
                    })
                    print(f"--- {tipo_s} capturado com sucesso.")

                wait.until(EC.element_to_be_clickable((By.XPATH, "//mat-icon[contains(text(), 'menu')]"))).click()
                driver.execute_script("arguments[0].click();", wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Continuar depois')]"))))
                time.sleep(1)
                driver.execute_script("arguments[0].click();", wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(text(), 'Confirmar')]"))))

            except Exception as e_aba:
                print(f"!!! Erro ao coletar dados: {e_aba}")
            
            driver.close()
            driver.switch_to.window(aba_lista)

    finally:
        if lista_dados:
            arquivo_excel = os.path.join(CAMINHO_SALVAR, "coleta_checklist.xlsx")
            df = pd.DataFrame(lista_dados)
            writer = pd.ExcelWriter(arquivo_excel, engine='xlsxwriter')
            df.to_excel(writer, index=False, sheet_name='Analise')
            
            worksheet = writer.sheets['Analise']
            worksheet.set_column('A:A', 15) # ID
            worksheet.set_column('B:B', 30) # Unidade
            worksheet.set_column('C:C', 20) # Tipo
            worksheet.set_column('D:E', 12) # Data/Hora
            worksheet.set_column('F:F', 50) # Descrição
            worksheet.set_column('G:G', 15) # Status
            worksheet.set_column('H:H', 40) # Resposta
            
            # Filtro de Aprovar/Reprovar na coluna G (índice 6)
            worksheet.data_validation(1, 6, len(df), 6, {
                'validate': 'list',
                'source': ['Aprovar', 'Reprovar']
            })
            writer.close()
            print(f"\n>>> PLANILHA GERADA EM: {arquivo_excel}")

if __name__ == "__main__":
    iniciar_automacao()