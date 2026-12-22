using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IRezervasyonRepository
{
    Task<List<Rezervasyon>> TumRezervasyonlariGetirAsync();
    Task<List<Rezervasyon>> MisafireGoreGetirAsync(int misafirId);
    Task<Rezervasyon?> IdIleRezervasyonGetirAsync(int rezervasyonId);
    Task<Rezervasyon> RezervasyonEkleAsync(Rezervasyon rezervasyon);
    Task<Rezervasyon> RezervasyonGuncelleAsync(Rezervasyon rezervasyon);
    Task<bool> RezervasyonSilAsync(int rezervasyonId);
}
