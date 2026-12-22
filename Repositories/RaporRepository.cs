using System.Data;
using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models.DTOs;
using OtelRezervasyonAPI.Repositories.Interfaces;

namespace OtelRezervasyonAPI.Repositories;

public class RaporRepository : IRaporRepository
{
    private readonly OtelDbContext _db;
    public RaporRepository(OtelDbContext db) => _db = db;

    public async Task<DolulukGelirRaporDto> DolulukVeGelirRaporuGetirAsync(int otelId, DateOnly baslangicTarih, DateOnly bitisTarih)
    {
        var dolulukOranParam = new SqlParameter("@dolulukOran", SqlDbType.Decimal)
        {
            Precision = 5,
            Scale = 2,
            Direction = ParameterDirection.Output
        };
        var doluOdaParam = new SqlParameter("@doluOda", SqlDbType.Int) { Direction = ParameterDirection.Output };
        var toplamOdaParam = new SqlParameter("@toplamOda", SqlDbType.Int) { Direction = ParameterDirection.Output };
        var toplamGelirParam = new SqlParameter("@toplamGelir", SqlDbType.Decimal)
        {
            Precision = 18,
            Scale = 2,
            Direction = ParameterDirection.Output
        };

        await _db.Database.ExecuteSqlRawAsync(
            "EXEC dolulukOraniVeGelirRaporu @dolulukOran OUTPUT, @doluOda OUTPUT, @toplamOda OUTPUT, @otelId, @baslangicTarih, @bitisTarih, @toplamGelir OUTPUT",
            dolulukOranParam,
            doluOdaParam,
            toplamOdaParam,
            new SqlParameter("@otelId", otelId),
            new SqlParameter("@baslangicTarih", baslangicTarih.ToDateTime(TimeOnly.MinValue)),
            new SqlParameter("@bitisTarih", bitisTarih.ToDateTime(TimeOnly.MinValue)),
            toplamGelirParam);

        return new DolulukGelirRaporDto
        {
            DolulukOran = dolulukOranParam.Value is DBNull ? 0 : (decimal)dolulukOranParam.Value,
            DoluOda = doluOdaParam.Value is DBNull ? 0 : (int)doluOdaParam.Value,
            ToplamOda = toplamOdaParam.Value is DBNull ? 0 : (int)toplamOdaParam.Value,
            ToplamGelir = toplamGelirParam.Value is DBNull ? 0 : (decimal)toplamGelirParam.Value
        };
    }
}
