using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface ITemizlikKaydiRepository
{
    Task<List<temizlikKaydi>> TumTemizlikKayitlariniGetirAsync();
    Task<temizlikKaydi?> IdIleGetirAsync(int temizlikKaydiId);
    Task<temizlikKaydi> TemizlikKaydiEkleAsync(temizlikKaydi kayit);
    Task<temizlikKaydi> TemizlikKaydiGuncelleAsync(temizlikKaydi kayit);
}
