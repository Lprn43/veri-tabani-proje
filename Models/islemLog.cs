using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("islemLog")]
public class islemLog
{
    [Key]
    public int islemId { get; set; }
    public DateTime islemTarihi { get; set; } = DateTime.Now;
    public string tabloAdi { get; set; } = "";
    public int kayitId { get; set; }
}
