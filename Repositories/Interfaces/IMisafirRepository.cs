using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IMisafirRepository
{
    Task<List<Misafir>> TumMisafirleriGetirAsync();
    Task<Misafir?> IdIleMisafirGetirAsync(int misafirId);
    Task<Misafir?> EpostaIleMisafirGetirAsync(string ePosta);
    Task<Misafir> MisafirEkleAsync(Misafir misafir);
    Task<Misafir> MisafirGuncelleAsync(Misafir misafir);
    Task<bool> MisafirSilAsync(int misafirId);
}
