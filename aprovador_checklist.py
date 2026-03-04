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
CAMINHO_EXCEL = r"\\files\VPFinan\Seguranca\Vigilância Eletrônica\dados lit\coleta_checklist.xlsx"

USUARIO = "ryannbizerra"
SENHA = "Emp.2025"

def iniciar_automacao_aprovacao():
    if not os.path.exists(CAMINHO_EXCEL):
        print("!!! ARQUIVO NÃO ENCONTRADO. Rode o extrator primeiro.")
        return

    print(">>> Lendo planilha de decisões...")
    df = pd.read_excel(CAMINHO_EXCEL)
    df['ID'] = df['ID'].astype(str).str.strip() # Garante que o ID é texto puro
    df['Status'] = df['Status'].fillna('').astype(str).str.strip().str.upper() 
    df['Resposta'] = df['Resposta'].fillna('').astype(str)
    
    # Transforma em dicionário usando o ID como chave (à prova de falhas)
    decisoes = df.set_index('ID').to_dict('index')

    options = Options()
    options.add_argument("--disable-gpu")
    options.add_experimental_option('excludeSwitches', ['enable-logging'])

    service = Service(CAMINHO_DRIVER)
    driver = webdriver.Edge(service=service, options=options)
    wait = WebDriverWait(driver, 30)
    
    ids_processados = set()
    cont_aprovados = 0
    cont_reprovados = 0
    cont_pulados = 0

    try:
        driver.get(URL_LOGIN)
        driver.maximize_window()
        wait.until(EC.element_to_be_clickable((By.NAME, "user-name"))).send_keys(USUARIO + Keys.ENTER)
        wait.until(EC.visibility_of_element_located((By.NAME, "user-password"))).send_keys(SENHA + Keys.ENTER)
        wait.until(lambda d: "login" not in d.current_url.lower())
        
        driver.get(URL_FILTRADA)
        time.sleep(6) 
        
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            seta = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "span[data-dropdown-target='#pagination-dropdown']")))
            driver.execute_script("arguments[0].click();", seta)
            opcao_200 = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(@class, 'mdc-list-item__text') and text()='200']")))
            driver.execute_script("arguments[0].click();", opcao_200)
            time.sleep(6) 
        except:
            pass

        while True:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))
            linhas = driver.find_elements(By.XPATH, "//tr[@class='data-table__body']")
            if not linhas: break

            linha_alvo = None
            id_val = None
            for linha in linhas:
                id_temp = linha.get_attribute("data-id")
                if id_temp and id_temp not in ids_processados:
                    linha_alvo = linha
                    id_val = str(id_temp).strip()
                    ids_processados.add(id_val)
                    break
            
            if not linha_alvo: 
                break

            unid_nome = linha_alvo.find_element(By.XPATH, ".//td[3]//span").text
            print(f"\n--- Analisando unidade na tela: {unid_nome} (ID: {id_val})")

            # REGRA PRINCIPAL: Se o ID não tá no Excel, PULA na hora.
            if id_val not in decisoes:
                print("    -> NÃO ESTÁ NA PLANILHA. Ignorando...")
                cont_pulados += 1
                continue
            
            acao_planilha = decisoes[id_val]['Status']
            texto_resposta = decisoes[id_val]['Resposta']

            # Se tá na planilha, mas você deixou o status em branco, ele pula também
            if acao_planilha not in ["APROVAR", "REPROVAR"]:
                print(f"    -> Status em branco na planilha. Ignorando...")
                cont_pulados += 1
                continue

            # A partir daqui, ele entra e aprova/reprova
            btn_lupa = linha_alvo.find_element(By.XPATH, ".//a[@title='Analisar avaliação']")
            aba_lista = driver.current_window_handle
            driver.execute_script("arguments[0].click();", btn_lupa)
            wait.until(lambda d: len(d.window_handles) > 1)
            driver.switch_to.window(driver.window_handles[-1])

            try:
                time.sleep(3)
                if acao_planilha == "APROVAR":
                    print("    -> Ação na Planilha: APROVAR. Executando...")
                    btn_aprovar = wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'mdc-button__label') and contains(text(), 'Aprovar')]")))
                    driver.execute_script("arguments[0].click();", btn_aprovar)
                    time.sleep(2)
                    botoes_confirmar = driver.find_elements(By.XPATH, "//span[contains(@class, 'mat-mdc-button-touch-target')]")
                    if botoes_confirmar: driver.execute_script("arguments[0].click();", botoes_confirmar[-1])
                    time.sleep(2)
                    btn_ok = driver.find_elements(By.XPATH, "//span[contains(@class, 'mdc-button__label') and contains(normalize-space(text()), 'Ok')]")
                    if btn_ok: driver.execute_script("arguments[0].click();", btn_ok[-1])
                    cont_aprovados += 1

                elif acao_planilha == "REPROVAR":
                    print("    -> Ação na Planilha: REPROVAR. Executando...")
                    btn_reprovar = wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'mdc-button__label') and contains(text(), 'Reprovar')]")))
                    driver.execute_script("arguments[0].click();", btn_reprovar)
                    time.sleep(2)
                    try:
                        caixa_texto = wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea")))
                        caixa_texto.send_keys(texto_resposta)
                    except:
                        pass
                    time.sleep(1)
                    botoes_confirmar = driver.find_elements(By.XPATH, "//span[contains(@class, 'mat-mdc-button-touch-target')]")
                    if botoes_confirmar: driver.execute_script("arguments[0].click();", botoes_confirmar[-1])
                    time.sleep(2)
                    btn_ok = driver.find_elements(By.XPATH, "//span[contains(@class, 'mdc-button__label') and contains(normalize-space(text()), 'Ok')]")
                    if btn_ok: driver.execute_script("arguments[0].click();", btn_ok[-1])
                    cont_reprovados += 1

                time.sleep(2)
            except Exception as e_aba:
                print(f"    !!! Erro: {e_aba}")
            
            driver.close()
            driver.switch_to.window(aba_lista)

    finally:
        print(f"\nRESUMO: Aprovados: {cont_aprovados} | Reprovados: {cont_reprovados} | Ignorados: {cont_pulados}")

if __name__ == "__main__":
    iniciar_automacao_aprovacao()