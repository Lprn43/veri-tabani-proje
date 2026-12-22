using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class EkHizmetRepository : IEkHizmetRepository
{
    private readonly OtelDbContext _db;
    public EkHizmetRepository(OtelDbContext db) => _db = db;

    public async Task<List<ekHizmet>> TumEkHizmetleriGetirAsync() =>
        await _db.ekHizmet.AsNoTracking().ToListAsync();

    public async Task<ekHizmet?> IdIleEkHizmetGetirAsync(int hizmetId) =>
        await _db.ekHizmet.FindAsync(hizmetId);

    public async Task<ekHizmet> EkHizmetEkleAsync(ekHizmet ekHizmet)
    {
        _db.ekHizmet.Add(ekHizmet);
        await _db.SaveChangesAsync();
        return ekHizmet;
    }

    public async Task<ekHizmet> EkHizmetGuncelleAsync(ekHizmet ekHizmet)
    {
        _db.ekHizmet.Update(ekHizmet);
        await _db.SaveChangesAsync();
        return ekHizmet;
    }

    public async Task<bool> EkHizmetSilAsync(int hizmetId)
    {
        var kayit = await _db.ekHizmet.FindAsync(hizmetId);
        if (kayit is null) return false;
        _db.ekHizmet.Remove(kayit);
        await _db.SaveChangesAsync();
        return true;
    }
}
