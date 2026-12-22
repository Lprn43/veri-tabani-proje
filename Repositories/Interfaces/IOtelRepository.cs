using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IOtelRepository
{
    Task<List<Otel>> TumOtelleriGetirAsync();
    Task<Otel?> IdIleOtelGetirAsync(int otelId);
    Task<Otel> OtelEkleAsync(Otel otel);
    Task<Otel> OtelGuncelleAsync(Otel otel);
    Task<bool> OtelSilAsync(int otelId);
}