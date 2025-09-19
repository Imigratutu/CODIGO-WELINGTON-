import os
import subprocess
import uuid


# -------------------------------
# MAPA DE MACS -> (Nome do PC, Grupo, IP)
# -------------------------------
mapa_macs = {
    
    "d4-3d-7e-b1-0e-ae": ("MSV-L01M01", "LABORATORIO-01", "192.168.92.11"),
    "d4-3d-7e-d5-8f-4e": ("MSV-L01M02", "LABORATORIO-01", "192.168.92.12"),
    "d4-3d-7e-d5-89-b9": ("MSV-L01M03", "LABORATORIO-01", "192.168.92.13"),
    "d4-3d-7e-d5-8c-49": ("MSV-L01M04", "LABORATORIO-01", "192.168.92.14"),
    "d4-3d-7e-b1-0c-79": ("MSV-L01M05", "LABORATORIO-01", "192.168.92.15"),
    "d4-3d-7e-d5-79-b6": ("MSV-L01M06", "LABORATORIO-01", "192.168.92.16"),
    "d4-3d-7e-b1-0c-ee": ("MSV-L01M07", "LABORATORIO-01", "192.168.92.17"),
    "d4-3d-7e-d5-8b-15": ("MSV-L01M08", "LABORATORIO-01", "192.168.92.18"),
    "d4-3d-7e-c4-37-cc": ("MSV-L01M09", "LABORATORIO-01", "192.168.92.19"),
    "d4-3d-7e-d5-8f-0c": ("MSV-L01M10", "LABORATORIO-01", "192.168.92.20"),
    "d4-3d-7e-d5-94-3c": ("MSV-L01M11", "LABORATORIO-01", "192.168.92.21"),
    "d4-3d-7e-d5-8c-ab": ("MSV-L01M12", "LABORATORIO-01", "192.168.92.22"),
    "d4-3d-7e-d5-8f-36": ("MSV-L01M13", "LABORATORIO-01", "192.168.92.23"),
    "d4-3d-7e-d5-91-d8": ("MSV-L01M14", "LABORATORIO-01", "192.168.92.24"),
    "d4-3d-7e-d5-86-cd": ("MSV-L01M15", "LABORATORIO-01", "192.168.92.25"),
    "d4-3d-7e-d5-89-87": ("MSV-L01M16", "LABORATORIO-01", "192.168.92.26"),
    "d4-3d-7e-b1-0c-ef": ("MSV-L01M17", "LABORATORIO-01", "192.168.92.27"),
    "d4-3d-7e-d5-7f-ea": ("MSV-L01M18", "LABORATORIO-01", "192.168.92.28"),
    "4c-72-b9-38-6a-18": ("MSV-L01M19", "LABORATORIO-01", "192.168.92.29"),
    "d4-3d-7e-d5-96-a3": ("MSV-L01M20", "LABORATORIO-01", "192.168.92.30"),
    "d4-3d-7e-d5-8a-72": ("MSV-L01M21", "LABORATORIO-01", "192.168.92.31"),
    "d4-3d-7e-d5-89-3d": ("MSV-L01M22", "LABORATORIO-01", "192.168.92.32"),
    "d4-3d-7e-b1-0b-6f": ("MSV-L01M23", "LABORATORIO-01", "192.168.92.33"),
    "d4-3d-7e-d5-96-97": ("MSV-L01M24", "LABORATORIO-01", "192.168.92.34"),
    "d4-3d-7e-d5-90-86": ("MSV-L01M25", "LABORATORIO-01", "192.168.92.35"),
    "d4-3d-7e-b1-0e-a5": ("MSV-L01M26", "LABORATORIO-01", "192.168.92.36"),
    "d4-3d-7e-d5-8a-b6": ("MSV-L01M27", "LABORATORIO-01", "192.168.92.37"),
    "d0-27-88-c9-65-d5": ("MSV-L01M28", "LABORATORIO-01", "192.168.92.38"),
    "4c-72-b9-38-6e-d7": ("MSV-L01M29", "LABORATORIO-01", "192.168.92.39"),
    "4c-72-b9-38-72-a6": ("MSV-L01M30", "LABORATORIO-01", "192.168.92.40"),
    "4c-72-b9-38-6a-f5": ("MSV-L01M31", "LABORATORIO-01", "192.168.92.41"),
    # pode adicionar até 192.168.92.43
}


# -------------------------------
# FUNÇÕES
# -------------------------------
def get_mac_address():
    mac = ':'.join(['{:02x}'.format((uuid.getnode() >> ele) & 0xff)
                   for ele in range(0, 8*6, 8)][::-1])
    return mac.replace(":", "-").lower()


def get_current_name():
    return os.environ["COMPUTERNAME"]


def get_current_workgroup():
    result = subprocess.run(
        'wmic computersystem get workgroup',
        shell=True, capture_output=True, text=True
    )
    lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
    return lines[1] if len(lines) > 1 else None


