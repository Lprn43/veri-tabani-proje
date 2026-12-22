using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IKonaklamaHizmetiService
{
    Task<List<KonaklamaHizmeti>> KonaklamayaGoreGetirAsync(int konaklamaId);
    Task<KonaklamaHizmeti> KonaklamaHizmetiEkleAsync(KonaklamaHizmeti hizmet);
    Task<bool> KonaklamaHizmetiSilAsync(int konaklamaHizmetId);
}
