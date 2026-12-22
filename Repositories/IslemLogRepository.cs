using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class IslemLogRepository : IIslemLogRepository
{
    private readonly OtelDbContext _db;
    public IslemLogRepository(OtelDbContext db) => _db = db;

    public async Task<List<islemLog>> TumLoglariGetirAsync() =>
        await _db.islemLog.AsNoTracking().OrderByDescending(l => l.islemTarihi).Take(100).ToListAsync();
}
