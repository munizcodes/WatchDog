if (!(Test-Path .env)) {
  "ADMIN_USER=gabriel`nADMIN_PASS=$([guid]::NewGuid().ToString('N'))`nPOSTGRES_PASSWORD=$([guid]::NewGuid().ToString('N'))" | Set-Content .env -Encoding ascii
}
docker compose build web
if ($LASTEXITCODE -eq 0) { docker compose up -d --no-build --wait }
