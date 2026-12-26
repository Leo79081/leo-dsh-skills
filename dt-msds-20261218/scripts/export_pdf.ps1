# Word COM -> PDF export (Dongtai doc pipeline, Word 12.0 on this machine).
# NOTE: keep this file ASCII-only. Windows PowerShell 5.1 mis-reads BOM-less UTF-8
#       non-ASCII comments and throws a ParserError.
# Usage:
#   powershell -ExecutionPolicy Bypass -File export_pdf.ps1 -Src "D:\path\xxx.docx"
#   powershell -ExecutionPolicy Bypass -File export_pdf.ps1 -Src "D:\a.docx" -Dst "D:\b.pdf"
# Note: Quit() often raises an RPC error; if "EXPORT OK" was printed, the PDF is fine.
param(
    [Parameter(Mandatory = $true)][string]$Src,
    [string]$Dst = ""
)
if ([string]::IsNullOrEmpty($Dst)) { $Dst = [System.IO.Path]::ChangeExtension($Src, ".pdf") }
if (-not (Test-Path $Src)) { Write-Output "ERROR: src not found: $Src"; exit 1 }

$w = New-Object -ComObject Word.Application
$w.Visible = $false
# 3rd arg ReadOnly=true: no ~$ lock file, source file untouched
$d = $w.Documents.Open($Src, $false, $true)
try {
    $d.ExportAsFixedFormat($Dst, 17)   # 17 = wdFormatPDF
    Write-Output "EXPORT OK: $Dst"
}
catch {
    Write-Output ("EXPORT FAIL: " + $_.Exception.Message)
}
try { $d.Close(0) } catch { }
try { $w.Quit() } catch { }
