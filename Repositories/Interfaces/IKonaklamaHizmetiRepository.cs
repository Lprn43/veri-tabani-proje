using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IKonaklamaHizmetiRepository
{
    Task<List<KonaklamaHizmeti>> KonaklamayaGoreGetirAsync(int konaklamaId);
    Task<KonaklamaHizmeti?> IdIleGetirAsync(int konaklamaHizmetId);
    Task<KonaklamaHizmeti> KonaklamaHizmetiEkleAsync(KonaklamaHizmeti hizmet);
    Task<bool> KonaklamaHizmetiSilAsync(int konaklamaHizmetId);
}
