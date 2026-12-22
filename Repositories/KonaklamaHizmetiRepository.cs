using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class KonaklamaHizmetiRepository : IKonaklamaHizmetiRepository
{
    private readonly OtelDbContext _db;
    public KonaklamaHizmetiRepository(OtelDbContext db) => _db = db;

    public async Task<List<KonaklamaHizmeti>> KonaklamayaGoreGetirAsync(int konaklamaId) =>
        await _db.konaklamaHizmeti.AsNoTracking().Where(k => k.konaklamaId == konaklamaId).ToListAsync();

    public async Task<KonaklamaHizmeti?> IdIleGetirAsync(int konaklamaHizmetId) =>
        await _db.konaklamaHizmeti.FindAsync(konaklamaHizmetId);

    public async Task<KonaklamaHizmeti> KonaklamaHizmetiEkleAsync(KonaklamaHizmeti hizmet)
    {
        _db.konaklamaHizmeti.Add(hizmet);
        await _db.SaveChangesAsync();
        return hizmet;
    }

    public async Task<bool> KonaklamaHizmetiSilAsync(int konaklamaHizmetId)
    {
        var kayit = await _db.konaklamaHizmeti.FindAsync(konaklamaHizmetId);
        if (kayit is null) return false;
        _db.konaklamaHizmeti.Remove(kayit);
        await _db.SaveChangesAsync();
        return true;
    }
}
