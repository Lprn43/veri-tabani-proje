using OtelRezervasyonAPI.Models.DTOs;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IRaporRepository
{
    Task<DolulukGelirRaporDto> DolulukVeGelirRaporuGetirAsync(int otelId, DateOnly baslangicTarih, DateOnly bitisTarih);
}
