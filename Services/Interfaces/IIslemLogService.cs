using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IIslemLogService
{
    Task<List<islemLog>> TumLoglariGetirAsync();
}
