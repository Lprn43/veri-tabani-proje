using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("oda")]
public class oda
{
    [Key]
    public int odaId { get; set; }
    public int odaNo { get; set; }
    public int kat { get; set; }
    public string durum { get; set; } = "";
    public int Otelid { get; set; }
    public int odaTipiId { get; set; }

    [ForeignKey(nameof(Otelid))]
    public Otel Otel { get; set; } = null!;
    [ForeignKey(nameof(odaTipiId))]
    public odaTipi odaTipi { get; set; } = null!;
    public List<Rezervasyon> rezervasyonlar { get; set; } = new();
    public List<temizlikKaydi> temizlikKayitlari { get; set; } = new();
}
