using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IOdaRepository
{
    Task<List<oda>> TumOdalariGetirAsync();
    Task<oda?> IdIleOdaGetirAsync(int odaId);
    Task<oda> OdaEkleAsync(oda oda);
    Task<oda> OdaGuncelleAsync(oda oda);
    Task<bool> OdaSilAsync(int odaId);
    Task<List<oda>> BosOdalariGetirAsync(int odaTipiId,int otelId,DateOnly baslangicTarihi,DateOnly bitisTarihi);
}