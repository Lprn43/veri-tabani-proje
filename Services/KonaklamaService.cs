using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Models.DTOs;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Services;

public class KonaklamaService : IKonaklamaService
{
    private readonly IKonaklamaRepository _konaklamaRepo;
    private readonly IRezervasyonRepository _rezervasyonRepo;

    public KonaklamaService(IKonaklamaRepository konaklamaRepo, IRezervasyonRepository rezervasyonRepo)
    {
        _konaklamaRepo = konaklamaRepo;
        _rezervasyonRepo = rezervasyonRepo;
    }

    public Task<List<Konaklama>> TumKonaklamalariGetirAsync() => _konaklamaRepo.TumKonaklamalariGetirAsync();
    public Task<List<Konaklama>> MisafirGecmisKonaklamalariGetirAsync(int misafirId) => _konaklamaRepo.MisafireGoreGecmisGetirAsync(misafirId);
    public Task<List<BugunGirenCikanDto>> BugunGirenVeCikanlariGetirAsync() => _konaklamaRepo.BugunGirenVeCikanlariGetirAsync();
    public Task<KonaklamaTutarDto?> TutarHesaplaAsync(int konaklamaId) => _konaklamaRepo.KonaklamaTutarHesaplaAsync(konaklamaId);

    public async Task<Konaklama> CheckInYapAsync(int rezervasyonId, int islemPersonelId)
    {
        var rezervasyon = await _rezervasyonRepo.IdIleRezervasyonGetirAsync(rezervasyonId)
            ?? throw new KeyNotFoundException("Rezervasyon bulunamadı.");

        if (rezervasyon.durum == "İptal")
            throw new InvalidOperationException("İptal edilmiş rezervasyona check-in yapılamaz.");

        var konaklama = new Konaklama
        {
            rezervasyonId = rezervasyonId,
            gercekGirisTarihi = DateOnly.FromDateTime(DateTime.Today),
            islemPersonelId = islemPersonelId
        };

        return await _konaklamaRepo.KonaklamaEkleAsync(konaklama);
    }

    public Task CheckOutYapAsync(int konaklamaId, string odemeTuru) =>
        _konaklamaRepo.CheckOutYapAsync(konaklamaId, odemeTuru);
}
