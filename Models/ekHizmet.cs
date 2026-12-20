using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("ekHizmet")]
public class ekHizmet
{
    [Key]
    public int hizmetId { get; set; }
    public string hizmetAdi { get; set; } = "";
    public int Otelid { get; set; }
    public double hizmetFiyati { get; set; }

    [ForeignKey(nameof(Otelid))]
    public Otel Otel { get; set; } = null!;
    public List<KonaklamaHizmeti> konaklamaHizmetleri { get; set; } = new();
}
