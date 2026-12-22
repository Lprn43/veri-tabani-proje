param(
    [string]$BaseUrl = "http://localhost:5000"
)

$ErrorActionPreference = "Continue"

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Path,
        [object]$Body = $null
    )

    $url = "$BaseUrl$Path"
    try {
        if ($null -ne $Body) {
            $json = $Body | ConvertTo-Json -Depth 5
            $res = Invoke-WebRequest -Uri $url -Method $Method -ContentType "application/json" -Body $json -UseBasicParsing -TimeoutSec 10
        } else {
            $res = Invoke-WebRequest -Uri $url -Method $Method -UseBasicParsing -TimeoutSec 10
        }
        Write-Host "[OK]   $Method $Path -> $($res.StatusCode) ($Name)" -ForegroundColor Green
    }
    catch {
        $status = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode } else { "ERR" }
        if ($Name -like "*401 beklenir*" -and $status -eq 401) {
            Write-Host "[OK]   $Method $Path -> 401 ($Name)" -ForegroundColor Green
        } else {
            Write-Host "[FAIL] $Method $Path -> $status ($Name) | $($_.Exception.Message)" -ForegroundColor Red
        }
    }
}

Write-Host "=== OtelRezervasyonAPI Endpoint Kontrolü ($BaseUrl) ===" -ForegroundColor Cyan

# 1. Temel DB ve Listeleme (GET) Kontrolleri
Test-Endpoint -Name "DB Bağlantı Testi" -Method "GET" -Path "/test-db"
Test-Endpoint -Name "Oteller" -Method "GET" -Path "/api/otel"
Test-Endpoint -Name "Oda Tipleri" -Method "GET" -Path "/api/odatipi"
Test-Endpoint -Name "Odalar" -Method "GET" -Path "/api/oda"
Test-Endpoint -Name "Boş Oda Arama (SP)" -Method "GET" -Path "/api/oda/bos?odaTipiId=1&otelId=1&baslangic=2026-07-01&bitis=2026-07-05"
Test-Endpoint -Name "Sezon Fiyatları" -Method "GET" -Path "/api/sezonfiyati"
Test-Endpoint -Name "Misafirler" -Method "GET" -Path "/api/misafir"
Test-Endpoint -Name "Personeller" -Method "GET" -Path "/api/personel"
Test-Endpoint -Name "Rezervasyonlar" -Method "GET" -Path "/api/rezervasyon"
Test-Endpoint -Name "Konaklamalar" -Method "GET" -Path "/api/konaklama"
Test-Endpoint -Name "Bugün Giren/Çıkanlar (View)" -Method "GET" -Path "/api/konaklama/bugun"
Test-Endpoint -Name "Ek Hizmetler" -Method "GET" -Path "/api/ekhizmet"
Test-Endpoint -Name "Ödemeler" -Method "GET" -Path "/api/odeme"
Test-Endpoint -Name "Temizlik Kayıtları" -Method "GET" -Path "/api/temizlikkaydi"
Test-Endpoint -Name "İşlem Logları" -Method "GET" -Path "/api/islemlog"
Test-Endpoint -Name "Doluluk ve Gelir Raporu (SP)" -Method "GET" -Path "/api/rapor/doluluk-ve-gelir?otelId=1&baslangic=2026-01-01&bitis=2026-12-31"

# 2. Auth (Login) Testi - Hatalı girişle 401 dönüp dönmediğini doğrular
Test-Endpoint -Name "Auth Login (401 beklenir)" -Method "POST" -Path "/api/auth/login" -Body @{
    kullaniciAd = "olmayan_kullanici"
    sifre = "yanlis"
}

Write-Host "=== Kontrol Tamamlandı ===" -ForegroundColor Cyan
