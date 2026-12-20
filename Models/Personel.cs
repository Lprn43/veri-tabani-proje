using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("Personel")]
public class Personel
{
    [Key]
    public int personelId { get; set; }
    public string ad { get; set; } = "";
    public string soyAd { get; set; } = "";
    public string gorev { get; set; } = "";
    public DateOnly iseGiris { get; set; }
    public int Otelid { get; set; }

    [ForeignKey(nameof(Otelid))]
    public Otel Otel { get; set; } = null!;
    public List<Konaklama> konaklamalar { get; set; } = new();
    public List<temizlikKaydi> temizlikKayitlari { get; set; } = new();
    public kullanici? kullanici { get; set; }
}
