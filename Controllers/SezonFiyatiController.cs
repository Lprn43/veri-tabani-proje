using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class SezonFiyatiController : ControllerBase
{
    private readonly ISezonFiyatiService _service;
    public SezonFiyatiController(ISezonFiyatiService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumSezonFiyatlariniGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var kayit = await _service.IdIleSezonFiyatiGetirAsync(id);
        return kayit is null ? NotFound() : Ok(kayit);
    }

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] sezonFiyati sezonFiyati)
    {
        try
        {
            var olusan = await _service.SezonFiyatiEkleAsync(sezonFiyati);
            return CreatedAtAction(nameof(Getir), new { id = olusan.fiyatId }, olusan);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] sezonFiyati sezonFiyati)
    {
        if (id != sezonFiyati.fiyatId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.SezonFiyatiGuncelleAsync(sezonFiyati));
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.SezonFiyatiSilAsync(id) ? NoContent() : NotFound();
}
