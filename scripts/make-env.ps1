# Creates a .env file with random secrets in the CURRENT folder, unless one already exists.
# Used by setup.bat and by the offline package's start.bat, so nobody has to edit .env by hand.
$ErrorActionPreference = 'Stop'
$envFile = Join-Path (Get-Location).Path '.env'

if (Test-Path $envFile) {
    Write-Host 'Keeping your existing .env'
    exit 0
}

function New-Secret([int]$Length, [string]$Chars) {
    $bytes = New-Object byte[] $Length
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $out = ''
    foreach ($b in $bytes) { $out += $Chars[$b % $Chars.Length] }
    return $out
}

$alnum = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
$code  = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'

$text = @(
    "CAI_SECRET_KEY=$(New-Secret 48 $alnum)",
    "CAI_DB_PASSWORD=$(New-Secret 24 $alnum)",
    "CAI_DB_ROOT_PASSWORD=$(New-Secret 24 $alnum)",
    "CAI_TEACHER_CODE=$(New-Secret 8 $code)"
) -join "`n"

# UTF-8 without a BOM, so Docker Compose reads the first line correctly
[System.IO.File]::WriteAllText($envFile, $text + "`n", (New-Object System.Text.UTF8Encoding($false)))
Write-Host 'Created .env with random passwords'
