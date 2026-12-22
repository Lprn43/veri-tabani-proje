using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class PersonelService : IPersonelService
{
    private readonly IPersonelRepository _repo;
    public PersonelService(IPersonelRepository repo) => _repo = repo;

    public Task<List<Personel>> TumPersonelleriGetirAsync() => _repo.TumPersonelleriGetirAsync();
    public Task<Personel?> IdIlePersonelGetirAsync(int personelId) => _repo.IdIlePersonelGetirAsync(personelId);
    public Task<Personel> PersonelEkleAsync(Personel personel) => _repo.PersonelEkleAsync(personel);
    public Task<Personel> PersonelGuncelleAsync(Personel personel) => _repo.PersonelGuncelleAsync(personel);
    public Task<bool> PersonelSilAsync(int personelId) => _repo.PersonelSilAsync(personelId);
}
