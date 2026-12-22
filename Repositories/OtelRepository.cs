using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class OtelRepository : IOtelRepository
{
    private readonly OtelDbContext _db;

    public OtelRepository(OtelDbContext db) => _db = db;

    public async Task<List<Otel>> TumOtelleriGetirAsync()
    {
        return await _db.Otel
            .AsNoTracking()
            .ToListAsync();
    }

    public async Task<Otel?> IdIleOtelGetirAsync(int otelId)
    {
        return await _db.Otel
            .AsNoTracking()
            .FirstOrDefaultAsync(o => o.Otelid == otelId);
    }

    public async Task<Otel> OtelEkleAsync(Otel otel)
    {
        _db.Otel.Add(otel);
        await _db.SaveChangesAsync();
        return otel;
    }

    public async Task<Otel> OtelGuncelleAsync(Otel otel)
    {
        _db.Otel.Update(otel);
        await _db.SaveChangesAsync();
        return otel;
    }

    public async Task<bool> OtelSilAsync(int otelId)
    {
        var otel = await _db.Otel.FirstOrDefaultAsync(o => o.Otelid == otelId);
        if (otel is null)
            return false;

        _db.Otel.Remove(otel);
        await _db.SaveChangesAsync();
        return true;
    }
}