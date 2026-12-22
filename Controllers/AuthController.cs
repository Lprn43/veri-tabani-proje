using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models.DTOs;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class AuthController : ControllerBase
{
    private readonly IAuthService _authService;
    public AuthController(IAuthService authService) => _authService = authService;

    [HttpPost("register")]
    public async Task<IActionResult> Register([FromBody] RegisterMisafirRequestDto request)
    {
        try
        {
            return Ok(await _authService.KayitOlAsync(request));
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPost("login")]
    public async Task<IActionResult> Login([FromBody] LoginRequestDto request)
    {
        try
        {
            return Ok(await _authService.GirisYapAsync(request));
        }
        catch (UnauthorizedAccessException ex)
        {
            return Unauthorized(new { mesaj = ex.Message });
        }
    }
}
