using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class EkHizmetService : IEkHizmetService
{
    private readonly IEkHizmetRepository _repo;
    public EkHizmetService(IEkHizmetRepository repo) => _repo = repo;

    public Task<List<ekHizmet>> TumEkHizmetleriGetirAsync() => _repo.TumEkHizmetleriGetirAsync();
    public Task<ekHizmet?> IdIleEkHizmetGetirAsync(int hizmetId) => _repo.IdIleEkHizmetGetirAsync(hizmetId);

    public Task<ekHizmet> EkHizmetEkleAsync(ekHizmet ekHizmet)
    {
        if (ekHizmet.hizmetFiyati <= 0)
            throw new ArgumentException("Hizmet fiyatı 0'dan büyük olmalıdır.");
        return _repo.EkHizmetEkleAsync(ekHizmet);
    }

    public Task<ekHizmet> EkHizmetGuncelleAsync(ekHizmet ekHizmet) => _repo.EkHizmetGuncelleAsync(ekHizmet);
    public Task<bool> EkHizmetSilAsync(int hizmetId) => _repo.EkHizmetSilAsync(hizmetId);
}
