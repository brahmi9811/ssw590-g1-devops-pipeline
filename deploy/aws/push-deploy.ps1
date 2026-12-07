# T13 step 3: copy deploy/ to the project server (~/project/deploy) and hand over the team SSH addresses for Caddy.
# Run by BD in Windows PowerShell on her PC. Safe to re-run: files are overwritten, .env and secrets/ on the server are kept.
# TEAM_IPS is read from the project security group's SSH rule and copied as a file; it is never printed.
$ErrorActionPreference = 'Stop'
$Server = 'ec2-user@35.153.84.26'
$Key    = "$env:USERPROFILE\.ssh\g1-project.pem"
$Deploy = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path   # this script lives in deploy/aws/
# scp -r copies everything: a local .env or secrets/ would overwrite the server's own, so stop instead (SD's review of PR #5).
foreach ($n in '.env', 'secrets') {
    if (Test-Path (Join-Path $Deploy $n)) { throw "$n exists in $Deploy; remove it so it cannot overwrite the server's copy." }
}

ssh -i $Key $Server 'mkdir -p ~/project'
scp -i $Key -r -q "$Deploy" "${Server}:project/"          # -> ~/project/deploy (dotfiles included)

$tmp = New-TemporaryFile
$ips = aws ec2 describe-security-groups --region us-east-1 --filters Name=group-name,Values=g1-project-sg `
    --query "SecurityGroups[0].IpPermissions[?FromPort==``22``].IpRanges[].CidrIp" --output text
($ips -split '\s+' | Where-Object { $_ }) -join ' ' | Out-File -Encoding ascii $tmp
scp -i $Key -q $tmp "${Server}:project/deploy/.team_ips"
Remove-Item $tmp
ssh -i $Key $Server 'cd ~/project/deploy && find . -type d ! -path "./secrets*" -exec chmod 755 {} + && find . -type f ! -path "./secrets/*" ! -name .env -exec chmod 644 {} + && find . -type f ! -path "./secrets/*" ! -name .env -exec sed -i "s/\r$//" {} + && ls -la && ls server agent jenkins'
