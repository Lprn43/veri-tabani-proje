using OtelRezervasyonAPI.Models.DTOs;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class RaporService : IRaporService
{
    private readonly IRaporRepository _repo;
    public RaporService(IRaporRepository repo) => _repo = repo;

    public Task<DolulukGelirRaporDto> DolulukVeGelirRaporuGetirAsync(int otelId, DateOnly baslangicTarih, DateOnly bitisTarih)
    {
        if (bitisTarih < baslangicTarih)
            throw new ArgumentException("Bitiş tarihi başlangıç tarihinden küçük olamaz.");
        return _repo.DolulukVeGelirRaporuGetirAsync(otelId, baslangicTarih, bitisTarih);
    }
}
