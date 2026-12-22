using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Models.DTOs;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IKonaklamaRepository
{
    Task<List<Konaklama>> TumKonaklamalariGetirAsync();
    Task<List<Konaklama>> MisafireGoreGecmisGetirAsync(int misafirId);
    Task<Konaklama?> IdIleKonaklamaGetirAsync(int konaklamaId);
    Task<Konaklama> KonaklamaEkleAsync(Konaklama konaklama);
    Task<Konaklama> KonaklamaGuncelleAsync(Konaklama konaklama);
    Task<List<BugunGirenCikanDto>> BugunGirenVeCikanlariGetirAsync();
    Task<KonaklamaTutarDto?> KonaklamaTutarHesaplaAsync(int konaklamaId);
    Task CheckOutYapAsync(int konaklamaId, string odemeTuru);
}
