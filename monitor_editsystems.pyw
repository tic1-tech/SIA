import subprocess
import os
import time
from datetime import datetime

process_name = "EDITSystems.exe"
app_path = r"C:\Program Files (x86)\T-Systems do Brasil Ltda\EDI TSystems\EDITSystems.exe"
restart_hour = "0800"
log_dir = r"C:\Users\Administrator\Documents\Log SIA"
log_file = os.path.join(log_dir, "monitor_log.txt")

def log_message(msg):
    """Escreve as mensagens em um arquivo de texto para que você possa auditar depois"""
    try:
        os.makedirs(log_dir, exist_ok=True)
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def is_process_running(name):
    try:
        result = subprocess.run(
            f'tasklist /FI "IMAGENAME eq {name}"',
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        return name.lower() in result.stdout.lower()
    except Exception as e:
        log_message(f"Erro ao verificar processo: {e}")
        return False

def restart_app():
    log_message("Rotina de reinício acionada. Finalizando processo...")
    # Usando subprocess.run com CREATE_NO_WINDOW para matar o processo silenciosamente
    subprocess.run(
        f'taskkill /F /IM "{process_name}"', 
        shell=True,
        capture_output=True, 
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    time.sleep(5)
    start_app()

def start_app():
    log_message("Tentando iniciar a aplicação...")
    try:
        # Popen é mais robusto que os.startfile quando rodando no Agendador de Tarefas (Sessão 0)
        subprocess.Popen([app_path], creationflags=subprocess.CREATE_NO_WINDOW)
        log_message("Aplicação iniciada (ou comando enviado com sucesso).")
    except Exception as e:
        log_message(f"Erro crítico ao tentar iniciar a aplicação: {e}")

def main():
    log_message("=== Monitor iniciado ===")
    last_restart_date = None

    while True:
        try:
            now = datetime.now()
            current_time = now.strftime("%H%M")
            current_date = now.date()

            # Rotina de Reinício Diário
            if current_time == restart_hour:
                if last_restart_date != current_date:
                    log_message(f"Executando reinício programado das {restart_hour}.")
                    restart_app()
                    last_restart_date = current_date
                    time.sleep(60)
                    continue

            # Verifica se caiu e reabre
            if not is_process_running(process_name):
                log_message(f"Alerta: {process_name} não está rodando. Iniciando processo agora...")
                start_app()

            time.sleep(60)

        except Exception as e:
            log_message(f"Erro inesperado no loop principal: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
