using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IOdemeRepository
{
    Task<List<Odeme>> TumOdemeleriGetirAsync();
    Task<List<Odeme>> KonaklamayaGoreGetirAsync(int konaklamaId);
    Task<Odeme?> IdIleOdemeGetirAsync(int odemeId);
    Task<Odeme> OdemeEkleAsync(Odeme odeme);
}
