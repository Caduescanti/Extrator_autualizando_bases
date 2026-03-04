import os
import time
import shutil
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys 
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


CAMINHO_DRIVER = r"\\files\VPFinan\Seguranca\Vigilância Eletrônica\Robo\msedgedriver.exe"  
PASTA_DOWNLOADS = os.path.join(os.path.expanduser('~'), 'Downloads')
CAMINHO_SALVAR = r"\\files\VPFinan\Seguranca\Vigilância Eletrônica\dados lit\checklistsinsitro"

CAMINHO_ARQUIVO = os.path.join(CAMINHO_SALVAR, "Sinistro.xlsx")
USUARIO = "ryannbizerra"
SENHA = "Emp.2025"

URL_LOGIN = "https://spa.checklistfacil.com.br/login?lang=pt-br"
URL_BI = "https://app.checklistfacil.com.br/evaluations?filter_id=64321&status%5B%5D=completed&period=start&start_date=01%2F01%2F2024&end_date=31%2F12%2F2042&checklists%5B%5D=410122"
URL_FILA = "https://app.checklistfacil.com.br/settings/queues"
URL_SHAREPOINT = "https://paguemenos.sharepoint.com/sites/PlanejamentoSeguranaPatrimonial/Documentos%20Compartilhados/Forms/AllItems.aspx?id=%2Fsites%2FPlanejamentoSeguranaPatrimonial%2FDocumentos%20Compartilhados%2FBI%5FCHECKLIST%5FSINISTRO%2FSinistro&viewid=99306b0a%2D76ec%2D4d3e%2Db961%2D604c3a4758f5&p=true"

