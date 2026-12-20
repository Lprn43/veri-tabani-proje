using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("Konaklama")]
public class Konaklama
{
    [Key]
    public int konaklamaId { get; set; }
    public int rezervasyonId { get; set; }
    public DateOnly? gercekGirisTarihi { get; set; }
    public DateOnly? gercekCikisTarihi { get; set; }
    public int islemPersonelId { get; set; }

    [ForeignKey(nameof(rezervasyonId))]
    public Rezervasyon Rezervasyon { get; set; } = null!;
    [ForeignKey(nameof(islemPersonelId))]
    public Personel Personel { get; set; } = null!;
    public List<KonaklamaHizmeti> konaklamaHizmetleri { get; set; } = new();
    public List<Odeme> odemeler { get; set; } = new();
}
