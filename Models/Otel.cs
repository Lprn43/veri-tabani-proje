using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OtelRezervasyonAPI.Models;

[Table("Otel")]
public class Otel
{
    [Key]
    public int Otelid { get; set; }
    public string sehir { get; set; } = "";
    public string ad { get; set; } = "";
    public int yildizMiktari { get; set; }

    public List<oda> odalar { get; set; } = new();
    public List<odaTipi> odaTipleri { get; set; } = new();
    public List<Personel> personeller { get; set; } = new();
    public List<ekHizmet> ekHizmetler { get; set; } = new();
}
