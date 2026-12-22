using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class SezonFiyatiRepository : ISezonFiyatiRepository
{
    private readonly OtelDbContext _db;
    public SezonFiyatiRepository(OtelDbContext db) => _db = db;

    public async Task<List<sezonFiyati>> TumSezonFiyatlariniGetirAsync() =>
        await _db.sezonFiyati.AsNoTracking().ToListAsync();

    public async Task<sezonFiyati?> IdIleSezonFiyatiGetirAsync(int fiyatId) =>
        await _db.sezonFiyati.FindAsync(fiyatId);

    public async Task<sezonFiyati> SezonFiyatiEkleAsync(sezonFiyati sezonFiyati)
    {
        _db.sezonFiyati.Add(sezonFiyati);
        await _db.SaveChangesAsync();
        return sezonFiyati;
    }

    public async Task<sezonFiyati> SezonFiyatiGuncelleAsync(sezonFiyati sezonFiyati)
    {
        _db.sezonFiyati.Update(sezonFiyati);
        await _db.SaveChangesAsync();
        return sezonFiyati;
    }

    public async Task<bool> SezonFiyatiSilAsync(int fiyatId)
    {
        var kayit = await _db.sezonFiyati.FindAsync(fiyatId);
        if (kayit is null) return false;
        _db.sezonFiyati.Remove(kayit);
        await _db.SaveChangesAsync();
        return true;
    }
}
