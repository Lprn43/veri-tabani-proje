using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class SezonFiyatiService : ISezonFiyatiService
{
    private readonly ISezonFiyatiRepository _repo;
    public SezonFiyatiService(ISezonFiyatiRepository repo) => _repo = repo;

    public Task<List<sezonFiyati>> TumSezonFiyatlariniGetirAsync() => _repo.TumSezonFiyatlariniGetirAsync();
    public Task<sezonFiyati?> IdIleSezonFiyatiGetirAsync(int fiyatId) => _repo.IdIleSezonFiyatiGetirAsync(fiyatId);

    public Task<sezonFiyati> SezonFiyatiEkleAsync(sezonFiyati sezonFiyati)
    {
        if (sezonFiyati.bitisTarih <= sezonFiyati.baslangicTarih)
            throw new ArgumentException("Bitiş tarihi başlangıç tarihinden sonra olmalıdır.");
        if (sezonFiyati.gecelikFiyat <= 0)
            throw new ArgumentException("Gecelik fiyat 0'dan büyük olmalıdır.");
        return _repo.SezonFiyatiEkleAsync(sezonFiyati);
    }

    public Task<sezonFiyati> SezonFiyatiGuncelleAsync(sezonFiyati sezonFiyati)
    {
        if (sezonFiyati.bitisTarih <= sezonFiyati.baslangicTarih)
            throw new ArgumentException("Bitiş tarihi başlangıç tarihinden sonra olmalıdır.");
        return _repo.SezonFiyatiGuncelleAsync(sezonFiyati);
    }

    public Task<bool> SezonFiyatiSilAsync(int fiyatId) => _repo.SezonFiyatiSilAsync(fiyatId);
}
