using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class RaporController : ControllerBase
{
    private readonly IRaporService _service;
    public RaporController(IRaporService service) => _service = service;

    [HttpGet("doluluk-ve-gelir")]
    public async Task<IActionResult> DolulukVeGelir(
        [FromQuery] int otelId,
        [FromQuery] DateOnly baslangic,
        [FromQuery] DateOnly bitis)
    {
        try
        {
            return Ok(await _service.DolulukVeGelirRaporuGetirAsync(otelId, baslangic, bitis));
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { mesaj = ex.Message });
        }
    }
}
