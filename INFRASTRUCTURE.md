# Dokumentasi Infrastruktur Proxmox: `aedoco`

**Terakhir diperbarui:** `2026-12-09 11:30:22`  
**Versi Proxmox:** `pve-manager/9.2.4/5e5ae681198514d4 (running kernel: 7.0.14-2-pve)`

## 1. Spesifikasi Hardware & Node

| Node | Status | CPU Model / Cores | RAM Total | Uptime |
| :--- | :--- | :--- | :--- | :--- |
| **aedoco** | online | Intel(R) Core(TM) i5-3470 CPU @ 3.20GHz (4 vCPU) | 27.10 GB | 909.5 jam |


## 2. Penyimpanan (Storage)

| Storage ID | Tipe | Konten | Total | Terpakai | Tersedia | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `local` | dir | iso,vztmpl,backup,import | 93.93 GB | 6.37 GB | 82.75 GB | Aktif |
| `local-lvm` | lvmthin | images,rootdir | 337.86 GB | 163.09 GB | 174.78 GB | Aktif |
| `hdd-backup` | dir | backup | 219.19 GB | 156.58 GB | 51.40 GB | Aktif |


## 3. Konfigurasi Jaringan

| Interface | Tipe | IP / CIDR | Gateway | Bridge Ports | Komentar |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `nic0` | eth | `-` | `-` | `-` | - |
| `vmbr0` | bridge | `192.168.1.50/24` | `192.168.1.1` | `nic0` | - |


## 4. Daftar Virtual Machine (QEMU)

| VMID | Nama | Status | vCPU | RAM | Disk | IP Address | Deskripsi/Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `100` | **aedoco-prod** | running | 4 | 10.00 GB | 200.00 GB | `192.168.1.51, 172.18.0.1, 172.19.0.1, 172.17.0.1` | - |
| `200` | **aedoco-staging** | running | 2 | 2.34 GB | 32.00 GB | `192.168.1.52, 172.17.0.1, 172.19.0.1, 172.18.0.1` | - |
| `300` | **aedoco-infra** | running | 2 | 5.40 GB | 200.00 GB | `192.168.1.53, 172.19.0.1, 172.18.0.1, 172.20.0.1, 172.17.0.1` | - |
| `900` | **Debian-13-Master** | stopped | 4 | 10.00 GB | 200.00 GB | `-` | - |


## 5. Daftar LXC Container

| CTID | Nama | Status | vCPU | RAM | Disk | IP Address | Deskripsi/Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |


## 6. Diagram Topologi

```mermaid
graph TD
    Host["aedoco (Proxmox Host)"]
    Host --> VM100["VM 100: aedoco-prod<br/>IP: 192.168.1.51, 172.18.0.1, 172.19.0.1, 172.17.0.1"]
    Host --> VM200["VM 200: aedoco-staging<br/>IP: 192.168.1.52, 172.17.0.1, 172.19.0.1, 172.18.0.1"]
    Host --> VM300["VM 300: aedoco-infra<br/>IP: 192.168.1.53, 172.19.0.1, 172.18.0.1, 172.20.0.1, 172.17.0.1"]
    Host --> VM900["VM 900: Debian-13-Master<br/>IP: -"]
```

## 7. Jadwal Backup Otomatis

| Job ID | Jadwal (Cron) | Storage Tujuan | Mode | Kompresi | Target VMID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `backup-2cb7935e-f6b6` | `02:00` | `hdd-backup` | snapshot | zstd | `100,200,300` |

