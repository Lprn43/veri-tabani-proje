using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("temizlikKaydi")]
public class temizlikKaydi
{
    [Key]
    public int temizlikKaydiId { get; set; }
    public int PersonelId { get; set; }
    public int odaId { get; set; }
    public DateOnly tarih { get; set; }
    public string durum { get; set; } = "";

    [ForeignKey(nameof(PersonelId))]
    public Personel Personel { get; set; } = null!;
    [ForeignKey(nameof(odaId))]
    public oda oda { get; set; } = null!;
}
