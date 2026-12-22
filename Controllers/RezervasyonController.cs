using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class RezervasyonController : ControllerBase
{
    private readonly IRezervasyonService _service;
    public RezervasyonController(IRezervasyonService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumRezervasyonlariGetirAsync());

    [HttpGet("misafir/{misafirId:int}")]
    public async Task<IActionResult> MisafireGoreGetir(int misafirId) =>
        Ok(await _service.MisafirRezervasyonlariniGetirAsync(misafirId));

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var rez = await _service.IdIleRezervasyonGetirAsync(id);
        return rez is null ? NotFound() : Ok(rez);
    }

    [HttpPost]
    public async Task<IActionResult> Olustur([FromBody] Rezervasyon rezervasyon)
    {
        try
        {
            var olusan = await _service.RezervasyonOlusturAsync(rezervasyon);
            return CreatedAtAction(nameof(Getir), new { id = olusan.rezervasyonId }, olusan);
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }

    [HttpPut("{id:int}/iptal")]
    public async Task<IActionResult> IptalEt(int id, [FromQuery] int? misafirId)
    {
        try
        {
            return Ok(await _service.RezervasyonIptalEtAsync(id, misafirId));
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { mesaj = ex.Message });
        }
        catch (UnauthorizedAccessException ex)
        {
            return Forbid(ex.Message);
        }
    }
}
