using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IOtelService
{
    Task<List<Otel>> TumOtelleriGetirAsync();
    Task<Otel?> IdIleOtelGetirAsync(int otelId);
    Task<Otel> OtelEkleAsync(Otel otel);
    Task<Otel> OtelGuncelleAsync(Otel otel);
    Task<bool> OtelSilAsync(int otelId);
}
