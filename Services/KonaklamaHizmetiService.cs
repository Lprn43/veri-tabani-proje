using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class KonaklamaHizmetiService : IKonaklamaHizmetiService
{
    private readonly IKonaklamaHizmetiRepository _repo;
    public KonaklamaHizmetiService(IKonaklamaHizmetiRepository repo) => _repo = repo;

    public Task<List<KonaklamaHizmeti>> KonaklamayaGoreGetirAsync(int konaklamaId) => _repo.KonaklamayaGoreGetirAsync(konaklamaId);

    public Task<KonaklamaHizmeti> KonaklamaHizmetiEkleAsync(KonaklamaHizmeti hizmet)
    {
        if (hizmet.adet is <= 0)
            throw new ArgumentException("Adet 0'dan büyük olmalıdır.");
        hizmet.tarih ??= DateOnly.FromDateTime(DateTime.Today);
        return _repo.KonaklamaHizmetiEkleAsync(hizmet);
    }

    public Task<bool> KonaklamaHizmetiSilAsync(int konaklamaHizmetId) => _repo.KonaklamaHizmetiSilAsync(konaklamaHizmetId);
}
