using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IEkHizmetService
{
    Task<List<ekHizmet>> TumEkHizmetleriGetirAsync();
    Task<ekHizmet?> IdIleEkHizmetGetirAsync(int hizmetId);
    Task<ekHizmet> EkHizmetEkleAsync(ekHizmet ekHizmet);
    Task<ekHizmet> EkHizmetGuncelleAsync(ekHizmet ekHizmet);
    Task<bool> EkHizmetSilAsync(int hizmetId);
}
