using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class OdaController : ControllerBase
{
    private readonly IOdaService _service;
    public OdaController(IOdaService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumOdalariGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var oda = await _service.IdIleOdaGetirAsync(id);
        return oda is null ? NotFound() : Ok(oda);
    }

    [HttpGet("bos")]
    public async Task<IActionResult> BosOdaAra(
        [FromQuery] int odaTipiId,
        [FromQuery] int otelId,
        [FromQuery] DateOnly baslangic,
        [FromQuery] DateOnly bitis)
    {
        try
        {
            return Ok(await _service.BosOdaAraAsync(odaTipiId, otelId, baslangic, bitis));
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] oda oda)
    {
        var olusan = await _service.OdaEkleAsync(oda);
        return CreatedAtAction(nameof(Getir), new { id = olusan.odaId }, olusan);
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] oda oda)
    {
        if (id != oda.odaId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.OdaGuncelleAsync(oda));
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.OdaSilAsync(id) ? NoContent() : NotFound();
}
