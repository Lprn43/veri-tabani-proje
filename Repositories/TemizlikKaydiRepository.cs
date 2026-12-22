using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class TemizlikKaydiRepository : ITemizlikKaydiRepository
{
    private readonly OtelDbContext _db;
    public TemizlikKaydiRepository(OtelDbContext db) => _db = db;

    public async Task<List<temizlikKaydi>> TumTemizlikKayitlariniGetirAsync() =>
        await _db.temizlikKaydi.AsNoTracking().ToListAsync();

    public async Task<temizlikKaydi?> IdIleGetirAsync(int temizlikKaydiId) =>
        await _db.temizlikKaydi.FindAsync(temizlikKaydiId);

    public async Task<temizlikKaydi> TemizlikKaydiEkleAsync(temizlikKaydi kayit)
    {
        _db.temizlikKaydi.Add(kayit);
        await _db.SaveChangesAsync();
        return kayit;
    }

    public async Task<temizlikKaydi> TemizlikKaydiGuncelleAsync(temizlikKaydi kayit)
    {
        _db.temizlikKaydi.Update(kayit);
        await _db.SaveChangesAsync();
        return kayit;
    }
}
