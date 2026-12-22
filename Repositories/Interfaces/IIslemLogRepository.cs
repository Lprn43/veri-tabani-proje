using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IIslemLogRepository
{
    Task<List<islemLog>> TumLoglariGetirAsync();
}
