using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class OtelController : ControllerBase
{
    private readonly IOtelService _service;
    public OtelController(IOtelService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumOtelleriGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var otel = await _service.IdIleOtelGetirAsync(id);
        return otel is null ? NotFound() : Ok(otel);
    }

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] Otel otel)
    {
        try
        {
            var olusan = await _service.OtelEkleAsync(otel);
            return CreatedAtAction(nameof(Getir), new { id = olusan.Otelid }, olusan);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] Otel otel)
    {
        if (id != otel.Otelid) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.OtelGuncelleAsync(otel));
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.OtelSilAsync(id) ? NoContent() : NotFound();
}
