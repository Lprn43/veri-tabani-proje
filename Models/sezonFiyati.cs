using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("sezonFiyati")]
public class sezonFiyati
{
    [Key]
    public int fiyatId { get; set; }
    public int tipId { get; set; }
    public DateOnly baslangicTarih { get; set; }
    public DateOnly bitisTarih { get; set; }
    public double gecelikFiyat { get; set; }

    [ForeignKey(nameof(tipId))]
    public odaTipi odaTipi { get; set; } = null!;
}
