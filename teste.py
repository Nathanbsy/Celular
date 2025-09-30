import subprocess
import sys
import socket
import time
import re

# Ajuste aqui os caminhos completos conforme sua instalação
ADB_PATH = r'C:\\Users\\Natha\\Downloads\\platform-tools\\adb.exe'
SCRCPY_PATH = r'C:\\Users\\Natha\\Downloads\\scrcpy-win32-v3.3.1\\scrcpy.exe'

def executar_comando(cmd):
    try:
        resultado = subprocess.run(cmd, capture_output=True, text=True)
        return resultado.stdout.strip()
    except Exception as e:
        print(f"❌ Erro ao executar comando: {cmd}\n{e}")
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
    print("🔍 Obtendo IP do celular via ADB...")
    saida = executar_comando([ADB_PATH, 'shell', 'ip route'])
    match = re.search(r'src (\d+\.\d+\.\d+\.\d+)', saida)
    if match:
        ip = match.group(1)
        print(f"📱 IP detectado: {ip}")
        return ip
    else:
        print("❌ Não foi possível detectar o IP do celular.")
        return None

def verificar_porta(ip, porta=5555, timeout=3):
    try:
        with socket.create_connection((ip, porta), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def conectar_wifi(ip):
    print("📡 Ativando ADB via Wi-Fi (modo TCP/IP)...")
    executar_comando([ADB_PATH, 'tcpip', '5555'])
    time.sleep(2)

    print(f"🔌 Tentando conectar a {ip}:5555 ...")
    resultado = executar_comando([ADB_PATH, 'connect', ip])
    if "connected" in resultado or "already connected" in resultado:
        print("✅ Conexão Wi-Fi realizada com sucesso!")
        return True
    else:
        print("❌ Falha ao conectar via Wi-Fi.")
        print("Detalhes:", resultado)
        return False

def iniciar_scrcpy(serial=None):
    print("🚀 Iniciando scrcpy...")
    try:
        if serial:
            subprocess.run([SCRCPY_PATH, "-s", serial])
        else:
            subprocess.run([SCRCPY_PATH])
    except FileNotFoundError:
        print("❌ scrcpy.exe não encontrado. Verifique o caminho.")
        sys.exit(1)

def main():
    print("📲 Espelhamento de tela Android via USB ou Wi-Fi (versão automática)")

    dispositivos = listar_dispositivos()

    if not dispositivos:
        print("❌ Nenhum dispositivo detectado.")
        print("ℹ️ Conecte o celular via USB com Depuração USB ativada primeiro.")
        return

    # Se só tem 1 dispositivo, usa direto
    if len(dispositivos) == 1:
        serial, status = dispositivos[0]
        if status == "device":
            print(f"🔌 Dispositivo detectado: {serial}")
            iniciar_scrcpy(serial)
        elif status == "unauthorized":
            print(f"⚠️ Dispositivo {serial} não autorizado. Aceite a depuração USB no celular.")
        else:
            print(f"⚠️ Dispositivo {serial} está em estado {status}.")
        return

    # Se tem mais de 1 dispositivo, pede escolha
    print("⚠️ Vários dispositivos detectados:")
    for i, (serial, status) in enumerate(dispositivos, 1):
        print(f"   [{i}] {serial} ({status})")

    escolha = input("👉 Digite o número do dispositivo que deseja usar: ")
    try:
        idx = int(escolha) - 1
        if 0 <= idx < len(dispositivos):
            serial, status = dispositivos[idx]
            if status == "device":
                iniciar_scrcpy(serial)
            elif status == "unauthorized":
                print(f"⚠️ Dispositivo {serial} não autorizado. Aceite a depuração USB no celular.")
            else:
                print(f"⚠️ Dispositivo {serial} está em estado {status}.")
        else:
            print("❌ Opção inválida.")
    except ValueError:
        print("❌ Entrada inválida.")

if __name__ == '__main__':
    main()