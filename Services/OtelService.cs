using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class OtelService : IOtelService
{
    private readonly IOtelRepository _repo;
    public OtelService(IOtelRepository repo) => _repo = repo;

    public Task<List<Otel>> TumOtelleriGetirAsync() => _repo.TumOtelleriGetirAsync();
    public Task<Otel?> IdIleOtelGetirAsync(int otelId) => _repo.IdIleOtelGetirAsync(otelId);

    public Task<Otel> OtelEkleAsync(Otel otel)
    {
        if (otel.yildizMiktari is < 1 or > 5)
            throw new ArgumentException("Yıldız miktarı 1 ile 5 arasında olmalıdır.");
        return _repo.OtelEkleAsync(otel);
    }

    public Task<Otel> OtelGuncelleAsync(Otel otel)
    {
        if (otel.yildizMiktari is < 1 or > 5)
            throw new ArgumentException("Yıldız miktarı 1 ile 5 arasında olmalıdır.");
        return _repo.OtelGuncelleAsync(otel);
    }

    public Task<bool> OtelSilAsync(int otelId) => _repo.OtelSilAsync(otelId);
}
