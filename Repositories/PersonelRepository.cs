using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class PersonelRepository : IPersonelRepository
{
    private readonly OtelDbContext _db;
    public PersonelRepository(OtelDbContext db) => _db = db;

    public async Task<List<Personel>> TumPersonelleriGetirAsync() =>
        await _db.Personel.AsNoTracking().ToListAsync();

    public async Task<Personel?> IdIlePersonelGetirAsync(int personelId) =>
        await _db.Personel.FindAsync(personelId);

    public async Task<Personel> PersonelEkleAsync(Personel personel)
    {
        _db.Personel.Add(personel);
        await _db.SaveChangesAsync();
        return personel;
    }

    public async Task<Personel> PersonelGuncelleAsync(Personel personel)
    {
        _db.Personel.Update(personel);
        await _db.SaveChangesAsync();
        return personel;
    }

    public async Task<bool> PersonelSilAsync(int personelId)
    {
        var kayit = await _db.Personel.FindAsync(personelId);
        if (kayit is null) return false;
        _db.Personel.Remove(kayit);
        await _db.SaveChangesAsync();
        return true;
    }
}
