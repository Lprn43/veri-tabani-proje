using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IMisafirService
{
    Task<List<Misafir>> TumMisafirleriGetirAsync();
    Task<Misafir?> IdIleMisafirGetirAsync(int misafirId);
    Task<Misafir> MisafirGuncelleAsync(Misafir misafir);
}
