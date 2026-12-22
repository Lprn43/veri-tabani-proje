using OtelRezervasyonAPI.Models.DTOs;

namespace OtelRezervasyonAPI.Services.Interfaces;

public interface IAuthService
{
    Task<AuthResponseDto> KayitOlAsync(RegisterMisafirRequestDto request);
    Task<AuthResponseDto> GirisYapAsync(LoginRequestDto request);
}
