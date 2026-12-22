using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class KonaklamaController : ControllerBase
{
    private readonly IKonaklamaService _service;
    public KonaklamaController(IKonaklamaService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumKonaklamalariGetirAsync());

    [HttpGet("misafir/{misafirId:int}")]
    public async Task<IActionResult> MisafirGecmisi(int misafirId) =>
        Ok(await _service.MisafirGecmisKonaklamalariGetirAsync(misafirId));

    [HttpGet("bugun")]
    public async Task<IActionResult> BugunGirenVeCikanlar() =>
        Ok(await _service.BugunGirenVeCikanlariGetirAsync());

    [HttpPost("check-in")]
    public async Task<IActionResult> CheckIn([FromQuery] int rezervasyonId, [FromQuery] int personelId)
    {
        try
        {
            return Ok(await _service.CheckInYapAsync(rezervasyonId, personelId));
        }
        catch (Exception ex) when (ex is KeyNotFoundException or InvalidOperationException)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPost("check-out")]
    public async Task<IActionResult> CheckOut([FromQuery] int konaklamaId, [FromQuery] string odemeTuru)
    {
        await _service.CheckOutYapAsync(konaklamaId, odemeTuru);
        return Ok(new { mesaj = "Check-out işlemi tamamlandı." });
    }

    [HttpGet("{konaklamaId:int}/tutar")]
    public async Task<IActionResult> TutarHesapla(int konaklamaId)
    {
        var sonuc = await _service.TutarHesaplaAsync(konaklamaId);
        return sonuc is null ? NotFound() : Ok(sonuc);
    }
}
