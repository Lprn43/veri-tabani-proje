using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class TemizlikKaydiController : ControllerBase
{
    private readonly ITemizlikKaydiService _service;
    public TemizlikKaydiController(ITemizlikKaydiService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumTemizlikKayitlariniGetirAsync());

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] temizlikKaydi kayit) =>
        Ok(await _service.TemizlikKaydiEkleAsync(kayit));

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] temizlikKaydi kayit)
    {
        if (id != kayit.temizlikKaydiId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.TemizlikKaydiGuncelleAsync(kayit));
    }
}
