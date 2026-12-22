using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class OdaTipiService : IOdaTipiService
{
    private readonly IOdaTipiRepository _repo;
    public OdaTipiService(IOdaTipiRepository repo) => _repo = repo;

    public Task<List<odaTipi>> TumOdaTipleriniGetirAsync() => _repo.TumOdaTipleriniGetirAsync();
    public Task<odaTipi?> IdIleOdaTipiGetirAsync(int tipId) => _repo.IdIleOdaTipiGetirAsync(tipId);

    public Task<odaTipi> OdaTipiEkleAsync(odaTipi odaTipi)
    {
        if (odaTipi.temelFiyat <= 0)
            throw new ArgumentException("Temel fiyat 0'dan büyük olmalıdır.");
        if (odaTipi.kapasite <= 0)
            throw new ArgumentException("Kapasite 0'dan büyük olmalıdır.");
        return _repo.OdaTipiEkleAsync(odaTipi);
    }

    public Task<odaTipi> OdaTipiGuncelleAsync(odaTipi odaTipi)
    {
        if (odaTipi.temelFiyat <= 0)
            throw new ArgumentException("Temel fiyat 0'dan büyük olmalıdır.");
        return _repo.OdaTipiGuncelleAsync(odaTipi);
    }

    public Task<bool> OdaTipiSilAsync(int tipId) => _repo.OdaTipiSilAsync(tipId);
}
