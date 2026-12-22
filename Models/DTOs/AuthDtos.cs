namespace OtelRezervasyonAPI.Models.DTOs;

public class LoginRequestDto
{
    public string KullaniciAd { get; set; } = "";
    public string Sifre { get; set; } = "";
}

public class RegisterMisafirRequestDto
{
    public string KullaniciAd { get; set; } = "";
    public string Sifre { get; set; } = "";
    public string Ad { get; set; } = "";
    public string Soyad { get; set; } = "";
    public string TcPasaport { get; set; } = "";
    public string TelNo { get; set; } = "";
    public string EPosta { get; set; } = "";
    public DateOnly DogumTarihi { get; set; }
}

public class AuthResponseDto
{
    public string Token { get; set; } = "";
    public string Rol { get; set; } = "";
    public int? MisafirId { get; set; }
    public int? PersonelId { get; set; }
}
