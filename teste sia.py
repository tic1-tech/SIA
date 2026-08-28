import subprocess
import os
import time
from datetime import datetime
from pywinauto import Application

process_name = "EDITSystems.exe"

app_path = r"C:\Program Files (x86)\T-Systems do Brasil Ltda\EDI TSystems\EDITSystems.exe"

restart_hour = "0800"

last_restart_date = None


def is_process_running(name):
    result = subprocess.run(
        f'tasklist /FI "IMAGENAME eq {name}"',
        capture_output=True,
        text=True
    )
    return name.lower() in result.stdout.lower()


def restart_app():
    print("?? Reiniciando aplicação...")
    os.system(f'taskkill /F /IM "{process_name}"')
    time.sleep(5)
    os.startfile(app_path)


def start_app():
    print("?? Abrindo aplicação...")
    os.startfile(app_path)


def test_app_ui():
    try:
        print("?? Testando interface da aplicação...")

        # conecta na aplicação
        app = Application(backend="uia").connect(path=process_name)
        window = app.top_window()

        window.set_focus()

        # tenta clicar no botão "Sobre"
        window.child_window(title="Sobre", control_type="Button").click_input()
        time.sleep(5)

        # tenta clicar no botão "OK"
        dialog = app.top_window()
        dialog.child_window(title="OK", control_type="Button").click_input()

        print("? Aplicação respondeu corretamente")
        return True

    except Exception as e:
        print(f"?? Falha ao interagir com a aplicação: {e}")
        return False


print("?? Monitor iniciado...")

while True:
    now = datetime.now()
    current_time = now.strftime("%H%M")
    current_date = now.date()

    # ?? Rotina das 08:00
    if current_time == restart_hour:
        if last_restart_date != current_date:
            print("? Rotina das 08:00 executada")
            restart_app()
            last_restart_date = current_date
            time.sleep(60)

    if is_process_running(process_name):

        # ?? Teste real da aplicação
        if not test_app_ui():
            print("?? Aplicação travada! Reiniciando...")
            restart_app()

    else:
        print("? Aplicação fechada. Abrindo...")
        start_app()

    time.sleep(60)
