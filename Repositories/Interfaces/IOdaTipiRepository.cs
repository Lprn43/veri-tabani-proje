using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IOdaTipiRepository
{
    Task <List<odaTipi>> TumOdaTipleriniGetirAsync();
    Task <odaTipi?> IdIleOdaTipiGetirAsync(int tipId);
    Task <odaTipi> OdaTipiEkleAsync(odaTipi odaTipi);
    Task <odaTipi> OdaTipiGuncelleAsync(odaTipi odaTipi);
    Task<bool> OdaTipiSilAsync(int tipId);
}