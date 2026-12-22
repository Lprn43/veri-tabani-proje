using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class OdaRepository : IOdaRepository
{
    private readonly OtelDbContext _db;

    public OdaRepository(OtelDbContext db) => _db = db;

    public async Task<List<oda>> TumOdalariGetirAsync()
    {
        return await _db.oda
            .AsNoTracking()
            .ToListAsync();
    }

    public async Task<oda?> IdIleOdaGetirAsync(int odaId)
    {
        return await _db.oda
            .AsNoTracking()
            .FirstOrDefaultAsync(o => o.odaId == odaId);
    }

    public async Task<oda> OdaEkleAsync(oda oda)
    {
        _db.oda.Add(oda);
        await _db.SaveChangesAsync();
        return oda;
    }

    public async Task<oda> OdaGuncelleAsync(oda oda)
    {
        _db.oda.Update(oda);
        await _db.SaveChangesAsync();
        return oda;
    }

    public async Task<bool> OdaSilAsync(int odaId)
    {
        var ODA = await _db.oda.FirstOrDefaultAsync(o => o.odaId == odaId);
        if (ODA is null)
            return false;

        _db.oda.Remove(ODA);
        await _db.SaveChangesAsync();
        return true;
    }
    public async Task<List<oda>> BosOdalariGetirAsync(int odaTipiId,int otelId,DateOnly baslangicTarihi,DateOnly bitisTarihi)
    {
        return await _db.oda
            .FromSql($"EXEC bosOdaListeleme @odaTipi={odaTipiId}, @otelId={otelId}, @baslangicTarihi={baslangicTarihi}, @bitisTarihi={bitisTarihi}")
            .AsNoTracking()
            .ToListAsync();
    }
}