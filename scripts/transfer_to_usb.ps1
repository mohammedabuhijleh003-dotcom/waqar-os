# WAQAR OS USB transfer helper (REVIEW BEFORE USE)
# SAFE RULES:
# - Does NOT format disk. Does NOT delete existing files. Does NOT write Fedora ISO.
# - Copies only the migration package file(s) to an existing, writable folder on the USB.
# - User must verify target path.

param(
  [Parameter(Mandatory=$true)][string]$SourcePackage,
  [Parameter(Mandatory=$true)][string]$TargetFolder
)

if (!(Test-Path $SourcePackage)) { throw "Source package not found: $SourcePackage" }
if (!(Test-Path $TargetFolder)) { throw "Target folder not found: $TargetFolder" }

Write-Host "This will COPY (not move, not delete) the package to:" $TargetFolder
Write-Host "Source:" $SourcePackage
$confirm = Read-Host "Type COPY to continue"
if ($confirm -ne "COPY") { Write-Host "Aborted. No changes made."; exit 1 }

Copy-Item -Path $SourcePackage -Destination $TargetFolder -Force
Write-Host "Copy complete. Verify checksum on destination."
