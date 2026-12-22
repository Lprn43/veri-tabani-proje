using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface ISezonFiyatiRepository
{
    Task<List<sezonFiyati>> TumSezonFiyatlariniGetirAsync();
    Task<sezonFiyati?> IdIleSezonFiyatiGetirAsync(int fiyatId);
    Task<sezonFiyati> SezonFiyatiEkleAsync(sezonFiyati sezonFiyati);
    Task<sezonFiyati> SezonFiyatiGuncelleAsync(sezonFiyati sezonFiyati);
    Task<bool> SezonFiyatiSilAsync(int fiyatId);
}
