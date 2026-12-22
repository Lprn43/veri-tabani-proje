using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Models.DTOs;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IKonaklamaService
{
    Task<List<Konaklama>> TumKonaklamalariGetirAsync();
    Task<List<Konaklama>> MisafirGecmisKonaklamalariGetirAsync(int misafirId);
    Task<List<BugunGirenCikanDto>> BugunGirenVeCikanlariGetirAsync();
    Task<Konaklama> CheckInYapAsync(int rezervasyonId, int islemPersonelId);
    Task CheckOutYapAsync(int konaklamaId, string odemeTuru);
    Task<KonaklamaTutarDto?> TutarHesaplaAsync(int konaklamaId);
}
