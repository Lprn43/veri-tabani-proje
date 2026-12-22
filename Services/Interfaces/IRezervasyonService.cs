using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IRezervasyonService
{
    Task<List<Rezervasyon>> TumRezervasyonlariGetirAsync();
    Task<List<Rezervasyon>> MisafirRezervasyonlariniGetirAsync(int misafirId);
    Task<Rezervasyon?> IdIleRezervasyonGetirAsync(int rezervasyonId);
    Task<Rezervasyon> RezervasyonOlusturAsync(Rezervasyon rezervasyon);
    Task<Rezervasyon> RezervasyonIptalEtAsync(int rezervasyonId, int? istekYapanMisafirId = null);
}
