using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class OdemeController : ControllerBase
{
    private readonly IOdemeService _service;
    public OdemeController(IOdemeService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumOdemeleriGetirAsync());

    [HttpGet("konaklama/{konaklamaId:int}")]
    public async Task<IActionResult> KonaklamayaGoreGetir(int konaklamaId) =>
        Ok(await _service.KonaklamayaGoreGetirAsync(konaklamaId));

    [HttpPost]
    public async Task<IActionResult> OdemeAl([FromBody] Odeme odeme)
    {
        try
        {
            return Ok(await _service.OdemeAlAsync(odeme));
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }
}
