using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class OdemeService : IOdemeService
{
    private readonly IOdemeRepository _repo;
    public OdemeService(IOdemeRepository repo) => _repo = repo;

    public Task<List<Odeme>> TumOdemeleriGetirAsync() => _repo.TumOdemeleriGetirAsync();
    public Task<List<Odeme>> KonaklamayaGoreGetirAsync(int konaklamaId) => _repo.KonaklamayaGoreGetirAsync(konaklamaId);

    public Task<Odeme> OdemeAlAsync(Odeme odeme)
    {
        if (odeme.tutar <= 0)
            throw new ArgumentException("Ödeme tutarı 0'dan büyük olmalıdır.");
        odeme.tarih = DateOnly.FromDateTime(DateTime.Today);
        return _repo.OdemeEkleAsync(odeme);
    }
}
