using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;
public class OdaTipiRepository : IOdaTipiRepository
{
    private readonly OtelDbContext _db;

    public OdaTipiRepository(OtelDbContext db) => _db = db;

    public async Task<List<odaTipi>> TumOdaTipleriniGetirAsync()
    {
        return await _db.odaTipi.AsNoTracking().ToListAsync();
    }
    public async Task<odaTipi?> IdIleOdaTipiGetirAsync(int tipId)
    {
        return await _db.odaTipi.AsNoTracking().FirstOrDefaultAsync(o => o.tipId == tipId);
    }
    public async Task<odaTipi> OdaTipiEkleAsync(odaTipi odaTipi)
    {
        _db.odaTipi.Add(odaTipi);
        await _db.SaveChangesAsync();
        return odaTipi;
    }
    public async Task<odaTipi> OdaTipiGuncelleAsync(odaTipi odaTipi)
    {
        _db.odaTipi.Update(odaTipi);
        await _db.SaveChangesAsync();
        return odaTipi;
    }
    public async Task<bool> OdaTipiSilAsync(int tipId)
    {
        var tip = await _db.odaTipi.FirstOrDefaultAsync(o => o.tipId == tipId);
        if(tip is null)
        {
            return false;
        }
        _db.odaTipi.Remove(tip);
        await _db.SaveChangesAsync();
        return true;
    }
}