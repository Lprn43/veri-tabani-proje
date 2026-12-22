using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class IslemLogService : IIslemLogService
{
    private readonly IIslemLogRepository _repo;
    public IslemLogService(IIslemLogRepository repo) => _repo = repo;

    public Task<List<islemLog>> TumLoglariGetirAsync() => _repo.TumLoglariGetirAsync();
}
