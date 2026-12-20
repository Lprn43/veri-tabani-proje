using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("kullanici")]
public class kullanici
{
    [Key]
    public int kulId { get; set; }
    public string? kullaniciAd { get; set; }
    public string? sifre { get; set; }
    public string rol { get; set; } = "";
    public int? misafirId { get; set; }
    public int? personelId { get; set; }

    [ForeignKey(nameof(misafirId))]
    public Misafir? Misafir { get; set; }
    [ForeignKey(nameof(personelId))]
    public Personel? Personel { get; set; }
}
