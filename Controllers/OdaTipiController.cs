using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class OdaTipiController : ControllerBase
{
    private readonly IOdaTipiService _service;
    public OdaTipiController(IOdaTipiService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumOdaTipleriniGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var tip = await _service.IdIleOdaTipiGetirAsync(id);
        return tip is null ? NotFound() : Ok(tip);
    }

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] odaTipi odaTipi)
    {
        try
        {
            var olusan = await _service.OdaTipiEkleAsync(odaTipi);
            return CreatedAtAction(nameof(Getir), new { id = olusan.tipId }, olusan);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] odaTipi odaTipi)
    {
        if (id != odaTipi.tipId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.OdaTipiGuncelleAsync(odaTipi));
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.OdaTipiSilAsync(id) ? NoContent() : NotFound();
}
