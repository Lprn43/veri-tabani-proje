using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IOdemeService
{
    Task<List<Odeme>> TumOdemeleriGetirAsync();
    Task<List<Odeme>> KonaklamayaGoreGetirAsync(int konaklamaId);
    Task<Odeme> OdemeAlAsync(Odeme odeme);
}
