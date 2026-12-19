var builder = WebApplication.CreateBuilder(args);

// 1. Controller'ları ekle
builder.Services.AddControllers();

// 2. Swagger/Swashbuckle ekle
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

// 3. Development ortamında Swagger UI'yi aç
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();      // JSON spec'i üretir (/swagger/v1/swagger.json)
    app.UseSwaggerUI();    // UI'yi açar (/swagger)
}

app.UseHttpsRedirection();
app.UseAuthorization();
app.MapControllers();
app.Run();