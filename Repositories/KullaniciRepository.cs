using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class KullaniciRepository : IKullaniciRepository
{
    private readonly OtelDbContext _db;
    public KullaniciRepository(OtelDbContext db) => _db = db;

    public async Task<kullanici?> KullaniciAdIleGetirAsync(string kullaniciAd) =>
        await _db.kullanici.AsNoTracking().FirstOrDefaultAsync(k => k.kullaniciAd == kullaniciAd);

    public async Task<kullanici?> IdIleGetirAsync(int kulId) =>
        await _db.kullanici.FindAsync(kulId);

    public async Task<kullanici> KullaniciEkleAsync(kullanici kullanici)
    {
        _db.kullanici.Add(kullanici);
        await _db.SaveChangesAsync();
        return kullanici;
    }
}
