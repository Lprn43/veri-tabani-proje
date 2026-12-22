using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class EkHizmetController : ControllerBase
{
    private readonly IEkHizmetService _service;
    public EkHizmetController(IEkHizmetService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumEkHizmetleriGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var hizmet = await _service.IdIleEkHizmetGetirAsync(id);
        return hizmet is null ? NotFound() : Ok(hizmet);
    }

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] ekHizmet ekHizmet)
    {
        try
        {
            var olusan = await _service.EkHizmetEkleAsync(ekHizmet);
            return CreatedAtAction(nameof(Getir), new { id = olusan.hizmetId }, olusan);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] ekHizmet ekHizmet)
    {
        if (id != ekHizmet.hizmetId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.EkHizmetGuncelleAsync(ekHizmet));
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.EkHizmetSilAsync(id) ? NoContent() : NotFound();
}
