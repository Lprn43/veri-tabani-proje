using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface ISezonFiyatiService
{
    Task<List<sezonFiyati>> TumSezonFiyatlariniGetirAsync();
    Task<sezonFiyati?> IdIleSezonFiyatiGetirAsync(int fiyatId);
    Task<sezonFiyati> SezonFiyatiEkleAsync(sezonFiyati sezonFiyati);
    Task<sezonFiyati> SezonFiyatiGuncelleAsync(sezonFiyati sezonFiyati);
    Task<bool> SezonFiyatiSilAsync(int fiyatId);
}
