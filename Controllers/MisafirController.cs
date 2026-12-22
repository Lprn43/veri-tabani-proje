using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class MisafirController : ControllerBase
{
    private readonly IMisafirService _service;
    public MisafirController(IMisafirService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumMisafirleriGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var misafir = await _service.IdIleMisafirGetirAsync(id);
        return misafir is null ? NotFound() : Ok(misafir);
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] Misafir misafir)
    {
        if (id != misafir.misafirId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.MisafirGuncelleAsync(misafir));
    }
}
