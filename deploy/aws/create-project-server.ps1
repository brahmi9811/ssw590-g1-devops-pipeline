# T13 step 1: create the final-project server. Run by BD in Windows PowerShell 5.1 on her PC (AWS CLI, us-east-1).
# Creates: key pair g1-project (private key saved to ~/.ssh only), security group g1-project-sg,
# t3.medium Amazon Linux 2023 with 30 GB gp3, and one Elastic IP. Every resource is tagged project=ssw590-final
# so the teardown can find it. The SSH rule copies the two team /32 addresses from the assignments server's group,
# so no address is typed or printed here. Safe to stop and re-run: each step skips what already exists.
$ErrorActionPreference = 'Stop'
$Region   = 'us-east-1'
$Ami      = 'ami-0ba6f88277b01a779'        # al2023-ami-2023.12.20261127.0-kernel-6.12-x86_64 (Nov 27, 2026)
$Vpc      = 'vpc-08a308ecc88120f9f'        # default VPC
$Subnet   = 'subnet-0f029655f57969079'     # same subnet as the assignments server
$OldSg    = 'sg-0415c75429368eb85'         # assignments server: source of the two team SSH addresses
$KeyFile  = "$env:USERPROFILE\.ssh\g1-project.pem"
function Tags($type) { "ResourceType=$type,Tags=[{Key=Name,Value=g1-project},{Key=project,Value=ssw590-final}]" }

# 1. Key pair (the private key never leaves this PC)
if (-not (aws ec2 describe-key-pairs --region $Region --filters Name=key-name,Values=g1-project --query "KeyPairs[].KeyName" --output text)) {
    aws ec2 create-key-pair --region $Region --key-name g1-project --key-type ed25519 --tag-specifications (Tags 'key-pair') `
        --query KeyMaterial --output text | Out-File -Encoding ascii $KeyFile
    icacls $KeyFile /inheritance:r /grant:r "$($env:USERNAME):(R)" | Out-Null   # OpenSSH refuses keys others can read
    Write-Host "key saved: $KeyFile"
}

# 2. Security group: 80/443 from anywhere, 22 from the two team addresses only
$Sg = aws ec2 describe-security-groups --region $Region --filters Name=group-name,Values=g1-project-sg --query "SecurityGroups[0].GroupId" --output text
if ($Sg -eq 'None' -or -not $Sg) {
    $Sg = aws ec2 create-security-group --region $Region --group-name g1-project-sg --vpc-id $Vpc `
        --description "SSW590 final project: web public, SSH team only" --tag-specifications (Tags 'security-group') --query GroupId --output text
    foreach ($p in 80, 443) { aws ec2 authorize-security-group-ingress --region $Region --group-id $Sg --protocol tcp --port $p --cidr 0.0.0.0/0 | Out-Null }
    $team = aws ec2 describe-security-groups --region $Region --group-ids $OldSg --query "SecurityGroups[0].IpPermissions[?FromPort==``22``].IpRanges[].CidrIp" --output text
    foreach ($c in ($team -split '\s+' | Where-Object { $_ })) { aws ec2 authorize-security-group-ingress --region $Region --group-id $Sg --protocol tcp --port 22 --cidr $c | Out-Null }
    Write-Host "security group: $Sg (SSH rules copied: $(($team -split '\s+' | Where-Object { $_ }).Count))"
}

# 3. Instance: t3.medium, 30 GB gp3 encrypted, IMDSv2 only. User data installs Docker and git only.
$Inst = aws ec2 describe-instances --region $Region --filters Name=tag:project,Values=ssw590-final "Name=instance-state-name,Values=pending,running,stopping,stopped" --query "Reservations[].Instances[].InstanceId" --output text
if (-not $Inst) {
    $ud = "$env:TEMP\g1-project-userdata.sh"
    @'
#!/bin/bash
set -eux
dnf -y update
dnf -y install docker git
systemctl enable --now docker
usermod -aG docker ec2-user
hostnamectl set-hostname g1-project
'@ | Out-File -Encoding ascii $ud
    $Inst = aws ec2 run-instances --region $Region --image-id $Ami --instance-type t3.medium --key-name g1-project `
        --subnet-id $Subnet --security-group-ids $Sg --user-data "file://$ud" `
        --block-device-mappings "DeviceName=/dev/xvda,Ebs={VolumeSize=30,VolumeType=gp3,Encrypted=true,DeleteOnTermination=true}" `
        --metadata-options "HttpTokens=required,HttpEndpoint=enabled" `
        --tag-specifications (Tags 'instance') (Tags 'volume') --query "Instances[0].InstanceId" --output text
    Write-Host "instance: $Inst (waiting until running)"
    aws ec2 wait instance-running --region $Region --instance-ids $Inst
}

# 4. Elastic IP, attached (an unattached one is billed: release it at teardown)
$Eip = aws ec2 describe-addresses --region $Region --filters Name=tag:project,Values=ssw590-final --query "Addresses[0].[AllocationId,PublicIp]" --output text
if ($Eip -eq 'None' -or -not $Eip) {
    $alloc = aws ec2 allocate-address --region $Region --domain vpc --tag-specifications (Tags 'elastic-ip') --query AllocationId --output text
    aws ec2 associate-address --region $Region --instance-id $Inst --allocation-id $alloc | Out-Null
}
aws ec2 describe-instances --region $Region --instance-ids $Inst `
    --query "Reservations[0].Instances[0].[InstanceId,InstanceType,State.Name,PublicIpAddress]" --output table
