# Optional Windows backup export for Mi9 RC1. Requires a trusted adb.exe.
# No access to block devices, no install, no reboot and no changes on the phone.
# Choose a local, private non-synced directory outside the public release.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$AdbPath,
    [Parameter(Mandatory=$true)][string]$Directory
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$adb = Get-Item -LiteralPath $AdbPath
$parent = Get-Item -LiteralPath $Directory
if ($adb.PSIsContainer -or $adb.Name -ine 'adb.exe' -or $adb.PSProvider.Name -ne 'FileSystem') {
    throw 'Specify the full path to your Android SDK Platform-Tools adb.exe.'
}
if (!$parent.PSIsContainer -or $parent.PSProvider.Name -ne 'FileSystem' -or $parent.FullName -notmatch '^[A-Za-z]:\\') {
    throw 'Choose an existing local private backup directory.'
}
$hostVolume = [System.IO.DriveInfo]::new($parent.Root.Name)
if ($hostVolume.DriveType -ne 'Fixed' -or $hostVolume.AvailableFreeSpace -lt 1536MB) {
    throw 'Select a local fixed drive with at least 1.5 GiB free.'
}
$release = [IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\') + '\'
$up = [IO.Directory]::GetParent($PSScriptRoot)
if ($null -ne $up -and [IO.File]::Exists([IO.Path]::Combine($up.FullName,'Mi9-Cepheus-RC1-Prebuilt.zip'))) {
    $release = $up.FullName.TrimEnd('\') + '\'
}
if (($parent.FullName.TrimEnd('\') + '\').StartsWith($release, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Never put private backups in the release directory.'
}
function Read-Mi9UsbOutput([string]$Command, [int]$Limit, [IO.Stream]$OutputStream) {
    $process = [Diagnostics.Process]::new()
    $psi = $process.StartInfo
    $psi.FileName = $adb.FullName
    $psi.WorkingDirectory = $adb.DirectoryName
    $psi.Arguments = '-d exec-out ' + $Command
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $active = $false
    try {
        if (!$process.Start()) { throw 'Cannot start adb.' }
        $active = $true
        $errors = $process.StandardError.ReadToEndAsync()
        $stream = $process.StandardOutput.BaseStream
        $buf = [byte[]]::new(262144)
        $clock = [Diagnostics.Stopwatch]::StartNew()
        $count = 0
        while ($true) {
            $read = $stream.ReadAsync($buf, 0, $buf.Length)
            if (!$read.Wait(90000) -or $clock.Elapsed.TotalSeconds -gt 240) {
                throw 'USB read timed out. Check USB debugging and Magisk permission.'
            }
            $size = $read.Result
            if (!$size) { break }
            $count += $size
            if ($count -gt $Limit) { throw 'Unexpected USB output size. Stop.' }
            $OutputStream.Write($buf,0,$size)
        }
        if (!$process.WaitForExit(10000) -or $process.ExitCode -ne 0 -or !$errors.Wait(10000)) {
            throw 'USB read failed. Connect exactly one authorized phone and check root access.'
        }
    } finally {
        if ($active -and !$process.WaitForExit(1000)) {
            try { $process.Kill() } catch { Write-Verbose 'USB client ended during cleanup.' }
        }
        $process.Dispose()
    }
}
function Read-Mi9UsbText([string]$Command) {
    $m = [IO.MemoryStream]::new()
    try {
        Read-Mi9UsbOutput $Command 512 $m
        return [Text.Encoding]::ASCII.GetString($m.ToArray()).Trim()
    } finally { $m.Dispose() }
}
if ((Read-Mi9UsbText 'getprop ro.product.device') -cne 'cepheus' -or
    (Read-Mi9UsbText 'getprop ro.build.version.incremental') -cne 'V12.5.6.0.RFACNXM') {
    throw 'The connected device or firmware does not match.'
}
Write-Host 'Check the phone for the Magisk USB shell authorization prompt.'
$receipt = Read-Mi9UsbText 'su -c "cat /data/adb/mi9-cepheus-rc1/ready.sha256"'
if ($receipt -cnotmatch '\A([a-f0-9]{64})  boot-before\.img\r?\n[a-f0-9]{64}  candidate\.img\z') {
    throw 'Missing or invalid receipt. First check the module preflight and root permission.'
}
$expected = $Matches[1]
$sub = 'mi9-private-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$target = (New-Item -Path $parent.FullName -Name $sub -ItemType Directory -ErrorAction Stop).FullName
$partial = [IO.Path]::Combine($target,'UNVERIFIED.part')
$file = [IO.Path]::Combine($target,'boot-before.img')
$handle = [IO.File]::Open($partial, 'CreateNew', 'Write', 'None')
try {
    Read-Mi9UsbOutput 'su -c "cat /data/adb/mi9-cepheus-rc1/boot-before.img"' 134217728 $handle
    $handle.Flush($true)
    if ($handle.Length -ne 134217728) { throw 'Incomplete backup. Do not use the .part file.' }
} finally { $handle.Dispose() }
$header = [byte[]]::new(8)
$check = [IO.File]::OpenRead($partial)
try {
    if ($check.Read($header,0,8) -ne 8 -or [Text.Encoding]::ASCII.GetString($header) -cne 'ANDROID!') {
        throw 'Wrong header. Stop here.'
    }
} finally { $check.Dispose() }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $partial).Hash -ine $expected) {
    throw 'SHA-256 mismatch. Do not use the .part file.'
}
[IO.File]::Move($partial,$file)
[IO.File]::WriteAllText([IO.Path]::Combine($target,'SHA256SUMS'),$expected + '  boot-before.img' + [char]10,[Text.Encoding]::ASCII)
Write-Host 'Verified 128 MiB private boot backup. Keep it offline. Never publish it.'
Write-Host $file
