using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Models;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class PersonelController : ControllerBase
{
    private readonly IPersonelService _service;
    public PersonelController(IPersonelService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumPersonelleriGetirAsync());

    [HttpGet("{id:int}")]
    public async Task<IActionResult> Getir(int id)
    {
        var personel = await _service.IdIlePersonelGetirAsync(id);
        return personel is null ? NotFound() : Ok(personel);
    }

    [HttpPost]
    public async Task<IActionResult> Ekle([FromBody] Personel personel)
    {
        var olusan = await _service.PersonelEkleAsync(personel);
        return CreatedAtAction(nameof(Getir), new { id = olusan.personelId }, olusan);
    }

    [HttpPut("{id:int}")]
    public async Task<IActionResult> Guncelle(int id, [FromBody] Personel personel)
    {
        if (id != personel.personelId) return BadRequest(new { mesaj = "ID uyuşmuyor." });
        return Ok(await _service.PersonelGuncelleAsync(personel));
    }

    [HttpDelete("{id:int}")]
    public async Task<IActionResult> Sil(int id) =>
        await _service.PersonelSilAsync(id) ? NoContent() : NotFound();
}
