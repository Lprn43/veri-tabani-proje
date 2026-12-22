using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IPersonelRepository
{
    Task<List<Personel>> TumPersonelleriGetirAsync();
    Task<Personel?> IdIlePersonelGetirAsync(int personelId);
    Task<Personel> PersonelEkleAsync(Personel personel);
    Task<Personel> PersonelGuncelleAsync(Personel personel);
    Task<bool> PersonelSilAsync(int personelId);
}
