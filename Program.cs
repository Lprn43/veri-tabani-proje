using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Repositories;
using OtelRezervasyonAPI.Repositories.Interfaces;
using OtelRezervasyonAPI.Services;
using OtelRezervasyonAPI.Services.Interfaces;

var builder = WebApplication.CreateBuilder(args);

// 1. Controller'ları ekle
builder.Services.AddControllers();

// 2. Swagger/Swashbuckle ekle
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddDbContext<OtelDbContext>(options => options.UseSqlServer(builder.Configuration.GetConnectionString("DefaultConnection")));

// Repository kayıtları
builder.Services.AddScoped<IOtelRepository, OtelRepository>();
builder.Services.AddScoped<IOdaTipiRepository, OdaTipiRepository>();
builder.Services.AddScoped<IOdaRepository, OdaRepository>();
builder.Services.AddScoped<ISezonFiyatiRepository, SezonFiyatiRepository>();
builder.Services.AddScoped<IMisafirRepository, MisafirRepository>();
builder.Services.AddScoped<IPersonelRepository, PersonelRepository>();
builder.Services.AddScoped<IKullaniciRepository, KullaniciRepository>();
builder.Services.AddScoped<IRezervasyonRepository, RezervasyonRepository>();
builder.Services.AddScoped<IKonaklamaRepository, KonaklamaRepository>();
builder.Services.AddScoped<IEkHizmetRepository, EkHizmetRepository>();
builder.Services.AddScoped<IKonaklamaHizmetiRepository, KonaklamaHizmetiRepository>();
builder.Services.AddScoped<IOdemeRepository, OdemeRepository>();
builder.Services.AddScoped<ITemizlikKaydiRepository, TemizlikKaydiRepository>();
builder.Services.AddScoped<IIslemLogRepository, IslemLogRepository>();
builder.Services.AddScoped<IRaporRepository, RaporRepository>();

// Service kayıtları
builder.Services.AddScoped<IAuthService, AuthService>();
builder.Services.AddScoped<IOtelService, OtelService>();
builder.Services.AddScoped<IOdaTipiService, OdaTipiService>();
builder.Services.AddScoped<IOdaService, OdaService>();
builder.Services.AddScoped<ISezonFiyatiService, SezonFiyatiService>();
builder.Services.AddScoped<IMisafirService, MisafirService>();
builder.Services.AddScoped<IPersonelService, PersonelService>();
builder.Services.AddScoped<IRezervasyonService, RezervasyonService>();
builder.Services.AddScoped<IKonaklamaService, KonaklamaService>();
builder.Services.AddScoped<IEkHizmetService, EkHizmetService>();
builder.Services.AddScoped<IKonaklamaHizmetiService, KonaklamaHizmetiService>();
builder.Services.AddScoped<IOdemeService, OdemeService>();
builder.Services.AddScoped<ITemizlikKaydiService, TemizlikKaydiService>();
builder.Services.AddScoped<IIslemLogService, IslemLogService>();
builder.Services.AddScoped<IRaporService, RaporService>();

var app = builder.Build();

// 3. Development ortamında Swagger UI'yi aç
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();      // JSON spec'i üretir (/swagger/v1/swagger.json)
    app.UseSwaggerUI();    // UI'yi açar (/swagger)
}

app.UseHttpsRedirection();
app.UseAuthorization();
app.MapGet("/test-db", async (OtelDbContext db) =>
    await db.Database.CanConnectAsync()
        ? Results.Ok("Bağlantı BAŞARILI")
        : Results.Problem("Bağlanılamadı"));
app.MapGet("/test-oteller", async (OtelDbContext db) =>
    Results.Ok(await db.Otel.ToListAsync()));
app.MapGet("/test-misafir",async (OtelDbContext db) =>
    Results.Ok(await db.Misafir.ToListAsync()));
app.MapControllers();
app.Run();