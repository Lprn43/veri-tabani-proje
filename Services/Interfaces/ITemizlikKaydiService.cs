using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface ITemizlikKaydiService
{
    Task<List<temizlikKaydi>> TumTemizlikKayitlariniGetirAsync();
    Task<temizlikKaydi> TemizlikKaydiEkleAsync(temizlikKaydi kayit);
    Task<temizlikKaydi> TemizlikKaydiGuncelleAsync(temizlikKaydi kayit);
}
