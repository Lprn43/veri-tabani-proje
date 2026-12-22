using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class KonaklamaHizmetiController : ControllerBase
{
    private readonly IKonaklamaHizmetiService _service;
    public KonaklamaHizmetiController(IKonaklamaHizmetiService service) => _service = service;

    [HttpGet("konaklama/{konaklamaId:int}")]
    public async Task<IActionResult> KonaklamayaGoreGetir(int konaklamaId) =>
        Ok(await _service.KonaklamayaGoreGetirAsync(konaklamaId));

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] KonaklamaHizmeti hizmet)
    {
        try
        {
            return Ok(await _service.KonaklamaHizmetiEkleAsync(hizmet));
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.KonaklamaHizmetiSilAsync(id) ? NoContent() : NotFound();
}