def iniciar_automacao():
    # Cria a pasta e a subpasta automaticamente se elas não existirem
    if not os.path.exists(CAMINHO_SALVAR):
        os.makedirs(CAMINHO_SALVAR)

    options = Options()
    options.add_argument("--disable-gpu")
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    
    prefs = {
        "download.default_directory": PASTA_DOWNLOADS,
        "download.prompt_for_download": False
    }
    options.add_experimental_option("prefs", prefs)

    service = Service(CAMINHO_DRIVER)
    driver = webdriver.Edge(service=service, options=options)
    wait = WebDriverWait(driver, 30)

    try:
       
        print(">>> [1/6] LOGIN: Acessando Checklist Fácil...")
        driver.get(URL_LOGIN)
        driver.maximize_window()
        wait.until(EC.element_to_be_clickable((By.NAME, "user-name"))).send_keys(USUARIO + Keys.ENTER)
        wait.until(EC.visibility_of_element_located((By.NAME, "user-password"))).send_keys(SENHA + Keys.ENTER)
        wait.until(lambda d: "login" not in d.current_url.lower())

       
        print(">>> [2/6] BI: Configurando Exportação...")
        driver.get(URL_BI)
        time.sleep(8) 
        
        btn_nuvem = wait.until(EC.presence_of_element_located((By.ID, "button-bulk-export")))
        driver.execute_script("arguments[0].click();", btn_nuvem)
        time.sleep(3)

        try:
            print("    - Selecionando a opção 'Todos'...")
            radio_todos = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@id='export-bulk-dialog-type-all' or (@name='export_type' and @value='all')]")))
            driver.execute_script("arguments[0].click();", radio_todos)
            time.sleep(1)
        except: pass

        # A MÁGICA HUMANA: PAUSA MANUAL DE 5 SEGUNDOS
        print("\n" + "="*55)
        print("    🖐️ ATENÇÃO: AÇÃO MANUAL NECESSÁRIA! 🖐️")
        print("    Você tem 5 SEGUNDOS para:")
        print("    1. Clicar na caixa de seleção XLSX")
        print("    2. Escolher a opção 'Itens em colunas'")
        print("="*55 + "\n")
        
        # Faz uma contagem regressiva no console
        for i in range(5, 0, -1):
            print(f"    - Retomando o controle em {i} segundo(s)...")
            time.sleep(1)

        # Clica no botão Exportar final
        print("    - Tempo esgotado! O robô assumiu. Confirmando exportação...")
        botoes_exportar = driver.find_elements(By.XPATH, "//span[contains(@class, 'mdc-button__label') and contains(normalize-space(text()), 'Exportar')] | //button[contains(., 'EXPORTAR')]")
        if botoes_exportar:
            driver.execute_script("arguments[0].click();", botoes_exportar[-1])
            print("    - Exportação solicitada na nuvem!")

     
        print(">>> [3/6] DOWNLOAD: Monitorando a fila...")
        driver.get(URL_FILA)
        
        # O RADAR: Tira uma foto dos arquivos que já existem na pasta ANTES de baixar
        arquivos_antes = set(os.listdir(PASTA_DOWNLOADS))

        while True:
            try:
                # Pega todos os botões de download visíveis na tabela
                botoes_download = driver.find_elements(By.CSS_SELECTOR, "a.js-row-download-button")
                
                if len(botoes_download) > 0:
                    btn_baixar = botoes_download[0] # Pega APENAS o primeiro da lista (o atual)
                    print("    - Botão de download encontrado! Clicando com o mouse...")
                    
                    # Desce a tela até o botão
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_baixar)
                    time.sleep(1)
                    
                    # O Clique Mestre
                    try:
                        btn_baixar.click()
                    except:
                        driver.execute_script("if(!window.baixou){arguments[0].click(); window.baixou=true;}", btn_baixar)
                    break 
                else:
                    raise Exception("Botões ainda não apareceram.")
                    
            except Exception as e:
                print("    - Relatório ainda processando... recarregando a página em 10s.")
                time.sleep(10)
                driver.refresh()
                time.sleep(4)
        
        print("    - Aguardando o navegador iniciar o arquivo...")
        time.sleep(5) 
        
        print("    - Baixando... aguardando finalização.")
        while any(f.endswith('.crdownload') or f.endswith('.tmp') for f in os.listdir(PASTA_DOWNLOADS)):
            time.sleep(2)
            
        # O RADAR: Diferença entre depois e antes!
        arquivos_depois = set(os.listdir(PASTA_DOWNLOADS))
        arquivos_novos = arquivos_depois - arquivos_antes
        arquivos_novos = {f for f in arquivos_novos if not f.endswith('.ini') and not f.endswith('.tmp')}

        if not arquivos_novos:
            raise Exception("Nenhum arquivo novo apareceu na pasta Downloads. O site bloqueou o clique.")
            
        nome_arquivo_baixado = list(arquivos_novos)[0]
        caminho_original = os.path.join(PASTA_DOWNLOADS, nome_arquivo_baixado)
        print(f"    - SUCESSO! O arquivo baixado se chama: {nome_arquivo_baixado}")

       
        print(f">>> [4/6] ARQUIVO: Transferindo para {CAMINHO_SALVAR}...")
        
        extensao = os.path.splitext(nome_arquivo_baixado)[1]
        caminho_final = os.path.join(CAMINHO_SALVAR, f"Sinistro{extensao}")

        # Apaga o Sinistro antigo se existir
        if os.path.exists(caminho_final):
            try:
                os.remove(caminho_final)
            except PermissionError:
                print(f"    !!! Feche o arquivo {caminho_final} no seu Excel!")
                time.sleep(5)
                os.remove(caminho_final) 
            
        # Transfere o arquivo com segurança usando copy2
        try:
            shutil.copy2(caminho_original, caminho_final)
            print(f"    - ARQUIVO PRONTO na pasta: {caminho_final}")
        except Exception as e:
            print(f"    !!! Erro ao copiar o arquivo: {e}")

       
        print(">>> [5/6] SHAREPOINT: Acessando a pasta na nuvem...")
        driver.get(URL_SHAREPOINT)
        time.sleep(20) # Tempo para a Microsoft carregar e autenticar

        
        print(">>> [6/6] SHAREPOINT: Limpeza e Upload...")
        
        # --- EXCLUSÃO ---
        try:
            print("    - Procurando o arquivo antigo na tela...")
            bolinha_check = wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'checkFocusRing') or contains(@class, 'check')]")))
            driver.execute_script("arguments[0].click();", bolinha_check)
            time.sleep(1.5)

            tres_pontinhos = wait.until(EC.presence_of_element_located((By.XPATH, "//button[@title='Mais Ações' or @data-automationid='moreActionsHeroField']")))
            driver.execute_script("arguments[0].click();", tres_pontinhos)
            time.sleep(1.5)

            btn_excluir_menu = wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'ms-ContextualMenu-itemText') and text()='Excluir']")))
            driver.execute_script("arguments[0].click();", btn_excluir_menu)
            time.sleep(1.5)

            btn_confirmar = wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'ms-Button-label') and text()='Excluir']")))
            driver.execute_script("arguments[0].click();", btn_confirmar)
            print("    - Arquivo antigo excluído com sucesso!")
            time.sleep(6) 
            
        except Exception as e:
            print("    - Arquivo antigo não localizado. Seguindo para o upload...")

        # --- UPLOAD DRAG AND DROP ---
        print(f"    - Iniciando o 'Arrastar e Soltar' invisível...")
        try:
            drop_area = wait.until(EC.presence_of_element_located((By.XPATH, "//div[@data-automationid='list-empty-placeholder']")))

            js_drop_file = """
                var target = arguments[0];
                var input = document.createElement('input');
                input.type = 'file';
                input.style.display = 'none';
                
                input.addEventListener('change', function() {
                    var dataTransfer = new DataTransfer();
                    dataTransfer.items.add(this.files[0]);
                    
                    var events = ['dragenter', 'dragover', 'drop'];
                    for (var i = 0; i < events.length; i++) {
                        var event = new DragEvent(events[i], { bubbles: true, cancelable: true, dataTransfer: dataTransfer });
                        target.dispatchEvent(event);
                    }
                });
                
                document.body.appendChild(input);
                return input;
            """
            
            fake_input = driver.execute_script(js_drop_file, drop_area)
            
            
            fake_input.send_keys(CAMINHO_ARQUIVO)
            
            print("    - Arquivo arrastado e solto com sucesso! Aguardando a nuvem processar (15s)...")
            time.sleep(15) 
            print("\n>>> SUCESSO TOTAL! Relatório de Sinistros atualizado no SharePoint.")

        except Exception as upload_erro:
            print(f"    !!! Falha ao simular o Drag and Drop: {upload_erro}")

    except Exception as e:
        print(f"\n!!! ERRO GERAL: {e}")
    finally:
        print(">>> Automação Finalizada. O navegador será fechado.")
        time.sleep(3)
        driver.quit() 

if __name__ == "__main__":
    iniciar_automacao()