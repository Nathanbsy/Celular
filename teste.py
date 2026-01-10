import subprocess
import sys
import socket
import time
import re

# Ajuste aqui os caminhos completos conforme sua instalação
ADB_PATH = r'C:\Users\Nathan\Documents\Extrair\platform-tools-latest-windows\platform-tools\adb.exe'
SCRCPY_PATH = r'C:\Users\Nathan\Documents\Extrair\platform-tools-latest-windows\scrcpy-win64-v3.3.3\scrcpy.exe'
def executar_comando(cmd):
    try:
        resultado = subprocess.run(cmd, capture_output=True, text=True)
        return resultado.stdout.strip()
    except Exception as e:
        print(f"Erro ao executar comando: {cmd}\n{e}")
        sys.exit(1)

def listar_dispositivos():
    saida = executar_comando([ADB_PATH, 'devices', '-l'])
    linhas = saida.split('\n')[1:]
    dispositivos = []
    for linha in linhas:
        if linha.strip():
            partes = linha.split()
            if len(partes) >= 2:
                dispositivos.append((partes[0], partes[1]))
    return dispositivos

def obter_ip_via_adb():
    print("Procurando o celular")
    saida = executar_comando([ADB_PATH, 'shell', 'ip route'])
    match = re.search(r'src (\d+\.\d+\.\d+\.\d+)', saida)
    if match:
        ip = match.group(1)
        print(f"IP detectado: {ip}")
        return ip
    else:
        print("Não foi possível detectar o celular.")
        return None

def verificar_porta(ip, porta=5555, timeout=3):
    try:
        with socket.create_connection((ip, porta), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def iniciar_scrcpy(serial=None):
    print("Iniciando scrpy")
    try:
        if serial:
            subprocess.run([SCRCPY_PATH, "-s", serial])
        else:
            subprocess.run([SCRCPY_PATH])
    except FileNotFoundError:
        print("scrcpy.exe não encontrado")
        sys.exit(1)

def main():
    print("Iniciando...")

    dispositivos = listar_dispositivos()

    if not dispositivos:
        print("Nenhum dispositivo detectado")
        print("Conecte o celular via USB com Depuração USB ativada primeiro")
        return

    if len(dispositivos) == 1:
        serial, status = dispositivos[0]
        if status == "device":
            print(f"Dispositivo detectado: {serial}")
            iniciar_scrcpy(serial)
        elif status == "unauthorized":
            print(f"Dispositivo {serial} não autorizado. Aceite a depuração USB no celular")
        else:
            print(f"Dispositivo {serial} está em estado {status}.")
        return

    print("Vários dispositivos detectados:")
    for i, (serial, status) in enumerate(dispositivos, 1):
        print(f"   [{i}] {serial} ({status})")

    escolha = input("Digite o número do dispositivo que deseja usar: ")
    try:
        idx = int(escolha) - 1
        if 0 <= idx < len(dispositivos):
            serial, status = dispositivos[idx]
            if status == "device":
                iniciar_scrcpy(serial)
            elif status == "unauthorized":
                print(f"Dispositivo {serial} não autorizado aceite a depuração USB no celular")
            else:                                                                                                                                                                                                                                                                                                   
                print(f"Dispositivo {serial} está em estado {status}.")
        else:
            print("Opção inválida.")
    except ValueError:
        print("Entrada inválida.")

if __name__ == '__main__':
    main()

#comentario dahora legal
