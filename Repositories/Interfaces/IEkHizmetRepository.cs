using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IEkHizmetRepository
{
    Task<List<ekHizmet>> TumEkHizmetleriGetirAsync();
    Task<ekHizmet?> IdIleEkHizmetGetirAsync(int hizmetId);
    Task<ekHizmet> EkHizmetEkleAsync(ekHizmet ekHizmet);
    Task<ekHizmet> EkHizmetGuncelleAsync(ekHizmet ekHizmet);
    Task<bool> EkHizmetSilAsync(int hizmetId);
}
