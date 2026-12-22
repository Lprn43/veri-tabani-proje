using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Models.DTOs;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class KonaklamaRepository : IKonaklamaRepository
{
    private readonly OtelDbContext _db;
    public KonaklamaRepository(OtelDbContext db) => _db = db;

    public async Task<List<Konaklama>> TumKonaklamalariGetirAsync() =>
        await _db.Konaklama.AsNoTracking().ToListAsync();

    public async Task<List<Konaklama>> MisafireGoreGecmisGetirAsync(int misafirId) =>
        await _db.Konaklama
            .Include(k => k.Rezervasyon)
            .AsNoTracking()
            .Where(k => k.Rezervasyon.misafirId == misafirId)
            .ToListAsync();

    public async Task<Konaklama?> IdIleKonaklamaGetirAsync(int konaklamaId) =>
        await _db.Konaklama.FindAsync(konaklamaId);

    public async Task<Konaklama> KonaklamaEkleAsync(Konaklama konaklama)
    {
        _db.Konaklama.Add(konaklama);
        await _db.SaveChangesAsync();
        return konaklama;
    }

    public async Task<Konaklama> KonaklamaGuncelleAsync(Konaklama konaklama)
    {
        _db.Konaklama.Update(konaklama);
        await _db.SaveChangesAsync();
        return konaklama;
    }

    public async Task<List<BugunGirenCikanDto>> BugunGirenVeCikanlariGetirAsync() =>
        await _db.Database
            .SqlQueryRaw<BugunGirenCikanDto>("SELECT * FROM BugunGirenlerVeCikanlar")
            .ToListAsync();

    public async Task<KonaklamaTutarDto?> KonaklamaTutarHesaplaAsync(int konaklamaId)
    {
        var sonuc = await _db.Database
            .SqlQuery<KonaklamaTutarDto>($"EXEC KonaklamaTutarHesapla @konaklamaId={konaklamaId}")
            .ToListAsync();
        return sonuc.FirstOrDefault();
    }

    public async Task CheckOutYapAsync(int konaklamaId, string odemeTuru) =>
        await _db.Database.ExecuteSqlInterpolatedAsync(
            $"EXEC CheckOutYap @konaklamaID={konaklamaId}, @odemeTuru={odemeTuru}");
}
