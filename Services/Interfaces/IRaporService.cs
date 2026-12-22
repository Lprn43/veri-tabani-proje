using OtelRezervasyonAPI.Models.DTOs;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IRaporService
{
    Task<DolulukGelirRaporDto> DolulukVeGelirRaporuGetirAsync(int otelId, DateOnly baslangicTarih, DateOnly bitisTarih);
}
