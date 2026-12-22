using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IOdaService
{
    Task<List<oda>> TumOdalariGetirAsync();
    Task<oda?> IdIleOdaGetirAsync(int odaId);
    Task<oda> OdaEkleAsync(oda oda);
    Task<oda> OdaGuncelleAsync(oda oda);
    Task<bool> OdaSilAsync(int odaId);
    Task<List<oda>> BosOdaAraAsync(int odaTipiId, int otelId, DateOnly baslangicTarihi, DateOnly bitisTarihi);
}
