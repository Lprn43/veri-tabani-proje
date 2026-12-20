using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("KonaklamaHizmeti")]
public class KonaklamaHizmeti
{
    [Key]
    public int konaklamaHizmetId { get; set; }
    public int konaklamaId { get; set; }
    public int? ekHizmetId { get; set; }
    public int? adet { get; set; }
    public DateOnly? tarih { get; set; }

    [ForeignKey(nameof(konaklamaId))]
    public Konaklama Konaklama { get; set; } = null!;
    [ForeignKey(nameof(ekHizmetId))]
    public ekHizmet? ekHizmet { get; set; }
}
