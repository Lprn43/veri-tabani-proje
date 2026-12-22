using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class MisafirRepository : IMisafirRepository
{
    private readonly OtelDbContext _db;
    public MisafirRepository(OtelDbContext db) => _db = db;

    public async Task<List<Misafir>> TumMisafirleriGetirAsync() =>
        await _db.Misafir.AsNoTracking().ToListAsync();

    public async Task<Misafir?> IdIleMisafirGetirAsync(int misafirId) =>
        await _db.Misafir.FindAsync(misafirId);

    public async Task<Misafir?> EpostaIleMisafirGetirAsync(string ePosta) =>
        await _db.Misafir.AsNoTracking().FirstOrDefaultAsync(m => m.ePosta == ePosta);

    public async Task<Misafir> MisafirEkleAsync(Misafir misafir)
    {
        _db.Misafir.Add(misafir);
        await _db.SaveChangesAsync();
        return misafir;
    }

    public async Task<Misafir> MisafirGuncelleAsync(Misafir misafir)
    {
        _db.Misafir.Update(misafir);
        await _db.SaveChangesAsync();
        return misafir;
    }

    public async Task<bool> MisafirSilAsync(int misafirId)
    {
        var kayit = await _db.Misafir.FindAsync(misafirId);
        if (kayit is null) return false;
        _db.Misafir.Remove(kayit);
        await _db.SaveChangesAsync();
        return true;
    }
}
