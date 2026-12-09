#!/usr/bin/env python3
import subprocess
import json
import datetime
import os

OUTPUT_DIR = "/root/proxmox-docs"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "INFRASTRUCTURE.md")

def run_cmd(cmd):
    """Menjalankan perintah shell dan mengembalikan output string."""
    result = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    return result.stdout.strip()

def pvesh_get(path):
    """Mengambil data JSON dari Proxmox API lokal via pvesh."""
    out = run_cmd(f"pvesh get {path} --output-format json")
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return {}

def format_bytes(size):
    """Konversi bytes ke format yang mudah dibaca (GB/TB)."""
    if not size:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"

def generate_docs():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hostname = run_cmd("hostname")
    pve_version = run_cmd("pveversion")

    md = []
    md.append(f"# Dokumentasi Infrastruktur Proxmox: `{hostname}`\n")
    md.append(f"**Terakhir diperbarui:** `{now}`  \n**Versi Proxmox:** `{pve_version}`\n")

    # 1. INFORMASI NODE & HARDWARE
    md.append("## 1. Spesifikasi Hardware & Node\n")
    nodes = pvesh_get("/nodes")
    md.append("| Node | Status | CPU Model / Cores | RAM Total | Uptime |")
    md.append("| :--- | :--- | :--- | :--- | :--- |")
    
    for n in nodes:
        node_name = n.get("node")
        status_data = pvesh_get(f"/nodes/{node_name}/status")
        cpu_info = status_data.get("cpuinfo", {})
        cpu_str = f"{cpu_info.get('model', 'N/A')} ({cpu_info.get('cpus', 0)} vCPU)"
        mem_total = format_bytes(status_data.get("memory", {}).get("total", 0))
        uptime_hrs = round(status_data.get("uptime", 0) / 3600, 1)
        md.append(f"| **{node_name}** | {n.get('status')} | {cpu_str} | {mem_total} | {uptime_hrs} jam |")
    md.append("\n")

    # 2. STORAGE
    md.append("## 2. Penyimpanan (Storage)\n")
    storages = pvesh_get(f"/nodes/{hostname}/storage")
    md.append("| Storage ID | Tipe | Konten | Total | Terpakai | Tersedia | Status |")
    md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for s in storages:
        total = format_bytes(s.get("total", 0))
        used = format_bytes(s.get("used", 0))
        avail = format_bytes(s.get("avail", 0))
        status = "Aktif" if s.get("active") == 1 else "Nonaktif"
        md.append(f"| `{s.get('storage')}` | {s.get('type')} | {s.get('content')} | {total} | {used} | {avail} | {status} |")
    md.append("\n")

    # 3. NETWORKING
    md.append("## 3. Konfigurasi Jaringan\n")
    networks = pvesh_get(f"/nodes/{hostname}/network")
    md.append("| Interface | Tipe | IP / CIDR | Gateway | Bridge Ports | Komentar |")
    md.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for net in networks:
        iface = net.get("iface", "")
        ntype = net.get("type", "")
        cidr = net.get("cidr", "-")
        gw = net.get("gateway", "-")
        ports = net.get("bridge_ports", "-")
        comments = net.get("comments", "").replace("\n", " ") or "-"
        md.append(f"| `{iface}` | {ntype} | `{cidr}` | `{gw}` | `{ports}` | {comments} |")
    md.append("\n")

    # 4. VIRTUAL MACHINES (QEMU)
    md.append("## 4. Daftar Virtual Machine (QEMU)\n")
    vms = sorted(pvesh_get(f"/nodes/{hostname}/qemu"), key=lambda x: int(x.get("vmid", 0)))
    md.append("| VMID | Nama | Status | vCPU | RAM | Disk | IP Address | Deskripsi/Notes |")
    md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    
    mermaid_nodes = [f"    Host[\"{hostname} (Proxmox Host)\"]"]
    
    for vm in vms:
        vmid = vm.get("vmid")
        name = vm.get("name", f"VM-{vmid}")
        status = vm.get("status")
        cpus = vm.get("cpus", 0)
        ram = format_bytes(vm.get("maxmem", 0))
        disk = format_bytes(vm.get("maxdisk", 0))
        
        # Ambil config untuk melihat deskripsi/notes
        cfg = pvesh_get(f"/nodes/{hostname}/qemu/{vmid}/config")
        desc = cfg.get("description", "-").replace("\n", "<br>")
        
        # Coba ambil IP dari QEMU Guest Agent jika VM menyala
        ip_list = []
        if status == "running":
            agent_net = pvesh_get(f"/nodes/{hostname}/qemu/{vmid}/agent/network-get-interfaces")
            for iface in agent_net.get("result", []):
                if iface.get("name") != "lo":
                    for ip_info in iface.get("ip-addresses", []):
                        if ip_info.get("ip-address-type") == "ipv4":
                            ip_list.append(ip_info.get("ip-address"))
        ip_str = ", ".join(ip_list) if ip_list else "-"
        
        md.append(f"| `{vmid}` | **{name}** | {status} | {cpus} | {ram} | {disk} | `{ip_str}` | {desc} |")
        mermaid_nodes.append(f"    Host --> VM{vmid}[\"VM {vmid}: {name}<br/>IP: {ip_str}\"]")
    md.append("\n")

    # 5. LXC CONTAINERS
    md.append("## 5. Daftar LXC Container\n")
    lxcs = sorted(pvesh_get(f"/nodes/{hostname}/lxc"), key=lambda x: int(x.get("vmid", 0)))
    md.append("| CTID | Nama | Status | vCPU | RAM | Disk | IP Address | Deskripsi/Notes |")
    md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    
    for ct in lxcs:
        ctid = ct.get("vmid")
        name = ct.get("name", f"CT-{ctid}")
        status = ct.get("status")
        cpus = ct.get("cpus", 0)
        ram = format_bytes(ct.get("maxmem", 0))
        disk = format_bytes(ct.get("maxdisk", 0))
        
        cfg = pvesh_get(f"/nodes/{hostname}/lxc/{ctid}/config")
        desc = cfg.get("description", "-").replace("\n", "<br>")
        net0 = cfg.get("net0", "")
        ip_str = "-"
        for part in net0.split(","):
            if part.startswith("ip="):
                ip_str = part.split("=")[1]
                
        md.append(f"| `{ctid}` | **{name}** | {status} | {cpus} | {ram} | {disk} | `{ip_str}` | {desc} |")
        mermaid_nodes.append(f"    Host --> CT{ctid}[\"CT {ctid}: {name}<br/>IP: {ip_str}\"]")
    md.append("\n")

    # 6. DIAGRAM TOPOLOGI OTOMATIS (MERMAID)
    md.append("## 6. Diagram Topologi\n")
    md.append("```mermaid")
    md.append("graph TD")
    md.extend(mermaid_nodes)
    md.append("```\n")

    # 7. JADWAL BACKUP (VZDUMP)
    md.append("## 7. Jadwal Backup Otomatis\n")
    backups = pvesh_get("/cluster/backup")
    if backups:
        md.append("| Job ID | Jadwal (Cron) | Storage Tujuan | Mode | Kompresi | Target VMID |")
        md.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for b in backups:
            vmids = b.get("vmid", "Semua (All)")
            md.append(f"| `{b.get('id')}` | `{b.get('schedule')}` | `{b.get('storage')}` | {b.get('mode')} | {b.get('compress')} | `{vmids}` |")
    else:
        md.append("*Tidak ada jadwal backup cluster yang dikonfigurasi.*")
    md.append("\n")

    # Tulis ke file Markdown
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    # Backup mentah file konfigurasi penting
    run_cmd(f"cp /etc/network/interfaces {OUTPUT_DIR}/interfaces.bak")
    run_cmd(f"cp /etc/pve/storage.cfg {OUTPUT_DIR}/storage.cfg.bak")

if __name__ == "__main__":
    generate_docs()
