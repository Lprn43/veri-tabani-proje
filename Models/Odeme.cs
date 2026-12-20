using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("Odeme")]
public class Odeme
{
    [Key]
    public int odemeId { get; set; }
    public int konaklamaId { get; set; }
    public double tutar { get; set; }
    public string odemeTuru { get; set; } = "";
    public DateOnly tarih { get; set; }

    [ForeignKey(nameof(konaklamaId))]
    public Konaklama Konaklama { get; set; } = null!;
}
