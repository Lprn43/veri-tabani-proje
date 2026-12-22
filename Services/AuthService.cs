using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Models.DTOs;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class AuthService : IAuthService
{
    private readonly IKullaniciRepository _kullaniciRepo;
    private readonly IMisafirRepository _misafirRepo;
    private readonly IConfiguration _config;

    public AuthService(IKullaniciRepository kullaniciRepo, IMisafirRepository misafirRepo, IConfiguration config)
    {
        _kullaniciRepo = kullaniciRepo;
        _misafirRepo = misafirRepo;
        _config = config;
    }

    public async Task<AuthResponseDto> KayitOlAsync(RegisterMisafirRequestDto request)
    {
        var mevcut = await _kullaniciRepo.KullaniciAdIleGetirAsync(request.KullaniciAd);
        if (mevcut is not null)
            throw new InvalidOperationException("Bu kullanıcı adı zaten alınmış.");

        var misafir = await _misafirRepo.MisafirEkleAsync(new Misafir
        {
            ad = request.Ad,
            soyad = request.Soyad,
            TCpasaport = request.TcPasaport,
            telNo = request.TelNo,
            ePosta = request.EPosta,
            dogumTarihi = request.DogumTarihi
        });

        var kullanici = await _kullaniciRepo.KullaniciEkleAsync(new kullanici
        {
            kullaniciAd = request.KullaniciAd,
            sifre = request.Sifre,
            rol = "misafir",
            misafirId = misafir.misafirId,
            personelId = null
        });

        return new AuthResponseDto
        {
            Token = JwtUret(kullanici),
            Rol = kullanici.rol,
            MisafirId = kullanici.misafirId,
            PersonelId = kullanici.personelId
        };
    }

    public async Task<AuthResponseDto> GirisYapAsync(LoginRequestDto request)
    {
        var kullanici = await _kullaniciRepo.KullaniciAdIleGetirAsync(request.KullaniciAd);
        if (kullanici is null || kullanici.sifre != request.Sifre)
            throw new UnauthorizedAccessException("Kullanıcı adı veya şifre hatalı.");

        return new AuthResponseDto
        {
            Token = JwtUret(kullanici),
            Rol = kullanici.rol,
            MisafirId = kullanici.misafirId,
            PersonelId = kullanici.personelId
        };
    }

    private string JwtUret(kullanici kullanici)
    {
        var gizliAnahtar = _config["Jwt:Key"] ?? "OtelRezervasyonSuperGizliAnahtar2026!";
        var header = Base64UrlEncode(Encoding.UTF8.GetBytes("{\"alg\":\"HS256\",\"typ\":\"JWT\"}"));
        var payloadObj = new
        {
            sub = kullanici.kulId,
            unique_name = kullanici.kullaniciAd,
            role = kullanici.rol,
            misafirId = kullanici.misafirId,
            personelId = kullanici.personelId,
            exp = DateTimeOffset.UtcNow.AddHours(12).ToUnixTimeSeconds()
        };
        var payload = Base64UrlEncode(Encoding.UTF8.GetBytes(JsonSerializer.Serialize(payloadObj)));
        var imzaGirdisi = $"{header}.{payload}";

        using var hmac = new HMACSHA256(Encoding.UTF8.GetBytes(gizliAnahtar));
        var imza = Base64UrlEncode(hmac.ComputeHash(Encoding.UTF8.GetBytes(imzaGirdisi)));
        return $"{imzaGirdisi}.{imza}";
    }

    private static string Base64UrlEncode(byte[] veri) =>
        Convert.ToBase64String(veri).TrimEnd('=').Replace('+', '-').Replace('/', '_');
}
