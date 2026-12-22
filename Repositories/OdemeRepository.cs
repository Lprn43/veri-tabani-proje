using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class OdemeRepository : IOdemeRepository
{
    private readonly OtelDbContext _db;
    public OdemeRepository(OtelDbContext db) => _db = db;

    public async Task<List<Odeme>> TumOdemeleriGetirAsync() =>
        await _db.Odeme.AsNoTracking().ToListAsync();

    public async Task<List<Odeme>> KonaklamayaGoreGetirAsync(int konaklamaId) =>
        await _db.Odeme.AsNoTracking().Where(o => o.konaklamaId == konaklamaId).ToListAsync();

    public async Task<Odeme?> IdIleOdemeGetirAsync(int odemeId) =>
        await _db.Odeme.FindAsync(odemeId);

    public async Task<Odeme> OdemeEkleAsync(Odeme odeme)
    {
        _db.Odeme.Add(odeme);
        await _db.SaveChangesAsync();
        return odeme;
    }
}
