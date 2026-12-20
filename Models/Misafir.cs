using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("Misafir")]
public class Misafir
{
    [Key]
    public int misafirId { get; set; }
    public string ad { get; set; } = "";
    public string soyad { get; set; } = "";
    public string TCpasaport { get; set; } = "";
    public string telNo { get; set; } = "";
    public string ePosta { get; set; } = "";
    public DateOnly dogumTarihi { get; set; }

    public List<Rezervasyon> rezervasyonlar { get; set; } = new();
    public kullanici? kullanici { get; set; }
}
