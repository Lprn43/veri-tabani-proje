using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class RezervasyonService : IRezervasyonService
{
    private readonly IRezervasyonRepository _repo;
    public RezervasyonService(IRezervasyonRepository repo) => _repo = repo;

    public Task<List<Rezervasyon>> TumRezervasyonlariGetirAsync() => _repo.TumRezervasyonlariGetirAsync();
    public Task<List<Rezervasyon>> MisafirRezervasyonlariniGetirAsync(int misafirId) => _repo.MisafireGoreGetirAsync(misafirId);
    public Task<Rezervasyon?> IdIleRezervasyonGetirAsync(int rezervasyonId) => _repo.IdIleRezervasyonGetirAsync(rezervasyonId);

    public async Task<Rezervasyon> RezervasyonOlusturAsync(Rezervasyon rezervasyon)
    {
        if (rezervasyon.cikisTarihi <= rezervasyon.girisTarihi)
            throw new ArgumentException("Çıkış tarihi giriş tarihinden sonra olmalıdır.");

        rezervasyon.olusturmaTarihi = DateOnly.FromDateTime(DateTime.Today);
        if (string.IsNullOrWhiteSpace(rezervasyon.durum))
            rezervasyon.durum = "Onaylı";

        return await _repo.RezervasyonEkleAsync(rezervasyon);
    }

    public async Task<Rezervasyon> RezervasyonIptalEtAsync(int rezervasyonId, int? istekYapanMisafirId = null)
    {
        var rezervasyon = await _repo.IdIleRezervasyonGetirAsync(rezervasyonId)
            ?? throw new KeyNotFoundException("Rezervasyon bulunamadı.");

        if (istekYapanMisafirId.HasValue && rezervasyon.misafirId != istekYapanMisafirId.Value)
            throw new UnauthorizedAccessException("Sadece kendi rezervasyonunuzu iptal edebilirsiniz.");

        rezervasyon.durum = "İptal";
        return await _repo.RezervasyonGuncelleAsync(rezervasyon);
    }
}
