# -*- coding: utf-8 -*-
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def upload_files(driver, folder_path):
    files = [f for f in os.listdir(folder_path) if f.endswith(".csv") and "_feito" not in f]
    if not files:
        print("Nenhum arquivo .csv encontrado na pasta especificada.")
        return

    # Ordena pelos números das partes (parte_10.csv -> 10)
    files.sort(key=lambda x: int(x.replace("parte_", "").replace(".csv", "")))

    for file_name in files:
        file_path = os.path.join(folder_path, file_name)
        print(f"Processando o arquivo: {file_name}")

        while True:  # tenta o mesmo arquivo até dar sucesso
            try:
                # Clica no botão "Escolha um arquivo..."
                filepicker_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "input.fp-btn-choose"))
                )
                filepicker_button.click()

                # Envia o arquivo CSV
                file_input_real = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
                )
                file_input_real.send_keys(file_path)

                # Clica no botão "Enviar este arquivo" dentro do modal
                upload_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button.fp-upload-btn"))
                )
                upload_button.click()

                # Aguarda o modal desaparecer
                WebDriverWait(driver, 30).until(
                    EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.fp-content-center"))
                )

                # Clica no botão "Carregar lista de usuários"
                try:
                    first_upload_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.ID, "id_submitbutton"))
                    )
                    first_upload_button.click()
                except:
                    first_upload_button = driver.find_element(By.ID, "id_submitbutton")
                    driver.execute_script("arguments[0].click();", first_upload_button)

                # Espera a página de configurações de upload carregar
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.ID, "id_uutype"))
                )

                # Seleciona opções nos dropdowns
                Select(driver.find_element(By.ID, "id_uutype")).select_by_value("3")  # Adicionar/Atualizar
                Select(driver.find_element(By.ID, "id_uuupdatetype")).select_by_value("2")  # Senha do arquivo
                Select(driver.find_element(By.ID, "id_uupasswordold")).select_by_value("1")  # Senha do arquivo
                Select(driver.find_element(By.ID, "id_uuforcepasswordchange")).select_by_value("0")  # Sobrepor padrões

                # Clica no botão final "Carregar lista de usuários"
                try:
                    final_upload_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.ID, "id_submitbutton"))
                    )
                    final_upload_button.click()
                except:
                    final_upload_button = driver.find_element(By.ID, "id_submitbutton")
                    driver.execute_script("arguments[0].click();", final_upload_button)

                # Aguarda o elemento <h2> com resultados aparecer (timeout grande)
                WebDriverWait(driver, 800).until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//h2[contains(text(), 'Resultados do carregamento de usuários')]")
                    )
                )

                print(f"Arquivo {file_name} carregado com sucesso.")

                # Renomeia o arquivo adicionando "_feito"
                base_name, ext = os.path.splitext(file_name)
                novo_nome = f"{base_name}_feito{ext}"
                novo_caminho = os.path.join(folder_path, novo_nome)
                os.rename(file_path, novo_caminho)
                print(f"Arquivo renomeado para: {novo_nome}")

                # Pequena pausa antes do próximo upload
                time.sleep(2)

                # Redireciona para a página de upload
                driver.get("https://xxxxxx.xxxxxx/admin/tool/uploaduser/index.php")
                time.sleep(2)

                break  # saiu do loop while, arquivo processado com sucesso

            except Exception as e:
                print(f"Erro ao processar {file_name}, tentando novamente: {e}")
                time.sleep(5)  # espera antes de tentar de novo

def automate_user_upload():
    folder_path = r"C:\Users\xxxxx\xxxxxxxxxx\xxxxxxxx\xxxxxxxx\Alunos\partes_csv"

    # Configurações do Chrome para ignorar logs de DevTools
    chrome_options = Options()
    chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])

    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=chrome_options)
    
    try:
        driver.get("https://xxxxxxx/login/index.php")

        # Login
        driver.find_element(By.ID, "username").send_keys("xxxxxxxxx")
        driver.find_element(By.ID, "password").send_keys("xxxxxxxx")
        driver.find_element(By.ID, "loginbtn").click()

        # Acesso Administração do site
        admin_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='https://www.xxxxxxxpr.gov.br/admin/search.php']"))
        )
        admin_button.click()

        # Aba Usuários
        users_tab = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='#linkusers']"))
        )
        users_tab.click()

        # Link Carregar lista de usuários
        upload_users_link = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='https://xxxxxxxxxxxxxx/admin/tool/uploaduser/index.php']"))
        )
        upload_users_link.click()

        # Inicia upload dos arquivos
        upload_files(driver, folder_path)

    except Exception as e:
        print(f"Ocorreu um erro geral: {e}")

    finally:
        print("Processo finalizado. Fechando o navegador em 5 segundos.")
        time.sleep(5)
        driver.quit()

if __name__ == "__main__":
    automate_user_upload()
