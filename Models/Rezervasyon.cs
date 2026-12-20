using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("Rezervasyon")]
public class Rezervasyon
{
    [Key]
    public int rezervasyonId { get; set; }
    public int misafirId { get; set; }
    public int odaId { get; set; }
    public DateOnly girisTarihi { get; set; }
    public DateOnly cikisTarihi { get; set; }
    public string durum { get; set; } = "";
    public DateOnly olusturmaTarihi { get; set; }

    [ForeignKey(nameof(misafirId))]
    public Misafir Misafir { get; set; } = null!;
    [ForeignKey(nameof(odaId))]
    public oda oda { get; set; } = null!;
    public Konaklama? Konaklama { get; set; }
}
