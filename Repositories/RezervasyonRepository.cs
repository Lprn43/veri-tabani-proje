using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class RezervasyonRepository : IRezervasyonRepository
{
    private readonly OtelDbContext _db;
    public RezervasyonRepository(OtelDbContext db) => _db = db;

    public async Task<List<Rezervasyon>> TumRezervasyonlariGetirAsync() =>
        await _db.Rezervasyon.AsNoTracking().ToListAsync();

    public async Task<List<Rezervasyon>> MisafireGoreGetirAsync(int misafirId) =>
        await _db.Rezervasyon.AsNoTracking().Where(r => r.misafirId == misafirId).ToListAsync();

    public async Task<Rezervasyon?> IdIleRezervasyonGetirAsync(int rezervasyonId) =>
        await _db.Rezervasyon.FindAsync(rezervasyonId);

    public async Task<Rezervasyon> RezervasyonEkleAsync(Rezervasyon rezervasyon)
    {
        _db.Rezervasyon.Add(rezervasyon);
        await _db.SaveChangesAsync();
        return rezervasyon;
    }

    public async Task<Rezervasyon> RezervasyonGuncelleAsync(Rezervasyon rezervasyon)
    {
        _db.Rezervasyon.Update(rezervasyon);
        await _db.SaveChangesAsync();
        return rezervasyon;
    }

    public async Task<bool> RezervasyonSilAsync(int rezervasyonId)
    {
        var kayit = await _db.Rezervasyon.FindAsync(rezervasyonId);
        if (kayit is null) return false;
        _db.Rezervasyon.Remove(kayit);
        await _db.SaveChangesAsync();
        return true;
    }
}
