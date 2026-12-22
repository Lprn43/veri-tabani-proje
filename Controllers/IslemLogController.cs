using Microsoft.AspNetCore.Mvc;
using OtelRezervasyonAPI.Services.Interfaces;

namespace OtelRezervasyonAPI.Controllers;

[ApiController]
[Route("api/[controller]")]
public class IslemLogController : ControllerBase
{
    private readonly IIslemLogService _service;
    public IslemLogController(IIslemLogService service) => _service = service;

    [HttpGet]
    public async Task<IActionResult> TumunuGetir() => Ok(await _service.TumLoglariGetirAsync());
}
