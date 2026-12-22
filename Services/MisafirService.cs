using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class MisafirService : IMisafirService
{
    private readonly IMisafirRepository _repo;
    public MisafirService(IMisafirRepository repo) => _repo = repo;

    public Task<List<Misafir>> TumMisafirleriGetirAsync() => _repo.TumMisafirleriGetirAsync();
    public Task<Misafir?> IdIleMisafirGetirAsync(int misafirId) => _repo.IdIleMisafirGetirAsync(misafirId);
    public Task<Misafir> MisafirGuncelleAsync(Misafir misafir) => _repo.MisafirGuncelleAsync(misafir);
}
