using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class TemizlikKaydiService : ITemizlikKaydiService
{
    private readonly ITemizlikKaydiRepository _repo;
    public TemizlikKaydiService(ITemizlikKaydiRepository repo) => _repo = repo;

    public Task<List<temizlikKaydi>> TumTemizlikKayitlariniGetirAsync() => _repo.TumTemizlikKayitlariniGetirAsync();
    public Task<temizlikKaydi> TemizlikKaydiEkleAsync(temizlikKaydi kayit) => _repo.TemizlikKaydiEkleAsync(kayit);
    public Task<temizlikKaydi> TemizlikKaydiGuncelleAsync(temizlikKaydi kayit) => _repo.TemizlikKaydiGuncelleAsync(kayit);
}