def renomear_pc(nome, grupo):
    print(f"Trocando nome para {nome} e grupo para {grupo}...")
    comando_nome = [
        "powershell",
        "-Command",
        f'Rename-Computer -NewName "{nome}" -Force -PassThru'
    ]
    comando_grupo = [
        "powershell",
        "-Command",
        f'Add-Computer -WorkGroupName "{grupo}" -Force'
    ]
    subprocess.run(comando_nome, shell=True)
    subprocess.run(comando_grupo, shell=True)
    print("Alteração concluída. Reinicie o computador para aplicar.")


def exec_command(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    return result.stdout


def detect_adapter():
    interfaces = exec_command("netsh interface show interface")
    for line in interfaces.splitlines():
        if "Conectado" in line:
            adapter_name = line.split()[-1]
            return adapter_name
    return "Ethernet"


def rename_adapter_if_needed(adapter):
    interfaces = exec_command("netsh interface show interface")
    if "Laboratorio-01" not in interfaces:
        print("Renomeando adaptador de rede...")
        subprocess.run(
            f'netsh interface set interface name="{adapter}" newname="Laboratorio-01"',
            shell=True
        )


def get_current_ip_dns(adapter):
    result = exec_command(f'netsh interface ip show config name="{adapter}"')
    ip, dns = None, []
    for line in result.splitlines():
        if "Endereço IP" in line or "IP Address" in line:
            ip = line.split(":")[-1].strip()
        if "DNS" in line:
            dns.append(line.split(":")[-1].strip())
    return ip, dns


def set_ip_dns_if_needed(ip):
    adapter = "Laboratorio-01"
    ip_atual, dns_atual = get_current_ip_dns(adapter)
    dns_correto = "192.168.92.2"

    mudar_ip = ip_atual != ip
    mudar_dns = dns_correto not in dns_atual

    if mudar_ip or mudar_dns:
        print(f"Ajustando rede: IP={ip}, DNS={dns_correto}...")
        subprocess.run(
            f'netsh interface ip set address name="{adapter}" static {ip} 255.255.252.0 192.168.92.2',
            shell=True
        )
        subprocess.run(
            f'netsh interface ip set dns name="{adapter}" static {dns_correto}',
            shell=True
        )
    else:
        print("IP e DNS já estão corretos, nada a fazer.")


def optimize_network():
    cmds = [
        "netsh int tcp set global ecncapability=disabled",
        "netsh int tcp set supplemental custom congestionprovider=ctcp",
        "netsh int tcp set heuristics disabled",
        "netsh int tcp set global timestamps=disabled",
        "netsh int tcp set global dca=enabled",
        "netsh int tcp set global autotuninglevel=disabled",
        "netsh winsock reset",
        "netsh http flush logbuffer",
        "netsh branchcache reset",
        "ipconfig /flushdns",
        "net start VeyonService"
    ]
    for cmd in cmds:
        subprocess.run(cmd, shell=True)


def is_proxy_configured():
    result = subprocess.run("netsh winhttp show proxy", shell=True, capture_output=True, text=True)
    if "Direct access" not in result.stdout:
        return True

    result = subprocess.run(
        'reg query "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings" /v ProxyEnable',
        shell=True, capture_output=True, text=True
    )
    if "0x1" in result.stdout:
        return True

    return False


def reset_proxy_if_needed():
    if not is_proxy_configured():
        print("Nenhum proxy ativo encontrado. Nada a fazer.")
        return

    print("Proxy detectado → Desabilitando...")
    subprocess.run("netsh winhttp reset proxy", shell=True)

    keys = [
        r'HKLM\Software\Microsoft\Windows\CurrentVersion\Internet Settings',
        r'HKLM\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Internet Settings',
        r'HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings',
        r'HKCU\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Internet Settings',
    ]
    for key in keys:
        subprocess.run(f'reg add "{key}" /v ProxyEnable /t REG_DWORD /d 0 /f', shell=True)
        subprocess.run(f'reg delete "{key}" /v ProxyServer /f', shell=True)
        subprocess.run(f'reg delete "{key}" /v AutoConfigURL /f', shell=True)

    print("Proxy desabilitado com sucesso.")


# -------------------------------
# MAIN
# -------------------------------
def main():
    mac = get_mac_address()
    print(f"MAC detectado: {mac}")

    if mac in mapa_macs:
        novo_nome, grupo, ip = mapa_macs[mac]
        nome_atual = get_current_name()
        grupo_atual = get_current_workgroup()

        print(f"Nome atual: {nome_atual}, Grupo atual: {grupo_atual}")

        if nome_atual.lower() != novo_nome.lower() or grupo_atual != grupo:
            renomear_pc(novo_nome, grupo)
        else:
            print("Nome e grupo já estão corretos.")

        adapter = detect_adapter()
        rename_adapter_if_needed(adapter)
        set_ip_dns_if_needed(ip)

        optimize_network()
        reset_proxy_if_needed()
    else:
        print("MAC não encontrado na lista. Nenhuma alteração feita.")


if __name__ == "__main__":
    main()
