using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("odaTipi")]
public class odaTipi
{
    [Key]
    public int tipId { get; set; }
    public string tipAdi { get; set; } = "";
    public int kapasite { get; set; }
    public string? aciklama { get; set; }
    public double temelFiyat { get; set; }
    public int Otelid { get; set; }

    [ForeignKey(nameof(Otelid))]
    public Otel Otel { get; set; } = null!;
    public List<oda> odalar { get; set; } = new();
    public List<sezonFiyati> sezonFiyatlari { get; set; } = new();
}
