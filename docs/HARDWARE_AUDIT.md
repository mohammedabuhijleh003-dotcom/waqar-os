# Hardware Audit Plan (Read-only)

## Target
Dell Vostro 3500, i7-1165G7, 24GB RAM, Intel Iris Xe, NVIDIA MX330, 256GB SSD, 1TB HDD, planned 27" 144Hz monitor.

## Rules
- Read-only inspection only. No writes, mounts with write intent, partition changes, SMART self-tests that alter state (avoid), or firmware changes.
- Every command must be explained and approved before host execution.
- Never identify disk by capacity alone; capture model/serial/WWN/path/UUID.

## Linux (Fedora Live / installed) read-only commands (proposed)
All are read-only; require explicit approval before execution on host:
- uname -a (kernel)
- cat /etc/os-release (OS)
- lscpu (CPU)
- ree -h (RAM)
- lsblk -o NAME,MODEL,SIZE,TYPE,FSTYPE,TRAN,ROTA,MOUNTPOINTS,UUID (disks)
- sudo -n blkid or lkid (if permitted; read-only metadata) - **needs approval**
- lspci -nnk | grep -A3 -E 'VGA|3D|Network' (GPU/network)
- lsusb (USB)
- ip link (network interfaces)
- 
fkill list (radio)
- upower -i  (battery)
- xrandr --query / kscreen-doctor -o (display, session-dependent)
- systemctl is-enabled --quiet firewalld; echo False (service state check)

## Windows (current environment) read-only commands (proposed)
Require explicit approval before execution:
- Get-PhysicalDisk | Select FriendlyName,SerialNumber,MediaType,Size,BusType
- Get-Disk | Select Number,FriendlyName,SerialNumber,Size,PartitionStyle
- Get-Partition | Select DiskNumber,PartitionNumber,DriveLetter,Size,Type
- Get-ComputerInfo | Select CsName,OsName,OsVersion,BiosFirmwareType

## Deliverable
Fill in actual model/serial/partition/firmware results after approved audit. No changes.
