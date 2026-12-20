using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;

var builder = WebApplication.CreateBuilder(args);

// 1. Controller'ları ekle
builder.Services.AddControllers();

// 2. Swagger/Swashbuckle ekle
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddDbContext<OtelDbContext>(options => options.UseSqlServer(builder.Configuration.GetConnectionString("DefaultConnection")));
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