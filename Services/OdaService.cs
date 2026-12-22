using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class OdaService : IOdaService
{
    private readonly IOdaRepository _repo;
    public OdaService(IOdaRepository repo) => _repo = repo;

    public Task<List<oda>> TumOdalariGetirAsync() => _repo.TumOdalariGetirAsync();
    public Task<oda?> IdIleOdaGetirAsync(int odaId) => _repo.IdIleOdaGetirAsync(odaId);
    public Task<oda> OdaEkleAsync(oda oda) => _repo.OdaEkleAsync(oda);
    public Task<oda> OdaGuncelleAsync(oda oda) => _repo.OdaGuncelleAsync(oda);
    public Task<bool> OdaSilAsync(int odaId) => _repo.OdaSilAsync(odaId);

    public Task<List<oda>> BosOdaAraAsync(int odaTipiId, int otelId, DateOnly baslangicTarihi, DateOnly bitisTarihi)
    {
        if (bitisTarihi <= baslangicTarihi)
            throw new ArgumentException("Çıkış tarihi, giriş tarihinden sonra olmalıdır.");
        return _repo.BosOdalariGetirAsync(odaTipiId, otelId, baslangicTarihi, bitisTarihi);
    }
}
