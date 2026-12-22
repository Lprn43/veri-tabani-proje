using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IPersonelService
{
    Task<List<Personel>> TumPersonelleriGetirAsync();
    Task<Personel?> IdIlePersonelGetirAsync(int personelId);
    Task<Personel> PersonelEkleAsync(Personel personel);
    Task<Personel> PersonelGuncelleAsync(Personel personel);
    Task<bool> PersonelSilAsync(int personelId);
}
