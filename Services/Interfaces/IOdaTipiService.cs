using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IOdaTipiService
{
    Task<List<odaTipi>> TumOdaTipleriniGetirAsync();
    Task<odaTipi?> IdIleOdaTipiGetirAsync(int tipId);
    Task<odaTipi> OdaTipiEkleAsync(odaTipi odaTipi);
    Task<odaTipi> OdaTipiGuncelleAsync(odaTipi odaTipi);
    Task<bool> OdaTipiSilAsync(int tipId);
}
